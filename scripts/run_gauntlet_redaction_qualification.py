#!/usr/bin/env python3
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from runtime.integrations.gauntlet_redaction import (
    GauntletArgumentRedactor,
    GauntletEvidenceBoundary,
)

POLICY = ROOT / "integrations" / "gauntlet" / "redaction-policy.json"


def canaries() -> dict[str, str]:
    return {
        "password": "CorrectHorse" + "BatteryStaple!2026",
        "api_key": "sk-proj-" + "EXAMPLEEXAMPLEEXAMPLE123456",
        "authorization": "Bearer " + "abcdefghijklmnopqrstuvwxyz012345",
        "cookie": "session=" + "super-secret-cookie-value",
        "jwt": "eyJhbGciOiJIUzI1NiJ9." + "eyJzdWIiOiIxMjM0NTY3ODkwIn0." + "c2lnbmF0dXJlMTIzNDU2",
        "unknown": "A7v9Q2m4X8k1P6r3" + "T5w0Z9c8N7b6L5j4",
        "url": "https://admin:" + "secret-pass@example.test/v1",
        "private_key": "-----BEGIN " + "PRIVATE KEY-----\n" + "ZmFrZS1rZXktbWF0ZXJpYWw=\n" + "-----END " + "PRIVATE KEY-----",
    }


def payload(values: dict[str, str]) -> dict[str, Any]:
    return {
        "turn": 7,
        "toolUseId": "tool-gauntlet-redaction",
        "name": "submit_login",
        "arguments": {
            "username": "mellonelay",
            "password": values["password"],
            "api_key": values["api_key"],
            "headers": {
                "Authorization": values["authorization"],
                "Accept": "application/json",
            },
            "cookies": [{"name": "session", "value": values["cookie"]}],
            "identity": {
                "jwt": values["jwt"],
                "opaque_value": values["unknown"],
                "endpoint": values["url"],
                "private_key_material": values["private_key"],
            },
            "safe": {
                "selector": "#login-button",
                "count": 2,
                "description": "Fixture action retains useful non-secret structure.",
            },
        },
    }


def write_json(path: Path, value: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def describe_shape(value: Any, *, path: str = "$") -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    if isinstance(value, dict):
        rows.append({"path": path, "type": "object", "size": len(value)})
        for key, child in value.items():
            rows.extend(describe_shape(child, path=f"{path}.{key}"))
    elif isinstance(value, list):
        rows.append({"path": path, "type": "array", "size": len(value)})
        for index, child in enumerate(value):
            rows.extend(describe_shape(child, path=f"{path}[{index}]"))
    elif isinstance(value, str):
        rows.append({"path": path, "type": "string", "length": len(value)})
    elif value is None:
        rows.append({"path": path, "type": "null"})
    else:
        rows.append({"path": path, "type": type(value).__name__})
    return rows


def run(output_dir: Path) -> dict[str, Any]:
    values = canaries()
    raw_payload = payload(values)
    redactor = GauntletArgumentRedactor.from_file(POLICY)
    boundary = GauntletEvidenceBoundary(redactor)
    progress_events: list[dict[str, Any]] = []
    event_events: list[dict[str, Any]] = []

    before_shape = {
        "fixture_id": "gauntlet-redaction-canary-v1",
        "contains_raw_values": False,
        "shape": describe_shape(raw_payload),
        "canary_count": len(values),
    }
    write_json(output_dir / "before-shape.json", before_shape)

    prepared = boundary.publish(
        "tool_call",
        raw_payload,
        journal_path=output_dir / "sinks" / "run.jsonl",
        progress_observers=[
            lambda action, params: progress_events.append(
                {"action": action, "params": params}
            )
        ],
        event_observers=[event_events.append],
        trace_path=output_dir / "sinks" / "trace.json",
        artifact_path=output_dir / "sinks" / "artifact.json",
    )
    write_json(output_dir / "sinks" / "progress-observer.json", progress_events)
    write_json(output_dir / "sinks" / "event-observer.json", event_events)
    write_json(
        output_dir / "after-redaction.json",
        {
            "fixture_id": "gauntlet-redaction-canary-v1",
            "event": prepared,
            "contains_raw_values": False,
        },
    )

    leaks: list[dict[str, str]] = []
    for path in sorted(candidate for candidate in output_dir.rglob("*") if candidate.is_file()):
        raw = path.read_bytes()
        for name, secret in values.items():
            if secret.encode("utf-8") in raw:
                leaks.append({"path": path.relative_to(output_dir).as_posix(), "canary": name})

    same_event = (
        json.loads((output_dir / "sinks" / "run.jsonl").read_text(encoding="utf-8"))
        == prepared
        == json.loads((output_dir / "sinks" / "trace.json").read_text(encoding="utf-8"))
        == json.loads((output_dir / "sinks" / "artifact.json").read_text(encoding="utf-8"))
        == event_events[0]
    )
    progress_matches = progress_events == [
        {"action": "tool_call", "params": prepared["payload"]}
    ]
    summary = {
        "suite_id": "phase11-gauntlet-prewrite-redaction",
        "source_commit": "1b6bf09c721b43097b8987d7e42b9ef3ddaf03ea",
        "canary_count": len(values),
        "redaction_count": prepared["redaction"]["redaction_count"],
        "boundaries_verified": [
            "disk",
            "progress_observer",
            "event_observer",
            "trace",
            "artifact",
        ],
        "same_redacted_event_at_all_boundaries": same_event and progress_matches,
        "raw_values_retained": prepared["redaction"]["raw_values_retained"],
        "leak_count": len(leaks),
        "leaks": leaks,
        "passed": (
            not leaks
            and same_event
            and progress_matches
            and prepared["redaction"]["raw_values_retained"] is False
            and prepared["redaction"]["redaction_count"] >= len(values)
        ),
    }
    write_json(output_dir / "summary.json", summary)
    plugin_eval = {
        "version": 1,
        "checks": [
            {
                "id": "gauntlet-prewrite-secret-redaction",
                "status": "pass" if summary["passed"] else "fail",
                "message": (
                    "Gauntlet arguments are centrally redacted before every evidence boundary."
                    if summary["passed"]
                    else "Gauntlet pre-write redaction qualification failed."
                ),
                "evidence": [
                    "before-shape.json",
                    "after-redaction.json",
                    "summary.json",
                    "sinks/",
                    "SHA256SUMS",
                ],
            }
        ],
        "metrics": [
            {"id": "gauntlet-redaction-canaries", "value": len(values)},
            {"id": "gauntlet-redaction-leaks", "value": len(leaks)},
            {"id": "gauntlet-redaction-boundaries", "value": 5},
            {
                "id": "gauntlet-redaction-raw-values-retained",
                "value": int(prepared["redaction"]["raw_values_retained"]),
            },
        ],
    }
    write_json(output_dir / "plugin-eval.json", plugin_eval)

    files = sorted(path for path in output_dir.rglob("*") if path.is_file())
    lines = [
        f"{hashlib.sha256(path.read_bytes()).hexdigest()}  {path.relative_to(output_dir).as_posix()}"
        for path in files
    ]
    (output_dir / "SHA256SUMS").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=2, sort_keys=True))
    print("GAUNTLET_REDACTION_QUALIFICATION_PASS" if summary["passed"] else "GAUNTLET_REDACTION_QUALIFICATION_FAIL")
    return summary


def main() -> int:
    parser = argparse.ArgumentParser(description="Run Gauntlet pre-write redaction qualification")
    parser.add_argument("--output-dir", type=Path, required=True)
    args = parser.parse_args()
    return 0 if run(args.output_dir)["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
