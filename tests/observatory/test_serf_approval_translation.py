#!/usr/bin/env python3
from __future__ import annotations

import copy
import json
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from runtime.integrations.serf_approval import (
    SerfApprovalJournal,
    SerfApprovalTranslator,
)
from runtime.observatory.common import ContractError

NOW = "2026-07-17T00:00:00+00:00"
REQUEST_TIME = "2026-07-16T23:58:00+00:00"
RESOLUTION_TIME = "2026-07-16T23:59:00+00:00"


def request_event(decision: str = "ask") -> dict:
    return {
        "schema_version": 1,
        "event_id": f"serf-{decision}-event",
        "event_type": "request",
        "job_id": "job-phase11-approval",
        "correlation_id": "corr-phase11-approval",
        "request_id": "request-phase11-approval",
        "mission_id": "mission-phase11",
        "occurred_at": REQUEST_TIME,
        "evidence_ref": "serf-hook:pre-tool-use:001",
        "decision": decision,
        "diagnostic_message": "unsupported decision diagnostic is not approval",
        "mutation_request": {
            "request_id": "request-phase11-approval",
            "mission_id": "mission-phase11",
            "operation": "write",
            "targets": ["workspace/result.txt"],
            "semantic_delta": "write verified result",
            "requester": "serf-agent",
            "requester_kind": "model",
            "constraint_effect": "preserved",
        },
    }


def resolution_event(outcome: str = "resume") -> dict:
    return {
        "schema_version": 1,
        "event_id": f"serf-resolution-{outcome}",
        "event_type": "resolution",
        "job_id": "job-phase11-approval",
        "correlation_id": "corr-phase11-approval",
        "request_id": "request-phase11-approval",
        "mission_id": "mission-phase11",
        "occurred_at": RESOLUTION_TIME,
        "evidence_ref": f"approval-service:{outcome}:001",
        "outcome": outcome,
        "actor": "mellonelay",
        "actor_kind": "user",
    }


def approval_contract(*, state: str = "approved") -> dict:
    return {
        "approval_id": f"approval-phase11-{state}",
        "request_id": "request-phase11-approval",
        "mission_id": "mission-phase11",
        "state": state,
        "authorization_basis": "explicit_user_approval",
        "reviewer": "mellonelay",
        "reviewer_kind": "user",
        "allowed_operations": ["write"],
        "allowed_targets": ["workspace/result.txt"],
        "evidence_ref": f"approval-contract:{state}:001",
        "expires_at": "2026-07-18T00:00:00+00:00",
    }


def expect_blocked(callback, phrase: str) -> None:
    try:
        callback()
    except ContractError as exc:
        assert phrase in str(exc), str(exc)
    else:
        raise AssertionError(f"expected ContractError containing {phrase!r}")


def main() -> None:
    translator = SerfApprovalTranslator()
    with tempfile.TemporaryDirectory(prefix="serf-approval-translation-") as tmp:
        root = Path(tmp)

        ask_required = translator.translate(
            request_event("ask"),
            [],
            journal_path=root / "ask-required.jsonl",
            now=NOW,
        )
        assert ask_required.state == "approval_required"
        assert ask_required.execution_allowed is False
        assert ask_required.approval_outcome == "approval_required"
        assert ask_required.diagnostic_digest
        assert "unsupported decision diagnostic" not in json.dumps(ask_required.to_dict())

        ask_allowed = translator.translate(
            request_event("ask"),
            [approval_contract()],
            journal_path=root / "ask-allowed.jsonl",
            now=NOW,
        )
        assert ask_allowed.state == "allowed"
        assert ask_allowed.execution_allowed is True
        assert ask_allowed.matched_approval_id == "approval-phase11-approved"
        assert "approval-contract:approved:001" in ask_allowed.evidence_refs

        ask_denied = translator.translate(
            request_event("ask"),
            [approval_contract(state="denied")],
            journal_path=root / "ask-denied.jsonl",
            now=NOW,
        )
        assert ask_denied.state == "blocked"
        assert ask_denied.execution_allowed is False
        assert "explicit_denial" in ask_denied.reason_codes

        self_approval = approval_contract()
        self_approval["reviewer"] = "serf-agent"
        self_approval["reviewer_kind"] = "model"
        ask_self_approved = translator.translate(
            request_event("ask"),
            [self_approval],
            journal_path=root / "ask-self-approval.jsonl",
            now=NOW,
        )
        assert ask_self_approved.state == "blocked"
        assert "reviewer_lacks_approval_authority" in ask_self_approved.reason_codes
        assert "self_approval_forbidden" in ask_self_approved.reason_codes

        expired = approval_contract()
        expired["expires_at"] = "2026-07-16T23:00:00+00:00"
        ask_expired = translator.translate(
            request_event("ask"),
            [expired],
            journal_path=root / "ask-expired.jsonl",
            now=NOW,
        )
        assert ask_expired.state == "approval_required"
        assert ask_expired.execution_allowed is False

        defer_journal = root / "defer-resume.jsonl"
        deferred = translator.translate(
            request_event("defer"),
            [approval_contract()],
            journal_path=defer_journal,
            now=NOW,
        )
        assert deferred.state == "deferred"
        assert deferred.execution_allowed is False
        resumed = translator.translate(
            request_event("defer"),
            [approval_contract()],
            resolution_event=resolution_event("resume"),
            journal_path=defer_journal,
            now=NOW,
        )
        assert resumed.state == "allowed"
        assert resumed.execution_allowed is True
        records = SerfApprovalJournal(defer_journal).read_verified()
        assert len(records) == 2
        assert records[0]["correlation_id"] == records[1]["correlation_id"]
        assert records[1]["previous_hash"] == records[0]["record_hash"]

        defer_unapproved = translator.translate(
            request_event("defer"),
            [],
            resolution_event=resolution_event("resume"),
            journal_path=root / "defer-unapproved.jsonl",
            now=NOW,
        )
        assert defer_unapproved.state == "approval_required"
        assert defer_unapproved.execution_allowed is False

        for outcome, expected_state in (
            ("deny", "blocked"),
            ("cancel", "cancelled"),
            ("timeout", "timed_out"),
        ):
            terminal = translator.translate(
                request_event("defer"),
                [approval_contract()],
                resolution_event=resolution_event(outcome),
                journal_path=root / f"defer-{outcome}.jsonl",
                now=NOW,
            )
            assert terminal.state == expected_state
            assert terminal.execution_allowed is False

        mismatch = resolution_event("resume")
        mismatch["correlation_id"] = "wrong-correlation"
        expect_blocked(
            lambda: translator.translate(
                request_event("defer"),
                [approval_contract()],
                resolution_event=mismatch,
                journal_path=root / "mismatch.jsonl",
                now=NOW,
            ),
            "correlation_id mismatch",
        )

        model_resume = resolution_event("resume")
        model_resume["actor_kind"] = "model"
        expect_blocked(
            lambda: translator.translate(
                request_event("defer"),
                [approval_contract()],
                resolution_event=model_resume,
                journal_path=root / "model-resume.jsonl",
                now=NOW,
            ),
            "actor_kind",
        )

        tampered_journal = root / "tampered.jsonl"
        translator.translate(
            request_event("ask"),
            [],
            journal_path=tampered_journal,
            now=NOW,
        )
        payload = json.loads(tampered_journal.read_text(encoding="utf-8"))
        payload["state"] = "allowed"
        tampered_journal.write_text(json.dumps(payload) + "\n", encoding="utf-8")
        expect_blocked(
            lambda: SerfApprovalJournal(tampered_journal).read_verified(),
            "hash mismatch",
        )

    print("SERF_APPROVAL_TRANSLATION_TEST_PASS")


if __name__ == "__main__":
    main()
