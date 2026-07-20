#!/usr/bin/env python3
from __future__ import annotations

import hashlib
import json
import re
import sys
from collections import Counter
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SKILLS_ROOT = ROOT / "skills"
SCHEMA_FILES = sorted(
    str(path.relative_to(ROOT)) for path in (ROOT / "schemas").glob("*.schema.json")
)
if str(ROOT / "scripts") not in sys.path:
    sys.path.insert(0, str(ROOT / "scripts"))

from skill_router import load_inputs as load_routing_inputs  # noqa: E402
from skill_router import validate_graph as validate_skill_graph  # noqa: E402


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def skill_name(path: Path) -> str | None:
    match = re.search(r"(?m)^name:\s*([^\n]+)$", path.read_text(errors="ignore"))
    if not match:
        return None
    return match.group(1).strip().strip('"').strip("'")


def main() -> int:
    errors: list[str] = []

    skill_files = sorted(SKILLS_ROOT.glob("*/SKILL.md"))
    if not skill_files:
        errors.append("no skills discovered")

    catalog_path = ROOT / "catalog" / "skills.json"
    ownership_path = ROOT / "catalog" / "ownership.json"
    routing_graph_path = ROOT / "catalog" / "skill-graph.json"

    for required in [catalog_path, ownership_path, routing_graph_path, *[ROOT / f for f in SCHEMA_FILES]]:
        if not required.exists():
            errors.append(f"missing {required.relative_to(ROOT)}")

    catalog = []
    if catalog_path.exists():
        try:
            catalog = json.loads(catalog_path.read_text())
        except Exception as exc:
            errors.append(f"invalid json catalog/skills.json: {exc}")

    ownership = {}
    if ownership_path.exists():
        try:
            ownership = json.loads(ownership_path.read_text())
        except Exception as exc:
            errors.append(f"invalid json catalog/ownership.json: {exc}")

    catalog_entries = [entry for entry in catalog if isinstance(entry, dict)]
    for field in ("id", "native_name", "path"):
        counts = Counter(entry.get(field) for entry in catalog_entries)
        duplicates = sorted(value for value, count in counts.items() if value and count > 1)
        if duplicates:
            errors.append(f"duplicate catalog {field} values: {duplicates}")
    catalog_by_path = {entry.get("path"): entry for entry in catalog_entries}
    discovered_paths = {f"skills/{path.parent.name}/SKILL.md" for path in skill_files}
    cataloged_paths = set(catalog_by_path)

    if discovered_paths != cataloged_paths:
        missing = sorted(discovered_paths - cataloged_paths)
        extra = sorted(cataloged_paths - discovered_paths)
        if missing:
            errors.append(f"uncataloged skills: {missing}")
        if extra:
            errors.append(f"stale catalog entries: {extra}")

    for skill_file in skill_files:
        name = skill_name(skill_file)
        if name != skill_file.parent.name:
            errors.append(f"name/path mismatch {name} != {skill_file.parent.name}: {skill_file}")
        metadata_file = skill_file.parent / "agents" / "openai.yaml"
        if not metadata_file.exists():
            errors.append(f"missing {metadata_file.relative_to(ROOT)}")
        entry = catalog_by_path.get(f"skills/{skill_file.parent.name}/SKILL.md")
        if entry:
            if entry.get("native_name") != skill_file.parent.name:
                errors.append(f"native_name mismatch for {skill_file.parent.name}")
            actual_hash = sha256(skill_file)
            if entry.get("sha256") != actual_hash:
                errors.append(
                    f"sha256 mismatch for {skill_file.parent.name}: "
                    f"catalog={entry.get('sha256')} actual={actual_hash}"
                )

    if not isinstance(ownership.get("skill-ownership"), dict):
        errors.append("ownership.json missing skill-ownership map")

    try:
        routing_catalog, routing_graph = load_routing_inputs()
        for routing_error in validate_skill_graph(routing_catalog, routing_graph):
            errors.append(f"skill routing graph: {routing_error}")
    except Exception as exc:
        errors.append(f"skill routing graph validation failed: {exc}")

    manifest_paths = [
        "package.json",
        ".claude-plugin/plugin.json",
        ".cursor-plugin/plugin.json",
        ".codex-plugin/plugin.json",
        ".kimi-plugin/plugin.json",
        ".claude-plugin/marketplace.json",
        "gemini-extension.json",
    ]
    manifests: dict[str, object] = {}
    for rel in manifest_paths:
        path = ROOT / rel
        if not path.exists():
            errors.append(f"missing compatibility manifest: {rel}")
            continue
        try:
            manifests[rel] = json.loads(path.read_text())
        except Exception as exc:
            errors.append(f"invalid json {rel}: {exc}")
    declared_versions: list[tuple[str, str]] = []
    version_config = ROOT / ".version-bump.json"
    if version_config.exists():
        try:
            cfg = json.loads(version_config.read_text())
            configured_items = cfg.get("files", [])
            configured_paths = {item.get("path") for item in configured_items if isinstance(item, dict)}
            missing_version_paths = sorted(set(manifest_paths) - configured_paths)
            if missing_version_paths:
                errors.append(f"compatibility manifests missing from version config: {missing_version_paths}")
            for item in configured_items:
                rel, field = item["path"], item["field"]
                data = manifests.get(rel)
                if data is None:
                    data = json.loads((ROOT / rel).read_text())
                value = data
                for part in field.split("."):
                    value = value[int(part)] if isinstance(value, list) else value[part]
                declared_versions.append((rel, str(value)))
        except Exception as exc:
            errors.append(f"invalid version declaration: {exc}")
    if declared_versions and len({v for _, v in declared_versions}) != 1:
        errors.append(f"manifest version drift: {declared_versions}")
    package = manifests.get("package.json")
    for rel in (".claude-plugin/plugin.json", ".cursor-plugin/plugin.json", ".codex-plugin/plugin.json"):
        data = manifests.get(rel)
        if isinstance(package, dict) and isinstance(data, dict) and data.get("name") != package.get("name"):
            errors.append(f"plugin name mismatch: {rel}")
    marketplace = manifests.get(".claude-plugin/marketplace.json")
    if isinstance(marketplace, dict):
        plugins = marketplace.get("plugins")
        if not isinstance(plugins, list) or len([x for x in plugins if isinstance(x, dict) and x.get("name") == "mellonelay-superpowers-full-harness"]) != 1:
            errors.append("marketplace must contain exactly one full harness plugin")

    for f in SCHEMA_FILES:
        path = ROOT / f
        try:
            json.loads(path.read_text())
        except Exception as exc:
            errors.append(f"invalid json {f}: {exc}")

    runtime_files = [
        "runtime/app_builder.py",
        "runtime/red_team.py",
        "runtime/browser_verification.py",
        "runtime/autonomous_loop.py",
        "runtime/release_hardening.py",
        "runtime/integrations/second_brain.py",
        "runtime/observatory/state_machine.py",
        "runtime/observatory/approval_gate.py",
        "runtime/observatory/evidence.py",
        "runtime/observatory/graph_router.py",
        "runtime/observatory/recovery.py",
        "runtime/observatory/adjudication.py",
        "runtime/observatory/cli.py",
        "runtime/observatory/schema_registry.py",
        "runtime/observatory/README.md",
        "docs/architecture/HYBRID_DURABLE_OBSERVATORY.md",
        "docs/architecture/HYBRID_DURABLE_OBSERVATORY_OPERATIONS.md",
        "docs/architecture/DETERMINISTIC_SKILL_ROUTING.md",
        "scripts/observatory_runtime.py",
        "scripts/skill_router.py",
        "tests/observatory/test_durable_runtime.py",
        "tests/routing/test_skill_router.py",
        "tests/routing/run-tests.sh",
    ]
    for rel in runtime_files:
        path = ROOT / rel
        if not path.exists():
            errors.append(f"missing durable runtime/routing file: {rel}")
            continue
        if path.suffix == ".py":
            try:
                compile(path.read_text(), str(path), "exec")
            except SyntaxError as exc:
                errors.append(f"invalid Python {rel}: {exc}")

    package_script = (ROOT / "scripts/package-codex-plugin.sh").read_text(errors="ignore")
    for required_payload in ("runtime", "schemas", "catalog", "scripts/agent", "scripts/observatory_runtime.py", "scripts/skill_router.py"):
        if required_payload not in package_script:
            errors.append(f"Codex package script omits required payload: {required_payload}")

    print(json.dumps({"skills": len(skill_files), "schemas": len(SCHEMA_FILES), "errors": errors}, indent=2))
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
