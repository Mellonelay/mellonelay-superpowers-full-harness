#!/usr/bin/env python3
from __future__ import annotations

import argparse
import ast
import hashlib
import json
from collections import deque
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
IMPORTER = ROOT / "scripts" / "import_vibe_registry.py"
VALIDATOR = ROOT / "scripts" / "validate_external_registry.py"
SELECTOR = ROOT / "scripts" / "select_external_specialist.py"
REQUIRED = {
    "scripts/import_vibe_registry.py": {"main", "archive_json", "parse_frontmatter"},
    "scripts/validate_external_registry.py": {"main", "validate_schema"},
    "scripts/select_external_specialist.py": {"main", "route", "verified_source"},
}
FORBIDDEN_IMPORTS = {"socket", "requests", "httpx", "urllib3", "pty"}
FORBIDDEN_CALLS = {
    "Popen",
    "run",
    "system",
    "popen",
    "fork",
    "exec",
    "eval",
    "execv",
    "execve",
    "create_subprocess_exec",
    "create_subprocess_shell",
}


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def node_label(node: dict[str, Any]) -> str:
    return str(node.get("label") or node.get("name") or "")


def node_location(node: dict[str, Any]) -> str:
    for key in ("source_location", "source_path", "path", "file", "filename"):
        value = node.get(key)
        if value:
            return str(value).replace("\\", "/")
    return json.dumps(node, sort_keys=True).replace("\\", "/")


def shortest_path(adjacency: dict[str, set[str]], starts: list[str], ends: set[str]) -> list[str]:
    queue = deque((start, [start]) for start in starts)
    seen = set(starts)
    while queue:
        current, path = queue.popleft()
        if current in ends:
            return path
        for neighbor in sorted(adjacency.get(current, set())):
            if neighbor not in seen:
                seen.add(neighbor)
                queue.append((neighbor, [*path, neighbor]))
    return []


def static_scan(path: Path) -> dict[str, Any]:
    tree = ast.parse(path.read_text(encoding="utf-8"))
    imports: set[str] = set()
    calls: set[str] = set()
    functions: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            imports.update(alias.name.split(".")[0] for alias in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module:
            imports.add(node.module.split(".")[0])
        elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            functions.add(node.name)
        elif isinstance(node, ast.Call):
            if isinstance(node.func, ast.Name):
                calls.add(node.func.id)
            elif isinstance(node.func, ast.Attribute):
                calls.add(node.func.attr)
    relative = path.relative_to(ROOT).as_posix()
    missing = sorted(REQUIRED[relative] - functions)
    forbidden_imports = sorted(imports & FORBIDDEN_IMPORTS)
    forbidden_calls = sorted(calls & FORBIDDEN_CALLS)
    return {
        "path": relative,
        "sha256": sha256(path),
        "missing_required_functions": missing,
        "forbidden_imports": forbidden_imports,
        "forbidden_calls": forbidden_calls,
        "passed": not missing and not forbidden_imports and not forbidden_calls,
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("graph", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    graph = json.loads(args.graph.read_text(encoding="utf-8"))
    nodes = graph.get("nodes", [])
    links = graph.get("links", graph.get("edges", []))
    by_id: dict[str, dict[str, Any]] = {}
    by_key: dict[tuple[str, str], list[str]] = {}
    for node in nodes:
        identifier = str(node.get("id", ""))
        if not identifier:
            continue
        by_id[identifier] = node
        label = node_label(node)
        location = node_location(node)
        for path, required_labels in REQUIRED.items():
            if path in location and label in required_labels:
                by_key.setdefault((path, label), []).append(identifier)

    adjacency: dict[str, set[str]] = {}
    for link in links:
        source = str(link.get("source", ""))
        target = str(link.get("target", ""))
        if source and target:
            adjacency.setdefault(source, set()).add(target)
            adjacency.setdefault(target, set()).add(source)

    required_keys = [
        (path, label) for path, labels in REQUIRED.items() for label in sorted(labels)
    ]
    missing = [f"{path}:{label}" for path, label in required_keys if not by_key.get((path, label))]

    path_specs = {
        "importer_main_to_archive_evidence": (
            ("scripts/import_vibe_registry.py", "main"),
            ("scripts/import_vibe_registry.py", "archive_json"),
        ),
        "importer_main_to_frontmatter_parser": (
            ("scripts/import_vibe_registry.py", "main"),
            ("scripts/import_vibe_registry.py", "parse_frontmatter"),
        ),
        "validator_main_to_schema_validation": (
            ("scripts/validate_external_registry.py", "main"),
            ("scripts/validate_external_registry.py", "validate_schema"),
        ),
        "selector_main_to_route": (
            ("scripts/select_external_specialist.py", "main"),
            ("scripts/select_external_specialist.py", "route"),
        ),
        "selector_route_to_verified_source": (
            ("scripts/select_external_specialist.py", "route"),
            ("scripts/select_external_specialist.py", "verified_source"),
        ),
    }
    paths: dict[str, Any] = {}
    for name, (left, right) in path_specs.items():
        found = shortest_path(
            adjacency,
            by_key.get(left, []),
            set(by_key.get(right, [])),
        )
        paths[name] = {
            "node_ids": found,
            "labels": [node_label(by_id[identifier]) for identifier in found],
            "passed": bool(found),
        }

    scans = [static_scan(path) for path in (IMPORTER, VALIDATOR, SELECTOR)]
    passed = not missing and all(item["passed"] for item in paths.values()) and all(
        item["passed"] for item in scans
    )
    result = {
        "schema_version": 1,
        "check_id": "vibe-governed-registry-graph",
        "graph": args.graph.as_posix(),
        "graph_sha256": sha256(args.graph),
        "nodes": len(nodes),
        "edges": len(links),
        "missing_symbols": missing,
        "paths": paths,
        "static_scans": scans,
        "execution_authority": "execution-fabric" if passed else None,
        "direct_external_execution_edges": 0 if passed else None,
        "passed": passed,
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(result, sort_keys=True))
    return 0 if passed else 1


if __name__ == "__main__":
    raise SystemExit(main())
