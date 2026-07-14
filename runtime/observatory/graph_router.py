from __future__ import annotations

from collections import deque
from dataclasses import asdict, dataclass
from pathlib import Path
import shlex
from typing import Any

from .common import ContractError, digest_file, load_json, utc_now
from .models import ProofClass


STRUCTURAL_OPERATIONS = {"architecture_recovery", "dependency_path", "impact_analysis", "source_query"}


@dataclass(frozen=True)
class GraphRoutingRequest:
    request_id: str
    mission_id: str
    operation: str
    query: str
    target_symbols: tuple[str, ...]
    target_paths: tuple[str, ...]
    max_nodes: int = 50
    max_depth: int = 2
    allow_broad_update: bool = False
    request_broad_update: bool = False

    @classmethod
    def from_dict(cls, value: dict[str, Any]) -> "GraphRoutingRequest":
        try:
            request = cls(
                request_id=value["request_id"],
                mission_id=value["mission_id"],
                operation=value["operation"],
                query=value.get("query", ""),
                target_symbols=tuple(value.get("target_symbols", [])),
                target_paths=tuple(value.get("target_paths", [])),
                max_nodes=int(value.get("max_nodes", 50)),
                max_depth=int(value.get("max_depth", 2)),
                allow_broad_update=bool(value.get("allow_broad_update", False)),
                request_broad_update=bool(value.get("request_broad_update", False)),
            )
        except (KeyError, TypeError, ValueError) as exc:
            raise ContractError(f"invalid graph routing request: {exc}") from exc
        if not request.request_id or not request.mission_id or not request.operation:
            raise ContractError("graph request identifiers and operation are required")
        if request.max_nodes < 1 or request.max_nodes > 5000:
            raise ContractError("max_nodes must be between 1 and 5000")
        if request.max_depth < 0 or request.max_depth > 10:
            raise ContractError("max_depth must be between 0 and 10")
        return request


@dataclass(frozen=True)
class RoutingDecision:
    request_id: str
    mission_id: str
    graph_path: str
    graph_digest: str
    decision: str
    proof_class: str
    selected_node_ids: tuple[str, ...]
    traversed_edges: tuple[dict[str, Any], ...]
    suggested_commands: tuple[str, ...]
    required_followups: tuple[str, ...]
    limitations: tuple[str, ...]
    generated_at: str

    def to_dict(self) -> dict[str, Any]:
        value = asdict(self)
        value["selected_node_ids"] = list(self.selected_node_ids)
        value["traversed_edges"] = list(self.traversed_edges)
        value["suggested_commands"] = list(self.suggested_commands)
        value["required_followups"] = list(self.required_followups)
        value["limitations"] = list(self.limitations)
        return value


class GraphSnapshot:
    def __init__(self, path: Path | str):
        self.path = Path(path)
        value = load_json(self.path)
        if not isinstance(value, dict):
            raise ContractError("graph snapshot must be an object")
        nodes = value.get("nodes", [])
        edges = value.get("links", value.get("edges", []))
        if not isinstance(nodes, list) or not isinstance(edges, list):
            raise ContractError("graph snapshot nodes and edges must be arrays")
        self.nodes = [node for node in nodes if isinstance(node, dict) and node.get("id")]
        self.edges = [edge for edge in edges if isinstance(edge, dict) and edge.get("source") and edge.get("target")]
        self.digest = digest_file(self.path)
        self.by_id = {str(node["id"]): node for node in self.nodes}
        self.adjacency: dict[str, list[dict[str, Any]]] = {}
        for edge in self.edges:
            source, target = str(edge["source"]), str(edge["target"])
            self.adjacency.setdefault(source, []).append(edge)
            self.adjacency.setdefault(target, []).append(edge)

    def match(self, symbols: tuple[str, ...], paths: tuple[str, ...]) -> list[str]:
        symbol_set = {item.casefold() for item in symbols}
        path_set = {item.casefold() for item in paths}
        exact: list[str] = []
        partial: list[str] = []
        for node in self.nodes:
            node_id = str(node["id"])
            label = str(node.get("label", ""))
            source_file = str(node.get("source_file", ""))
            values = {node_id.casefold(), label.casefold()}
            if symbol_set & values or source_file.casefold() in path_set:
                exact.append(node_id)
                continue
            if any(symbol in label.casefold() or symbol in node_id.casefold() for symbol in symbol_set):
                partial.append(node_id)
            elif any(path in source_file.casefold() for path in path_set):
                partial.append(node_id)
        return list(dict.fromkeys(exact + partial))

    def bounded_neighborhood(
        self,
        seeds: list[str],
        max_nodes: int,
        max_depth: int,
    ) -> tuple[list[str], list[dict[str, Any]]]:
        selected: list[str] = []
        traversed: list[dict[str, Any]] = []
        seen_nodes: set[str] = set()
        seen_edges: set[tuple[str, str, str]] = set()
        queue = deque((seed, 0) for seed in seeds if seed in self.by_id)
        while queue and len(selected) < max_nodes:
            node_id, depth = queue.popleft()
            if node_id in seen_nodes:
                continue
            seen_nodes.add(node_id)
            selected.append(node_id)
            if depth >= max_depth:
                continue
            for edge in self.adjacency.get(node_id, []):
                source, target = str(edge["source"]), str(edge["target"])
                relation = str(edge.get("relation", "related"))
                key = (source, target, relation)
                if key not in seen_edges:
                    seen_edges.add(key)
                    traversed.append({
                        "source": source,
                        "target": target,
                        "relation": relation,
                        "confidence": edge.get("confidence"),
                    })
                neighbor = target if source == node_id else source
                if neighbor not in seen_nodes and len(seen_nodes) + len(queue) < max_nodes:
                    queue.append((neighbor, depth + 1))
        return selected, traversed


class ScopedGraphRouter:
    """Generate bounded Graphify plans while preserving proof-class boundaries."""

    def route(
        self,
        snapshot: GraphSnapshot,
        request: GraphRoutingRequest | dict[str, Any],
    ) -> RoutingDecision:
        req = (
            request
            if isinstance(request, GraphRoutingRequest)
            else GraphRoutingRequest.from_dict(request)
        )
        limitations = ["graph evidence is structural and cannot prove runtime behavior or semantic reading"]
        followups: list[str] = []
        if req.request_broad_update and not req.allow_broad_update:
            return RoutingDecision(
                request_id=req.request_id,
                mission_id=req.mission_id,
                graph_path=str(snapshot.path),
                graph_digest=snapshot.digest,
                decision="blocked_broad_update",
                proof_class=ProofClass.STRUCTURALLY_PARSED.value,
                selected_node_ids=(),
                traversed_edges=(),
                suggested_commands=(),
                required_followups=("obtain explicit broad-update approval and budget",),
                limitations=tuple(limitations),
                generated_at=utc_now(),
            )
        seeds = snapshot.match(req.target_symbols, req.target_paths)
        selected, traversed = snapshot.bounded_neighborhood(seeds, req.max_nodes, req.max_depth)
        commands: list[str] = []
        graph_arg = f"--graph {snapshot.path}"
        for symbol in req.target_symbols[:3]:
            commands.append(f"graphify explain {shlex.quote(symbol)} {graph_arg}")
        if len(req.target_symbols) >= 2:
            commands.append(
                "graphify path "
                f"{shlex.quote(req.target_symbols[0])} "
                f"{shlex.quote(req.target_symbols[1])} {graph_arg}"
            )
        if req.query:
            commands.append(
                f"graphify query {shlex.quote(req.query)} "
                f"{graph_arg} --budget {req.max_nodes * 20}"
            )
        decision = "targeted_structural_query"
        if req.operation == "runtime_claim":
            decision = "structural_advisory_only"
            followups.append("run a scoped runtime verification command and capture runtime_verified evidence")
        elif req.operation == "whole_scope_claim":
            decision = "structural_advisory_only"
            followups.extend([
                "run scripts/verify_read_coverage.py on a complete coverage ledger",
                "collect semantically_read or visually_inspected evidence for every applicable source",
            ])
        elif req.operation not in STRUCTURAL_OPERATIONS:
            decision = "unsupported_operation"
            followups.append("route the request through a non-Graphify capability owner")
        if not seeds:
            limitations.append("no exact or partial target nodes matched the bounded request")
        if req.request_broad_update and req.allow_broad_update:
            commands.append("graphify update . --no-cluster")
            limitations.append("broad update was explicitly authorized but remains structural extraction only")
        return RoutingDecision(
            request_id=req.request_id,
            mission_id=req.mission_id,
            graph_path=str(snapshot.path),
            graph_digest=snapshot.digest,
            decision=decision,
            proof_class=ProofClass.STRUCTURALLY_PARSED.value,
            selected_node_ids=tuple(selected),
            traversed_edges=tuple(traversed),
            suggested_commands=tuple(commands),
            required_followups=tuple(followups),
            limitations=tuple(limitations),
            generated_at=utc_now(),
        )
