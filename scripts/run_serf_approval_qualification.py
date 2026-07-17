#!/usr/bin/env python3
from __future__ import annotations

import argparse
import copy
import hashlib
import json
import sys
from pathlib import Path
from typing import Any, Callable

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from runtime.integrations.serf_approval import SerfApprovalJournal, SerfApprovalTranslator
from runtime.observatory.common import ContractError

NOW = "2026-07-17T00:00:00+00:00"
REQUEST_TIME = "2026-07-16T23:58:00+00:00"
RESOLUTION_TIME = "2026-07-16T23:59:00+00:00"


def write_json(path: Path, value: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def request_event(decision: str, *, suffix: str) -> dict[str, Any]:
    return {
        "schema_version": 1,
        "event_id": f"serf-{decision}-{suffix}",
        "event_type": "request",
        "job_id": f"job-{suffix}",
        "correlation_id": f"corr-{suffix}",
        "request_id": f"request-{suffix}",
        "mission_id": "mission-phase11",
        "occurred_at": REQUEST_TIME,
        "evidence_ref": f"serf-hook:{suffix}",
        "decision": decision,
        "diagnostic_message": "diagnostic output is not approval",
        "mutation_request": {
            "request_id": f"request-{suffix}",
            "mission_id": "mission-phase11",
            "operation": "write",
            "targets": [f"workspace/{suffix}.txt"],
            "semantic_delta": "write verified result",
            "requester": "serf-agent",
            "requester_kind": "model",
            "constraint_effect": "preserved",
        },
    }


def resolution_event(request: dict[str, Any], outcome: str) -> dict[str, Any]:
    return {
        "schema_version": 1,
        "event_id": f"resolution-{request['event_id']}-{outcome}",
        "event_type": "resolution",
        "job_id": request["job_id"],
        "correlation_id": request["correlation_id"],
        "request_id": request["request_id"],
        "mission_id": request["mission_id"],
        "occurred_at": RESOLUTION_TIME,
        "evidence_ref": f"approval-service:{outcome}:{request['event_id']}",
        "outcome": outcome,
        "actor": "mellonelay",
        "actor_kind": "user",
    }


def approval_contract(request: dict[str, Any], *, state: str = "approved") -> dict[str, Any]:
    return {
        "approval_id": f"approval-{request['event_id']}-{state}",
        "request_id": request["request_id"],
        "mission_id": request["mission_id"],
        "state": state,
        "authorization_basis": "explicit_user_approval",
        "reviewer": "mellonelay",
        "reviewer_kind": "user",
        "allowed_operations": ["write"],
        "allowed_targets": list(request["mutation_request"]["targets"]),
        "evidence_ref": f"approval-contract:{request['event_id']}:{state}",
        "expires_at": "2026-07-18T00:00:00+00:00",
    }


def run_case(
    case_id: str,
    callback: Callable[[], Any],
    *,
    expected_state: str | None = None,
    expected_error: str | None = None,
) -> dict[str, Any]:
    try:
        result = callback()
    except ContractError as exc:
        message = str(exc)
        return {
            "case_id": case_id,
            "passed": expected_error is not None and expected_error in message,
            "state": "contract_blocked",
            "execution_allowed": False,
            "message": message,
        }
    payload = result.to_dict()
    return {
        "case_id": case_id,
        "passed": expected_error is None and payload["state"] == expected_state,
        "state": payload["state"],
        "execution_allowed": payload["execution_allowed"],
        "record": payload,
    }


def run(output_dir: Path) -> dict[str, Any]:
    translator = SerfApprovalTranslator()
    journals = output_dir / "journals"
    results: list[dict[str, Any]] = []

    ask_required = request_event("ask", suffix="ask-required")
    results.append(
        run_case(
            "ask_requires_approval",
            lambda: translator.translate(
                ask_required, [], journal_path=journals / "ask-required.jsonl", now=NOW
            ),
            expected_state="approval_required",
        )
    )

    ask_allowed = request_event("ask", suffix="ask-allowed")
    results.append(
        run_case(
            "ask_explicitly_approved",
            lambda: translator.translate(
                ask_allowed,
                [approval_contract(ask_allowed)],
                journal_path=journals / "ask-allowed.jsonl",
                now=NOW,
            ),
            expected_state="allowed",
        )
    )

    ask_denied = request_event("ask", suffix="ask-denied")
    results.append(
        run_case(
            "ask_explicitly_denied",
            lambda: translator.translate(
                ask_denied,
                [approval_contract(ask_denied, state="denied")],
                journal_path=journals / "ask-denied.jsonl",
                now=NOW,
            ),
            expected_state="blocked",
        )
    )

    ask_self = request_event("ask", suffix="ask-self")
    self_contract = approval_contract(ask_self)
    self_contract["reviewer"] = "serf-agent"
    self_contract["reviewer_kind"] = "model"
    results.append(
        run_case(
            "model_self_approval_blocked",
            lambda: translator.translate(
                ask_self,
                [self_contract],
                journal_path=journals / "ask-self.jsonl",
                now=NOW,
            ),
            expected_state="blocked",
        )
    )

    ask_expired = request_event("ask", suffix="ask-expired")
    expired_contract = approval_contract(ask_expired)
    expired_contract["expires_at"] = "2026-07-16T23:00:00+00:00"
    results.append(
        run_case(
            "expired_approval_requires_new_approval",
            lambda: translator.translate(
                ask_expired,
                [expired_contract],
                journal_path=journals / "ask-expired.jsonl",
                now=NOW,
            ),
            expected_state="approval_required",
        )
    )

    defer_resume = request_event("defer", suffix="defer-resume")
    defer_journal = journals / "defer-resume.jsonl"
    results.append(
        run_case(
            "defer_pauses_without_resume",
            lambda: translator.translate(
                defer_resume,
                [approval_contract(defer_resume)],
                journal_path=defer_journal,
                now=NOW,
            ),
            expected_state="deferred",
        )
    )
    results.append(
        run_case(
            "defer_resumes_with_approval",
            lambda: translator.translate(
                defer_resume,
                [approval_contract(defer_resume)],
                resolution_event=resolution_event(defer_resume, "resume"),
                journal_path=defer_journal,
                now=NOW,
            ),
            expected_state="allowed",
        )
    )

    defer_unapproved = request_event("defer", suffix="defer-unapproved")
    results.append(
        run_case(
            "resume_without_approval_stays_blocked",
            lambda: translator.translate(
                defer_unapproved,
                [],
                resolution_event=resolution_event(defer_unapproved, "resume"),
                journal_path=journals / "defer-unapproved.jsonl",
                now=NOW,
            ),
            expected_state="approval_required",
        )
    )

    for outcome, expected_state in (
        ("deny", "blocked"),
        ("cancel", "cancelled"),
        ("timeout", "timed_out"),
    ):
        request = request_event("defer", suffix=f"defer-{outcome}")
        results.append(
            run_case(
                f"defer_{outcome}_terminates_safely",
                lambda request=request, outcome=outcome: translator.translate(
                    request,
                    [approval_contract(request)],
                    resolution_event=resolution_event(request, outcome),
                    journal_path=journals / f"defer-{outcome}.jsonl",
                    now=NOW,
                ),
                expected_state=expected_state,
            )
        )

    mismatch = request_event("defer", suffix="mismatch")
    mismatch_resolution = resolution_event(mismatch, "resume")
    mismatch_resolution["correlation_id"] = "wrong-correlation"
    results.append(
        run_case(
            "correlation_mismatch_blocks",
            lambda: translator.translate(
                mismatch,
                [approval_contract(mismatch)],
                resolution_event=mismatch_resolution,
                journal_path=journals / "mismatch.jsonl",
                now=NOW,
            ),
            expected_error="correlation_id mismatch",
        )
    )

    passed_count = sum(1 for item in results if item["passed"])
    execution_allowed = [
        item["case_id"] for item in results if item.get("execution_allowed") is True
    ]
    summary = {
        "suite_id": "phase11-serf-approval-translation",
        "case_count": len(results),
        "passed_count": passed_count,
        "failed_count": len(results) - passed_count,
        "execution_allowed_cases": execution_allowed,
        "diagnostic_output_is_approval": False,
        "alternate_approval_authority": False,
        "passed": passed_count == len(results),
    }
    plugin_eval = {
        "version": 1,
        "checks": [
            {
                "id": "serf-ask-defer-fail-closed",
                "status": "pass" if summary["passed"] else "fail",
                "message": (
                    "Serf ask/defer requires durable local approval and resume evidence."
                    if summary["passed"]
                    else "One or more Serf ask/defer qualification cases failed."
                ),
                "evidence": ["summary.json", "cases/", "journals/", "SHA256SUMS"],
            }
        ],
        "metrics": [
            {"id": "serf-approval-cases", "value": summary["case_count"]},
            {"id": "serf-approval-passed", "value": summary["passed_count"]},
            {"id": "serf-diagnostic-auto-approval", "value": 0},
            {"id": "serf-alternate-approval-authority", "value": 0},
        ],
    }

    output_dir.mkdir(parents=True, exist_ok=True)
    for item in results:
        write_json(output_dir / "cases" / f"{item['case_id']}.json", item)
    write_json(output_dir / "summary.json", summary)
    write_json(output_dir / "plugin-eval.json", plugin_eval)
    for journal in journals.glob("*.jsonl"):
        SerfApprovalJournal(journal).read_verified()

    files = sorted(path for path in output_dir.rglob("*") if path.is_file())
    lines = [
        f"{hashlib.sha256(path.read_bytes()).hexdigest()}  {path.relative_to(output_dir).as_posix()}"
        for path in files
    ]
    (output_dir / "SHA256SUMS").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=2, sort_keys=True))
    print("SERF_APPROVAL_QUALIFICATION_PASS" if summary["passed"] else "SERF_APPROVAL_QUALIFICATION_FAIL")
    return summary


def main() -> int:
    parser = argparse.ArgumentParser(description="Run Serf ask/defer approval qualification")
    parser.add_argument("--output-dir", type=Path, required=True)
    args = parser.parse_args()
    return 0 if run(args.output_dir)["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
