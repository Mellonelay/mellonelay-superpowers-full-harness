#!/usr/bin/env python3
from __future__ import annotations

import json
import sys
from collections import deque
from pathlib import Path


def node_id(node: dict) -> str:
    return str(node.get("id", ""))


def node_label(node: dict) -> str:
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
        for neighbor in adjacency.get(current, set()):
            if neighbor not in seen:
                seen.add(neighbor)
                queue.append((neighbor, [*path, neighbor]))
    return []


def main() -> int:
    target = Path(sys.argv[1] if len(sys.argv) > 1 else ".").resolve()
    graph_path = target / "graphify-out" / "graph.json"
    path_ids: list[str] = []
    detail = "graphify-out/graph.json is missing"

    if graph_path.is_file():
        graph = json.loads(graph_path.read_text(encoding="utf-8"))
        nodes = graph.get("nodes", [])
        links = graph.get("links", graph.get("edges", []))
        by_label: dict[str, list[str]] = {}
        for node in nodes:
            by_label.setdefault(node_label(node), []).append(node_id(node))
        adjacency: dict[str, set[str]] = {}
        for link in links:
            source = str(link.get("source", ""))
            target_id = str(link.get("target", ""))
            if source and target_id:
                adjacency.setdefault(source, set()).add(target_id)
                adjacency.setdefault(target_id, set()).add(source)

        candidates = [
            shortest_path(adjacency, start, end)
            for start in by_label.get("SchemaRegistry", [])
            for end in by_label.get("ReadCoverageVerifier", [])
        ]
        candidates = [candidate for candidate in candidates if candidate]
        path_ids = min(candidates, key=len) if candidates else []
        detail = (
            f"Graph analysis found {1 if path_ids else 0} "
            "schema-to-read-verifier paths."
        )

    passed = bool(path_ids)
    payload = {
        "checks": [
            {
                "id": "observatory-schema-verifier-connectivity",
                "category": "observatory",
                "severity": "warning",
                "status": "pass" if passed else "fail",
                "message": detail,
                "evidence": [
                    "graphify-out/graph.json",
                    "scripts/verify_observatory_graph.py",
                    "runtime/observatory/read_coverage.py",
                ],
                "remediation": []
                if passed
                else [
                    "Add an explicit SchemaRegistry to ReadCoverageVerifier runtime path."
                ],
            }
        ],
        "metrics": [
            {
                "id": "observatory-schema-verifier-paths",
                "category": "observatory",
                "value": 1 if passed else 0,
                "unit": "paths",
                "band": "good" if passed else "poor",
            },
            {
                "id": "observatory-schema-verifier-path-length",
                "category": "observatory",
                "value": len(path_ids),
                "unit": "nodes",
                "band": "good" if passed else "poor",
            },
        ],
        "artifacts": [
            {
                "id": "phase11-schema-connectivity-graph",
                "type": "evidence",
                "label": "Schema to read-verifier Graphify path",
                "description": "graphify-out/graph.json",
            }
        ],
    }
    print(json.dumps(payload, ensure_ascii=False, sort_keys=True))
    return 0 if passed else 1


if __name__ == "__main__":
    raise SystemExit(main())
