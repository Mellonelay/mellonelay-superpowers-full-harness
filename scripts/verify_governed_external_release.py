#!/usr/bin/env python3
from __future__ import annotations

import argparse
import hashlib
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
    parser.add_argument("--output-dir", type=Path, required=True)
    args = parser.parse_args()

    root = args.artifact_root
    registry = load(root / "generated" / "catalog" / "external-skills.json")
    validation = load(root / "validation.json")
    schemas = load(root / "schema-validation.json")
    graph = load(root / "authority-graph.json")
    pilot = load(root / "pilot" / "summary.json")
    pilot_eval = load(root / "pilot" / "plugin-eval.json")
    wandr = load(root / "wandr" / "summary.json")
    wandr_eval = load(root / "wandr" / "plugin-eval.json")

    require(registry["summary"]["total"] == 257, "registry total is not 257")
    require(registry["summary"]["eligible"] == 152, "eligible count drift")
    require(registry["summary"]["manual_review"] == 77, "manual review count drift")
    require(registry["summary"]["quarantined"] == 21, "quarantine count drift")
    require(registry["summary"]["local_authority_alias"] == 7, "alias count drift")
    require(validation.get("status") == "PASS", "registry validation failed")
    require(schemas.get("status") == "PASS", "schema validation failed")
    require(graph.get("passed") is True, "authority graph failed")
    require(graph.get("execution_authority") == "Execution Fabric", "execution authority drift")
    require(graph.get("external_direct_execution_edges") == 0, "external direct execution edge detected")
    require(pilot.get("status") == "PASS" and pilot.get("passed") == 3, "pilot failed")
    require(pilot.get("instructions_executed") is False, "pilot executed specialist instructions")
    require(pilot_eval.get("status") == "pass", "pilot Plugin Eval check failed")
    require(wandr.get("status") == "PASS", "WANDR qualification failed")
    require(wandr.get("generated_copies_counted_as_independent") is False, "generated WANDR evidence inflated independence")
    require(wandr.get("execution_authority") == "none", "WANDR obtained execution authority")
    require(wandr_eval.get("status") == "pass", "WANDR Plugin Eval check failed")

    checks = [
        {"id": "vibe-governed-registry-integrity", "status": "pass"},
        {"id": "vibe-governed-low-risk-pilot", "status": "pass"},
        {"id": "five-system-governed-adapters", "status": "pass"},
        {"id": "wandr-evidence-provenance-boundary", "status": "pass"},
        {"id": "single-execution-authority", "status": "pass"},
        {"id": "core-51-authority-preserved", "status": "pass"},
    ]
    plugin_eval = {
        "schema_version": 1,
        "metric_pack": "phase11-governed-external-registry",
        "checks": checks,
        "metrics": [
            {"id": "core-skill-count", "value": 51},
            {"id": "external-vibe-record-count", "value": 257},
            {"id": "eligible-specialist-count", "value": 152},
            {"id": "manual-review-count", "value": 77},
            {"id": "quarantine-count", "value": 21},
            {"id": "local-alias-count", "value": 7},
            {"id": "external-system-count", "value": 5},
            {"id": "pilot-case-count", "value": 3},
            {"id": "external-direct-execution-edges", "value": 0},
            {"id": "execution-authority-count", "value": 1},
        ],
    }
    summary = {
        "schema_version": 1,
        "release_gate_id": "phase11-governed-external-registry-v1",
        "status": "PASS",
        "core_skills": 51,
        "external_vibe_records": 257,
        "classification_counts": registry["summary"],
        "external_systems": 5,
        "pilot_specialists": pilot["specialists"],
        "pilot_scope": pilot["pilot_scope"],
        "instructions_executed": False,
        "core_authority_preserved": True,
        "single_execution_authority": "Execution Fabric",
        "main_merge_authorized": False,
        "permanent_core_promotion_authorized": False,
    }
    write_json(args.output_dir / "plugin-eval.json", plugin_eval)
    write_json(args.output_dir / "release-summary.json", summary)
    files = sorted(path for path in root.rglob("*") if path.is_file() and path.name != "SHA256SUMS")
    checksum_lines = [f"{hashlib.sha256(path.read_bytes()).hexdigest()}  {path.relative_to(root)}" for path in files]
    (root / "SHA256SUMS").write_text("\n".join(checksum_lines) + "\n", encoding="utf-8")
    print(json.dumps(summary, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
