#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any


def load(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def write_json(path: Path, value: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def require(condition: bool, message: str) -> None:
    if not condition:
        raise SystemExit(f"FAIL: {message}")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--artifact-root", type=Path, required=True)
    parser.add_argument("--systems", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    args = parser.parse_args()

    root = args.artifact_root
    registry = load(root / "generated" / "catalog" / "external-skills.json")
    validation = load(root / "validation" / "summary.json")
    schemas = load(root / "schema-validation.json")
    registry_graph = load(root / "registry-graph.json")
    adapter_graph = load(root / "adapter-graph.json")
    pilot = load(root / "pilot" / "summary.json")
    pilot_eval = load(root / "pilot" / "plugin-eval.json")
    wandr = load(root / "wandr" / "summary.json")
    wandr_eval = load(root / "wandr" / "plugin-eval.json")
    codebase_memory = load(root / "codebase-memory" / "summary.json")
    codebase_memory_eval = load(root / "codebase-memory" / "plugin-eval.json")
    crawl4ai_rag = load(root / "crawl4ai-rag" / "summary.json")
    crawl4ai_rag_eval = load(root / "crawl4ai-rag" / "plugin-eval.json")
    systems = load(args.systems)

    expected = {
        "eligible": 152,
        "manual_review": 77,
        "quarantined": 21,
        "local_authority_alias": 7,
    }
    require(registry["record_count"] == 257, "registry total is not 257")
    require(registry["core_skill_count"] == 53, "core skill count drift")
    core_skill_count = registry["core_skill_count"]
    require(registry["status_counts"] == expected, "classification count drift")
    require(validation.get("passed") is True and not validation.get("errors"), "registry validation failed")
    require(validation.get("source_verified_count") == 257, "not all source records were verified")
    require(schemas.get("status") == "PASS", "schema validation failed")
    require(schemas.get("registry_records") == 257, "schema registry count drift")
    require(schemas.get("system_records") == 7, "external system count drift")
    require(schemas.get("route_records", 0) >= 5, "route schema coverage incomplete")
    require(registry_graph.get("passed") is True, "registry graph failed")
    require(registry_graph.get("execution_authority") == "execution-fabric", "registry execution authority drift")
    require(registry_graph.get("direct_external_execution_edges") == 0, "registry direct execution edge detected")
    require(adapter_graph.get("passed") is True, "adapter graph failed")
    require(adapter_graph.get("execution_authority") == "Execution Fabric", "adapter execution authority drift")
    require(adapter_graph.get("external_direct_execution_edges") == 0, "adapter direct execution edge detected")
    require(adapter_graph.get("external_self_routing_edges") == 0, "adapter self-routing edge detected")
    require(pilot.get("status") == "PASS" and pilot.get("passed") == 3, "pilot failed")
    require(pilot.get("instructions_executed") is False, "pilot executed specialist instructions")
    require(pilot_eval.get("status") == "pass", "pilot Plugin Eval check failed")
    require(wandr.get("status") == "PASS", "WANDR qualification failed")
    require(wandr.get("generated_copies_counted_as_independent") is False, "generated WANDR evidence inflated independence")
    require(wandr.get("execution_authority") == "none", "WANDR obtained execution authority")
    require(wandr_eval.get("status") == "pass", "WANDR Plugin Eval check failed")
    require(codebase_memory.get("status") == "PASS", "codebase-memory qualification failed")
    require(codebase_memory.get("execution_authority") == "none", "codebase-memory obtained execution authority")
    require(codebase_memory.get("completion_authority") == "none", "codebase-memory obtained completion authority")
    require(codebase_memory.get("untrusted_data") is True, "codebase-memory output was not tagged untrusted")
    require(codebase_memory_eval.get("status") == "pass", "codebase-memory Plugin Eval check failed")
    require(crawl4ai_rag.get("status") == "PASS", "crawl4ai-rag qualification failed")
    require(crawl4ai_rag.get("execution_authority") == "none", "crawl4ai-rag obtained execution authority")
    require(crawl4ai_rag.get("completion_authority") == "none", "crawl4ai-rag obtained completion authority")
    require(crawl4ai_rag.get("untrusted_data") is True, "crawl4ai-rag output was not tagged untrusted")
    require(crawl4ai_rag.get("network_accessed") is False, "crawl4ai-rag accessed network during qualification")
    require(crawl4ai_rag_eval.get("status") == "pass", "crawl4ai-rag Plugin Eval check failed")
    require(len(systems.get("systems", [])) == 7, "seven-system registry incomplete")
    require(all(item.get("self_routing") is False for item in systems["systems"]), "external system self-routing enabled")
    require(all(item.get("authority") in {"none", "execution-fabric-only"} for item in systems["systems"]), "invalid external system authority")

    plugin_eval = {
        "schema_version": 1,
        "metric_pack": "phase11-governed-external-registry",
        "checks": [
            {"id": "vibe-governed-registry-integrity", "status": "pass"},
            {"id": "vibe-governed-low-risk-pilot", "status": "pass"},
            {"id": "seven-system-governed-adapters", "status": "pass"},
            {"id": "wandr-evidence-provenance-boundary", "status": "pass"},
            {"id": "codebase-memory-read-only-authority", "status": "pass"},
            {"id": "crawl4ai-rag-read-only-authority", "status": "pass"},
            {"id": "single-execution-authority", "status": "pass"},
            {"id": "core-53-authority-preserved", "status": "pass"},
        ],
        "metrics": [
            {"id": "core-skill-count", "value": core_skill_count},
            {"id": "external-vibe-record-count", "value": 257},
            {"id": "eligible-specialist-count", "value": 152},
            {"id": "manual-review-count", "value": 77},
            {"id": "quarantine-count", "value": 21},
            {"id": "local-alias-count", "value": 7},
            {"id": "external-system-count", "value": 7},
            {"id": "pilot-case-count", "value": 3},
            {"id": "external-direct-execution-edges", "value": 0},
            {"id": "execution-authority-count", "value": 1},
        ],
    }
    summary = {
        "schema_version": 1,
        "release_gate_id": "phase11-governed-external-registry-v3",
        "status": "PASS",
        "core_skills": core_skill_count,
        "external_vibe_records": 257,
        "classification_counts": expected,
        "external_systems": 7,
        "pilot_specialists": pilot["specialists"],
        "pilot_scope": pilot["pilot_scope"],
        "instructions_executed": False,
        "core_authority_preserved": True,
        "single_execution_authority": "execution-fabric",
        "main_merge_authorized": False,
        "permanent_core_promotion_authorized": False,
    }
    write_json(args.output_dir / "plugin-eval-release.json", plugin_eval)
    write_json(args.output_dir / "release-summary.json", summary)
    print(json.dumps(summary, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
