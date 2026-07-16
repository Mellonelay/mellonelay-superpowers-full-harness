#!/usr/bin/env python3
from __future__ import annotations

import json
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from runtime.integrations.gauntlet_redaction import (
    GauntletArgumentRedactor,
    GauntletEvidenceBoundary,
)
from runtime.observatory.common import ContractError

POLICY = ROOT / "integrations" / "gauntlet" / "redaction-policy.json"
REDACTED = "[REDACTED]"
CANARIES = {
    "password": "CorrectHorse" + "BatteryStaple!2026",
    "api_key": "sk-proj-" + "EXAMPLEEXAMPLEEXAMPLE123456",
    "authorization": "Bearer " + "abcdefghijklmnopqrstuvwxyz012345",
    "cookie": "session=" + "super-secret-cookie-value",
    "jwt": "eyJhbGciOiJIUzI1NiJ9." + "eyJzdWIiOiIxMjM0NTY3ODkwIn0." + "c2lnbmF0dXJlMTIzNDU2",
    "unknown": "A7v9Q2m4X8k1P6r3" + "T5w0Z9c8N7b6L5j4",
    "url": "https://admin:" + "secret-pass@example.test/v1",
    "private_key": "-----BEGIN " + "PRIVATE KEY-----\n" + "ZmFrZS1rZXktbWF0ZXJpYWw=\n" + "-----END " + "PRIVATE KEY-----",
}


def assert_no_canaries(value: object) -> None:
    rendered = json.dumps(value, sort_keys=True)
    for secret in CANARIES.values():
        assert secret not in rendered, secret


def main() -> None:
    redactor = GauntletArgumentRedactor.from_file(POLICY)
    boundary = GauntletEvidenceBoundary(redactor)
    payload = {
        "turn": 3,
        "toolUseId": "tool-001",
        "name": "submit_login",
        "arguments": {
            "username": "mellonelay",
            "password": CANARIES["password"],
            "api_key": CANARIES["api_key"],
            "headers": {
                "Authorization": CANARIES["authorization"],
                "Accept": "application/json",
                "X-Debug-Id": "debug-123",
            },
            "cookies": [
                {"name": "session", "value": CANARIES["cookie"]},
                {"name": "theme", "value": "dark"},
            ],
            "identity": {
                "jwt": CANARIES["jwt"],
                "opaque_value": CANARIES["unknown"],
                "endpoint": CANARIES["url"],
                "private_key_material": CANARIES["private_key"],
            },
            "safe": {
                "selector": "#login-button",
                "count": 2,
                "enabled": True,
                "description": "Click the login button after entering the fixture account.",
            },
        },
    }

    result = redactor.redact(payload)
    assert result.findings
    assert result.value["arguments"]["username"] == "mellonelay"
    assert result.value["arguments"]["password"] == REDACTED
    assert result.value["arguments"]["api_key"] == REDACTED
    assert result.value["arguments"]["headers"]["Authorization"] == REDACTED
    assert result.value["arguments"]["headers"]["Accept"] == "application/json"
    assert result.value["arguments"]["cookies"][0]["value"] == REDACTED
    assert result.value["arguments"]["cookies"][1]["value"] == REDACTED
    assert result.value["arguments"]["identity"]["jwt"] == REDACTED
    assert result.value["arguments"]["identity"]["opaque_value"] == REDACTED
    assert result.value["arguments"]["identity"]["endpoint"] == REDACTED
    assert result.value["arguments"]["identity"]["private_key_material"] == REDACTED
    assert result.value["arguments"]["safe"]["selector"] == "#login-button"
    assert result.value["arguments"]["safe"]["count"] == 2
    assert result.value["arguments"]["safe"]["enabled"] is True
    assert_no_canaries(result.value)

    progress_events: list[tuple[str, dict]] = []
    event_events: list[dict] = []
    with tempfile.TemporaryDirectory(prefix="gauntlet-redaction-") as tmp:
        root = Path(tmp)
        prepared = boundary.publish(
            "tool_call",
            payload,
            journal_path=root / "run.jsonl",
            progress_observers=[lambda action, params: progress_events.append((action, params))],
            event_observers=[event_events.append],
            trace_path=root / "trace.json",
            artifact_path=root / "artifact.json",
        )
        assert len(progress_events) == 1
        assert len(event_events) == 1
        assert progress_events[0] == ("tool_call", prepared["payload"])
        assert event_events[0] == prepared
        assert prepared["redaction"]["raw_values_retained"] is False
        assert prepared["redaction"]["redaction_count"] >= len(CANARIES)
        assert_no_canaries(prepared)

        journal_event = json.loads((root / "run.jsonl").read_text(encoding="utf-8"))
        trace_event = json.loads((root / "trace.json").read_text(encoding="utf-8"))
        artifact_event = json.loads((root / "artifact.json").read_text(encoding="utf-8"))
        assert journal_event == prepared
        assert trace_event == prepared
        assert artifact_event == prepared
        for path in root.rglob("*"):
            if path.is_file():
                raw = path.read_bytes()
                for secret in CANARIES.values():
                    assert secret.encode("utf-8") not in raw, (path, secret)

    try:
        redactor.redact({"bad": object()})
    except ContractError as exc:
        assert "not JSON-compatible" in str(exc)
    else:
        raise AssertionError("non-JSON payload must fail closed")

    print("GAUNTLET_PREWRITE_REDACTION_TEST_PASS")


if __name__ == "__main__":
    main()
