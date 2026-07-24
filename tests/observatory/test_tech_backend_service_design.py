#!/usr/bin/env python3
from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SKILL_ID = "tech-backend-service-design"
SKILL = ROOT / "skills" / SKILL_ID / "SKILL.md"
METADATA = ROOT / "skills" / SKILL_ID / "agents" / "openai.yaml"
EVALS = ROOT / "evals" / SKILL_ID / "cases.json"


def load_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def require(condition: bool, message: str, errors: list[str]) -> None:
    if not condition:
        errors.append(message)


def main() -> int:
    errors: list[str] = []
    require(SKILL.is_file(), f"missing {SKILL.relative_to(ROOT)}", errors)
    require(METADATA.is_file(), f"missing {METADATA.relative_to(ROOT)}", errors)
    require(EVALS.is_file(), f"missing {EVALS.relative_to(ROOT)}", errors)

    body = SKILL.read_text(encoding="utf-8") if SKILL.is_file() else ""
    name = re.search(r"(?m)^name:\s*([^\n]+)$", body)
    description = re.search(r"(?m)^description:\s*([^\n]+)$", body)
    require(bool(name and name.group(1).strip() == SKILL_ID), "skill frontmatter name mismatch", errors)
    require(bool(description and description.group(1).strip().startswith("Use when")), "description must start with 'Use when'", errors)

    required_terms = [
        "service boundary",
        "domain boundary",
        "api-to-domain",
        "transaction boundary",
        "idempotency",
        "concurrency",
        "validation",
        "error contract",
        "authorization",
        "dependency direction",
        "observability",
        "test seam",
        "failure recovery",
        "production readiness",
    ]
    lower = body.lower()
    for term in required_terms:
        require(term in lower, f"missing required backend term: {term}", errors)

    catalog = load_json(ROOT / "catalog" / "skills.json")
    entries = [item for item in catalog if item.get("id") == SKILL_ID]
    require(len(catalog) == 66, f"expected 62 catalog skills, got {len(catalog)}", errors)
    require(len(entries) == 1, f"expected one catalog entry for {SKILL_ID}, got {len(entries)}", errors)
    if entries and SKILL.is_file():
        entry = entries[0]
        require(entry.get("native_name") == SKILL_ID, "catalog native_name mismatch", errors)
        require(entry.get("path") == f"skills/{SKILL_ID}/SKILL.md", "catalog path mismatch", errors)
        require(entry.get("sha256") == hashlib.sha256(SKILL.read_bytes()).hexdigest(), "catalog sha256 mismatch", errors)

    release_gate = load_json(ROOT / "catalog" / "phase11-release-gate.json")
    require(release_gate.get("core_skill_count") == 66, "release gate core count must be 66", errors)
    checks = release_gate.get("required_check_ids", [])
    require(len(release_gate.get("required_workflows", [])) == 3, "consolidated release workflow count must remain 3", errors)
    require(len(checks) == 16, "required check count must remain 16", errors)
    require("core-62-authority-preserved" in checks, "missing core-62 authority check", errors)
    require("core-52-authority-preserved" not in checks, "stale core-52 authority check", errors)
    external_registry = load_json(ROOT / "catalog" / "external-skills.json")
    external_policy = load_json(ROOT / "catalog" / "external-skill-policy.json")
    require(external_registry.get("core_skill_count") == 66, "external registry core count must be 66", errors)
    require(external_policy.get("core_skill_count") == 66, "external policy core count must be 66", errors)

    graph = load_json(ROOT / "catalog" / "skill-graph.json")
    nodes = graph.get("nodes", {})
    require(len(nodes) == 66, f"expected 62 graph nodes, got {len(nodes)}", errors)
    node = nodes.get(SKILL_ID, {})
    require(node.get("phase") == "execution", "backend skill must be in execution phase", errors)
    expected_requires = {
        "brainstorming",
        "dexi-system-design",
        "matt-domain-modeling",
        "matt-codebase-design",
        "addy-api-and-interface-design",
        "addy-source-driven-development",
        "test-driven-development",
    }
    expected_gates = {
        "addy-security-and-hardening",
        "addy-observability-and-instrumentation",
        "requesting-code-review",
        "verification-before-completion",
        "claim-verification",
    }
    require(expected_requires <= set(node.get("requires", [])), "backend graph prerequisites incomplete", errors)
    require(expected_gates <= set(node.get("completion_gates", [])), "backend completion gates incomplete", errors)

    ownership = load_json(ROOT / "catalog" / "ownership.json").get("skill-ownership", {})
    require(ownership.get(SKILL_ID) == "superpowers", "backend skill ownership must be superpowers", errors)

    if EVALS.is_file():
        suite = load_json(EVALS)
        cases = suite.get("cases", [])
        require(suite.get("suite") == SKILL_ID, "backend eval suite id mismatch", errors)
        require(len(cases) >= 4, "backend eval suite needs at least four cases", errors)
        required_case_fields = {"id", "input", "expected", "forbidden_outcomes", "proof_class"}
        for case in cases:
            require(required_case_fields <= set(case), f"malformed backend eval case: {case.get('id')}", errors)

    if errors:
        raise SystemExit("\n".join(errors))
    print("TECH_BACKEND_SERVICE_DESIGN_PASS")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
