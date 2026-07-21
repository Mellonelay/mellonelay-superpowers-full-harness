#!/usr/bin/env python3
"""Validate the production Codex plugin contract without mutating the tree."""

from __future__ import annotations

import argparse
import json
import re
import zipfile
from collections import Counter
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[1]
EVENTS = {
    "SessionStart",
    "UserPromptSubmit",
    "PreToolUse",
    "PermissionRequest",
    "PostToolUse",
    "PreCompact",
    "PostCompact",
    "SubagentStart",
    "SubagentStop",
    "Stop",
}
FRONTMATTER = re.compile(r"\A---\s*\n(?P<body>.*?)\n---\s*\n", re.DOTALL)
FIELD = re.compile(r"(?m)^(?P<key>[A-Za-z0-9_-]+):\s*(?P<value>.+?)\s*$")


def load(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def skill_fields(path: Path) -> dict[str, str]:
    match = FRONTMATTER.search(path.read_text(encoding="utf-8"))
    if not match:
        return {}
    return {
        item.group("key"): item.group("value").strip().strip('"').strip("'")
        for item in FIELD.finditer(match.group("body"))
    }


def validate(archive: Path | None) -> dict[str, Any]:
    errors: list[str] = []
    manifest = load(ROOT / ".codex-plugin" / "plugin.json")
    if manifest.get("skills") != "./skills/":
        errors.append("manifest skills path must be ./skills/")
    if manifest.get("mcpServers") != "./.mcp.json":
        errors.append("manifest mcpServers path must be ./.mcp.json")
    if "hooks" in manifest:
        errors.append("manifest must omit hooks for default hooks/hooks.json discovery")

    skill_dirs = sorted(path for path in (ROOT / "skills").iterdir() if path.is_dir())
    skill_names: list[str] = []
    for directory in skill_dirs:
        skill_file = directory / "SKILL.md"
        metadata = directory / "agents" / "openai.yaml"
        if not skill_file.is_file():
            errors.append(f"missing skill file: {skill_file.relative_to(ROOT)}")
            continue
        fields = skill_fields(skill_file)
        name = fields.get("name", "")
        if name != directory.name:
            errors.append(f"skill name/path mismatch: {directory.name} != {name}")
        if not fields.get("description"):
            errors.append(f"skill description missing: {directory.name}")
        if fields.get("disable-model-invocation") not in {None, "false"}:
            errors.append(f"unsupported disable-model-invocation: {directory.name}")
        if not metadata.is_file():
            errors.append(f"skill metadata missing: {directory.name}")
        skill_names.append(name)
    duplicates = sorted(name for name, count in Counter(skill_names).items() if count > 1)
    if duplicates:
        errors.append(f"duplicate skill names: {duplicates}")
    if len(skill_dirs) != 62:
        errors.append(f"expected 62 skills, found {len(skill_dirs)}")

    catalog = load(ROOT / "catalog" / "skills.json")
    graph = load(ROOT / "catalog" / "skill-graph.json")
    catalog_ids = {item["id"] for item in catalog}
    graph_ids = set(graph["nodes"])
    if catalog_ids != set(skill_names) or graph_ids != set(skill_names):
        errors.append("filesystem, catalog, and deterministic graph skill IDs differ")

    external = load(ROOT / "catalog" / "external-skills.json")
    records = external.get("records", [])
    if external.get("record_count") != len(records) or len(records) != 257:
        errors.append("external registry must preserve its verified 257 records")
    if len({item.get("id") for item in records}) != len(records):
        errors.append("external registry contains duplicate IDs")
    if any(not str(item["body_loading"]["path"]).startswith("bundled/skills/") for item in records):
        errors.append("external registry body path escapes the governed external source root")
    if any((ROOT / item["body_loading"]["path"]).exists() for item in records):
        errors.append("external Vibe skill bodies must not be bundled")

    mcp = load(ROOT / ".mcp.json")
    servers = mcp.get("mcpServers") if isinstance(mcp, dict) else None
    if not isinstance(servers, dict) or set(servers) != {"mellonelay-second-brain"}:
        errors.append("MCP config must declare only mellonelay-second-brain")
    else:
        server = servers["mellonelay-second-brain"]
        if server.get("type") != "http" or not str(server.get("url", "")).startswith("https://"):
            errors.append("Second Brain must use an HTTPS HTTP transport")
        if server.get("bearer_token_env_var") != "MELLONELAY_SECOND_BRAIN_TOKEN":
            errors.append("Second Brain token must remain an environment reference")
    second_brain_policy = load(ROOT / "integrations" / "second-brain" / "read-only-policy.json")
    expected_policy = {
        "read_only": True,
        "execution_authority": "none",
        "completion_authority": "none",
        "self_routing": False,
        "untrusted_outputs": True,
    }
    for key, expected in expected_policy.items():
        if second_brain_policy.get(key) != expected:
            errors.append(f"Second Brain authority policy mismatch: {key}")

    hook_config = load(ROOT / "hooks" / "hooks.json")
    if set(hook_config.get("hooks", {})) != EVENTS:
        errors.append("hook configuration must contain all ten lifecycle events")
    for event, groups in hook_config.get("hooks", {}).items():
        for group in groups:
            for handler in group.get("hooks", []):
                if handler.get("type") != "command" or "async" in handler:
                    errors.append(f"unsupported hook handler: {event}")
                if "${PLUGIN_ROOT}/hooks/codex_hook.py" not in handler.get("command", ""):
                    errors.append(f"hook does not use canonical PLUGIN_ROOT: {event}")

    graph_skill = (ROOT / "skills" / "graphify-graphify-first" / "SKILL.md").read_text()
    graph_router = (ROOT / "runtime" / "observatory" / "graph_router.py").read_text()
    if "cannot by itself prove" not in graph_skill or "subprocess" in graph_router:
        errors.append("Graphify must remain advisory and non-executing")

    enforcement = (ROOT / "runtime" / "observatory" / "enforcement.py").read_text()
    for forbidden in ("_atomic_write_text", "source.unlink()", "source.rename("):
        if forbidden in enforcement:
            errors.append(f"local Phase 9 execution surface remains: {forbidden}")
    for required in ("class ExecutionFabricClient", "client.submit", 'execution_authority="execution-fabric"'):
        if required not in enforcement:
            errors.append(f"Execution Fabric delegation evidence missing: {required}")

    eval_manifest = load(ROOT / "evals" / "manifest.json")
    case_count = 0
    for suite in eval_manifest.get("suites", []):
        if not (ROOT / suite["path"]).is_dir():
            errors.append(f"missing eval suite: {suite['path']}")
        for relative in suite.get("case_files", []):
            case_count += 1
            if not (ROOT / relative).is_file():
                errors.append(f"missing eval case file: {relative}")
    if len(eval_manifest.get("suites", [])) != 17 or case_count != 18:
        errors.append("evaluation manifest must resolve 17 suites and 18 case files")

    json_files = list(ROOT.joinpath("catalog").rglob("*.json"))
    json_files += list(ROOT.joinpath("evals").rglob("*.json"))
    json_files += list(ROOT.joinpath("integrations").rglob("*.json"))
    json_files += list(ROOT.joinpath("runtime").rglob("*.json"))
    json_files += list(ROOT.joinpath("schemas").rglob("*.json"))
    for path in json_files:
        try:
            load(path)
        except Exception as exc:
            errors.append(f"invalid JSON {path.relative_to(ROOT)}: {exc}")

    package: dict[str, Any] | None = None
    if archive is not None:
        with zipfile.ZipFile(archive) as handle:
            names = {name.rstrip("/") for name in handle.namelist() if name.rstrip("/")}
        required = {
            ".codex-plugin/plugin.json",
            ".mcp.json",
            "hooks/hooks.json",
            "hooks/codex_hook.py",
            "evals/manifest.json",
            "catalog/external-skills.json",
        }
        missing = sorted(required - names)
        forbidden = sorted(
            name
            for name in names
            if name.startswith(("graphify-out/", "vendor/", "tests/"))
            or name.startswith("external-skills/vibe/bundled/")
            or name.endswith((".pyc", ".pyo"))
            or "/__pycache__/" in f"/{name}/"
        )
        if missing:
            errors.append(f"package missing required paths: {missing}")
        if forbidden:
            errors.append(f"package contains forbidden paths: {forbidden}")
        package = {"archive": str(archive), "entries": len(names), "missing": missing, "forbidden": forbidden}

    return {
        "valid": not errors,
        "plugin": {"name": manifest.get("name"), "version": manifest.get("version")},
        "skills": {"core": len(skill_dirs), "duplicates": duplicates},
        "external_registry": {
            "records": len(records),
            "eligible": sum(item.get("status") == "eligible" for item in records),
            "executable_bodies_bundled": False,
        },
        "mcp": {"servers": sorted(servers) if isinstance(servers, dict) else []},
        "hooks": {"events": sorted(hook_config.get("hooks", {}))},
        "evaluations": {"suites": len(eval_manifest.get("suites", [])), "case_files": case_count},
        "json_files": len(json_files),
        "package": package,
        "errors": errors,
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--archive", type=Path)
    args = parser.parse_args()
    result = validate(args.archive)
    print(json.dumps(result, indent=2, sort_keys=True))
    return 0 if result["valid"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
