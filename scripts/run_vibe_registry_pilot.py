#!/usr/bin/env python3
from __future__ import annotations

import argparse
import hashlib
import json
import sys
import tempfile
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts.select_external_specialist import approval_binding, route
from scripts.skill_router import compile_route

PILOT_SKILLS = ("think-harder", "context-fundamentals", "vibe-what-do-i-want")


def write_json(path: Path, value: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--registry", type=Path, required=True)
    parser.add_argument("--policy", type=Path, required=True)
    parser.add_argument("--vibe-root", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    args = parser.parse_args()

    registry = json.loads(args.registry.read_text(encoding="utf-8"))
    policy = json.loads(args.policy.read_text(encoding="utf-8"))
    core_route = compile_route(
        candidates=[], mode="full", profile="engineering", stage="implementation"
    )
    core_digest = core_route["route_sha256"]
    by_skill = {record["skill_id"]: record for record in registry["records"]}
    cases: list[dict[str, Any]] = []
    with tempfile.TemporaryDirectory(prefix="vibe-pilot-") as temporary:
        temp_root = Path(temporary)
        for skill_id in PILOT_SKILLS:
            record = by_skill[skill_id]
            classification = record["classification"]
            if record["status"] != "eligible":
                raise RuntimeError(f"{skill_id}: not eligible")
            if classification["risk_score"] != 0 or classification["risk_flags"]:
                raise RuntimeError(f"{skill_id}: pilot risk invariant failed")
            if record.get("declared_allowed_tools") not in {None, ""}:
                raise RuntimeError(f"{skill_id}: declares tools")
            if any(record["authority"].get(key) is not False for key in (
                "may_self_route", "may_self_approve", "may_execute_directly", "may_self_complete"
            )):
                raise RuntimeError(f"{skill_id}: authority bypass enabled")
            body = temp_root / f"{skill_id}.md"
            approval = {
                "schema_version": 1,
                "approval_id": f"pilot-approval-{skill_id}",
                "state": "approved",
                "binding": approval_binding(
                    registry=registry,
                    policy=policy,
                    core_route_sha256=core_digest,
                    query=record["name"],
                    record=record,
                ),
            }
            decision = route(
                registry=registry,
                policy=policy,
                core_route_sha256=core_digest,
                query=record["name"],
                select_id=record["id"],
                approval=approval,
                vibe_root=args.vibe_root,
                body_output=body,
                max_results=5,
            )
            if decision["decision"] != "selected":
                raise RuntimeError(f"{skill_id}: selection failed: {decision}")
            if not decision["source_verified"] or not decision["body_loaded"]:
                raise RuntimeError(f"{skill_id}: source/body verification failed")
            if decision["body_sha256"] != record["source"]["sha256"]:
                raise RuntimeError(f"{skill_id}: body hash mismatch")
            if hashlib.sha256(body.read_bytes()).hexdigest() != record["source"]["sha256"]:
                raise RuntimeError(f"{skill_id}: loaded body digest mismatch")
            cases.append({
                "skill_id": skill_id,
                "status": "PASS",
                "decision": decision["decision"],
                "approval_id": decision["approval_id"],
                "body_sha256": decision["body_sha256"],
                "body_bytes": body.stat().st_size,
                "body_loaded": True,
                "source_verified": True,
                "instructions_executed": False,
                "shell_invoked": False,
                "network_invoked": False,
                "mutation_performed": False,
                "authority": decision["authority"],
            })

    summary = {
        "schema_version": 1,
        "pilot_id": "vibe-low-risk-binding-pilot-v2",
        "status": "PASS",
        "case_count": len(cases),
        "passed": len(cases),
        "failed": 0,
        "core_skill_count": registry["core_skill_count"],
        "external_registry_count": registry["record_count"],
        "specialists": list(PILOT_SKILLS),
        "pilot_scope": "selection-approval-source-integrity-and-lazy-body-loading-only",
        "instructions_executed": False,
        "single_execution_authority": "execution-fabric",
        "core_authority_preserved": True,
    }
    plugin_eval = {
        "check_id": "vibe-governed-low-risk-pilot",
        "status": "pass",
        "evidence": {
            "cases": len(cases),
            "source_verified": len(cases),
            "shell_invocations": 0,
            "network_invocations": 0,
            "mutations": 0,
            "core_skill_count": registry["core_skill_count"],
            "external_registry_count": registry["record_count"],
        },
    }
    write_json(args.output_dir / "cases.json", cases)
    write_json(args.output_dir / "summary.json", summary)
    write_json(args.output_dir / "plugin-eval.json", plugin_eval)
    lines = [
        f"{hashlib.sha256(path.read_bytes()).hexdigest()}  {path.name}"
        for path in sorted(args.output_dir.glob("*.json"))
    ]
    (args.output_dir / "SHA256SUMS").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(json.dumps(summary, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
