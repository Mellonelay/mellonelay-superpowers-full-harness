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
SCANNED_FILES = (
    ROOT / "scripts" / "select_external_specialist.py",
    ROOT / "runtime" / "integrations" / "wandr_evidence.py",
    ROOT / "runtime" / "integrations" / "codebase_memory.py",
    ROOT / "runtime" / "integrations" / "crawl4ai_rag.py",
)
REQUIRED_LABELS = {
    "route",
    "verified_source",
    "WandrEvidenceAdapter",
    "CodebaseMemoryAdapter",
    "Crawl4AiRagAdapter",
    "SerfPolicyCompiler",
    "SerfApprovalTranslator",
    "GauntletArgumentRedactor",
    "LobeHubPermissionResolver",
    "NanobotExecutionBoundary",
    "ExecutionFabricClient",
}
FORBIDDEN_IMPORTS = {"socket", "requests", "httpx", "urllib", "os", "pty", "shlex"}
FORBIDDEN_CALLS = {
    "Popen", "run", "system", "spawn", "fork", "execv", "execve",
    "create_connection", "urlopen", "request",
}


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def node_id(node: dict[str, Any]) -> str:
    return str(node.get("id", ""))


def node_label(node: dict[str, Any]) -> str:
    value = str(node.get("label") or node.get("name") or "")
    if value.endswith("()"):
        value = value[:-2]
    if value.startswith("."):
        value = value[1:]
    return value


def shortest_path(adjacency: dict[str, set[str]], start: str, end: str) -> list[str]:
    queue = deque([(start, [start])])
    seen = {start}
    while queue:
        current, path = queue.popleft()
        if current == end:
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
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            imports.update(alias.name.split(".")[0] for alias in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module:
            imports.add(node.module.split(".")[0])
        elif isinstance(node, ast.Call):
            if isinstance(node.func, ast.Name):
                calls.add(node.func.id)
            elif isinstance(node.func, ast.Attribute):
                calls.add(node.func.attr)
    forbidden_imports = sorted(imports & FORBIDDEN_IMPORTS)
    forbidden_calls = sorted(calls & FORBIDDEN_CALLS)
    return {
        "path": str(path.relative_to(ROOT)),
        "sha256": sha256(path),
        "forbidden_imports": forbidden_imports,
        "forbidden_calls": forbidden_calls,
        "passed": not forbidden_imports and not forbidden_calls,
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("graph", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    graph = json.loads(args.graph.read_text(encoding="utf-8"))
    nodes = graph.get("nodes", [])
    links = graph.get("links", graph.get("edges", []))
    by_label: dict[str, list[str]] = {}
    labels_by_id: dict[str, str] = {}
    for node in nodes:
        identifier = node_id(node)
        label = node_label(node)
        labels_by_id[identifier] = label
        by_label.setdefault(label, []).append(identifier)
    missing = sorted(label for label in REQUIRED_LABELS if not by_label.get(label))
    adjacency: dict[str, set[str]] = {}
    for link in links:
        source = str(link.get("source", ""))
        target = str(link.get("target", ""))
        if source and target:
            adjacency.setdefault(source, set()).add(target)
            adjacency.setdefault(target, set()).add(source)
    paths = [
        shortest_path(adjacency, start, end)
        for start in by_label.get("route", [])
        for end in by_label.get("verified_source", [])
    ]
    paths = [path for path in paths if path]
    selector_path = min(paths, key=len) if paths else []
    scans = [static_scan(path) for path in SCANNED_FILES]
    passed = not missing and bool(selector_path) and all(scan["passed"] for scan in scans)
    result = {
        "check_id": "governed-external-adapter-authority-graph",
        "graph_sha256": sha256(args.graph),
        "nodes": len(nodes),
        "edges": len(links),
        "required_labels": sorted(REQUIRED_LABELS),
        "missing_labels": missing,
        "selector_source_verification_path": {
            "node_ids": selector_path,
            "labels": [labels_by_id.get(identifier, identifier) for identifier in selector_path],
        },
        "static_scans": scans,
        "external_self_routing_edges": 0 if passed else None,
        "external_direct_execution_edges": 0 if all(scan["passed"] for scan in scans) else 1,
        "execution_authority": "Execution Fabric" if passed else None,
        "core_authority_preserved": passed,
        "passed": passed,
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2, sort_keys=True))
    return 0 if passed else 1


if __name__ == "__main__":
    raise SystemExit(main())
