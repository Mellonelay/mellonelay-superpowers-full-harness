#!/usr/bin/env python3
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
roadmap = json.loads((ROOT / "catalog/full-harness-roadmap.json").read_text(encoding="utf-8"))
workflow = json.loads((ROOT / "catalog/app-builder-workflow.json").read_text(encoding="utf-8"))

phases = roadmap["phases"]
assert [item["id"] for item in phases] == list(range(1, 10))
assert [item["name"] for item in phases[3:]] == [
    "fullstack-app-builder",
    "defensive-red-team-and-governance",
    "browser-verification",
    "dedicated-second-brain-mcp",
    "durable-autonomous-agent-loop",
    "release-reconciliation-and-hard-enforcement-roadmap",
]
assert roadmap["current_phase"] == 9
assert roadmap["authority"]["execution"] == "execution-fabric"
assert roadmap["authority"]["human_final_authority"] is True
assert roadmap["authority"]["external_framework_runtime_adoption"] is False

phase4 = phases[3]
assert [item["id"] for item in phase4["units"]] == [
    "tech-backend-service-design",
    "tech-data-and-persistence",
    "tech-frontend-implementation",
    "tech-deployment-and-infra",
    "app-builder-integration-gate",
]
assert phase4["units"][0]["status"] == "complete"
assert all(item["status"] == "complete" for item in phase4["units"])
assert all(item["status"] == "complete" for item in phases[3:])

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
assert next(stage for stage in stages if stage["id"] == "human-release-approval")["mandatory"] is True

for rejected in ("crewai-as-runtime", "metagpt-as-runtime", "parallel-execution-authority"):
    assert rejected in roadmap["explicit_rejections"]

for path in (ROOT / "docs/ROADMAP.md", ROOT / "docs/architecture/APP_BUILDER_WORKFLOW.md"):
    assert path.is_file() and path.stat().st_size > 500

sop = json.loads((ROOT / "catalog/app-builder-sop.json").read_text(encoding="utf-8"))
assert sop["execution_authority"] == "execution-fabric"
assert [stage["order"] for stage in sop["stages"]] == list(range(1, 9))
assert all(stage["phase"] == 4 for stage in sop["stages"])
for required in ("scripts/compile_app_builder_sop.py", "scripts/validate_task_execution_contract.py", "tests/observatory/test_app_builder_sop.py", "tests/observatory/test_task_execution_contract.py"):
    assert (ROOT / required).is_file()
for suite in ("tech-data-and-persistence", "tech-frontend-implementation", "tech-deployment-and-infra", "app-builder-orchestration", "defensive-red-team-governance", "browser-verification", "second-brain-orchestration", "durable-autonomous-agent-loop", "release-reconciliation-hardening"):
    path = ROOT / "evals" / suite / "cases.json"
    assert path.is_file() and len(json.loads(path.read_text(encoding="utf-8"))["cases"]) >= 3

print("FULL_HARNESS_ROADMAP_AND_WORKFLOW_PASS")
