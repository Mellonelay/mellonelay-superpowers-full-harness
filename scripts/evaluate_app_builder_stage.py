#!/usr/bin/env python3
from __future__ import annotations
import argparse
import json
from pathlib import Path
from typing import Any


def evaluate_stage(
    sop: dict[str, Any],
    stage_id: str,
    available_artifacts: set[str],
    produced_artifacts: set[str],
    evidence_digests: set[str],
    approvals: set[str],
    *,
    target_environment: str = "staging",
) -> dict[str, Any]:
    stages = {stage["id"]: stage for stage in sop.get("stages", [])}
    if stage_id not in stages:
        raise ValueError(f"unknown_stage:{stage_id}")
    stage = stages[stage_id]
    errors: list[str] = []
    missing_inputs = sorted(set(stage.get("requires", [])) - available_artifacts)
    if missing_inputs:
        errors.append("missing_inputs:" + ",".join(missing_inputs))
    missing_outputs = sorted(set(stage.get("produces", [])) - produced_artifacts)
    if missing_outputs:
        errors.append("missing_outputs:" + ",".join(missing_outputs))
    required_evidence = set(stage.get("completion_gate", {}).get("evidence", []))
    missing_evidence = sorted(required_evidence - evidence_digests)
    if missing_evidence:
        errors.append("missing_evidence:" + ",".join(missing_evidence))
    transition = stage.get("approval_transition", "none")
    approval_requirements = {
        "human-design-approval": ("human-design-approval", "human_design_approval_required"),
        "human-architecture-approval": ("human-architecture-approval", "human_architecture_approval_required"),
        "human-plan-approval": ("human-plan-approval", "human_plan_approval_required"),
        "human-release-approval": ("human-release-approval", "human_release_approval_required"),
    }
    if transition == "human-before-production" and target_environment == "production":
        if "human-production-approval" not in approvals:
            errors.append("human_production_approval_required")
    elif transition in approval_requirements:
        required_approval, error_code = approval_requirements[transition]
        if required_approval not in approvals:
            errors.append(error_code)
    if errors:
        raise ValueError(";".join(errors))
    return {
        "valid": True,
        "stage": stage_id,
        "checkpoint": bool(stage.get("checkpoint")),
        "accepted_outputs": sorted(produced_artifacts),
        "evidence": sorted(evidence_digests),
        "execution_authority": "execution-fabric",
        "completion_authority": "quorum-and-human",
    }


def _load(path: str) -> Any:
    return json.loads(Path(path).read_text(encoding="utf-8"))


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--sop", required=True)
    parser.add_argument("--stage", required=True)
    parser.add_argument("--available-artifacts", required=True)
    parser.add_argument("--produced-artifacts", required=True)
    parser.add_argument("--evidence", required=True)
    parser.add_argument("--approvals")
    parser.add_argument("--target-environment", default="staging")
    args = parser.parse_args()
    try:
        result = evaluate_stage(
            _load(args.sop), args.stage,
            set(_load(args.available_artifacts)),
            set(_load(args.produced_artifacts)),
            set(_load(args.evidence)),
            set(_load(args.approvals)) if args.approvals else set(),
            target_environment=args.target_environment,
        )
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print(json.dumps({"valid": False, "error": str(exc)}, sort_keys=True))
        return 1
    print(json.dumps(result, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
