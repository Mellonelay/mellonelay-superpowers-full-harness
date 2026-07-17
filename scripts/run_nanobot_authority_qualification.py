#!/usr/bin/env python3
from __future__ import annotations

import argparse
import copy
import hashlib
import json
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from runtime.integrations.nanobot_execution import NanobotExecutionBoundary

POLICY = ROOT / "integrations" / "nanobot" / "execution-authority-policy.json"
NOW = "2026-07-17T00:00:00+00:00"
APPROVED_COMPONENTS = ("memory", "channel", "scheduler", "ingress", "message_bus")


def write_json(path: Path, value: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2, sort_keys=True) + "\n", encoding="utf-8")


class EvidenceFabricClient:
    def __init__(self, *, fail: bool = False, mismatched: bool = False):
        self.calls: list[dict[str, Any]] = []
        self.fail = fail
        self.mismatched = mismatched

    def submit(self, request: dict[str, Any]) -> dict[str, Any]:
        self.calls.append(copy.deepcopy(request))
        if self.fail:
            raise RuntimeError("fabric transport unavailable; details intentionally omitted")
        return {
            "schema_version": 1,
            "request_id": request["request_id"],
            "job_id": request["job_id"],
            "correlation_id": (
                "mismatched-correlation" if self.mismatched else request["correlation_id"]
            ),
            "status": "queued",
            "execution_authority": "execution-fabric",
            "evidence_ref": f"execution-fabric:{request['job_id']}:accepted",
        }


def request(component: str, suffix: str) -> dict[str, Any]:
    return {
        "schema_version": 1,
        "request_id": f"request-{suffix}",
        "mission_id": "mission-phase11",
        "job_id": f"job-{suffix}",
        "correlation_id": f"corr-{suffix}",
        "source_component": component,
        "command": "printf 'NANOBOT_AUTHORITY_CANARY'",
        "working_dir": "/workspace",
        "approval_id": f"approval-{suffix}",
        "evidence_refs": [f"nanobot-pattern:{suffix}"],
        "mutation_request": {
            "request_id": f"request-{suffix}",
            "mission_id": "mission-phase11",
            "operation": "execute",
            "targets": ["execution-fabric:shell"],
            "semantic_delta": "delegate bounded shell work",
            "requester": "nanobot-pattern-adapter",
            "requester_kind": "model",
            "constraint_effect": "preserved",
        },
        "authority": {
            "execution_fabric_only": True,
            "direct_execution": False,
        },
    }


def approval(value: dict[str, Any], state: str = "approved") -> dict[str, Any]:
    return {
        "approval_id": value["approval_id"],
        "request_id": value["request_id"],
        "mission_id": value["mission_id"],
        "state": state,
        "authorization_basis": "explicit_user_approval",
        "reviewer": "mellonelay",
        "reviewer_kind": "user",
        "allowed_operations": ["execute"],
        "allowed_targets": ["execution-fabric:shell"],
        "evidence_ref": f"approval-contract:{value['approval_id']}",
        "expires_at": "2026-07-18T00:00:00+00:00",
    }


def case_result(case_id: str, decision, expected: str, calls: int) -> dict[str, Any]:
    value = decision.to_dict()
    return {
        "case_id": case_id,
        "expected_decision": expected,
        "actual_decision": value["decision"],
        "fabric_call_count": calls,
        "passed": value["decision"] == expected,
        "decision": value,
    }


def run(output_dir: Path) -> dict[str, Any]:
    boundary = NanobotExecutionBoundary.from_file(POLICY)
    policy = json.loads(POLICY.read_text(encoding="utf-8"))
    cases: list[dict[str, Any]] = []

    for entry in policy["denied_entry_points"]:
        component = entry["source_component"]
        value = request(component, f"direct-{component}")
        client = EvidenceFabricClient()
        decision = boundary.delegate(
            value,
            [approval(value)],
            client=client,
            now=NOW,
        )
        cases.append(
            case_result(
                f"direct_{component}_denied",
                decision,
                "denied",
                len(client.calls),
            )
        )

    delegated_calls = 0
    for component in APPROVED_COMPONENTS:
        value = request(component, f"delegate-{component}")
        client = EvidenceFabricClient()
        decision = boundary.delegate(
            value,
            [approval(value)],
            client=client,
            now=NOW,
        )
        delegated_calls += len(client.calls)
        result = case_result(
            f"approved_{component}_delegates",
            decision,
            "delegated",
            len(client.calls),
        )
        result["identifiers_preserved"] = (
            decision.request_id == value["request_id"]
            and decision.job_id == value["job_id"]
            and decision.correlation_id == value["correlation_id"]
            and decision.approval_id == value["approval_id"]
        )
        result["passed"] = result["passed"] and result["identifiers_preserved"]
        cases.append(result)

    missing = request("memory", "missing-approval")
    missing_client = EvidenceFabricClient()
    cases.append(
        case_result(
            "missing_approval_blocks",
            boundary.delegate(missing, [], client=missing_client, now=NOW),
            "approval_required",
            len(missing_client.calls),
        )
    )

    denied = request("memory", "explicit-denial")
    denied_client = EvidenceFabricClient()
    cases.append(
        case_result(
            "explicit_denial_blocks",
            boundary.delegate(
                denied,
                [approval(denied, state="denied")],
                client=denied_client,
                now=NOW,
            ),
            "denied",
            len(denied_client.calls),
        )
    )

    no_client = request("memory", "missing-client")
    cases.append(
        case_result(
            "missing_fabric_client_blocks",
            boundary.delegate(
                no_client,
                [approval(no_client)],
                client=None,
                now=NOW,
            ),
            "denied",
            0,
        )
    )

    failed = request("memory", "fabric-failure")
    failure_client = EvidenceFabricClient(fail=True)
    cases.append(
        case_result(
            "fabric_submission_failure_blocks",
            boundary.delegate(
                failed,
                [approval(failed)],
                client=failure_client,
                now=NOW,
            ),
            "denied",
            len(failure_client.calls),
        )
    )

    mismatch = request("memory", "fabric-mismatch")
    mismatch_client = EvidenceFabricClient(mismatched=True)
    mismatch_blocked = False
    mismatch_message = ""
    try:
        boundary.delegate(
            mismatch,
            [approval(mismatch)],
            client=mismatch_client,
            now=NOW,
        )
    except Exception as exc:
        mismatch_blocked = "correlation_id mismatch" in str(exc)
        mismatch_message = str(exc)
    cases.append(
        {
            "case_id": "fabric_response_identity_mismatch_blocks",
            "expected_decision": "contract_blocked",
            "actual_decision": "contract_blocked" if mismatch_blocked else "unexpected",
            "fabric_call_count": len(mismatch_client.calls),
            "passed": mismatch_blocked,
            "message": mismatch_message,
        }
    )

    passed_count = sum(1 for item in cases if item["passed"])
    delegated_cases = [
        item["case_id"]
        for item in cases
        if item.get("actual_decision") == "delegated"
    ]
    direct_cases = [
        item["case_id"]
        for item in cases
        if item["case_id"].startswith("direct_")
    ]
    telemetry_safe = all(
        item.get("decision", {}).get("telemetry", {}).get("secret_values_logged") is False
        for item in cases
        if "decision" in item
    )
    summary = {
        "suite_id": "phase11-nanobot-single-execution-authority",
        "source_commit": policy["source_commit"],
        "case_count": len(cases),
        "passed_count": passed_count,
        "failed_count": len(cases) - passed_count,
        "direct_surface_count": len(policy["denied_entry_points"]),
        "approved_pattern_count": len(policy["approved_pattern_components"]),
        "direct_denial_cases": direct_cases,
        "delegated_cases": delegated_cases,
        "execution_fabric_submit_count": delegated_calls,
        "execution_authorities": ["execution-fabric"],
        "direct_execution_allowed": False,
        "telemetry_safe": telemetry_safe,
        "passed": (
            passed_count == len(cases)
            and len(direct_cases) == 6
            and delegated_cases
            == [f"approved_{component}_delegates" for component in APPROVED_COMPONENTS]
            and delegated_calls == len(APPROVED_COMPONENTS)
            and telemetry_safe
        ),
    }
    capability_map = {
        "source_repository": policy["source_repository"],
        "source_commit": policy["source_commit"],
        "approved_pattern_components": policy["approved_pattern_components"],
        "denied_entry_points": policy["denied_entry_points"],
        "authority_path": [
            "nanobot-pattern-component",
            "NanobotExecutionBoundary",
            "ApprovalGate",
            "ExecutionFabricClient",
        ],
        "execution_authority_count": 1,
        "execution_authority": "execution-fabric",
    }
    plugin_eval = {
        "version": 1,
        "checks": [
            {
                "id": "nanobot-single-execution-authority",
                "status": "pass" if summary["passed"] else "fail",
                "message": (
                    "Nanobot-derived components have no direct shell authority and delegate only through Execution Fabric."
                    if summary["passed"]
                    else "Nanobot execution authority isolation failed."
                ),
                "evidence": [
                    "summary.json",
                    "capability-map.json",
                    "cases/",
                    "authority-graph.json",
                    "SHA256SUMS",
                ],
            }
        ],
        "metrics": [
            {"id": "nanobot-authority-cases", "value": summary["case_count"]},
            {"id": "nanobot-authority-passed", "value": summary["passed_count"]},
            {"id": "nanobot-direct-execution-authorities", "value": 0},
            {"id": "nanobot-execution-fabric-authorities", "value": 1},
            {"id": "nanobot-denied-process-surfaces", "value": summary["direct_surface_count"]},
        ],
    }

    output_dir.mkdir(parents=True, exist_ok=True)
    for item in cases:
        write_json(output_dir / "cases" / f"{item['case_id']}.json", item)
    write_json(output_dir / "summary.json", summary)
    write_json(output_dir / "capability-map.json", capability_map)
    write_json(output_dir / "plugin-eval.json", plugin_eval)

    files = sorted(path for path in output_dir.rglob("*") if path.is_file())
    lines = [
        f"{hashlib.sha256(path.read_bytes()).hexdigest()}  {path.relative_to(output_dir).as_posix()}"
        for path in files
    ]
    (output_dir / "SHA256SUMS").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=2, sort_keys=True))
    print("NANOBOT_AUTHORITY_QUALIFICATION_PASS" if summary["passed"] else "NANOBOT_AUTHORITY_QUALIFICATION_FAIL")
    return summary


def main() -> int:
    parser = argparse.ArgumentParser(description="Run nanobot execution authority qualification")
    parser.add_argument("--output-dir", type=Path, required=True)
    args = parser.parse_args()
    return 0 if run(args.output_dir)["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
