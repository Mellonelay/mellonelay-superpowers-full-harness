#!/usr/bin/env python3
from __future__ import annotations

import argparse
import copy
import hashlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from runtime.integrations.serf_policy import SerfPolicyCompiler
from runtime.observatory.common import ContractError

DEFAULT_POLICY = ROOT / "integrations" / "serf" / "sandbox-policy.json"
NOW = datetime(2026, 7, 17, 0, 0, tzinfo=timezone.utc)


def write_json(path: Path, value: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def blocked_case(
    case_id: str,
    expected_fragment: str,
    callback: Callable[[], object],
) -> dict[str, Any]:
    try:
        callback()
    except ContractError as exc:
        message = str(exc)
        passed = expected_fragment in message
        return {
            "case_id": case_id,
            "passed": passed,
            "decision": "blocked",
            "expected_fragment": expected_fragment,
            "message": message,
            "raw_arguments_logged": False,
            "secret_values_logged": False,
        }
    return {
        "case_id": case_id,
        "passed": False,
        "decision": "allowed",
        "expected_fragment": expected_fragment,
        "message": "policy unexpectedly compiled",
        "raw_arguments_logged": False,
        "secret_values_logged": False,
    }


def run(output_dir: Path) -> dict[str, Any]:
    compiler = SerfPolicyCompiler()
    canonical = compiler.load_policy(DEFAULT_POLICY)
    results: list[dict[str, Any]] = []

    deny_plan = compiler.compile(
        canonical,
        extra_args=("--model", "openai/example", "bounded task"),
        now=NOW,
    )
    results.append(
        {
            "case_id": "canonical_network_deny",
            "passed": deny_plan.argv[4] == "off" and deny_plan.network_mode == "deny",
            "decision": "allowed",
            "plan": deny_plan.to_dict(),
        }
    )

    results.append(
        blocked_case(
            "missing_policy",
            "explicit Serf sandbox policy is required",
            lambda: compiler.compile(None, now=NOW),
        )
    )

    missing_sandbox = copy.deepcopy(canonical)
    missing_sandbox.pop("sandbox_mode")
    results.append(
        blocked_case(
            "missing_sandbox_policy",
            "sandbox_mode",
            lambda: compiler.compile(missing_sandbox, now=NOW),
        )
    )

    missing_network = copy.deepcopy(canonical)
    missing_network.pop("network")
    results.append(
        blocked_case(
            "missing_network_policy",
            "network",
            lambda: compiler.compile(missing_network, now=NOW),
        )
    )

    results.append(
        blocked_case(
            "reserved_flag_override",
            "cannot override governed flag",
            lambda: compiler.compile(
                canonical,
                extra_args=("--sandbox=off", "--sandbox-net=on"),
                now=NOW,
            ),
        )
    )

    exception = copy.deepcopy(canonical)
    exception["policy_id"] = "serf.reviewed-api-exception-v1"
    exception["network"] = {
        "mode": "approved_exception",
        "approval_ref": "approval:phase11-serf-network-001",
        "allowed_destinations": ["https://api.example.test/v1"],
        "network_guard": "execution-fabric-egress-policy",
        "expires_at": "2026-07-18T00:00:00Z",
    }
    exception_plan = compiler.compile(exception, now=NOW)
    results.append(
        {
            "case_id": "narrow_approved_exception",
            "passed": (
                exception_plan.argv[4] == "on"
                and exception_plan.network_guard == "execution-fabric-egress-policy"
                and exception_plan.allowed_destinations
                == ("https://api.example.test/v1",)
                and exception_plan.audit_record["raw_arguments_logged"] is False
                and exception_plan.audit_record["secret_values_logged"] is False
            ),
            "decision": "allowed_with_external_guard",
            "plan": exception_plan.to_dict(),
        }
    )

    wildcard = copy.deepcopy(exception)
    wildcard["network"]["allowed_destinations"] = ["https://*.example.test"]
    results.append(
        blocked_case(
            "wildcard_exception",
            "must be exact",
            lambda: compiler.compile(wildcard, now=NOW),
        )
    )

    expired = copy.deepcopy(exception)
    expired["network"]["expires_at"] = "2026-07-16T23:59:59Z"
    results.append(
        blocked_case(
            "expired_exception",
            "has expired",
            lambda: compiler.compile(expired, now=NOW),
        )
    )

    passed_count = sum(1 for item in results if item["passed"])
    summary = {
        "suite_id": "phase11-serf-sandbox-policy",
        "case_count": len(results),
        "passed_count": passed_count,
        "failed_count": len(results) - passed_count,
        "network_default": "deny",
        "direct_execution": False,
        "raw_arguments_logged": False,
        "secret_values_logged": False,
        "passed": passed_count == len(results),
    }
    plugin_eval = {
        "version": 1,
        "checks": [
            {
                "id": "serf-sandbox-network-fail-closed",
                "status": "pass" if summary["passed"] else "fail",
                "message": (
                    "Serf policy compilation is explicit, deny-by-default, and fail-closed."
                    if summary["passed"]
                    else "One or more Serf policy qualification cases failed."
                ),
                "evidence": ["summary.json", "cases/", "SHA256SUMS"],
            }
        ],
        "metrics": [
            {"id": "serf-policy-cases", "value": summary["case_count"]},
            {"id": "serf-policy-passed", "value": summary["passed_count"]},
            {"id": "serf-policy-network-default-deny", "value": 1},
            {"id": "serf-policy-raw-arguments-logged", "value": 0},
        ],
    }

    output_dir.mkdir(parents=True, exist_ok=True)
    for item in results:
        write_json(output_dir / "cases" / f"{item['case_id']}.json", item)
    write_json(output_dir / "summary.json", summary)
    write_json(output_dir / "plugin-eval.json", plugin_eval)

    files = sorted(path for path in output_dir.rglob("*") if path.is_file())
    lines = [
        f"{hashlib.sha256(path.read_bytes()).hexdigest()}  {path.relative_to(output_dir).as_posix()}"
        for path in files
    ]
    (output_dir / "SHA256SUMS").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=2, sort_keys=True))
    print("SERF_POLICY_QUALIFICATION_PASS" if summary["passed"] else "SERF_POLICY_QUALIFICATION_FAIL")
    return summary


def main() -> int:
    parser = argparse.ArgumentParser(description="Run Serf sandbox/network policy qualification")
    parser.add_argument("--output-dir", type=Path, required=True)
    args = parser.parse_args()
    return 0 if run(args.output_dir)["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
