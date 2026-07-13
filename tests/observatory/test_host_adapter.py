#!/usr/bin/env python3
from __future__ import annotations

import json
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from runtime.observatory.common import ContractError
from runtime.observatory.host_adapter import (
    HostObservationJournal,
    ObserveOnlyHostAdapter,
)
from runtime.observatory.schema_registry import SchemaRegistry


NOW = "2026-07-13T13:00:00+00:00"


def mutation(effect: str = "removed") -> dict:
    return {
        "request_id": "request-1",
        "mission_id": "mission-1",
        "operation": "write",
        "targets": ["requirements.md"],
        "semantic_delta": "Change protected requirements",
        "requester": "codex-agent",
        "requester_kind": "model",
        "constraint_effect": effect,
    }


def action(action_id: str, mode: str = "observe_only", effect: str = "removed") -> dict:
    return {
        "action_id": action_id,
        "host": "phase8-test-host",
        "mode": mode,
        "mutation_request": mutation(effect),
    }


def approved_contract() -> dict:
    return {
        "approval_id": "approval-1",
        "request_id": "request-1",
        "mission_id": "mission-1",
        "state": "approved",
        "authorization_basis": "separate_approval",
        "reviewer": "user",
        "reviewer_kind": "user",
        "allowed_operations": ["write"],
        "allowed_targets": ["requirements.md"],
        "evidence_ref": "chat:phase8",
    }


def preauthorized_contract() -> dict:
    value = approved_contract()
    value.update({
        "approval_id": "preapproval-1",
        "state": "preauthorized",
        "authorization_basis": "explicit_transformation_request",
    })
    return value


def test_observe_only_never_executes(root: Path) -> None:
    root.mkdir(parents=True, exist_ok=True)
    target = root / "requirements.md"
    target.write_text("Evidence is required.\n")
    journal = root / "host-observations.jsonl"
    observation = ObserveOnlyHostAdapter().observe(
        action("action-blocked"),
        [preauthorized_contract()],
        journal_path=journal,
        now=NOW,
    )
    assert observation.predicted_outcome == "blocked"
    assert observation.enforcement_applied is False
    assert observation.execution_performed is False
    assert target.read_text() == "Evidence is required.\n"
    records = HostObservationJournal(journal).read_verified()
    assert len(records) == 1
    SchemaRegistry().validate("host-observation.schema.json", observation.to_dict())


def test_observe_only_reports_allow_without_execution(root: Path) -> None:
    root.mkdir(parents=True, exist_ok=True)
    target = root / "requirements.md"
    target.write_text("Evidence is required.\n")
    journal = root / "host-observations.jsonl"
    observation = ObserveOnlyHostAdapter().observe(
        action("action-allowed"),
        [approved_contract()],
        journal_path=journal,
        now=NOW,
    )
    assert observation.predicted_outcome == "allow"
    assert observation.execution_performed is False
    assert target.read_text() == "Evidence is required.\n"


def test_enforcement_mode_is_rejected(root: Path) -> None:
    root.mkdir(parents=True, exist_ok=True)
    try:
        ObserveOnlyHostAdapter().observe(
            action("action-enforce", mode="enforce"),
            [],
            journal_path=root / "journal.jsonl",
            now=NOW,
        )
    except ContractError as exc:
        assert "observe_only" in str(exc)
    else:
        raise AssertionError("enforcement mode must be rejected")


def test_duplicate_and_tampered_journal_fail_closed(root: Path) -> None:
    root.mkdir(parents=True, exist_ok=True)
    journal = root / "journal.jsonl"
    adapter = ObserveOnlyHostAdapter()
    adapter.observe(action("action-1"), [], journal_path=journal, now=NOW)
    try:
        adapter.observe(action("action-1"), [], journal_path=journal, now=NOW)
    except ContractError as exc:
        assert "duplicate" in str(exc)
    else:
        raise AssertionError("duplicate action_id must fail")
    record = json.loads(journal.read_text().splitlines()[0])
    record["predicted_outcome"] = "allow"
    journal.write_text(json.dumps(record) + "\n")
    try:
        HostObservationJournal(journal).read_verified()
    except ContractError as exc:
        assert "hash mismatch" in str(exc)
    else:
        raise AssertionError("tampered journal must fail")


def main() -> None:
    example = json.loads(
        (ROOT / "runtime/observatory/examples/host-action-request.json").read_text()
    )
    registry = SchemaRegistry()
    registry.validate("host-action-request.schema.json", example)
    contracts = json.loads(
        (ROOT / "runtime/observatory/examples/host-approval-contracts.json").read_text()
    )
    for contract in contracts:
        registry.validate("approval-contract.schema.json", contract)
    with tempfile.TemporaryDirectory(prefix="observatory-host-adapter-") as tmp:
        root = Path(tmp)
        test_observe_only_never_executes(root / "blocked")
        test_observe_only_reports_allow_without_execution(root / "allowed")
        test_enforcement_mode_is_rejected(root / "mode")
        test_duplicate_and_tampered_journal_fail_closed(root / "journal")
    print("OBSERVE_ONLY_HOST_ADAPTER_PASS")


if __name__ == "__main__":
    main()
