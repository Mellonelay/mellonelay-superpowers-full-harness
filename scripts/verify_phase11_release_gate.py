#!/usr/bin/env python3
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
from typing import Any


def load_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def write_json(path: Path, value: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def verify(root: Path, runs: list[dict[str, Any]], expected_sha: str) -> dict[str, Any]:
    errors: list[str] = []
    policy = load_json(root / "catalog/phase11-release-gate.json")
    phase10 = load_json(root / "evidence/phase10/PHASE11_RELEASE_REFERENCE.json")
    adapter_contract = load_json(root / "runtime/integrations/phase11-release-contract.json")
    serf_reference = load_json(root / "integrations/serf/phase11-release-reference.json")
    serf_policy = load_json(root / "integrations/serf/attestation-policy.json")
    skills = load_json(root / "catalog/skills.json")
    external_skills = load_json(root / "catalog/external-skills.json")
    external_systems = load_json(root / "catalog/external-systems.json")

    required = policy.get("required_workflows", [])
    if not isinstance(required, list) or not required or len(required) != len(set(required)):
        errors.append("release policy must contain unique required workflows")

    by_name: dict[str, list[dict[str, Any]]] = {}
    for run in runs:
        by_name.setdefault(str(run.get("name")), []).append(run)

    workflow_results: list[dict[str, Any]] = []
    for name in required:
        matching = by_name.get(name, [])
        if len(matching) != 1:
            errors.append(f"workflow {name!r} has {len(matching)} matching runs")
            continue
        run = matching[0]
        result = {
            "name": name,
            "run_id": run.get("id"),
            "status": run.get("status"),
            "conclusion": run.get("conclusion"),
            "head_sha": run.get("head_sha"),
            "event": run.get("event"),
            "html_url": run.get("html_url"),
        }
        workflow_results.append(result)
        if result["status"] != "completed":
            errors.append(f"workflow {name!r} is not completed")
        if result["conclusion"] != "success":
            errors.append(f"workflow {name!r} did not succeed")
        if result["head_sha"] != expected_sha:
            errors.append(f"workflow {name!r} is not bound to {expected_sha}")
        if result["event"] != "pull_request":
            errors.append(f"workflow {name!r} was not produced by the release PR")

    skill_ids = [item.get("id") for item in skills if isinstance(item, dict)]
    expected_skill_count = policy.get("core_skill_count")
    if len(skills) != expected_skill_count:
        errors.append(f"core skill count is {len(skills)}, expected {expected_skill_count}")
    if len(skill_ids) != len(set(skill_ids)):
        errors.append("core skill IDs are not unique")

    checksum_line = (
        root / "evidence/phase10/final-harness-synthesis.tar.gz.sha256"
    ).read_text(encoding="utf-8").strip()
    checksum_value = checksum_line.split()[0] if checksum_line else ""
    frozen_hash = policy.get("phase10_archive_sha256")
    if phase10.get("archive_sha256") != frozen_hash or checksum_value != frozen_hash:
        errors.append("Phase 10 archive hash does not match the release policy")
    archive_path = root / str(phase10.get("archive", ""))
    if not archive_path.is_file() or sha256(archive_path) != frozen_hash:
        errors.append("Phase 10 archive bytes do not match the frozen hash")
    if phase10.get("graph_nodes") != 63485 or phase10.get("graph_edges") != 154369:
        errors.append("Phase 10 graph totals drifted")
    if phase10.get("phase11_issues") != list(range(13, 21)):
        errors.append("Phase 11 issue mapping is incomplete")

    if serf_reference.get("approved_commit") != serf_policy.get("approved_commit"):
        errors.append("Serf release reference and attestation policy disagree")
    if serf_reference.get("required_profile") != serf_policy.get("attestation_profile"):
        errors.append("Serf attestation profile drifted")
    if serf_policy.get("authority", {}).get("execution_fabric_remains_authoritative") is not True:
        errors.append("Execution Fabric is not authoritative in Serf policy")
    if serf_policy.get("authority", {}).get("installation_allowed") is not False:
        errors.append("Serf installation was enabled")
    if serf_policy.get("authority", {}).get("production_deployment_allowed") is not False:
        errors.append("Serf production deployment was enabled")

    authorities = adapter_contract.get("required_authorities", {})
    expected_authorities = {
        "routing": "kernel-capability-router",
        "approval": "local-approval-gate",
        "execution": "execution-fabric",
        "completion": "quorum",
    }
    if authorities != expected_authorities:
        errors.append("adapter authority contract drifted")
    forbidden = adapter_contract.get("forbidden", {})
    if set(forbidden) != {
        "adapter_self_routing",
        "adapter_self_approval",
        "adapter_direct_shell",
        "adapter_self_completion",
    } or not all(value is True for value in forbidden.values()):
        errors.append("adapter forbidden-authority contract is incomplete")

    authority = policy.get("authority", {})
    if authority != {
        "core_catalog_authoritative": True,
        "execution_fabric_authoritative": True,
        "quorum_completion_required": True,
        "external_skill_promotion_allowed": False,
        "production_deployment_allowed": False,
    }:
        errors.append("release authority policy drifted")

    collector = policy.get("collector", {})
    expected_collector = {
        "per_page": 100,
        "max_pages": 20,
        "retryable_http_codes": [429, 500, 502, 503, 504],
        "retry_after_required": True,
        "transport_retry_required": True,
        "fail_closed": True,
    }
    if collector != expected_collector:
        errors.append("release workflow collector policy drifted")

    required_checks = policy.get("required_check_ids", [])
    expected_checks = {
        "observatory-schema-verifier-connectivity",
        "observatory-live-quorum-evidence",
        "serf-reproducible-attestation",
        "serf-sandbox-network-fail-closed",
        "serf-ask-defer-fail-closed",
        "gauntlet-prewrite-secret-redaction",
        "lobehub-connector-permission-fail-closed",
        "nanobot-single-execution-authority",
        "vibe-governed-registry-integrity",
        "vibe-governed-low-risk-pilot",
        "seven-system-governed-adapters",
        "wandr-evidence-provenance-boundary",
        "codebase-memory-read-only-authority",
        "crawl4ai-rag-read-only-authority",
        "single-execution-authority",
        "core-51-authority-preserved",
    }
    if len(required_checks) != len(expected_checks) or set(required_checks) != expected_checks:
        errors.append("release policy blocker checks are incomplete or drifted")

    expected_status_counts = {
        "eligible": 152,
        "manual_review": 77,
        "quarantined": 21,
        "local_authority_alias": 7,
    }
    if external_skills.get("record_count") != 257:
        errors.append("external Vibe registry count is not 257")
    if external_skills.get("core_skill_count") != 51:
        errors.append("external registry core skill authority drifted")
    if external_skills.get("status_counts") != expected_status_counts:
        errors.append("external Vibe classification counts drifted")
    records = external_skills.get("records", [])
    if not isinstance(records, list) or len(records) != 257:
        errors.append("external Vibe registry records are incomplete")
    systems = external_systems.get("systems", [])
    if not isinstance(systems, list) or len(systems) != 7:
        errors.append("seven-system governed adapter registry is incomplete")
    elif any(item.get("self_routing") is not False for item in systems):
        errors.append("an external system has self-routing authority")

    passed = not errors
    return {
        "schema_version": 1,
        "gate_id": policy.get("gate_id"),
        "expected_head_sha": expected_sha,
        "passed": passed,
        "errors": errors,
        "core_skill_count": len(skills),
        "required_workflow_count": len(required),
        "successful_workflow_count": sum(
            1 for item in workflow_results if item["conclusion"] == "success"
        ),
        "required_check_ids": required_checks,
        "workflow_results": workflow_results,
        "phase10_archive_sha256": frozen_hash,
        "serf_approved_commit": serf_policy.get("approved_commit"),
        "authority": authority,
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--runs", type=Path, required=True)
    parser.add_argument("--expected-sha", required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    args = parser.parse_args()

    runs = load_json(args.runs)
    if not isinstance(runs, list):
        raise SystemExit("workflow run evidence must be a JSON list")
    summary = verify(args.root.resolve(), runs, args.expected_sha)
    args.output_dir.mkdir(parents=True, exist_ok=True)
    write_json(args.output_dir / "summary.json", summary)
    plugin_eval = {
        "schema_version": 1,
        "checks": [
            {
                "id": "phase11-combined-release-gate",
                "status": "pass" if summary["passed"] else "fail",
                "evidence": "summary.json",
            }
        ],
        "metrics": [
            {"id": "phase11-release-required-workflows", "value": summary["required_workflow_count"]},
            {"id": "phase11-release-successful-workflows", "value": summary["successful_workflow_count"]},
            {"id": "phase11-release-core-skills", "value": summary["core_skill_count"]},
            {"id": "phase11-release-errors", "value": len(summary["errors"])},
        ],
    }
    write_json(args.output_dir / "plugin-eval.json", plugin_eval)
    print(json.dumps(summary, sort_keys=True))
    return 0 if summary["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
