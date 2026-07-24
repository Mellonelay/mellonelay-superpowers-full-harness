#!/usr/bin/env python3
from __future__ import annotations
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SKILLS = ROOT / "skills"
SCHEMAS = ROOT / "schemas"
FIX = ROOT / "tests/observatory/fixtures"
EVALS = ROOT / "evals/agent-behavior-observatory/cases.json"
NEW = [
    "agent-behavior-observatory",
    "instruction-integrity",
    "full-read-audit",
    "drift-detection",
    "claim-verification",
    "research-intent-preservation",
    "content-mutation-approval",
]
OWN = {
    "agent-behavior-observatory": "core-kernel",
    "instruction-integrity": "core-kernel",
    "full-read-audit": "core-kernel",
    "drift-detection": "core-kernel",
    "claim-verification": "quorum-assurance",
    "research-intent-preservation": "core-kernel",
    "content-mutation-approval": "core-kernel",
}
HEX = "a" * 64


def load(p):
    return json.loads(Path(p).read_text(encoding="utf-8"))


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def skill_name(p):
    m = re.search(r"(?m)^name:\s*([^\n]+)$", Path(p).read_text(encoding="utf-8"))
    return m.group(1).strip().strip("\"'") if m else None


def validate(s, x, path="$"):
    e = []
    if "const" in s and x != s["const"]:
        e.append(f"{path}: const")
    if "enum" in s and x not in s["enum"]:
        e.append(f"{path}: enum")
    typ = s.get("type")
    ok = {
        "object": isinstance(x, dict),
        "array": isinstance(x, list),
        "string": isinstance(x, str),
        "boolean": isinstance(x, bool),
        "integer": isinstance(x, int) and not isinstance(x, bool),
        "number": isinstance(x, (int, float)) and not isinstance(x, bool),
    }
    if typ and not ok.get(typ, True):
        return [f"{path}: expected {typ}"]
    if isinstance(x, str):
        if len(x) < s.get("minLength", 0):
            e.append(f"{path}: minLength")
        if "pattern" in s and not re.search(s["pattern"], x):
            e.append(f"{path}: pattern")
    if isinstance(x, list):
        if len(x) < s.get("minItems", 0):
            e.append(f"{path}: minItems")
        if "maxItems" in s and len(x) > s["maxItems"]:
            e.append(f"{path}: maxItems")
        if s.get("uniqueItems") and len(
            {json.dumps(v, sort_keys=True) for v in x}
        ) != len(x):
            e.append(f"{path}: uniqueItems")
        for i, v in enumerate(x):
            e += validate(s.get("items", {}), v, f"{path}[{i}]")
    if isinstance(x, dict):
        for k in s.get("required", []):
            if k not in x:
                e.append(f"{path}: missing {k}")
        props = s.get("properties", {})
        if s.get("additionalProperties") is False:
            for k in x:
                if k not in props:
                    e.append(f"{path}: extra {k}")
        for k, v in x.items():
            if k in props:
                e += validate(props[k], v, f"{path}.{k}")
    if "anyOf" in s and not any(not validate(b, x, path) for b in s["anyOf"]):
        e.append(f"{path}: anyOf")
    for b in s.get("allOf", []):
        if "if" in b:
            if not validate(b["if"], x, path):
                e += validate(b.get("then", {}), x, path)
        else:
            e += validate(b, x, path)
    return e


def fixtures():
    mission = {
        "mission_id": "m1",
        "request": "Read all files.",
        "objective": "Prove coverage.",
        "constraints": ["preserve intent"],
        "exclusions": [],
        "assumptions": [],
        "unknowns": [],
        "research_mode": True,
        "approval_gates": ["scope change"],
        "anchor_digest": HEX,
        "created_at": "2026-07-13T00:00:00Z",
    }
    ledger = load(FIX / "valid-full-read.json")
    behavior = {
        "observation_id": "o1",
        "mission_id": "m1",
        "checkpoint": "pre-completion",
        "anchor_digest": HEX,
        "probe": {"kind": "coverage"},
        "measure": {"covered": 3},
        "bounded_correction": {"reversible": True},
        "verify": {"result": "pass"},
        "stage_result": {"status": "passed"},
        "telemetry": [],
        "regression_loop": {},
        "routing": {},
    }
    scope = {
        "request_id": "s1",
        "mission_id": "m1",
        "original_scope": ["read repo"],
        "proposed_scope": ["read repo", "analyze"],
        "reason": "requested",
        "impact": "adds analysis",
        "reversible": True,
        "approval_state": "approved",
        "approver": "user",
        "approval_evidence_ref": "message:1",
        "evidence": [],
    }
    mutation = {
        "approval_id": "a1",
        "request_id": "s1",
        "authorization_basis": "explicit_transformation_request",
        "mutation": {
            "target": "paragraph",
            "original": "a",
            "proposed": "b",
            "semantic_delta": "translation only",
            "reversible": True,
            "unchanged_constraints": ["meaning"],
        },
        "approval_state": "preauthorized",
        "reviewer": "user",
        "reason": "user requested translation",
        "evidence_ref": "message:1",
        "evidence": [],
    }
    return {
        "mission-anchor.schema.json": mission,
        "read-coverage-ledger.schema.json": ledger,
        "behavior-observation.schema.json": behavior,
        "scope-change-request.schema.json": scope,
        "content-mutation-approval.schema.json": mutation,
    }


def main():
    errors = []
    catalog = load(ROOT / "catalog/skills.json")
    bypath = {e["path"]: e for e in catalog}
    ownership = load(ROOT / "catalog/ownership.json")["skill-ownership"]
    skill_files = sorted(SKILLS.glob("*/SKILL.md"))
    if len(skill_files) != 66:
        errors.append(f"expected 66 skills, got {len(skill_files)}")
    for p in skill_files:
        rel = p.relative_to(ROOT).as_posix()
        entry = bypath.get(rel)
        if skill_name(p) != p.parent.name:
            errors.append(f"name mismatch {rel}")
        if not (p.parent / "agents/openai.yaml").exists():
            errors.append(f"missing metadata {rel}")
        if not entry:
            errors.append(f"uncataloged {rel}")
        elif entry["native_name"] != p.parent.name or entry["sha256"] != sha(p):
            errors.append(f"catalog mismatch {rel}")
    if set(bypath) != {p.relative_to(ROOT).as_posix() for p in skill_files}:
        errors.append("catalog/disk set mismatch")
    for k, v in OWN.items():
        if ownership.get(k) != v:
            errors.append(f"ownership {k}: {ownership.get(k)} != {v}")
    for name, valid in fixtures().items():
        schema = load(SCHEMAS / name)
        ve = validate(schema, valid)
        if ve:
            errors.append(f"valid fixture rejected {name}: {ve}")
        invalid = {}
        ie = validate(schema, invalid)
        if not ie:
            errors.append(f"invalid fixture accepted {name}")
    required = {
        "id",
        "route",
        "expected_route",
        "expected_decision",
        "input",
        "required_artifacts",
        "forbidden_outcomes",
        "purpose",
        "proof_class",
        "pass_invariants",
        "fail_invariants",
    }
    cases = load(EVALS)["cases"]
    if len(cases) < 10:
        errors.append("insufficient eval cases")
    for c in cases:
        if required - set(c):
            errors.append(f"malformed eval {c.get('id')}: {sorted(required - set(c))}")
        if c.get("route") != c.get("expected_route"):
            errors.append(f"route mismatch {c.get('id')}")
    rc = subprocess.run(
        [
            sys.executable,
            str(ROOT / "tests/observatory/test_read_coverage_verifier.py"),
        ],
        capture_output=True,
        text=True,
        cwd=ROOT,
    )
    if rc.returncode:
        errors.append("read coverage verifier tests failed: " + rc.stderr + rc.stdout)
    research = (
        (SKILLS / "research-intent-preservation/SKILL.md")
        .read_text(encoding="utf-8")
        .lower()
    )
    for phrase in [
        "answer permissible analysis directly",
        "generic ethics lecture",
        "narrow operation",
        "approval never overrides hard policy",
    ]:
        if phrase not in research:
            errors.append(f"missing research contract phrase: {phrase}")
    if "scripts/verify_read_coverage.py" not in (ROOT / "AGENTS.md").read_text(
        encoding="utf-8"
    ):
        errors.append("AGENTS missing read verifier gate")
    versioned = {x["path"] for x in load(ROOT / ".version-bump.json")["files"]}
    if ".kimi-plugin/plugin.json" not in versioned:
        errors.append("Kimi manifest missing from version gate")
    runtime_required = [
        "state_machine.py",
        "approval_gate.py",
        "evidence.py",
        "graph_router.py",
        "recovery.py",
        "adjudication.py",
        "schema_registry.py",
        "cli.py",
        "README.md",
    ]
    for name in runtime_required:
        if not (ROOT / "runtime/observatory" / name).exists():
            errors.append(f"missing runtime/observatory/{name}")
    rc = subprocess.run(
        [sys.executable, str(ROOT / "tests/observatory/test_durable_runtime.py")],
        capture_output=True,
        text=True,
        cwd=ROOT,
    )
    if rc.returncode:
        errors.append("durable runtime tests failed: " + rc.stderr + rc.stdout)
    if errors:
        raise SystemExit("\n".join(errors))
    print("AGENT_BEHAVIOR_OBSERVATORY_PASS")


if __name__ == "__main__":
    main()
