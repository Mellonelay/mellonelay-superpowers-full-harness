#!/usr/bin/env python3
from __future__ import annotations

import argparse
import hashlib
import heapq
import json
import re
import sys
from copy import deepcopy
from pathlib import Path
from typing import Any

from jsonschema import Draft202012Validator
from select_external_specialist import route as select_external_specialist

ROOT = Path(__file__).resolve().parents[1]
CATALOG_PATH = ROOT / "catalog" / "skills.json"
GRAPH_PATH = ROOT / "catalog" / "skill-graph.json"
PROFILES_ROOT = ROOT / "profiles"
COMMANDS = {"validate-graph", "suggest", "compile", "external", "validate-route"}


def normalize_cli_argv(argv: list[str]) -> tuple[list[str], bool]:
    """Accept one quoted free-form request as suggestion-only compatibility syntax."""
    if (
        len(argv) != 1
        or argv[0] in COMMANDS
        or argv[0].startswith("-")
        or not any(character.isspace() for character in argv[0])
    ):
        return argv, False
    return ["suggest", "--request", argv[0].strip()], True


class RoutingError(ValueError):
    pass


def canonical_json(value: Any) -> str:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def sha256_json(value: Any) -> str:
    return hashlib.sha256(canonical_json(value).encode("utf-8")).hexdigest()


def load_json(path: Path) -> Any:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception as exc:
        raise RoutingError(f"cannot load {path.relative_to(ROOT)}: {exc}") from exc


def load_inputs() -> tuple[list[dict[str, Any]], dict[str, Any]]:
    catalog = load_json(CATALOG_PATH)
    graph = load_json(GRAPH_PATH)
    if not isinstance(catalog, list):
        raise RoutingError("catalog/skills.json must be an array")
    if not isinstance(graph, dict):
        raise RoutingError("catalog/skill-graph.json must be an object")
    return catalog, graph


def materialize_nodes(graph: dict[str, Any]) -> dict[str, dict[str, Any]]:
    defaults = graph.get("defaults", {})
    raw_nodes = graph.get("nodes", {})
    if not isinstance(defaults, dict) or not isinstance(raw_nodes, dict):
        raise RoutingError("graph defaults and nodes must be objects")
    nodes: dict[str, dict[str, Any]] = {}
    for skill_id, raw in raw_nodes.items():
        if not isinstance(skill_id, str) or not isinstance(raw, dict):
            raise RoutingError("graph nodes must map string IDs to objects")
        node = deepcopy(defaults)
        node.update(deepcopy(raw))
        nodes[skill_id] = node
    return nodes


def catalog_ids(catalog: list[dict[str, Any]]) -> list[str]:
    ids: list[str] = []
    for index, entry in enumerate(catalog):
        if not isinstance(entry, dict) or not isinstance(entry.get("id"), str):
            raise RoutingError(f"catalog entry {index} has no string id")
        ids.append(entry["id"])
    return ids


def validate_graph(catalog: list[dict[str, Any]], graph: dict[str, Any]) -> list[str]:
    errors: list[str] = []
    try:
        ids = catalog_ids(catalog)
        nodes = materialize_nodes(graph)
    except RoutingError as exc:
        return [str(exc)]

    if len(ids) != len(set(ids)):
        errors.append("catalog contains duplicate skill IDs")

    catalog_set = set(ids)
    node_set = set(nodes)
    missing = sorted(catalog_set - node_set)
    extra = sorted(node_set - catalog_set)
    if missing:
        errors.append(f"graph missing catalog skills: {missing}")
    if extra:
        errors.append(f"graph contains unknown skills: {extra}")

    phase_order = graph.get("phase_order")
    valid_profiles = graph.get("valid_profiles")
    valid_invocations = graph.get("valid_invocations")
    entry_chain = graph.get("entry_chain")
    intent_skill = graph.get("intent_contract_skill")

    if not isinstance(phase_order, list) or not phase_order or len(phase_order) != len(set(phase_order)):
        errors.append("phase_order must be a non-empty unique array")
        phase_order = []
    if not isinstance(valid_profiles, list) or not valid_profiles:
        errors.append("valid_profiles must be a non-empty array")
        valid_profiles = []
    if not isinstance(valid_invocations, list) or not valid_invocations:
        errors.append("valid_invocations must be a non-empty array")
        valid_invocations = []
    if not isinstance(entry_chain, list) or len(entry_chain) < 3:
        errors.append("entry_chain must contain at least three skills")
        entry_chain = []
    if intent_skill not in catalog_set:
        errors.append("intent_contract_skill is not a catalog skill")

    references: dict[str, list[str]] = {}
    for skill_id, node in nodes.items():
        phase = node.get("phase")
        invocation = node.get("invocation")
        profiles = node.get("profiles")
        if phase not in phase_order:
            errors.append(f"{skill_id}: invalid phase {phase!r}")
        if invocation not in valid_invocations:
            errors.append(f"{skill_id}: invalid invocation {invocation!r}")
        if not isinstance(profiles, list) or not profiles:
            errors.append(f"{skill_id}: profiles must be a non-empty array")
        else:
            unknown_profiles = sorted(set(profiles) - set(valid_profiles))
            if unknown_profiles:
                errors.append(f"{skill_id}: unknown profiles {unknown_profiles}")
        if invocation == "manual_only" and "minimal" in (profiles or []):
            errors.append(f"{skill_id}: manual-only skill cannot be in minimal profile")
        for field in ("triggers", "requires", "completion_gates", "conflicts"):
            value = node.get(field)
            if not isinstance(value, list) or any(not isinstance(item, str) for item in value):
                errors.append(f"{skill_id}: {field} must be an array of strings")
        refs = list(node.get("requires", [])) + list(node.get("completion_gates", [])) + list(node.get("conflicts", []))
        references[skill_id] = refs
        unknown = sorted(set(refs) - catalog_set)
        if unknown:
            errors.append(f"{skill_id}: unknown graph references {unknown}")
        if skill_id in node.get("requires", []):
            errors.append(f"{skill_id}: cannot require itself")

    unknown_entry = sorted(set(entry_chain) - catalog_set)
    if unknown_entry:
        errors.append(f"entry_chain contains unknown skills: {unknown_entry}")

    # Only strict prerequisite edges participate in cycle detection. Completion
    # gates are stage-dependent and receive explicit source->gate edges at compile time.
    state: dict[str, int] = {}
    stack: list[str] = []

    def visit(skill_id: str) -> None:
        status = state.get(skill_id, 0)
        if status == 2:
            return
        if status == 1:
            try:
                start = stack.index(skill_id)
                cycle = stack[start:] + [skill_id]
            except ValueError:
                cycle = stack + [skill_id]
            errors.append("requires cycle: " + " -> ".join(cycle))
            return
        state[skill_id] = 1
        stack.append(skill_id)
        for requirement in nodes.get(skill_id, {}).get("requires", []):
            if requirement in nodes:
                visit(requirement)
        stack.pop()
        state[skill_id] = 2

    for skill_id in sorted(nodes):
        visit(skill_id)

    return sorted(set(errors))


def load_profile(profile: str) -> dict[str, Any]:
    path = PROFILES_ROOT / f"{profile}.json"
    if not path.exists():
        raise RoutingError(f"unknown profile: {profile}")
    value = load_json(path)
    if not isinstance(value, dict) or not isinstance(value.get("capabilities"), list):
        raise RoutingError(f"invalid profile file: {path.relative_to(ROOT)}")
    return value


def normalize_text(text: str) -> str:
    return " ".join(re.findall(r"[a-z0-9]+", text.lower()))


def suggest_candidates(request: str, catalog: list[dict[str, Any]], graph: dict[str, Any], profile: str) -> list[dict[str, Any]]:
    nodes = materialize_nodes(graph)
    request_normalized = normalize_text(request)
    request_tokens = set(request_normalized.split())
    suggestions: list[dict[str, Any]] = []
    for entry in catalog:
        skill_id = entry["id"]
        node = nodes[skill_id]
        if profile not in node["profiles"]:
            continue
        if node["invocation"] in {"automatic", "automatic_non_minimal"}:
            continue
        score = 0
        matched: list[str] = []
        for trigger in node["triggers"]:
            trigger_normalized = normalize_text(trigger)
            if trigger_normalized and trigger_normalized in request_normalized:
                score += 100 + len(trigger_normalized.split())
                matched.append(trigger)
                continue
            trigger_tokens = set(trigger_normalized.split())
            overlap = len(request_tokens & trigger_tokens)
            if overlap >= 2 or (overlap == 1 and len(trigger_tokens) == 1):
                score += overlap * 10
                matched.append(trigger)
        description_tokens = set(normalize_text(str(entry.get("description", ""))).split())
        score += min(12, len(request_tokens & description_tokens))
        if score >= 20:
            suggestions.append({"id": skill_id, "score": score, "matched_triggers": sorted(set(matched))})
    suggestions.sort(key=lambda item: (-item["score"], item["id"]))
    return suggestions


def compile_route(
    *,
    candidates: list[str],
    mode: str,
    profile: str,
    stage: str,
    approved_manual: set[str] | None = None,
    request: str | None = None,
) -> dict[str, Any]:
    catalog, graph = load_inputs()
    errors = validate_graph(catalog, graph)
    if errors:
        raise RoutingError("invalid skill graph: " + "; ".join(errors))
    nodes = materialize_nodes(graph)
    ids = set(catalog_ids(catalog))
    approved_manual = approved_manual or set()

    if mode not in {"minimal", "iteration", "full"}:
        raise RoutingError(f"invalid mode: {mode}")
    if stage not in {"discovery", "implementation", "completion"}:
        raise RoutingError(f"invalid stage: {stage}")
    load_profile(profile)

    unknown_candidates = sorted(set(candidates) - ids)
    if unknown_candidates:
        raise RoutingError(f"unknown candidate skills: {unknown_candidates}")
    unknown_approvals = sorted(approved_manual - ids)
    if unknown_approvals:
        raise RoutingError(f"manual approvals reference unknown skills: {unknown_approvals}")

    selected: set[str] = set(graph["entry_chain"])
    reasons: dict[str, list[str]] = {skill_id: ["mandatory entry chain"] for skill_id in graph["entry_chain"]}
    dependency_edges: set[tuple[str, str]] = set()
    gate_edges: set[tuple[str, str]] = set()

    for left, right in zip(graph["entry_chain"], graph["entry_chain"][1:]):
        dependency_edges.add((left, right))

    if mode in {"iteration", "full"}:
        intent_skill = graph["intent_contract_skill"]
        selected.add(intent_skill)
        reasons.setdefault(intent_skill, []).append(f"mandatory for {mode} mode")
        dependency_edges.add(("kernel-using-full-harness", intent_skill))
        dependency_edges.add((intent_skill, "kernel-capability-router"))

    for skill_id in candidates:
        selected.add(skill_id)
        reasons.setdefault(skill_id, []).append("provisional candidate")

    def authorize(skill_id: str) -> None:
        node = nodes[skill_id]
        if profile not in node["profiles"]:
            raise RoutingError(f"{skill_id} is not available in profile {profile}")
        if node["invocation"] == "manual_only" and skill_id not in approved_manual:
            raise RoutingError(f"manual-only skill lacks explicit approval: {skill_id}")

    def add_requires(skill_id: str) -> None:
        authorize(skill_id)
        for requirement in nodes[skill_id]["requires"]:
            dependency_edges.add((requirement, skill_id))
            if requirement not in selected:
                selected.add(requirement)
                reasons.setdefault(requirement, []).append(f"required by {skill_id}")
                add_requires(requirement)
            else:
                authorize(requirement)

    for skill_id in sorted(selected):
        add_requires(skill_id)

    if stage == "completion":
        queue = list(sorted(selected))
        processed: set[str] = set()
        while queue:
            source = queue.pop(0)
            if source in processed:
                continue
            processed.add(source)
            for gate in nodes[source]["completion_gates"]:
                gate_edges.add((source, gate))
                if gate not in selected:
                    selected.add(gate)
                    reasons.setdefault(gate, []).append(f"completion gate for {source}")
                    add_requires(gate)
                    queue.append(gate)

    for skill_id in selected:
        authorize(skill_id)

    conflicts: list[str] = []
    for skill_id in sorted(selected):
        for other in nodes[skill_id]["conflicts"]:
            if other in selected:
                conflicts.append(f"{skill_id} conflicts with {other}")
    if conflicts:
        raise RoutingError("; ".join(sorted(set(conflicts))))

    edges = dependency_edges | gate_edges
    indegree = {skill_id: 0 for skill_id in selected}
    outgoing: dict[str, set[str]] = {skill_id: set() for skill_id in selected}
    for source, target in edges:
        if source not in selected or target not in selected or source == target:
            continue
        if target not in outgoing[source]:
            outgoing[source].add(target)
            indegree[target] += 1

    phase_index = {name: index for index, name in enumerate(graph["phase_order"])}
    ready: list[tuple[int, str]] = []
    for skill_id, count in indegree.items():
        if count == 0:
            heapq.heappush(ready, (phase_index[nodes[skill_id]["phase"]], skill_id))

    ordered: list[str] = []
    while ready:
        _, skill_id = heapq.heappop(ready)
        ordered.append(skill_id)
        for target in sorted(outgoing[skill_id]):
            indegree[target] -= 1
            if indegree[target] == 0:
                heapq.heappush(ready, (phase_index[nodes[target]["phase"]], target))

    if len(ordered) != len(selected):
        unresolved = sorted(skill_id for skill_id, count in indegree.items() if count > 0)
        raise RoutingError(f"selected route contains a cycle: {unresolved}")

    excluded = sorted(ids - selected)
    catalog_digest = sha256_json(catalog)
    graph_digest = sha256_json(graph)
    route = {
        "version": 1,
        "mode": mode,
        "profile": profile,
        "stage": stage,
        "request": request,
        "candidates": list(dict.fromkeys(candidates)),
        "approved_manual": sorted(approved_manual),
        "catalog_sha256": catalog_digest,
        "graph_sha256": graph_digest,
        "ordered_skills": ordered,
        "edges": [{"from": source, "to": target} for source, target in sorted(edges) if source in selected and target in selected],
        "reasons": {skill_id: sorted(set(reasons.get(skill_id, []))) for skill_id in ordered},
        "excluded_skills": excluded,
    }
    route["route_sha256"] = sha256_json({key: value for key, value in route.items() if key != "route_sha256"})
    return route


def validate_route(route: dict[str, Any]) -> list[str]:
    errors: list[str] = []
    if not isinstance(route, dict):
        return ["route must be an object"]
    try:
        expected = compile_route(
            candidates=list(route.get("candidates", [])),
            mode=str(route.get("mode", "")),
            profile=str(route.get("profile", "")),
            stage=str(route.get("stage", "")),
            approved_manual=set(route.get("approved_manual", [])),
            request=route.get("request"),
        )
    except Exception as exc:
        return [str(exc)]

    for field in ("catalog_sha256", "graph_sha256", "ordered_skills", "edges", "reasons", "excluded_skills", "route_sha256"):
        if route.get(field) != expected.get(field):
            errors.append(f"route field does not match current graph: {field}")
    return errors


def external_route(
    *,
    core_route: dict[str, Any],
    registry: dict[str, Any],
    policy: dict[str, Any],
    query: str,
    select_id: str | None,
    approval: dict[str, Any] | None,
    vibe_root: Path | None,
    body_output: Path | None,
    max_results: int,
) -> dict[str, Any]:
    core_errors = validate_route(core_route)
    if core_errors:
        raise RoutingError("invalid core route: " + "; ".join(core_errors))
    if max_results < 1 or max_results > 50:
        raise RoutingError("max-results must be between 1 and 50")

    if approval is not None:
        approval_schema = load_json(
            ROOT / "schemas" / "external-skill-approval.schema.json"
        )
        approval_errors = sorted(
            Draft202012Validator(approval_schema).iter_errors(approval),
            key=lambda error: list(error.path),
        )
        if approval_errors:
            raise RoutingError(
                "invalid external approval: "
                + "; ".join(error.message for error in approval_errors)
            )

    result = select_external_specialist(
        registry=registry,
        policy=policy,
        core_route_sha256=core_route["route_sha256"],
        query=query,
        select_id=select_id,
        approval=approval,
        vibe_root=vibe_root,
        body_output=body_output,
        max_results=max_results,
    )
    route_schema = load_json(ROOT / "schemas" / "external-skill-route.schema.json")
    route_errors = sorted(
        Draft202012Validator(route_schema).iter_errors(result),
        key=lambda error: list(error.path),
    )
    if route_errors:
        raise RoutingError(
            "invalid external route: "
            + "; ".join(error.message for error in route_errors)
        )
    return result


def write_output(value: Any, output: Path | None) -> None:
    text = json.dumps(value, indent=2, sort_keys=True, ensure_ascii=False) + "\n"
    if output:
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text(text, encoding="utf-8")
    else:
        sys.stdout.write(text)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Deterministic Mellonelay skill graph compiler and validator")
    sub = parser.add_subparsers(dest="command", required=True)

    sub.add_parser("validate-graph", help="validate catalog/skill-graph.json against all installed skills")

    suggest = sub.add_parser("suggest", help="lexically suggest candidates after evaluating all catalog metadata")
    suggest.add_argument("--request", required=True)
    suggest.add_argument("--profile", default="engineering")
    suggest.add_argument("--limit", type=int, default=12)

    compile_cmd = sub.add_parser("compile", help="expand and order a minimum-sufficient route")
    compile_cmd.add_argument("--candidate", action="append", default=[])
    compile_cmd.add_argument("--request")
    compile_cmd.add_argument("--use-suggestions", action="store_true")
    compile_cmd.add_argument("--mode", choices=["minimal", "iteration", "full"], required=True)
    compile_cmd.add_argument("--profile", choices=["minimal", "engineering", "security", "full"], required=True)
    compile_cmd.add_argument("--stage", choices=["discovery", "implementation", "completion"], default="discovery")
    compile_cmd.add_argument("--approve-manual", action="append", default=[])
    compile_cmd.add_argument("--output", type=Path)

    external = sub.add_parser(
        "external",
        help="run governed external discovery or selection after a validated core route",
    )
    external.add_argument("--core-route", type=Path, required=True)
    external.add_argument("--registry", type=Path, required=True)
    external.add_argument("--policy", type=Path, required=True)
    external.add_argument("--query", required=True)
    external.add_argument("--select-id")
    external.add_argument("--approval", type=Path)
    external.add_argument("--vibe-root", type=Path)
    external.add_argument("--body-output", type=Path)
    external.add_argument("--output", type=Path, required=True)
    external.add_argument("--max-results", type=int, default=10)

    validate = sub.add_parser("validate-route", help="recompile and verify a persisted route artifact")
    validate.add_argument("route", type=Path)
    return parser


def main() -> int:
    normalized_argv, shorthand = normalize_cli_argv(sys.argv[1:])
    args = build_parser().parse_args(normalized_argv)
    try:
        catalog, graph = load_inputs()
        if args.command == "validate-graph":
            errors = validate_graph(catalog, graph)
            result = {"valid": not errors, "skills": len(catalog), "graph_nodes": len(graph.get("nodes", {})), "errors": errors}
            write_output(result, None)
            return 0 if not errors else 1

        if args.command == "suggest":
            suggestions = suggest_candidates(args.request, catalog, graph, args.profile)[: max(0, args.limit)]
            write_output({"request": args.request, "profile": args.profile, "suggestions": suggestions, "invocation": "natural-language-shorthand" if shorthand else "explicit-subcommand"}, None)
            return 0

        if args.command == "compile":
            candidates = list(args.candidate)
            if args.use_suggestions:
                if not args.request:
                    raise RoutingError("--use-suggestions requires --request")
                candidates.extend(item["id"] for item in suggest_candidates(args.request, catalog, graph, args.profile))
            candidates = list(dict.fromkeys(candidates))
            route = compile_route(
                candidates=candidates,
                mode=args.mode,
                profile=args.profile,
                stage=args.stage,
                approved_manual=set(args.approve_manual),
                request=args.request,
            )
            write_output(route, args.output)
            return 0

        if args.command == "external":
            result = external_route(
                core_route=load_json(args.core_route),
                registry=load_json(args.registry),
                policy=load_json(args.policy),
                query=args.query,
                select_id=args.select_id,
                approval=load_json(args.approval) if args.approval else None,
                vibe_root=args.vibe_root,
                body_output=args.body_output,
                max_results=args.max_results,
            )
            write_output(result, args.output)
            print(json.dumps(result, sort_keys=True))
            return 0 if result["decision"] in {"discovery", "selected", "local_alias"} else 2

        route = load_json(args.route)
        errors = validate_route(route)
        result = {"valid": not errors, "route": str(args.route), "errors": errors}
        write_output(result, None)
        return 0 if not errors else 1
    except RoutingError as exc:
        write_output({"valid": False, "error": str(exc)}, None)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
