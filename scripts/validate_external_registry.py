#!/usr/bin/env python3
from __future__ import annotations

import argparse
import hashlib
import importlib
import json
import re
from collections import Counter
from pathlib import Path
from typing import Any

EXPECTED_COUNTS = {"eligible": 152, "manual_review": 77, "quarantined": 21, "local_authority_alias": 7}
EXPECTED_SYSTEMS = {"serf", "gauntlet", "wandr", "lobehub", "nanobot"}
HEX64 = re.compile(r"^[0-9a-f]{64}$")


def load(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def fail(message: str) -> None:
    raise SystemExit(f"FAIL: {message}")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--registry", type=Path, required=True)
    parser.add_argument("--policy", type=Path, required=True)
    parser.add_argument("--systems", type=Path, required=True)
    parser.add_argument("--core-catalog", type=Path, required=True)
    parser.add_argument("--repo-root", type=Path, default=Path("."))
    parser.add_argument("--vibe-root", type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()

    registry = load(args.registry)
    policy = load(args.policy)
    systems = load(args.systems)
    core = load(args.core_catalog)
    if len(core) != 51:
        fail(f"core skill count drifted to {len(core)}")
    core_ids = {entry["id"] for entry in core}
    if len(core_ids) != 51:
        fail("core catalog has duplicate IDs")

    records = registry.get("records")
    if not isinstance(records, list) or len(records) != 257:
        fail("external registry must contain exactly 257 records")
    ids = [record.get("id") for record in records]
    if len(set(ids)) != 257:
        fail("external registry IDs are not unique")
    counts = Counter(record.get("status") for record in records)
    if dict(counts) != EXPECTED_COUNTS:
        fail(f"classification counts mismatch: {dict(counts)}")

    aliases: set[str] = set()
    pilot_count = 0
    for record in records:
        status = record["status"]
        source = record.get("source", {})
        if source.get("commit") != registry["source"]["commit"]:
            fail(f"{record['id']}: source commit drift")
        if not HEX64.fullmatch(str(source.get("sha256", ""))):
            fail(f"{record['id']}: missing source SHA-256")
        if record.get("network_default") != "deny":
            fail(f"{record['id']}: network default must be deny")
        if status == "eligible":
            if not record.get("selection_allowed") or not record.get("body_load_allowed"):
                fail(f"{record['id']}: eligible record is not selectable")
            if not record.get("approval_required") or not record.get("sandbox_required"):
                fail(f"{record['id']}: eligible record lacks approval/sandbox gate")
            if record.get("execution_authority") != "execution-fabric-only":
                fail(f"{record['id']}: invalid execution authority")
        elif status == "local_authority_alias":
            target = record.get("local_authority_alias")
            if target not in core_ids:
                fail(f"{record['id']}: alias target is not a core skill")
            aliases.add(record["id"])
            if record.get("body_load_allowed") or record.get("selection_allowed"):
                fail(f"{record['id']}: alias must not load external body")
        else:
            if record.get("body_load_allowed") or record.get("selection_allowed"):
                fail(f"{record['id']}: blocked status exposes body selection")
            if record.get("execution_authority") != "none":
                fail(f"{record['id']}: blocked status has execution authority")
        if record.get("pilot_eligible"):
            pilot_count += 1
            if status != "eligible" or record.get("risk_score") != 0 or record.get("risk_flags"):
                fail(f"{record['id']}: invalid pilot eligibility")
        if args.vibe_root:
            path = args.vibe_root / source["path"]
            if not path.is_file() or hashlib.sha256(path.read_bytes()).hexdigest() != source["sha256"]:
                fail(f"{record['id']}: source body missing or mismatched")

    expected_aliases = {"brainstorming", "receiving-code-review", "requesting-code-review", "subagent-driven-development", "systematic-debugging", "verification-before-completion", "writing-plans"}
    if aliases != expected_aliases:
        fail(f"local alias set mismatch: {sorted(aliases)}")
    if policy.get("core_authority_immutable") is not True:
        fail("external policy does not preserve core authority")

    system_records = systems.get("systems")
    if not isinstance(system_records, list) or {record.get("id") for record in system_records} != EXPECTED_SYSTEMS:
        fail("external system set mismatch")
    for system in system_records:
        if system.get("authority") not in {"none", "execution-fabric-only"}:
            fail(f"{system['id']}: invalid authority")
        if system.get("self_routing") is not False:
            fail(f"{system['id']}: self-routing must be false")
        for path_text in system.get("required_paths", []):
            if not (args.repo_root / path_text).exists():
                fail(f"{system['id']}: missing required path {path_text}")
        if system.get("python_module"):
            importlib.import_module(system["python_module"])

    result = {
        "status": "PASS",
        "core_skills": 51,
        "external_records": 257,
        "classification_counts": EXPECTED_COUNTS,
        "pilot_eligible": pilot_count,
        "external_systems": sorted(EXPECTED_SYSTEMS),
        "single_execution_authority": "Execution Fabric",
        "core_authority_preserved": True,
    }
    rendered = json.dumps(result, indent=2, sort_keys=True) + "\n"
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(rendered, encoding="utf-8")
    print(rendered, end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
