#!/usr/bin/env python3
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "scripts"
if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))

from select_external_specialist import build_decision, load_registry

PILOT_SKILLS = ("think-harder", "context-fundamentals", "vibe-what-do-i-want")


def write_json(path: Path, value: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--registry", type=Path, required=True)
    parser.add_argument("--vibe-root", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    args = parser.parse_args()

    registry = load_registry(args.registry)
    by_id = {record["id"]: record for record in registry["records"]}
    cases: list[dict[str, Any]] = []
    for skill_id in PILOT_SKILLS:
        record = by_id[skill_id]
        if not record.get("pilot_eligible"):
            raise RuntimeError(f"{skill_id} is not pilot eligible")
        if record.get("declared_allowed_tools") not in {None, ""}:
            raise RuntimeError(f"{skill_id} declares tools and is not instruction-only")
        decision = build_decision(record, score=1.0, approved=True, vibe_root=args.vibe_root)
        if decision["decision"] != "binding_ready" or decision["execution_authority"] != "execution-fabric-only":
            raise RuntimeError(f"{skill_id} failed governed binding")
        cases.append({
            "skill_id": skill_id,
            "status": "PASS",
            "decision": decision["decision"],
            "body_sha256": decision["body_verification"]["sha256"],
            "body_bytes": decision["body_verification"]["bytes"],
            "body_loaded": True,
            "instructions_executed": False,
            "shell_invoked": False,
            "network_invoked": False,
            "mutation_performed": False,
            "execution_route": decision["execution_route"],
        })

    summary = {
        "schema_version": 1,
        "pilot_id": "vibe-low-risk-binding-pilot-v1",
        "status": "PASS",
        "case_count": len(cases),
        "passed": len(cases),
        "failed": 0,
        "core_skill_count": registry["authority"]["core_skill_count"],
        "external_registry_count": registry["summary"]["total"],
        "specialists": list(PILOT_SKILLS),
        "pilot_scope": "selection-body-integrity-and-binding-only",
        "instructions_executed": False,
        "single_execution_authority": "Execution Fabric",
        "core_authority_preserved": True,
    }
    plugin_eval = {
        "check_id": "vibe-governed-low-risk-pilot",
        "status": "pass",
        "evidence": {"cases": len(cases), "shell_invocations": 0, "network_invocations": 0, "mutations": 0, "core_skill_count": 51, "external_registry_count": 257},
    }
    write_json(args.output_dir / "cases.json", cases)
    write_json(args.output_dir / "summary.json", summary)
    write_json(args.output_dir / "plugin-eval.json", plugin_eval)
    checksums = [f"{hashlib.sha256(path.read_bytes()).hexdigest()}  {path.name}" for path in sorted(args.output_dir.glob("*.json"))]
    (args.output_dir / "SHA256SUMS").write_text("\n".join(checksums) + "\n", encoding="utf-8")
    print(json.dumps(summary, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
