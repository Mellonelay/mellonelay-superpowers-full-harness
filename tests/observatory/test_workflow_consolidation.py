#!/usr/bin/env python3
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
WORKFLOW_DIR = ROOT / ".github" / "workflows"
EXPECTED_FILES = {
    "jules-controlled-session.yml",
    "observatory-ci.yml",
    "phase11-serf-attestation.yml",
    "phase11-vibe-registry.yml",
}
EXPECTED_RELEASE_WORKFLOWS = {
    "Observatory CI",
    "Phase 11 Serf Attestation",
    "Phase 11 Vibe Registry",
}

actual = {path.name for path in WORKFLOW_DIR.glob("*.yml")}
assert actual == EXPECTED_FILES, (sorted(actual), sorted(EXPECTED_FILES))

policy = json.loads((ROOT / "catalog" / "phase11-release-gate.json").read_text())
assert policy["schema_version"] == 2
assert set(policy["required_workflows"]) == EXPECTED_RELEASE_WORKFLOWS
assert policy["workflow_model"]["repository_workflow_file_count"] == 4
assert policy["workflow_model"]["required_release_workflow_count"] == 3
assert "collector" not in policy

observatory = (WORKFLOW_DIR / "observatory-ci.yml").read_text()
assert "observatory / governed-contracts" in observatory
assert "scripts/ci/run-governed-contracts.sh" in observatory
assert "scripts/sync_skill_catalog.py --check" in observatory
assert "scripts/skill_router.py validate-graph" in observatory

print("workflow consolidation tests: 4/4 passed")
