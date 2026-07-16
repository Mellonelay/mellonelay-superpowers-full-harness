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
ADAPTER = ROOT / "runtime" / "integrations" / "nanobot_execution.py"
POLICY = ROOT / "integrations" / "nanobot" / "execution-authority-policy.json"
REQUIRED_LABELS = {
    "NanobotExecutionBoundary",
    "ApprovalGate",
    "ExecutionFabricClient",
}
FORBIDDEN_IMPORTS = {"subprocess", "asyncio", "os", "pty", "shlex"}
FORBIDDEN_CALL_NAMES = {
    "Popen",
    "run",
    "system",
    "spawn",
    "fork",
    "execv",
    "execve",
    "create_subprocess_exec",
    "create_subprocess_shell",
}


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def node_id(node: dict[str, Any]) -> str:
    return str(node.get("id", ""))


def node_label(node: dict[str, Any]) -> str:
    return str(node.get("label") or node.get("name") or "")


def shortest_path(
    adjacency: dict[str, set[str]], start: str, end: str
) -> list[str]:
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


def static_authority_scan(path: Path) -> dict[str, Any]:
    source = path.read_text(encoding="utf-8")
    tree = ast.parse(source)
    imports: set[str] = set()
    calls: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            imports.update(alias.name.split(".")[0] for alias in node.names)
        elif isinstance(node, ast.ImportFrom):
            if node.module:
                imports.add(node.module.split(".")[0])
        elif isinstance(node, ast.Call):
            function = node.func
            if isinstance(function, ast.Name):
                calls.add(function.id)
            elif isinstance(function, ast.Attribute):
                calls.add(function.attr)
    forbidden_imports = sorted(imports.intersection(FORBIDDEN_IMPORTS))
    forbidden_calls = sorted(calls.intersection(FORBIDDEN_CALL_NAMES))
    required_symbols = {
        "NanobotExecutionBoundary": False,
        "ApprovalGate": False,
        "ExecutionFabricClient": False,
    }
    for node in ast.walk(tree):
        if isinstance(node, (ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)):
            if node.name in required_symbols:
                required_symbols[node.name] = True
        elif isinstance(node, ast.Name) and node.id in required_symbols:
            required_symbols[node.id] = True
    return {
        "adapter": str(path.relative_to(ROOT)),
        "sha256": sha256(path),
        "forbidden_imports": forbidden_imports,
        "forbidden_calls": forbidden_calls,
        "required_symbols": required_symbols,
        "passed": (
            not forbidden_imports
            and not forbidden_calls
            and all(required_symbols.values())
        ),
    }


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Verify the nanobot-to-Execution-Fabric authority path"
    )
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

    def path_between(left: str, right: str) -> list[str]:
        candidates = [
            shortest_path(adjacency, start, end)
            for start in by_label.get(left, [])
            for end in by_label.get(right, [])
        ]
        candidates = [candidate for candidate in candidates if candidate]
        return min(candidates, key=len) if candidates else []

    boundary_to_approval = path_between("NanobotExecutionBoundary", "ApprovalGate")
    boundary_to_fabric = path_between(
        "NanobotExecutionBoundary", "ExecutionFabricClient"
    )
    policy = json.loads(POLICY.read_text(encoding="utf-8"))
    policy_checks = {
        "execution_authority": policy.get("execution_authority"),
        "direct_execution_allowed": policy.get("direct_execution_allowed"),
        "approved_pattern_count": len(policy.get("approved_pattern_components", [])),
        "denied_entry_point_count": len(policy.get("denied_entry_points", [])),
        "denied_components_unique": len(
            {
                item.get("source_component")
                for item in policy.get("denied_entry_points", [])
            }
        )
        == len(policy.get("denied_entry_points", [])),
    }
    static_scan = static_authority_scan(ADAPTER)
    paths = {
        "nanobot_boundary_to_approval_gate": {
            "node_ids": boundary_to_approval,
            "labels": [labels_by_id.get(identifier, identifier) for identifier in boundary_to_approval],
        },
        "nanobot_boundary_to_execution_fabric": {
            "node_ids": boundary_to_fabric,
            "labels": [labels_by_id.get(identifier, identifier) for identifier in boundary_to_fabric],
        },
    }
    passed = (
        not missing
        and bool(boundary_to_approval)
        and bool(boundary_to_fabric)
        and static_scan["passed"]
        and policy_checks["execution_authority"] == "execution-fabric"
        and policy_checks["direct_execution_allowed"] is False
        and policy_checks["approved_pattern_count"] == 5
        and policy_checks["denied_entry_point_count"] == 6
        and policy_checks["denied_components_unique"] is True
    )
    result = {
        "check_id": "nanobot-single-execution-authority-graph",
        "graph": str(args.graph),
        "graph_sha256": sha256(args.graph),
        "nodes": len(nodes),
        "edges": len(links),
        "required_labels": sorted(REQUIRED_LABELS),
        "missing_labels": missing,
        "paths": paths,
        "static_scan": static_scan,
        "policy_checks": policy_checks,
        "execution_authority_count": 1 if passed else 0,
        "execution_authority": "execution-fabric" if passed else None,
        "forbidden_local_execution_edges": 0 if static_scan["passed"] else 1,
        "passed": passed,
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(
        json.dumps(result, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    print(json.dumps(result, indent=2, sort_keys=True))
    print("NANOBOT_AUTHORITY_GRAPH_PASS" if passed else "NANOBOT_AUTHORITY_GRAPH_FAIL")
    return 0 if passed else 1


if __name__ == "__main__":
    raise SystemExit(main())
