#!/usr/bin/env python3
from __future__ import annotations
import argparse
import json
from pathlib import Path
from typing import Any

from scripts.validate_task_execution_contract import validate_contract


def compile_contracts(sop: dict[str, Any], specs: dict[str, Any], initial_artifacts: set[str]) -> dict[str, Any]:
    available = set(initial_artifacts)
    contracts: dict[str, dict[str, Any]] = {}
    errors: list[str] = []
    for stage in sop.get("stages", []):
        artifact = stage.get("task_contract_artifact")
        if artifact:
            spec = specs.get(stage["id"])
            if not isinstance(spec, dict):
                errors.append(f"{stage['id']}:task_spec_required")
            else:
                contract = {
                    "task_id": spec.get("task_id", stage["id"]),
                    "stage": stage["id"],
                    "objective": spec.get("objective", ""),
                    "required_inputs": list(stage.get("requires", [])),
                    "expected_outputs": list(stage.get("produces", [])),
                    "expected_output_schema": spec.get("expected_output_schema"),
                    "allowed_tools": spec.get("allowed_tools", []),
                    "evidence_requirements": list(stage.get("completion_gate", {}).get("evidence", [])),
                    "retry_budget": stage.get("retry_ceiling"),
                    "approval_gate": spec.get("approval_gate", stage.get("approval_transition", "none")),
                    "execution_authority": "execution-fabric",
                    "rollback": spec.get("rollback", ""),
                }
                result = validate_contract(contract, available)
                if not result["valid"]:
                    errors.extend(f"{stage['id']}:{item}" for item in result["errors"])
                contracts[artifact] = contract
        available.update(stage.get("produces", []))
    if errors:
        raise ValueError(";".join(errors))
    expected = {stage["task_contract_artifact"] for stage in sop.get("stages", []) if stage.get("task_contract_artifact")}
    if set(contracts) != expected:
        raise ValueError("task_contract_set_incomplete")
    return {"valid": True, "contracts": contracts, "execution_authority": "execution-fabric"}


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--sop", required=True)
    parser.add_argument("--specs", required=True)
    parser.add_argument("--initial-artifacts", required=True)
    parser.add_argument("--output-dir", required=True)
    args = parser.parse_args()
    try:
        sop = json.loads(Path(args.sop).read_text(encoding="utf-8"))
        specs = json.loads(Path(args.specs).read_text(encoding="utf-8"))
        initial = set(json.loads(Path(args.initial_artifacts).read_text(encoding="utf-8")))
        result = compile_contracts(sop, specs, initial)
        output = Path(args.output_dir)
        output.mkdir(parents=True, exist_ok=True)
        for artifact, contract in result["contracts"].items():
            (output / f"{artifact}.json").write_text(json.dumps(contract, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print(json.dumps({"valid": False, "error": str(exc)}, sort_keys=True))
        return 1
    print(json.dumps({"valid": True, "artifacts": sorted(result["contracts"])}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
