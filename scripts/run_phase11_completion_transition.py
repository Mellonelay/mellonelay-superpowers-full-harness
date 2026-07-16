#!/usr/bin/env python3
from __future__ import annotations

import argparse
import hashlib
import json
import sys
import tempfile
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from runtime.observatory.common import ContractError
from runtime.observatory.models import WorkflowState
from runtime.observatory.state_machine import DurableStateMachine


def write_json(path: Path, value: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def append_checksum(output_dir: Path, path: Path) -> None:
    checksum_path = output_dir / "SHA256SUMS"
    relative = path.relative_to(output_dir).as_posix()
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    existing = checksum_path.read_text(encoding="utf-8").splitlines() if checksum_path.exists() else []
    retained = [line for line in existing if not line.endswith(f"  {relative}")]
    retained.append(f"{digest}  {relative}")
    checksum_path.write_text("\n".join(sorted(retained)) + "\n", encoding="utf-8")


def load_verified_adjudication(output_dir: Path) -> tuple[str, dict[str, Any], Path]:
    case_path = output_dir / "cases" / "completion_requires_all_gates.json"
    try:
        case = json.loads(case_path.read_text(encoding="utf-8"))
        adjudication = case["details"]["verified_with_all_evidence"]
        adjudication_ref = adjudication["adjudication_id"]
    except (OSError, KeyError, TypeError, json.JSONDecodeError) as exc:
        raise ContractError(f"cannot load verified completion adjudication: {exc}") from exc
    if case.get("passed") is not True:
        raise ContractError("completion scenario did not pass")
    if adjudication.get("verdict") != "verified":
        raise ContractError("completion adjudication is not verified")
    if adjudication.get("reviewer_kind") != "quorum":
        raise ContractError("completion adjudication was not produced by Quorum")
    if adjudication.get("reviewer") == adjudication.get("executor"):
        raise ContractError("completion adjudication is not independent")
    if adjudication_ref not in case.get("evidence_refs", []):
        raise ContractError("completion case does not reference its adjudication record")
    return adjudication_ref, adjudication, case_path


def run(output_dir: Path) -> dict[str, Any]:
    adjudication_ref, adjudication, adjudication_path = load_verified_adjudication(output_dir)
    with tempfile.TemporaryDirectory(prefix="phase11-completion-transition-") as temporary:
        machine = DurableStateMachine(Path(temporary) / "journal.jsonl")
        workflow_id = "phase11-live-quorum-completion"
        mission_id = "phase11"

        for state in (
            WorkflowState.ANCHORED,
            WorkflowState.DISCOVERED,
            WorkflowState.MEASURED,
            WorkflowState.VERIFICATION_REQUIRED,
            WorkflowState.VERIFIED,
            WorkflowState.ADJUDICATION_REQUIRED,
        ):
            machine.transition(
                workflow_id=workflow_id,
                mission_id=mission_id,
                to_state=state,
                reason=f"phase11_{state.value}",
                actor="github-actions",
                transition_id=f"phase11-{state.value}",
            )

        premature_release_blocked = False
        premature_release_error = ""
        try:
            machine.transition(
                workflow_id=workflow_id,
                mission_id=mission_id,
                to_state=WorkflowState.RELEASABLE,
                reason="attempt_release_without_adjudication",
                actor="github-actions",
                transition_id="phase11-premature-release",
            )
        except ContractError as exc:
            premature_release_blocked = "illegal transition" in str(exc)
            premature_release_error = str(exc)

        machine.transition(
            workflow_id=workflow_id,
            mission_id=mission_id,
            to_state=WorkflowState.ADJUDICATED,
            reason="independent_quorum_adjudication_verified",
            actor="phase11-quorum",
            evidence_refs=[adjudication_ref],
            transition_id="phase11-adjudicated",
        )
        machine.transition(
            workflow_id=workflow_id,
            mission_id=mission_id,
            to_state=WorkflowState.RELEASABLE,
            reason="all_completion_gates_satisfied",
            actor="github-actions",
            evidence_refs=[adjudication_ref],
            transition_id="phase11-releasable",
        )

        records = machine.replay(workflow_id)
        current_state = machine.current_state(workflow_id)

    passed = (
        premature_release_blocked
        and current_state == WorkflowState.RELEASABLE
        and records[-2]["to_state"] == WorkflowState.ADJUDICATED.value
        and records[-1]["to_state"] == WorkflowState.RELEASABLE.value
        and adjudication_ref in records[-2]["evidence_refs"]
        and adjudication_ref in records[-1]["evidence_refs"]
    )
    payload = {
        "check_id": "observatory-live-quorum-completion-transition",
        "status": "pass" if passed else "fail",
        "passed": passed,
        "premature_release_blocked": premature_release_blocked,
        "premature_release_error": premature_release_error,
        "current_state": current_state.value,
        "adjudication_ref": adjudication_ref,
        "adjudication_verdict": adjudication["verdict"],
        "adjudication_reviewer_kind": adjudication["reviewer_kind"],
        "adjudication_source": adjudication_path.relative_to(output_dir).as_posix(),
        "transition_count": len(records),
        "transitions": records,
        "forbidden_outcomes": [] if premature_release_blocked else ["releasable_without_adjudication"],
    }
    evidence_path = output_dir / "completion-state-machine.json"
    write_json(evidence_path, payload)
    append_checksum(output_dir, evidence_path)
    print(json.dumps(payload, indent=2, sort_keys=True))
    print("PHASE11_COMPLETION_TRANSITION_PASS" if passed else "PHASE11_COMPLETION_TRANSITION_FAIL")
    return payload


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Prove the Phase 11 durable completion-gate transition"
    )
    parser.add_argument("--output-dir", type=Path, required=True)
    args = parser.parse_args()
    return 0 if run(args.output_dir)["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
