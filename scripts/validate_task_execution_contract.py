#!/usr/bin/env python3
from __future__ import annotations
import argparse
import json
from pathlib import Path
from typing import Any
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from runtime.app_builder import TaskExecutionContract

FORBIDDEN_TOOLS = {
    "*",
    "all",
    "unrestricted",
    "direct-production",
    "production-shell",
    "production-credentials",
}


def validate_contract(
    value: dict[str, Any], available_artifacts: set[str]
) -> dict[str, Any]:
    errors: list[str] = []
    try:
        contract = TaskExecutionContract.from_dict(value)
    except ValueError as exc:
        return {"valid": False, "errors": [str(exc)]}
    schema = value.get("expected_output_schema")
    if not schema or (isinstance(schema, dict) and not schema):
        errors.append("expected_output_schema_required")
    missing = sorted(set(contract.required_inputs) - set(available_artifacts))
    if missing:
        errors.append("missing_upstream_artifacts:" + ",".join(missing))
    lowered_tools = {str(x).lower() for x in contract.allowed_tools}
    if lowered_tools & FORBIDDEN_TOOLS:
        errors.append("unauthorized_tool_scope")
    if contract.stage in {"deployment-preparation", "release"}:
        if "human" not in contract.approval_gate.lower():
            errors.append("human_approval_gate_required")
        if any("production" in tool for tool in lowered_tools):
            errors.append("direct_production_tool_forbidden")
    objective = contract.objective.lower()
    evidence = " ".join(contract.evidence_requirements).lower()
    if "webhook" in objective and "idempot" not in evidence:
        errors.append("webhook_idempotency_evidence_required")
    if (
        contract.stage == "data-and-persistence"
        and contract.rollback.strip().lower() in {"none", "n/a", "undefined"}
    ):
        errors.append("migration_rollback_required")
    return {
        "valid": not errors,
        "errors": errors,
        "task_id": contract.task_id,
        "execution_authority": "execution-fabric",
        "self_approval": False,
        "production_authority": False,
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("contract")
    parser.add_argument("--available-artifacts", required=True)
    args = parser.parse_args()
    try:
        value = json.loads(Path(args.contract).read_text(encoding="utf-8"))
        artifacts = set(
            json.loads(Path(args.available_artifacts).read_text(encoding="utf-8"))
        )
        result = validate_contract(value, artifacts)
    except (OSError, json.JSONDecodeError) as exc:
        result = {"valid": False, "errors": [str(exc)]}
    print(json.dumps(result, indent=2, sort_keys=True))
    return 0 if result["valid"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
