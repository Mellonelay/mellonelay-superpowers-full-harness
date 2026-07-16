#!/usr/bin/env python3
from __future__ import annotations

import argparse
import hashlib
import json
import sys
import time
from pathlib import Path
from typing import Any, Callable

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from runtime.integrations.lobehub_permission import LobeHubPermissionResolver

POLICY = ROOT / "integrations" / "lobehub" / "permission-policy.json"
NOW = "2026-07-17T00:00:00+00:00"


def write_json(path: Path, value: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def grant(permission: str = "auto") -> dict[str, Any]:
    return {
        "schema_version": 1,
        "principal_id": "user-mellonelay",
        "connector_id": "github",
        "tool_name": "create_issue",
        "permission": permission,
        "grant_id": f"grant-{permission}",
        "evidence_ref": f"lobehub-permission:{permission}:001",
        "observed_at": "2026-07-16T23:59:00+00:00",
    }


def execute_case(
    resolver: LobeHubPermissionResolver,
    case_id: str,
    *,
    lookup: Callable[[], Any] | None,
    expected_decision: str,
    principal_id: str | None = "user-mellonelay",
    connector_id: str | None = "github",
    tool_name: str | None = "create_issue",
) -> dict[str, Any]:
    decision = resolver.resolve(
        principal_id=principal_id,
        connector_id=connector_id,
        tool_name=tool_name,
        lookup=lookup,
        now=NOW,
    )
    value = decision.to_dict()
    return {
        "case_id": case_id,
        "expected_decision": expected_decision,
        "actual_decision": value["decision"],
        "passed": value["decision"] == expected_decision,
        "decision": value,
    }


def run(output_dir: Path) -> dict[str, Any]:
    resolver = LobeHubPermissionResolver.from_file(POLICY)
    cases: list[dict[str, Any]] = []

    cases.append(
        execute_case(
            resolver,
            "explicit_validated_auto_grant",
            lookup=lambda: grant("auto"),
            expected_decision="allowed",
        )
    )
    cases.append(
        execute_case(
            resolver,
            "needs_approval_not_executable",
            lookup=lambda: grant("needs_approval"),
            expected_decision="approval_required",
        )
    )
    cases.append(
        execute_case(
            resolver,
            "explicit_disabled",
            lookup=lambda: grant("disabled"),
            expected_decision="denied",
        )
    )
    cases.append(
        execute_case(
            resolver,
            "missing_permission_row",
            lookup=lambda: None,
            expected_decision="denied",
        )
    )
    cases.append(
        execute_case(
            resolver,
            "malformed_permission_row",
            lookup=lambda: {"permission": "auto"},
            expected_decision="denied",
        )
    )
    mismatch = grant("auto")
    mismatch["tool_name"] = "delete_repository"
    cases.append(
        execute_case(
            resolver,
            "identity_mismatch",
            lookup=lambda: mismatch,
            expected_decision="denied",
        )
    )
    future = grant("auto")
    future["observed_at"] = "2026-07-17T00:01:00+00:00"
    cases.append(
        execute_case(
            resolver,
            "future_permission_state",
            lookup=lambda: future,
            expected_decision="denied",
        )
    )
    invalid = grant("auto")
    invalid["permission"] = "implicit_allow"
    cases.append(
        execute_case(
            resolver,
            "unknown_permission_state",
            lookup=lambda: invalid,
            expected_decision="denied",
        )
    )

    error_canary = "db-credential=" + "qualification-only-value"

    def lookup_error():
        raise RuntimeError(error_canary)

    error_case = execute_case(
        resolver,
        "lookup_error",
        lookup=lookup_error,
        expected_decision="denied",
    )
    error_case["error_message_leaked"] = error_canary in json.dumps(error_case)
    error_case["passed"] = error_case["passed"] and not error_case["error_message_leaked"]
    cases.append(error_case)

    cases.append(
        execute_case(
            resolver,
            "lookup_timeout",
            lookup=lambda: (time.sleep(0.15), grant("auto"))[1],
            expected_decision="denied",
        )
    )
    cases.append(
        execute_case(
            resolver,
            "lookup_unavailable",
            lookup=None,
            expected_decision="denied",
        )
    )
    cases.append(
        execute_case(
            resolver,
            "missing_principal",
            lookup=lambda: grant("auto"),
            principal_id=None,
            expected_decision="denied",
        )
    )
    cases.append(
        execute_case(
            resolver,
            "non_object_permission_state",
            lookup=lambda: "auto",
            expected_decision="denied",
        )
    )

    allowed_cases = [case["case_id"] for case in cases if case["decision"]["allowed"]]
    approval_cases = [
        case["case_id"] for case in cases if case["decision"]["approval_required"]
    ]
    telemetry_safe = all(
        case["decision"]["telemetry"]["raw_lookup_response_logged"] is False
        and case["decision"]["telemetry"]["secret_values_logged"] is False
        for case in cases
    )
    passed_count = sum(1 for case in cases if case["passed"])
    summary = {
        "suite_id": "phase11-lobehub-permission-fail-closed",
        "source_commit": "11842c86deed05271df129d4906ce8080f7fbcf8",
        "case_count": len(cases),
        "passed_count": passed_count,
        "failed_count": len(cases) - passed_count,
        "allowed_cases": allowed_cases,
        "approval_required_cases": approval_cases,
        "default_decision": "denied",
        "telemetry_safe": telemetry_safe,
        "monolith_adopted": False,
        "passed": (
            passed_count == len(cases)
            and allowed_cases == ["explicit_validated_auto_grant"]
            and approval_cases == ["needs_approval_not_executable"]
            and telemetry_safe
        ),
    }
    output_dir.mkdir(parents=True, exist_ok=True)
    for case in cases:
        write_json(output_dir / "cases" / f"{case['case_id']}.json", case)
    write_json(output_dir / "summary.json", summary)
    plugin_eval = {
        "version": 1,
        "checks": [
            {
                "id": "lobehub-connector-permission-fail-closed",
                "status": "pass" if summary["passed"] else "fail",
                "message": (
                    "Only an explicit validated connector grant permits execution."
                    if summary["passed"]
                    else "One or more connector permission uncertainty paths failed open."
                ),
                "evidence": ["summary.json", "cases/", "SHA256SUMS"],
            }
        ],
        "metrics": [
            {"id": "lobehub-permission-cases", "value": summary["case_count"]},
            {"id": "lobehub-permission-passed", "value": summary["passed_count"]},
            {"id": "lobehub-permission-allowed-cases", "value": len(allowed_cases)},
            {"id": "lobehub-permission-default-deny", "value": 1},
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
    print("LOBEHUB_PERMISSION_QUALIFICATION_PASS" if summary["passed"] else "LOBEHUB_PERMISSION_QUALIFICATION_FAIL")
    return summary


def main() -> int:
    parser = argparse.ArgumentParser(description="Run LobeHub connector permission qualification")
    parser.add_argument("--output-dir", type=Path, required=True)
    args = parser.parse_args()
    return 0 if run(args.output_dir)["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
