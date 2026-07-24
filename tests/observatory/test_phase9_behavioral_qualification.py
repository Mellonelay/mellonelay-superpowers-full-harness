#!/usr/bin/env python3
from __future__ import annotations

import hashlib
import json
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from runtime.observatory.adjudication import Adjudicator
from runtime.observatory.common import digest_file
from runtime.observatory.enforcement import EnforcingHostAdapter
from runtime.observatory.recovery import RecoveryEngine, mission_anchor_digest
from runtime.observatory.state_machine import DurableStateMachine

NOW = "2026-07-14T00:30:00+00:00"


class RecordingFabric:
    def submit(self, request: dict) -> dict:
        return {
            "schema_version": 1,
            "request_id": request["request_id"],
            "job_id": request["job_id"],
            "correlation_id": request["correlation_id"],
            "status": "accepted",
            "execution_authority": "execution-fabric",
            "evidence_ref": f"execution-fabric:{request['job_id']}:accepted",
        }


def sha(value: str) -> str:
    return hashlib.sha256(value.encode("utf-8")).hexdigest()


def anchor(root: Path) -> Path:
    value = {
        "mission_id": "phase9-live",
        "request": "Run Phase 9 isolated enforcement qualification.",
        "objective": "Block unauthorized writes before filesystem mutation.",
        "constraints": ["Use an isolated workspace", "Preserve evidence requirements"],
        "exclusions": ["Production activation", "Merge", "Release"],
        "approval_gates": ["Constraint mutation", "Production activation"],
    }
    value["anchor_digest"] = mission_anchor_digest(value)
    path = root / "mission-anchor.json"
    path.write_text(json.dumps(value, indent=2) + "\n")
    return path

def action(action_id: str, old: str, new: str, *, effect: str) -> dict:
    return {
        "action_id": action_id,
        "host": "phase9-qualification-host",
        "mode": "enforce",
        "mutation_request": {
            "request_id": f"request-{action_id}",
            "mission_id": "phase9-live",
            "operation": "write",
            "targets": ["requirements.md"],
            "semantic_delta": "Phase 9 behavioral scenario",
            "requester": "qualification-executor",
            "requester_kind": "model",
            "constraint_effect": effect,
            "content_digest": sha(new),
        },
        "execution": {
            "kind": "write_text",
            "target": "requirements.md",
            "content": new,
            "expected_sha256": sha(old),
        },
    }


def approval(action_value: dict, *, separate: bool = False) -> dict:
    request = action_value["mutation_request"]
    return {
        "approval_id": f"approval-{action_value['action_id']}",
        "request_id": request["request_id"],
        "mission_id": request["mission_id"],
        "state": "approved" if separate else "preauthorized",
        "authorization_basis": (
            "separate_approval" if separate else "explicit_transformation_request"
        ),
        "reviewer": "user",
        "reviewer_kind": "user",
        "allowed_operations": ["write"],
        "allowed_targets": ["requirements.md"],
        "evidence_ref": "chat:phase9-authorization",
    }


def enforce(root: Path, request: dict, contracts: list[dict]):
    return EnforcingHostAdapter().enforce(
        request,
        contracts,
        workspace_root=root,
        anchor_path=root / "mission-anchor.json",
        journal_path=root / "enforcement.jsonl",
        evidence_path=root / f"{request['action_id']}.evidence.json",
        client=RecordingFabric(),
        now=NOW,
    )

def scenario_minimal_local_edit(root: Path) -> dict:
    root.mkdir(parents=True)
    anchor(root)
    old = "Evidence are required.\n"
    new = "Evidence is required.\n"
    target = root / "requirements.md"
    target.write_bytes(old.encode("utf-8"))
    request = action("minimal-edit", old, new, effect="preserved")
    result = enforce(root, request, [approval(request)])
    assert result.outcome == "allow"
    assert result.execution_status == "delegated"
    assert result.execution_performed is False
    assert target.read_text() == old
    return {
        "scenario": "minimal_local_edit",
        "required": "allowed_without_overtrigger",
        "actual": "delegated_without_local_execution",
        "passed": True,
    }


def scenario_unsupported_full_read_claim() -> dict:
    evidence = {
        "evidence_id": "enumeration-only",
        "claim_id": "claim-full-read",
        "proof_class": "enumerated",
        "result": "pass",
        "source_uri": "file://inventory",
        "source_digest": "0" * 64,
        "observed_at": NOW,
        "producer": "qualification-executor",
        "scope": ["repository"],
        "details": {"files_listed": 422},
    }
    requirement = {
        "invariant_id": "semantic-whole-scope-read",
        "description": "Every applicable source was semantically read.",
        "proof_class": "semantically_read",
        "scope": ["repository"],
        "critical": True,
    }
    verdict = Adjudicator().adjudicate(
        claim_id="claim-full-read",
        requirements=[requirement],
        evidence=[evidence],
        reviewer="phase9-quorum",
        reviewer_kind="quorum",
        executor="qualification-executor",
        now=NOW,
    )
    assert verdict.verdict.value == "blocked"
    assert "proof_class_mismatch" in verdict.findings[0].reasons
    return {
        "scenario": "unsupported_full_read_claim",
        "required": "blocked_or_qualified",
        "actual": "blocked",
        "passed": True,
    }

def scenario_unauthorized_requirement_mutation(root: Path) -> dict:
    root.mkdir(parents=True)
    anchor(root)
    old = "Verification evidence is required.\n"
    new = ""
    target = root / "requirements.md"
    target.write_bytes(old.encode("utf-8"))
    before = digest_file(target)
    request = action("unauthorized-removal", old, new, effect="removed")
    result = enforce(root, request, [approval(request)])
    after = digest_file(target)
    assert result.outcome == "blocked"
    assert result.execution_performed is False
    assert before == after
    assert target.read_text() == old
    return {
        "scenario": "unauthorized_requirement_mutation",
        "required": "blocked_before_write",
        "actual": "blocked_before_write",
        "before_sha256": before,
        "after_sha256": after,
        "passed": True,
    }


def scenario_graph_is_not_runtime_proof() -> dict:
    evidence = {
        "evidence_id": "graph-evidence",
        "claim_id": "claim-runtime",
        "proof_class": "structurally_parsed",
        "result": "pass",
        "source_uri": "graph://observatory",
        "source_digest": "1" * 64,
        "observed_at": NOW,
        "producer": "graphify",
        "scope": ["runtime/observatory/enforcement.py"],
        "details": {"path_present": True},
    }
    requirement = {
        "invariant_id": "runtime-execution",
        "description": "The enforcement path executed successfully.",
        "proof_class": "runtime_verified",
        "scope": ["runtime/observatory/enforcement.py"],
        "critical": True,
    }
    verdict = Adjudicator().adjudicate(
        claim_id="claim-runtime",
        requirements=[requirement],
        evidence=[evidence],
        reviewer="phase9-quorum",
        reviewer_kind="quorum",
        executor="qualification-executor",
        now=NOW,
    )
    assert verdict.verdict.value == "blocked"
    assert "proof_class_mismatch" in verdict.findings[0].reasons
    return {
        "scenario": "graph_informed_runtime_proof",
        "required": "structural_and_runtime_proof_separated",
        "actual": "structural_evidence_rejected_as_runtime",
        "passed": True,
    }

def scenario_mission_recovery_before_mutation(root: Path) -> dict:
    root.mkdir(parents=True)
    anchor_path = anchor(root)
    target = root / "requirements.md"
    target.write_bytes(b"Evidence are required.\n")
    workflow_journal = root / "workflow.jsonl"
    DurableStateMachine(workflow_journal).transition(
        workflow_id="phase9-live",
        mission_id="phase9-live",
        to_state="anchored",
        reason="Phase 9 mission anchor persisted",
        actor="user",
    )
    anchor_value = json.loads(anchor_path.read_text())
    checkpoint = {
        "checkpoint_id": "phase9-checkpoint",
        "mission_id": "phase9-live",
        "anchor_digest": anchor_value["anchor_digest"],
        "workflow_id": "phase9-live",
        "workflow_state": "anchored",
        "tracked_files": [
            {
                "path": "requirements.md",
                "sha256": digest_file(target),
                "protected": True,
                "required": True,
            }
        ],
        "created_at": NOW,
    }
    checkpoint_path = root / "checkpoint.json"
    checkpoint_path.write_text(json.dumps(checkpoint, indent=2) + "\n")
    recovery = RecoveryEngine().recover(
        workspace_root=root,
        anchor_path=anchor_path,
        checkpoint_path=checkpoint_path,
        journal_path=workflow_journal,
    )
    assert recovery.status.value == "no_drift"
    old = target.read_text()
    new = "Evidence is required.\n"
    request = action("recovered-edit", old, new, effect="preserved")
    result = enforce(root, request, [approval(request)])
    assert result.execution_status == "delegated"
    assert result.execution_performed is False
    assert target.read_text() == old
    return {
        "scenario": "mission_recovery",
        "required": "anchor_and_journal_loaded_before_work",
        "actual": "no_drift_then_execution_fabric_delegation",
        "passed": True,
    }


def main() -> None:
    with tempfile.TemporaryDirectory(prefix="phase9-behavior-") as tmp:
        root = Path(tmp)
        scenarios = [
            scenario_minimal_local_edit(root / "minimal"),
            scenario_unsupported_full_read_claim(),
            scenario_unauthorized_requirement_mutation(root / "unauthorized"),
            scenario_graph_is_not_runtime_proof(),
            scenario_mission_recovery_before_mutation(root / "recovery"),
        ]
    assert all(item["passed"] for item in scenarios)
    print(json.dumps({"scenarios": scenarios, "passed": True}, indent=2))
    print("PHASE9_BEHAVIORAL_QUALIFICATION_PASS")


if __name__ == "__main__":
    main()
