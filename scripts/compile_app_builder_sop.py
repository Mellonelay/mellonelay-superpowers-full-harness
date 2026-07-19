#!/usr/bin/env python3
from __future__ import annotations
import argparse, json
from pathlib import Path
from typing import Any

MAX_RETRIES = 5

def compile_sop(sop: dict[str, Any], route: dict[str, Any], initial_artifacts: set[str], evidence_digests: set[str], approvals: set[str], *, repair_required: bool = False, target_environment: str = "staging") -> dict[str, Any]:
    errors: list[str] = []
    if sop.get("execution_authority") != "execution-fabric": errors.append("execution_authority_mismatch")
    if sop.get("completion_authority") != "quorum-and-human": errors.append("completion_authority_mismatch")
    stages = sop.get("stages", [])
    if [x.get("order") for x in stages] != list(range(1, len(stages) + 1)): errors.append("non_contiguous_stage_order")
    route_skills = set(route.get("ordered_skills", []))
    available = set(initial_artifacts)
    compiled: list[dict[str, Any]] = []
    for stage in stages:
        sid = str(stage.get("id", "unknown"))
        retry = stage.get("retry_ceiling")
        if not isinstance(retry, int) or isinstance(retry, bool) or not 0 <= retry <= MAX_RETRIES: errors.append(f"{sid}:invalid_retry_ceiling")
        missing = sorted(set(stage.get("requires", [])) - available)
        if missing: errors.append(f"{sid}:missing_artifacts:{','.join(missing)}")
        skill = stage.get("skill")
        if skill and skill not in route_skills: errors.append(f"{sid}:skill_not_in_route:{skill}")
        required_evidence = set(stage.get("completion_gate", {}).get("evidence", []))
        absent_evidence = sorted(required_evidence - evidence_digests)
        if absent_evidence: errors.append(f"{sid}:missing_evidence:{','.join(absent_evidence)}")
        transition = stage.get("approval_transition", "none")
        if target_environment == "production" and transition == "human-before-production" and "human-production-approval" not in approvals:
            errors.append(f"{sid}:human_production_approval_required")
        available.update(stage.get("produces", []))
        compiled.append({'stage':sid,'skill':skill,'checkpoint':bool(stage.get('checkpoint')),'retry_ceiling':retry})
    if repair_required and "systematic-debugging" not in route_skills: errors.append("repair_route_missing_systematic_debugging")
    if errors: raise ValueError(";".join(errors))
    return {'valid':True,'compiled_stages':compiled,'artifacts':sorted(available),'execution_authority':'execution-fabric','completion_authority':'quorum-and-human','production_execution_allowed':False}

def _load(path: str) -> Any: return json.loads(Path(path).read_text(encoding='utf-8'))
def main() -> int:
    parser=argparse.ArgumentParser(); parser.add_argument('--sop',required=True); parser.add_argument('--route',required=True); parser.add_argument('--artifacts',required=True); parser.add_argument('--evidence',required=True); parser.add_argument('--approvals'); parser.add_argument('--repair-required',action='store_true'); parser.add_argument('--target-environment',default='staging')
    args=parser.parse_args()
    try:
        result=compile_sop(_load(args.sop),_load(args.route),set(_load(args.artifacts)),set(_load(args.evidence)),set(_load(args.approvals)) if args.approvals else set(),repair_required=args.repair_required,target_environment=args.target_environment)
    except (OSError,ValueError,json.JSONDecodeError) as exc:
        print(json.dumps({'valid':False,'error':str(exc)},sort_keys=True)); return 1
    print(json.dumps(result,indent=2,sort_keys=True)); return 0
if __name__ == '__main__': raise SystemExit(main())
