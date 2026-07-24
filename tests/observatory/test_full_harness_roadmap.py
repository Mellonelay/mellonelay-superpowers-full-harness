#!/usr/bin/env python3
from __future__ import annotations
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
roadmap = json.loads((ROOT / "catalog/full-harness-roadmap.json").read_text())
workflow = json.loads((ROOT / "catalog/app-builder-workflow.json").read_text())
phases = roadmap["phases"]
assert [item["id"] for item in phases] == list(range(1, 10))
assert [item["name"] for item in phases[3:]] == [
    "fullstack-app-builder", "defensive-red-team-and-governance", "browser-verification",
    "dedicated-second-brain-mcp", "durable-autonomous-agent-loop",
    "release-reconciliation-and-hard-enforcement-roadmap",
]
assert roadmap["current_phase"] == 9
assert roadmap["authority"]["execution"] == "execution-fabric"
assert roadmap["authority"]["human_final_authority"] is True
assert roadmap["authority"]["external_framework_runtime_adoption"] is False
assert {p["id"]: p["status"] for p in phases[3:]} == {
    4: "partial", 5: "partial", 6: "incomplete", 7: "complete", 8: "complete", 9: "complete"
}
assert all(p.get("blockers") for p in phases[3:] if p["id"] not in {7, 8, 9})
assert phases[6].get("blockers") == []
assert phases[7].get("blockers") == []
assert phases[8].get("blockers") == []
phase4 = phases[3]
assert [item["id"] for item in phase4["units"]] == [
    "tech-backend-service-design", "tech-data-and-persistence",
    "tech-frontend-implementation", "tech-deployment-and-infra", "app-builder-integration-gate",
]
assert all(item["status"] == "implementation-complete" for item in phase4["units"][:4])
assert phase4["units"][4]["status"] == "partial"
assert workflow["execution_authority"] == "execution-fabric"
assert workflow["completion_authority"] == "quorum-and-human"
rules = workflow["task_contract"]["rules"]
assert rules["unbounded_retries_allowed"] is False
assert rules["self_approval_allowed"] is False
assert rules["direct_production_authority_allowed"] is False
stages = workflow["stages"]
assert [stage["order"] for stage in stages] == list(range(1, len(stages) + 1))
assert next(stage for stage in stages if stage["id"] == "defensive-red-team")["phase"] == 5
assert next(stage for stage in stages if stage["id"] == "browser-verification")["phase"] == 6
assert next(stage for stage in stages if stage["id"] == "second-brain-record-and-retrieve")["phase"] == 7
assert next(stage for stage in stages if stage["id"] == "durable-agent-loop")["phase"] == 8
for rejected in ("crewai-as-runtime", "metagpt-as-runtime", "parallel-execution-authority"):
    assert rejected in roadmap["explicit_rejections"]

sop = json.loads((ROOT / "catalog/app-builder-sop.json").read_text())
assert [stage["order"] for stage in sop["stages"]] == list(range(1, 13))
assert next(stage for stage in sop["stages"] if stage["id"] == "task-contract-compilation")["produces"] == [
    "backend-task-contract", "data-task-contract", "frontend-task-contract", "deployment-task-contract",
    "verification-task-contract", "termination-contract"
]
profile = json.loads((ROOT / "profiles/fullstack-app-builder.json").read_text())
assert profile["scope"] == "phases-1-through-9"
assert "tech-backend-service-design" in profile["skills"]
assert "defensive-red-team-governance" in profile["skills"]
full = json.loads((ROOT / "profiles/engineering-os-full.json").read_text())
assert full["scope"] == "phase-4-through-9-integration"
assert "defensive-red-team-governance" in full["skills"]
for required in (
    "scripts/compile_app_builder_sop.py", "scripts/compile_task_execution_contracts.py",
    "scripts/evaluate_app_builder_stage.py", "scripts/validate_task_execution_contract.py",
    "tests/observatory/test_app_builder_sop.py", "tests/observatory/test_task_execution_contract.py",
    "tests/observatory/test_task_contract_compiler.py",
):
    assert (ROOT / required).is_file()
for suite in (
    "tech-data-and-persistence", "tech-frontend-implementation", "tech-deployment-and-infra",
    "app-builder-orchestration", "defensive-red-team-governance", "browser-verification",
    "second-brain-orchestration", "durable-autonomous-agent-loop", "release-reconciliation-hardening",
):
    path = ROOT / "evals" / suite / "cases.json"
    assert path.is_file() and len(json.loads(path.read_text())["cases"]) >= 3
print("FULL_HARNESS_ROADMAP_AND_WORKFLOW_PASS")
