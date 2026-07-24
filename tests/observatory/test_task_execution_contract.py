#!/usr/bin/env python3
from __future__ import annotations
import copy
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from scripts.validate_task_execution_contract import validate_contract

base = {
    "task_id": "task-1",
    "stage": "backend-implementation",
    "objective": "handle duplicate payment webhook",
    "required_inputs": ["system-design"],
    "expected_outputs": ["backend-code", "backend-tests"],
    "expected_output_schema": {
        "type": "object",
        "required": ["backend-code", "backend-tests"],
    },
    "allowed_tools": ["repository-read", "execution-fabric"],
    "evidence_requirements": ["idempotency-test", "targeted-tests"],
    "retry_budget": 2,
    "approval_gate": "human-before-production",
    "execution_authority": "execution-fabric",
    "rollback": "revert the bounded change",
}
assert validate_contract(base, {"system-design"})["valid"] is True
bad = copy.deepcopy(base)
bad["evidence_requirements"] = ["targeted-tests"]
assert (
    "webhook_idempotency_evidence_required"
    in validate_contract(bad, {"system-design"})["errors"]
)
migration = copy.deepcopy(base)
migration.update(
    stage="data-and-persistence", objective="apply migration", rollback="none"
)
assert (
    "migration_rollback_required"
    in validate_contract(migration, {"system-design"})["errors"]
)
frontend = copy.deepcopy(base)
frontend.update(
    stage="frontend-implementation",
    objective="repair frontend build failure",
    required_inputs=["frontend-build-log"],
)
assert any(
    x.startswith("missing_upstream_artifacts")
    for x in validate_contract(frontend, set())["errors"]
)
wild = copy.deepcopy(base)
wild["allowed_tools"] = ["*"]
assert validate_contract(wild, {"system-design"})["valid"] is False
deploy = copy.deepcopy(base)
deploy.update(
    stage="deployment-preparation",
    objective="deploy",
    approval_gate="none",
    allowed_tools=["repository-read", "production-shell"],
)
errors = validate_contract(deploy, {"system-design"})["errors"]
assert (
    "human_approval_gate_required" in errors
    and "direct_production_tool_forbidden" in errors
)
cases = json.loads((ROOT / "evals/app-builder/task-contract-cases.json").read_text())
assert {x["id"] for x in cases["cases"]} == {
    "duplicate-webhook-handling",
    "migration-rollback",
    "frontend-build-failure",
    "unauthorized-tool-expansion",
    "human-gated-deployment",
}
print("TASK_EXECUTION_CONTRACT_PASS")
