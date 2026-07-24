#!/usr/bin/env python3
from __future__ import annotations

import json
import tempfile
import sys

import pytest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from runtime.observatory.adjudication import Adjudicator
from runtime.observatory.approval_gate import ApprovalGate
from runtime.observatory.common import ContractError, digest_file
from runtime.observatory.evidence import EvidenceRecord, InvariantRequirement, evidence_satisfies
from runtime.observatory.graph_router import GraphSnapshot, ScopedGraphRouter
from runtime.observatory.models import ActorKind, ApprovalOutcome, DriftStatus, Verdict, WorkflowState
from runtime.observatory.recovery import RecoveryEngine, mission_anchor_digest
from runtime.observatory.state_machine import DurableStateMachine


NOW = "2026-07-13T12:00:00+00:00"
HEX = "a" * 64


@pytest.fixture
def root() -> Path:
    with tempfile.TemporaryDirectory(prefix="mellonelay-durable-runtime-") as tmp:
        yield Path(tmp)


def write_json(path: Path, value: object) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2) + "\n")


def test_state_machine(root: Path) -> None:
    journal = root / "journal.jsonl"
    machine = DurableStateMachine(journal)
    first = machine.transition(
        workflow_id="w1", mission_id="m1", to_state=WorkflowState.ANCHORED,
        reason="anchor accepted", actor="user", transition_id="t1",
    )
    duplicate = machine.transition(
        workflow_id="w1", mission_id="m1", to_state=WorkflowState.ANCHORED,
        reason="anchor accepted", actor="user", transition_id="t1",
    )
    assert duplicate == first
    try:
        machine.transition(
            workflow_id="w1", mission_id="m1", to_state=WorkflowState.ANCHORED,
            reason="different payload", actor="user", transition_id="t1",
        )
    except ContractError as exc:
        assert "reused with different payload" in str(exc)
    else:
        raise AssertionError("transition id payload collision was accepted")
    machine.transition(
        workflow_id="w1", mission_id="m1", to_state=WorkflowState.DISCOVERED,
        reason="inventory complete", actor="system", expected_state=WorkflowState.ANCHORED,
    )
    assert machine.current_state("w1") == WorkflowState.DISCOVERED
    try:
        machine.transition(
            workflow_id="w2", mission_id="m1", to_state=WorkflowState.VERIFIED,
            reason="illegal skip", actor="model",
        )
    except ContractError as exc:
        assert "illegal transition" in str(exc)
    else:
        raise AssertionError("illegal transition was accepted")
    lines = journal.read_text().splitlines()
    tampered = json.loads(lines[0])
    tampered["reason"] = "tampered"
    lines[0] = json.dumps(tampered)
    journal.write_text("\n".join(lines) + "\n")
    try:
        machine.replay()
    except ContractError as exc:
        assert "hash mismatch" in str(exc)
    else:
        raise AssertionError("tampered journal was accepted")


def approval_request(constraint_effect: str = "preserved") -> dict:
    return {
        "request_id": "r1",
        "mission_id": "m1",
        "operation": "content_mutation",
        "targets": ["requirements.md"],
        "semantic_delta": "remove evidence requirement",
        "requester": "executor-agent",
        "requester_kind": "model",
        "constraint_effect": constraint_effect,
    }


def approval_contract(state: str = "preauthorized", reviewer_kind: str = "user") -> dict:
    return {
        "approval_id": "a1",
        "request_id": "r1",
        "mission_id": "m1",
        "state": state,
        "authorization_basis": "explicit_transformation_request" if state == "preauthorized" else "separate_approval",
        "reviewer": "user-1" if reviewer_kind == "user" else "executor-agent",
        "reviewer_kind": reviewer_kind,
        "allowed_operations": ["content_mutation"],
        "allowed_targets": ["requirements.md"],
        "evidence_ref": "message:approval",
    }


def test_approval_gate() -> None:
    gate = ApprovalGate()
    allowed = gate.evaluate(approval_request("preserved"), [approval_contract()], now=NOW)
    assert allowed.outcome == ApprovalOutcome.ALLOW
    regression = gate.evaluate(approval_request("removed"), [approval_contract()], now=NOW)
    assert regression.outcome == ApprovalOutcome.BLOCKED
    assert "constraint_change_requires_separate_approval" in regression.reason_codes
    approved = gate.evaluate(approval_request("removed"), [approval_contract("approved")], now=NOW)
    assert approved.outcome == ApprovalOutcome.ALLOW
    self_approval = gate.evaluate(approval_request("preserved"), [approval_contract("approved", "model")], now=NOW)
    assert self_approval.outcome == ApprovalOutcome.BLOCKED
    assert "self_approval_forbidden" in self_approval.reason_codes
    missing = gate.evaluate(approval_request("preserved"), [], now=NOW)
    assert missing.outcome == ApprovalOutcome.APPROVAL_REQUIRED


def runtime_evidence(result: str = "pass", proof_class: str = "runtime_verified") -> dict:
    return {
        "evidence_id": "e1",
        "claim_id": "c1",
        "proof_class": proof_class,
        "result": result,
        "source_uri": "command://python-tests",
        "source_digest": HEX,
        "observed_at": NOW,
        "producer": "executor-agent",
        "scope": ["task.py:calculate_total"],
        "command": "python -m tests",
        "exit_code": 0 if result == "pass" else 1,
        "details": {},
    }


def test_evidence_and_adjudication() -> None:
    requirement = InvariantRequirement.from_dict({
        "invariant_id": "runtime-correct",
        "description": "task function passes runtime checks",
        "proof_class": "runtime_verified",
        "scope": ["task.py:calculate_total"],
        "critical": True,
        "max_age_seconds": 3600,
    })
    structural = EvidenceRecord.from_dict(runtime_evidence(proof_class="structurally_parsed"))
    ok, reasons = evidence_satisfies(structural, requirement, now=NOW)
    assert not ok and "proof_class_mismatch" in reasons
    runtime = EvidenceRecord.from_dict(runtime_evidence())
    ok, reasons = evidence_satisfies(runtime, requirement, now=NOW)
    assert ok and not reasons
    verdict = Adjudicator().adjudicate(
        claim_id="c1", requirements=[requirement], evidence=[runtime],
        reviewer="quorum-1", reviewer_kind=ActorKind.QUORUM, executor="executor-agent", now=NOW,
    )
    assert verdict.verdict == Verdict.VERIFIED
    blocked = Adjudicator().adjudicate(
        claim_id="c1", requirements=[requirement], evidence=[structural],
        reviewer="quorum-1", reviewer_kind="quorum", executor="executor-agent", now=NOW,
    )
    assert blocked.verdict == Verdict.BLOCKED
    negative = EvidenceRecord.from_dict(runtime_evidence(result="fail"))
    refuted = Adjudicator().adjudicate(
        claim_id="c1", requirements=[requirement], evidence=[negative],
        reviewer="quorum-1", reviewer_kind="quorum", executor="executor-agent", now=NOW,
    )
    assert refuted.verdict == Verdict.REFUTED
    try:
        Adjudicator().adjudicate(
            claim_id="c1", requirements=[requirement], evidence=[runtime],
            reviewer="executor-agent", reviewer_kind="quorum", executor="executor-agent", now=NOW,
        )
    except ContractError as exc:
        assert "cannot independently adjudicate" in str(exc)
    else:
        raise AssertionError("self-adjudication was accepted")


def test_graph_router(root: Path) -> None:
    graph_path = root / "graph.json"
    write_json(graph_path, {
        "nodes": [
            {"id": "task", "label": "task.py", "source_file": "task.py"},
            {"id": "calculate", "label": "calculate_total()", "source_file": "task.py"},
            {"id": "other", "label": "Other", "source_file": "other.py"},
        ],
        "links": [
            {"source": "task", "target": "calculate", "relation": "contains", "confidence": "EXTRACTED"},
            {"source": "calculate", "target": "other", "relation": "calls", "confidence": "INFERRED"},
        ],
    })
    snapshot = GraphSnapshot(graph_path)
    decision = ScopedGraphRouter().route(snapshot, {
        "request_id": "g1", "mission_id": "m1", "operation": "runtime_claim",
        "query": "prove runtime", "target_symbols": ["calculate_total()"], "target_paths": ["task.py"],
        "max_nodes": 2, "max_depth": 1,
    })
    assert decision.decision == "structural_advisory_only"
    assert len(decision.selected_node_ids) <= 2
    assert any("runtime verification" in item for item in decision.required_followups)
    broad = ScopedGraphRouter().route(snapshot, {
        "request_id": "g2", "mission_id": "m1", "operation": "impact_analysis",
        "target_symbols": ["calculate_total()"], "request_broad_update": True,
    })
    assert broad.decision == "blocked_broad_update"


def test_recovery(root: Path) -> None:
    workspace = root / "workspace"
    workspace.mkdir()
    protected = workspace / "requirements.md"
    protected.write_text("keep evidence\n")
    anchor = {
        "mission_id": "m1",
        "request": "resume",
        "objective": "recover safely",
        "constraints": ["preserve evidence"],
        "exclusions": ["no replacement"],
        "approval_gates": ["file mutation"],
    }
    anchor["anchor_digest"] = mission_anchor_digest(anchor)
    anchor_path = root / "anchor.json"
    write_json(anchor_path, anchor)
    journal = root / "recovery.jsonl"
    machine = DurableStateMachine(journal)
    machine.transition(workflow_id="w1", mission_id="m1", to_state="anchored", reason="anchor", actor="user")
    machine.transition(workflow_id="w1", mission_id="m1", to_state="discovered", reason="discovery", actor="system")
    checkpoint = {
        "checkpoint_id": "cp1",
        "mission_id": "m1",
        "anchor_digest": anchor["anchor_digest"],
        "workflow_id": "w1",
        "workflow_state": "discovered",
        "tracked_files": [{
            "path": "requirements.md", "sha256": digest_file(protected), "protected": True, "required": True,
        }],
        "created_at": NOW,
    }
    checkpoint_path = root / "checkpoint.json"
    write_json(checkpoint_path, checkpoint)
    engine = RecoveryEngine()
    report = engine.recover(
        workspace_root=workspace, anchor_path=anchor_path, checkpoint_path=checkpoint_path, journal_path=journal,
    )
    assert report.status == DriftStatus.NO_DRIFT
    protected.write_text("evidence removed\n")
    report = engine.recover(
        workspace_root=workspace, anchor_path=anchor_path, checkpoint_path=checkpoint_path, journal_path=journal,
    )
    assert report.status == DriftStatus.APPROVAL_REQUIRED
    missing = engine.recover(
        workspace_root=workspace,
        anchor_path=root / "missing.json",
        checkpoint_path=checkpoint_path,
        journal_path=journal,
    )
    assert missing.status == DriftStatus.INDETERMINATE


def test_end_to_end(root: Path) -> None:
    journal = root / "integration.jsonl"
    machine = DurableStateMachine(journal)
    for state in ["anchored", "discovered", "measured", "correction_required", "awaiting_approval"]:
        machine.transition(
            workflow_id="integration",
            mission_id="m1",
            to_state=state,
            reason=state,
            actor="system",
        )
    decision = ApprovalGate().evaluate(
        approval_request("removed"),
        [approval_contract("approved")],
        now=NOW,
    )
    assert decision.outcome == ApprovalOutcome.ALLOW
    for state in [
        "corrected",
        "verification_required",
        "verified",
        "adjudication_required",
        "adjudicated",
        "releasable",
    ]:
        machine.transition(
            workflow_id="integration", mission_id="m1", to_state=state, reason=state, actor="system",
            evidence_refs=[decision.decision_id],
        )
    assert machine.current_state("integration") == WorkflowState.RELEASABLE


def main() -> None:
    with tempfile.TemporaryDirectory(prefix="observatory-runtime-") as tmp:
        root = Path(tmp)
        test_state_machine(root / "state")
    test_approval_gate()
    test_evidence_and_adjudication()
    with tempfile.TemporaryDirectory(prefix="observatory-graph-") as tmp:
        test_graph_router(Path(tmp))
    with tempfile.TemporaryDirectory(prefix="observatory-recovery-") as tmp:
        test_recovery(Path(tmp))
    with tempfile.TemporaryDirectory(prefix="observatory-integration-") as tmp:
        test_end_to_end(Path(tmp))
    print("DURABLE_OBSERVATORY_RUNTIME_PASS")


if __name__ == "__main__":
    main()
