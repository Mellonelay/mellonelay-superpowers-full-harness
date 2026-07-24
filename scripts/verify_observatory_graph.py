#!/usr/bin/env python3
from __future__ import annotations

import argparse
import hashlib
import json
from collections import deque
from pathlib import Path

REQUIRED_LABELS = {
    "ApprovalGate",
    "EnforcingHostAdapter",
    "ObserveOnlyHostAdapter",
    "SchemaRegistry",
    "ReadCoverageVerifier",
    "DurableStateMachine",
    "RecoveryEngine",
    "Adjudicator",
    "ScopedGraphRouter",
}


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def node_id(node: dict) -> str:
    return str(node.get("id", ""))


def node_label(node: dict) -> str:
    return str(node.get("label") or node.get("name") or "")


def shortest_path(adjacency: dict[str, set[str]], start: str, end: str) -> list[str]:
    queue = deque([(start, [start])])
    seen = {start}
    while queue:
        current, path = queue.popleft()
        if current == end:
            return path
        for neighbor in adjacency.get(current, set()):
            if neighbor not in seen:
                seen.add(neighbor)
                queue.append((neighbor, [*path, neighbor]))
    return []


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Verify Observatory runtime nodes and control paths"
    )
    parser.add_argument("graph")
    args = parser.parse_args()
    path = Path(args.graph)
    graph = json.loads(path.read_text(encoding="utf-8"))
    nodes = graph.get("nodes", [])
    links = graph.get("links", graph.get("edges", []))
    by_label: dict[str, list[str]] = {}
    for node in nodes:
        by_label.setdefault(node_label(node), []).append(node_id(node))
    missing = sorted(label for label in REQUIRED_LABELS if not by_label.get(label))
    adjacency: dict[str, set[str]] = {}
    for link in links:
        source = str(link.get("source", ""))
        target = str(link.get("target", ""))
        if source and target:
            adjacency.setdefault(source, set()).add(target)
            adjacency.setdefault(target, set()).add(source)

    def path_between(left: str, right: str) -> list[str]:
        if not by_label.get(left) or not by_label.get(right):
            return []
        candidates = [
            shortest_path(adjacency, start, end)
            for start in by_label[left]
            for end in by_label[right]
        ]
        candidates = [item for item in candidates if item]
        return min(candidates, key=len) if candidates else []

    paths = {
        "schema_to_read_verifier": path_between(
            "SchemaRegistry", "ReadCoverageVerifier"
        ),
        "schema_to_approval": path_between("SchemaRegistry", "ApprovalGate"),
        "schema_to_observe_adapter": path_between(
            "SchemaRegistry", "ObserveOnlyHostAdapter"
        ),
        "schema_to_enforcement_adapter": path_between(
            "SchemaRegistry", "EnforcingHostAdapter"
        ),
        "enforcement_to_approval": path_between(
            "EnforcingHostAdapter", "ApprovalGate"
        ),
        "state_to_recovery": path_between("DurableStateMachine", "RecoveryEngine"),
    }
    result = {
        "graph": str(path),
        "sha256": digest(path),
        "nodes": len(nodes),
        "edges": len(links),
        "required_labels": sorted(REQUIRED_LABELS),
        "missing_labels": missing,
        "paths": paths,
        "passed": not missing and all(paths.values()),
    }
    print(json.dumps(result, indent=2, sort_keys=True))
    return 0 if result["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
