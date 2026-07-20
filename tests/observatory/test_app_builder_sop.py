#!/usr/bin/env python3
from __future__ import annotations
import copy
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from scripts.compile_app_builder_sop import compile_sop
from scripts.evaluate_app_builder_stage import evaluate_stage

sop = json.loads((ROOT / "catalog/app-builder-sop.json").read_text())
route = {"ordered_skills": [
    "kernel-intent-contract", "addy-source-driven-development", "dexi-system-design",
    "tech-backend-service-design", "tech-data-and-persistence",
    "tech-frontend-implementation", "tech-deployment-and-infra",
    "app-builder-orchestration", "systematic-debugging",
]}

result = compile_sop(sop, route, {"user-mission"})
assert result["valid"] is True
assert result["production_execution_allowed"] is False
assert len(result["compiled_stages"]) == 9
assert next(x for x in result["compiled_stages"] if x["stage"] == "backend-implementation")["task_contract_artifact"] == "backend-task-contract"
assert {"backend-task-contract", "data-task-contract", "frontend-task-contract", "deployment-task-contract"} <= set(result["planned_artifacts"])

missing = copy.deepcopy(sop)
missing["stages"].pop(1)
for index, stage in enumerate(missing["stages"], 1):
    stage["order"] = index
try:
    compile_sop(missing, route, {"user-mission"})
except ValueError as exc:
    assert "missing_artifacts" in str(exc)
else:
    raise AssertionError("missing research was accepted")

reordered = copy.deepcopy(sop)
reordered["stages"][1], reordered["stages"][2] = reordered["stages"][2], reordered["stages"][1]
for index, stage in enumerate(reordered["stages"], 1):
    stage["order"] = index
try:
    compile_sop(reordered, route, {"user-mission"})
except ValueError as exc:
    assert "missing_artifacts" in str(exc)
else:
    raise AssertionError("architecture before research was accepted")

no_debug = {"ordered_skills": [x for x in route["ordered_skills"] if x != "systematic-debugging"]}
try:
    compile_sop(sop, no_debug, {"user-mission"}, repair_required=True)
except ValueError as exc:
    assert "repair_route_missing_systematic_debugging" in str(exc)
else:
    raise AssertionError("repair route without debugging was accepted")

exhausted = copy.deepcopy(sop)
exhausted["stages"][4]["retry_ceiling"] = 99
try:
    compile_sop(exhausted, route, {"user-mission"})
except ValueError as exc:
    assert "invalid_retry_ceiling" in str(exc)
else:
    raise AssertionError("unbounded retry accepted")

contract_stage = next(x for x in sop["stages"] if x["id"] == "task-contract-compilation")
try:
    evaluate_stage(
        sop, contract_stage["id"], set(contract_stage["requires"]),
        set(contract_stage["produces"]), set(), set(),
    )
except ValueError as exc:
    assert "missing_evidence" in str(exc)
else:
    raise AssertionError("contract stage completed without evidence")

production = next(x for x in sop["stages"] if x["id"] == "deployment-preparation")
try:
    evaluate_stage(
        sop, production["id"], set(production["requires"]),
        set(production["produces"]), set(production["completion_gate"]["evidence"]), set(),
        target_environment="production",
    )
except ValueError as exc:
    assert "human_production_approval_required" in str(exc)
else:
    raise AssertionError("production stage completed without human approval")

release = next(x for x in sop["stages"] if x["id"] == "integrated-verification")
try:
    evaluate_stage(
        sop, release["id"], set(release["requires"]),
        set(release["produces"]), set(release["completion_gate"]["evidence"]), set(),
    )
except ValueError as exc:
    assert "human_release_approval_required" in str(exc)
else:
    raise AssertionError("release stage completed without human approval")

accepted = evaluate_stage(
    sop, release["id"], set(release["requires"]),
    set(release["produces"]), set(release["completion_gate"]["evidence"]),
    {"human-release-approval"},
)
assert accepted["valid"] is True

cases = json.loads((ROOT / "evals/app-builder/sop-cases.json").read_text())
assert {x["id"] for x in cases["cases"]} == {
    "missing-research", "architecture-before-requirements", "failed-test-repair-routing",
    "retry-exhaustion", "blocked-production-deployment",
}
print("APP_BUILDER_SOP_PASS")
