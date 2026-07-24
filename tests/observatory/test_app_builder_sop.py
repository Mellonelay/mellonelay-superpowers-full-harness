#!/usr/bin/env python3
from __future__ import annotations

import copy
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from scripts.compile_app_builder_sop import compile_sop  # noqa: E402
from scripts.evaluate_app_builder_stage import evaluate_stage  # noqa: E402

sop = json.loads((ROOT / "catalog/app-builder-sop.json").read_text())
route = {"ordered_skills": [
    "kernel-intent-contract",
    "repository-knowledge-synthesis",
    "brainstorming",
    "dexi-system-design",
    "addy-security-and-hardening",
    "app-builder-orchestration",
    "tech-backend-service-design",
    "tech-data-and-persistence",
    "tech-frontend-implementation",
    "tech-deployment-and-infra",
    "browser-verification",
    "quorum-quorum-review",
    "systematic-debugging",
]}

result = compile_sop(sop, route, {"user-mission"})
assert result["valid"] is True
assert result["production_execution_allowed"] is False
assert len(result["compiled_stages"]) == 12
assert sop["supports_non_git_workspace"] is True
assert next(x for x in result["compiled_stages"] if x["stage"] == "backend-implementation")["task_contract_artifact"] == "backend-task-contract"
assert {"termination-contract", "verification-task-contract", "typed-handoff", "release-candidate"} <= set(result["planned_artifacts"])

# Source lineage and repository knowledge are mandatory before product design.
missing_repository = copy.deepcopy(sop)
missing_repository["stages"].pop(1)
for index, stage in enumerate(missing_repository["stages"], 1):
    stage["order"] = index
try:
    compile_sop(missing_repository, route, {"user-mission"})
except ValueError as exc:
    assert "missing_artifacts" in str(exc)
else:
    raise AssertionError("product design without repository evidence was accepted")

# Architecture cannot run before requirements/domain artifacts.
reordered = copy.deepcopy(sop)
reordered["stages"][2], reordered["stages"][3] = reordered["stages"][3], reordered["stages"][2]
for index, stage in enumerate(reordered["stages"], 1):
    stage["order"] = index
try:
    compile_sop(reordered, route, {"user-mission"})
except ValueError as exc:
    assert "missing_artifacts" in str(exc)
else:
    raise AssertionError("architecture before requirements was accepted")

# Repair requires the debugging route and retry ceilings stay bounded.
no_debug = {"ordered_skills": [x for x in route["ordered_skills"] if x != "systematic-debugging"]}
try:
    compile_sop(sop, no_debug, {"user-mission"}, repair_required=True)
except ValueError as exc:
    assert "repair_route_missing_systematic_debugging" in str(exc)
else:
    raise AssertionError("repair route without debugging was accepted")

exhausted = copy.deepcopy(sop)
exhausted["stages"][6]["retry_ceiling"] = 99
try:
    compile_sop(exhausted, route, {"user-mission"})
except ValueError as exc:
    assert "invalid_retry_ceiling" in str(exc)
else:
    raise AssertionError("unbounded retry accepted")

# Each approval stage fails closed until the exact human approval exists.
approval_cases = {
    "product-requirements-and-domain-model": ("human_design_approval_required", "human-design-approval"),
    "product-and-system-architecture": ("human_architecture_approval_required", "human-architecture-approval"),
    "task-contract-compilation": ("human_plan_approval_required", "human-plan-approval"),
    "independent-adjudication-and-release-candidate": ("human_release_approval_required", "human-release-approval"),
}
for stage_id, (error_code, approval) in approval_cases.items():
    stage = next(x for x in sop["stages"] if x["id"] == stage_id)
    try:
        evaluate_stage(sop, stage_id, set(stage["requires"]), set(stage["produces"]), set(stage["completion_gate"]["evidence"]), set())
    except ValueError as exc:
        assert error_code in str(exc)
    else:
        raise AssertionError(f"{stage_id} completed without approval")
    accepted = evaluate_stage(sop, stage_id, set(stage["requires"]), set(stage["produces"]), set(stage["completion_gate"]["evidence"]), {approval})
    assert accepted["valid"] is True

production = next(x for x in sop["stages"] if x["id"] == "deployment-preparation")
try:
    evaluate_stage(sop, production["id"], set(production["requires"]), set(production["produces"]), set(production["completion_gate"]["evidence"]), set(), target_environment="production")
except ValueError as exc:
    assert "human_production_approval_required" in str(exc)
else:
    raise AssertionError("production stage completed without human approval")

cases = json.loads((ROOT / "evals/app-builder/sop-cases.json").read_text())
assert len(cases["cases"]) >= 5
print("APP_BUILDER_SOP_RC3_PASS")
