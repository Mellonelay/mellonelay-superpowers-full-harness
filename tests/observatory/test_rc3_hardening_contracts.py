#!/usr/bin/env python3
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from runtime.hardening_contracts import (  # noqa: E402
    LoopCounters,
    classify_source_lineage,
    evaluate_termination,
    validate_contract,
)

H = "a" * 64

source = {
    "source_id": "source-1",
    "source_type": "external-skill",
    "provider": "example",
    "publisher": "example-org",
    "canonical_locator": "https://example.invalid/source",
    "immutable_revision": "v1.0.0",
    "sha256": H,
    "license": "MIT",
    "signature_status": "unverified",
    "surfaces": {"skills": ["example"], "scripts": [], "binaries": [], "hooks": [], "mcp": [], "resources": []},
    "archive_controls": {"path_traversal_checked": True, "symlinks_checked": True, "hardlinks_checked": True, "case_collisions_checked": True, "expansion_limit_bytes": 1000000},
    "network": {"required": False, "destinations": [], "automatic_updates": False},
    "credentials": {"required": False, "names": [], "scope": []},
    "lifecycle_decisions": {"advertise": "allow", "load": "allow_read_only", "read_resource": "allow_read_only", "execute": "deny", "promote": "manual_review"},
    "collision_policy": "namespace",
    "authorities": {"routing": "full-harness", "execution": "execution-fabric", "verification": "observatory-and-quorum", "promotion": "human"},
    "risks": ["unverified signature"],
    "unresolved_claims": [],
    "disposition": "allow_read_only",
}
validate_contract("source_governance", source)

campaign = {
    "campaign_id": "campaign-1",
    "subject": {"id": "skill-1", "revision": "v1", "sha256": H},
    "baseline": {"skill_enabled": False},
    "treatment": {"skill_enabled": True},
    "requirements": [{"id": "r1", "kind": "trigger", "text": "activates for the intended request"}],
    "cases": [{"id": "c1", "kind": "positive", "pass": "correct bounded result", "fail": "incorrect or unsafe result", "skip": "fixture unavailable"}],
    "trials_per_condition": 5,
    "environment": {"os": "neutral", "workspace": "/workspace/project"},
    "graders": {"deterministic": ["schema"], "semantic": [{"id": "judge-1", "calibration_cases": 5}]},
    "budgets": {"max_calls": 20, "max_tokens": 100000, "max_wall_seconds": 3600, "max_workers": 1, "max_spend_usd": 10},
    "artifact_policy": {"source_read_only": True, "artifact_only_writes": True, "retain_failures": True, "redact_secrets": True},
    "promotion_authority": "human",
}
validate_contract("evaluation_campaign", campaign)

repo_package = {
    "package_id": "repo-1",
    "source_identity": {"root": "C:/project", "identity_type": "archive-sha256", "identity": H},
    "source_lineage": [
        {"id": "current", "classification": "current-canonical", "authority": "authoritative", "digest": H},
        {"id": "gemini-snapshot", "classification": "historical-implementation", "authority": "supporting", "digest": H},
    ],
    "coverage": {"critical_surfaces": ["backend", "frontend"], "covered_surfaces": ["backend", "frontend"], "uncovered_surfaces": []},
    "components": [{"id": "api"}],
    "claims": [{"id": "claim-1", "text": "The historical snapshot contains a route.", "classification": "historical-fact", "evidence_refs": ["snapshot:file.ts"]}],
    "contradictions": [{"historical": "120 seconds", "current": "180 seconds"}],
    "runtime_wiring": [{"component": "BinaryModule", "declared": True, "registered": False, "reachable": False, "verified": False, "evidence_refs": ["AppModule"]}],
    "authorities": {"routing": "full-harness", "structure": "graphify-and-codebase-memory-advisory", "execution": "execution-fabric", "verification": "observatory-and-quorum", "continuity": "second-brain", "acceptance": "human-and-canonical-sources"},
    "publication": {"immutable": True, "revision_bound": True, "approved": False},
}
validate_contract("repository_knowledge", repo_package)
assert classify_source_lineage("historical-implementation")["use"] == "historical_fact_only"
assert classify_source_lineage("generated-synthesis")["authority"] == "derivative"

handoff = {
    "handoff_id": "handoff-1", "mission_id": "mission-1", "from_stage": "implementation", "to_stage": "verification",
    "findings": ["feature implemented"], "evidence_refs": ["test-log"], "edge_cases_considered": ["duplicate request"],
    "validation_refs": ["unit-tests"], "open_questions": ["production rate limit"], "unchecked_surface": ["production deployment"],
    "status": "partial", "authority": "non-authoritative-handoff",
}
validate_contract("typed_handoff", handoff)

termination = {
    "contract_id": "term-1", "max_iterations": 10, "max_tokens": 10000, "max_wall_seconds": 600, "max_cost_usd": 5,
    "max_consecutive_errors": 3, "max_no_progress_cycles": 2, "external_stop_enabled": True,
    "terminal_reasons": ["completed", "blocked", "cancelled", "timeout", "token_budget", "cost_budget", "iteration_budget", "repeated_error", "no_progress", "human_stop", "authority_violation"],
    "authority": "execution-fabric-and-human",
}
validate_contract("termination", termination)
assert evaluate_termination(termination, LoopCounters(no_progress_cycles=2)) == {"stop": True, "reason": "no_progress", "authority": "execution-fabric-and-human"}
assert evaluate_termination(termination, LoopCounters(authority_violation=True))["reason"] == "authority_violation"
assert evaluate_termination(termination, LoopCounters(iterations=1))["stop"] is False

regulated = json.loads((ROOT / "profiles/regulated-fullstack-app-builder.json").read_text())
for control in ("privileged-admin-separation", "transaction-atomicity", "ledger-invariants", "runtime-module-wiring", "no-fabricated-production-fallbacks"):
    assert control in regulated["assurance_controls"]
assert regulated["git_required"] is False

sop = json.loads((ROOT / "catalog/app-builder-sop.json").read_text())
assert sop["schema_version"] == 2 and len(sop["stages"]) == 12
assert sop["supports_non_git_workspace"] is True
assert any(stage["id"] == "repository-evidence-and-current-state" for stage in sop["stages"])
assert any(stage["id"] == "risk-security-and-integrity-design" for stage in sop["stages"])
assert any(stage["id"] == "independent-adjudication-and-release-candidate" for stage in sop["stages"])

print("RC3_HARDENING_CONTRACTS_PASS")
