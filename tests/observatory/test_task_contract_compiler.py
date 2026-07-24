#!/usr/bin/env python3
from __future__ import annotations
import copy
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from scripts.compile_task_execution_contracts import compile_contracts

sop = json.loads((ROOT / "catalog/app-builder-sop.json").read_text(encoding="utf-8"))
specs = {
    "backend-implementation": {
        "objective": "Implement the bounded backend service",
        "expected_output_schema": {"type": "object"},
        "allowed_tools": ["repository-read", "execution-fabric"],
        "rollback": "revert the bounded backend commit",
    },
    "data-and-persistence": {
        "objective": "Implement migrations and persistence",
        "expected_output_schema": {"type": "object"},
        "allowed_tools": ["repository-read", "execution-fabric"],
        "rollback": "run the verified down migration and restore backup",
    },
    "frontend-implementation": {
        "objective": "Implement the accessible frontend",
        "expected_output_schema": {"type": "object"},
        "allowed_tools": ["repository-read", "execution-fabric"],
        "rollback": "revert the bounded frontend commit",
    },
    "deployment-preparation": {
        "objective": "Prepare staging deployment",
        "expected_output_schema": {"type": "object"},
        "allowed_tools": ["repository-read", "execution-fabric"],
        "approval_gate": "human-before-production",
        "rollback": "restore the previous immutable release",
    },
    "integrated-runtime-and-browser-verification": {
        "objective": "Verify integrated runtime, browser, security, and network behavior",
        "expected_output_schema": {"type": "object"},
        "allowed_tools": ["repository-read", "browser-read", "execution-fabric"],
        "rollback": "discard generated verification artifacts and restore the prior staging state",
    },
}
result = compile_contracts(sop, specs, {"user-mission"})
assert result["valid"] is True
assert set(result["contracts"]) == {
    "backend-task-contract", "data-task-contract", "frontend-task-contract", "deployment-task-contract",
    "verification-task-contract"
}
assert all(item["execution_authority"] == "execution-fabric" for item in result["contracts"].values())

missing = copy.deepcopy(specs)
missing.pop("frontend-implementation")
try:
    compile_contracts(sop, missing, {"user-mission"})
except ValueError as exc:
    assert "frontend-implementation:task_spec_required" in str(exc)
else:
    raise AssertionError("missing task specification accepted")

unsafe = copy.deepcopy(specs)
unsafe["deployment-preparation"]["allowed_tools"] = ["production-shell"]
try:
    compile_contracts(sop, unsafe, {"user-mission"})
except ValueError as exc:
    assert "direct_production_tool_forbidden" in str(exc)
else:
    raise AssertionError("direct production tool accepted")

print("TASK_CONTRACT_COMPILER_PASS")
