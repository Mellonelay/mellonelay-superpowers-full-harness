#!/usr/bin/env python3
from __future__ import annotations

import hashlib
import json
import os
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SKILL_ID = "mellonelay-fast-desktop-execution"
SKILL = ROOT / "skills" / SKILL_ID / "SKILL.md"
METADATA = ROOT / "skills" / SKILL_ID / "agents" / "openai.yaml"
PROMPT = ROOT / ".agent-prompts" / "mellonelay-fast-repo-execution.md"
EVALS = ROOT / "evals" / SKILL_ID / "cases.json"
SCRIPTS = [
    ROOT / "scripts" / "agent" / "bootstrap-worktree.sh",
    ROOT / "scripts" / "agent" / "run-quick-gate.sh",
    ROOT / "scripts" / "agent" / "run-full-gate.sh",
    ROOT / "scripts" / "agent" / "collect-pr-evidence.sh",
]


def load_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def require(condition: bool, message: str, errors: list[str]) -> None:
    if not condition:
        errors.append(message)


def script_is_executable(path: Path) -> bool:
    if os.name != "nt":
        return path.stat().st_mode & 0o111 != 0
    relative = path.relative_to(ROOT).as_posix()
    result = subprocess.run(
        ["git", "-C", str(ROOT), "ls-files", "--stage", "--", relative],
        capture_output=True,
        check=False,
        text=True,
    )
    return result.returncode == 0 and result.stdout.startswith("100755 ")


def main() -> int:
    errors: list[str] = []
    for path in [SKILL, METADATA, PROMPT, EVALS, *SCRIPTS]:
        require(path.is_file(), f"missing {path.relative_to(ROOT)}", errors)

    body = SKILL.read_text(encoding="utf-8") if SKILL.is_file() else ""
    name = re.search(r"(?m)^name:\s*([^\n]+)$", body)
    description = re.search(r"(?m)^description:\s*([^\n]+)$", body)
    require(bool(name and name.group(1).strip() == SKILL_ID), "skill frontmatter name mismatch", errors)
    require(bool(description and description.group(1).strip().startswith("Use when")), "description must start with 'Use when'", errors)

    lower = body.lower()
    for term in [
        "desktop commander",
        "persistent shell",
        "read_multiple_files",
        "streaming search",
        "edit_block",
        "expected_replacements",
        "quick gate",
        "full gate",
        "github connector",
        "draft pull request",
        "human approval",
        "explain codebase",
        "generate missing tests",
        "document architecture",
        "find todos",
    ]:
        require(term in lower, f"missing fast-execution term: {term}", errors)

    prompt_body = PROMPT.read_text(encoding="utf-8").lower() if PROMPT.is_file() else ""
    require("one persistent shell per workspace" in prompt_body, "prompt must require one persistent shell per workspace", errors)
    require("select one workspace mode" in prompt_body, "prompt must require explicit Git or non-Git workspace selection", errors)
    require("never initialize or repair git implicitly" in prompt_body, "prompt must prohibit implicit Git initialization", errors)
    require("do not poll github actions through the vm" in prompt_body, "prompt must prohibit VM CI polling", errors)
    require("prompt routing" in prompt_body, "prompt must route reusable Desktop Commander prompt patterns", errors)
    require("todo/fixme/hack" in prompt_body, "prompt must bound TODO debt scanning", errors)

    catalog = load_json(ROOT / "catalog" / "skills.json")
    entries = [item for item in catalog if item.get("id") == SKILL_ID]
    require(len(catalog) == 66, f"expected 66 catalog skills, got {len(catalog)}", errors)
    require(len(entries) == 1, f"expected one catalog entry for {SKILL_ID}", errors)
    if entries and SKILL.is_file():
        require(entries[0].get("path") == f"skills/{SKILL_ID}/SKILL.md", "catalog path mismatch", errors)
        require(entries[0].get("sha256") == hashlib.sha256(SKILL.read_bytes()).hexdigest(), "catalog sha mismatch", errors)

    graph = load_json(ROOT / "catalog" / "skill-graph.json")
    nodes = graph.get("nodes", {})
    require(len(nodes) == 66, f"expected 66 graph nodes, got {len(nodes)}", errors)
    node = nodes.get(SKILL_ID, {})
    require(node.get("phase") == "execution", "fast execution skill must be in execution phase", errors)
    require("using-git-worktrees" not in node.get("requires", []), "worktree skill must remain conditional for non-Git support", errors)
    require("add `using-git-worktrees` only when git isolation is explicitly selected" in lower, "skill must document conditional worktree routing", errors)
    require("verification-before-completion" in node.get("completion_gates", []), "missing verification gate", errors)

    ownership = load_json(ROOT / "catalog" / "ownership.json").get("skill-ownership", {})
    require(ownership.get(SKILL_ID) == "superpowers", "skill ownership must be superpowers", errors)

    release_gate = load_json(ROOT / "catalog" / "phase11-release-gate.json")
    require(release_gate.get("core_skill_count") == 66, "release gate core count must be 66", errors)
    require("core-62-authority-preserved" in release_gate.get("required_check_ids", []), "missing core-62 authority check", errors)

    suite = load_json(EVALS) if EVALS.is_file() else {}
    require(suite.get("suite") == SKILL_ID, "eval suite id mismatch", errors)
    require(len(suite.get("cases", [])) >= 5, "eval suite needs at least five cases", errors)

    package_script = (ROOT / "scripts" / "package-codex-plugin.sh").read_text(encoding="utf-8")
    require(".agent-prompts" in package_script, "package must include custom prompts", errors)
    require("scripts/agent" in package_script, "package must include agent scripts", errors)

    release_source = (ROOT / "scripts" / "verify_governed_external_release.py").read_text(encoding="utf-8")
    require('"value": core_skill_count' in release_source, "release metric must derive the core count", errors)
    require('"core_skills": core_skill_count' in release_source, "release summary must derive the core count", errors)

    runner = (ROOT / "tests" / "observatory" / "run-tests.sh").read_text(encoding="utf-8")
    require("test_mellonelay_fast_desktop_execution.py" in runner, "observatory runner must execute fast workflow test", errors)

    for script in SCRIPTS:
        if script.is_file():
            require(script_is_executable(script), f"script is not executable: {script.relative_to(ROOT)}", errors)
            script_body = script.read_text(encoding="utf-8")
            if script.name in {"run-quick-gate.sh", "run-full-gate.sh"}:
                require("sync_skill_catalog.py --check" in script_body, f"{script.name} must check catalog drift", errors)
                require("sync_openai_skill_metadata.py --check" in script_body, f"{script.name} must check OpenAI metadata drift", errors)
                require("validate_openai_plugin_contract.py" in script_body, f"{script.name} must validate OpenAI authoring contract", errors)

    if errors:
        raise SystemExit("\n".join(errors))
    print("MELLONELAY_FAST_DESKTOP_EXECUTION_PASS")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
