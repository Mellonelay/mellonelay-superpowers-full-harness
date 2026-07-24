#!/usr/bin/env python3
from __future__ import annotations

import argparse
import hashlib
import json
import zipfile
from pathlib import Path

REQUIRED = {
    ".mcp.json",
    ".agent-prompts/mellonelay-fast-repo-execution.md",
    ".codex-plugin/plugin.json",
    "AGENTS.md",
    "catalog/app-builder-workflow.json",
    "catalog/app-builder-sop.json",
    "scripts/compile_app_builder_sop.py",
    "scripts/validate_task_execution_contract.py",
    "catalog/full-harness-roadmap.json",
    "catalog/ownership.json",
    "catalog/skill-graph.json",
    "catalog/skills.json",
    "docs/CODEX_INSTALLATION_GUIDE.md",
    "docs/ROADMAP.md",
    "docs/architecture/APP_BUILDER_WORKFLOW.md",
    "docs/OPENAI_SKILL_PLUGIN_CONTRACT.md",
    "scripts/validate_openai_plugin_contract.py",
    "scripts/sync_openai_skill_metadata.py",
    "external-skills/vibe/LICENSE",
    "evals/manifest.json",
    "hooks/codex_hook.py",
    "hooks/hooks.json",
    "external-skills/vibe/provenance.json",
    "integrations/serf/sandbox-policy.json",
    "profiles/full.json",
    "profiles/fullstack-app-builder.json",
    "runtime/app_builder.py",
    "runtime/red_team.py",
    "runtime/browser_verification.py",
    "runtime/autonomous_loop.py",
    "runtime/release_hardening.py",
    "runtime/integrations/second_brain.py",
    "schemas/task-execution-contract.schema.json",
    "schemas/app-builder-sop.schema.json",
    "schemas/red-team-report.schema.json",
    "schemas/browser-verification-report.schema.json",
    "schemas/second-brain-record.schema.json",
    "schemas/autonomous-agent-loop.schema.json",
    "schemas/release-hardening-report.schema.json",
    "provenance/imports.json",
    "requirements-observatory.txt",
    "ruff.toml",
    "docs/architecture/FULLSTACK_APP_BUILDER_RC3.md",
    "docs/architecture/MELLONELAY_FULL_HARNESS_RC3_COMPLETE_USAGE_GUIDE.md",
    "docs/workflows/CODEBASE_ANALYSIS_AND_DOCUMENTATION.md",
    "docs/workflows/CODE_ANALYSIS_AND_CLEANUP.md",
    "docs/workflows/CONTEXT_ENGINEERING.md",
    "docs/templates/progress/codebase-analysis-progress.md",
    "docs/templates/progress/code-analysis-progress.md",
    "docs/templates/progress/context-engineering-progress.md",
    "profiles/codebase-analysis-documentation.json",
    "profiles/conservative-code-analysis-cleanup.json",
    "profiles/project-context-engineering.json",
    "profiles/regulated-fullstack-app-builder.json",
    "runtime/hardening_contracts.py",
    "schemas/agent-skill-evaluation-campaign.schema.json",
    "schemas/agent-skill-source-governance.schema.json",
    "schemas/repository-knowledge-package.schema.json",
    "schemas/technical-debt-assessment.schema.json",
    "schemas/termination-contract.schema.json",
    "schemas/typed-handoff.schema.json",
    "skills/agent-skill-evaluation-engineering/SKILL.md",
    "skills/agent-skill-source-governance/SKILL.md",
    "skills/repository-knowledge-synthesis/SKILL.md",
    "skills/technical-debt-assessment/SKILL.md",
    "runtime/observatory/README.md",
    "runtime/observatory/approval_gate.py",
    "runtime/observatory/enforcement.py",
    "runtime/observatory/host_adapter.py",
    "runtime/observatory/schema_registry.py",
    "runtime/observatory/state_machine.py",
    "runtime/observatory/examples/host-action-request.json",
    "runtime/observatory/examples/host-approval-contracts.json",
    "runtime/observatory/examples/host-enforcement-action.json",
    "runtime/observatory/examples/host-enforcement-approval-contracts.json",
    "runtime/observatory/examples/phase9-mission-anchor.json",
    "schemas/host-action-request.schema.json",
    "schemas/host-observation.schema.json",
    "schemas/host-enforcement-action.schema.json",
    "schemas/host-enforcement-record.schema.json",
    "schemas/host-enforcement-result.schema.json",
    "schemas/skill-route.schema.json",
    "schemas/external-skill-approval.schema.json",
    "schemas/external-skill-route.schema.json",
    "scripts/agent/bootstrap-worktree.sh",
    "scripts/agent/run-quick-gate.sh",
    "scripts/agent/run-full-gate.sh",
    "scripts/agent/collect-pr-evidence.sh",
    "scripts/observatory_runtime.py",
    "scripts/package-codex-plugin.sh",
    "scripts/validate_codex_plugin_bundle.py",
    "scripts/select_external_specialist.py",
    "scripts/skill_router.py",
}
ALLOWED_DOCS = (
    "docs/CODEX_INSTALLATION_GUIDE.md",
    "docs/OPENAI_SKILL_PLUGIN_CONTRACT.md",
    "docs/ROADMAP.md",
    "docs/architecture",
    "docs/workflows",
    "docs/templates",
    "docs/provenance",
)
FORBIDDEN_PREFIXES = (
    ".git/", ".github/", ".devcontainer/", "tests/", "work/",
    "graphify-out/", ".observatory/", "__pycache__/",
    "external-skills/vibe/bundled/", "external-skills/vibe/skills/",
)


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate the Observatory Codex package")
    parser.add_argument("archive")
    args = parser.parse_args()
    archive = Path(args.archive)
    with zipfile.ZipFile(archive) as handle:
        raw_names = handle.namelist()
    names = {name.rstrip("/") for name in raw_names if name.rstrip("/")}
    missing = sorted(REQUIRED - names)
    forbidden = sorted(
        name for name in names
        if name.endswith(".pyc")
        or "/__pycache__/" in f"/{name}/"
        or (
            name.startswith("docs/")
            and not any(
                name == allowed or name.startswith(f"{allowed}/")
                for allowed in ALLOWED_DOCS
            )
        )
        or any(name.startswith(prefix) for prefix in FORBIDDEN_PREFIXES)
    )
    duplicates = sorted({name for name in raw_names if raw_names.count(name) > 1})
    metadata = sorted(
        name for name in names
        if name.startswith("skills/") and name.endswith("/agents/openai.yaml")
    )
    skill_roots = {
        name.split("/", 2)[1]
        for name in names
        if name.startswith("skills/") and len(name.split("/")) >= 2
    }
    result = {
        "archive": str(archive),
        "sha256": sha256(archive),
        "entries": len(names),
        "skills": len(skill_roots),
        "metadata_files": len(metadata),
        "missing_required": missing,
        "forbidden_paths": forbidden,
        "duplicate_entries": duplicates,
    }
    result["passed"] = (
        not missing
        and not forbidden
        and not duplicates
        and len(skill_roots) == len(metadata) == 66
    )
    print(json.dumps(result, indent=2, sort_keys=True))
    return 0 if result["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
