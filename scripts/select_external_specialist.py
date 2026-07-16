#!/usr/bin/env python3
from __future__ import annotations

import argparse
import hashlib
import json
import re
from pathlib import Path
from typing import Any


def tokenize(value: str) -> set[str]:
    return {token for token in re.findall(r"[a-z0-9]+", value.casefold()) if len(token) >= 2}


def load_registry(path: Path) -> dict[str, Any]:
    value = json.loads(path.read_text(encoding="utf-8"))
    if value.get("schema_version") != 1 or not isinstance(value.get("records"), list):
        raise ValueError("Unsupported external registry")
    return value


def choose_record(registry: dict[str, Any], *, query: str | None, skill_id: str | None) -> tuple[dict[str, Any], float]:
    records = registry["records"]
    by_id = {record["id"]: record for record in records}
    if skill_id:
        if skill_id not in by_id:
            raise ValueError(f"Unknown external skill: {skill_id}")
        return by_id[skill_id], 1.0
    if not query:
        raise ValueError("Either --query or --skill-id is required")
    query_tokens = tokenize(query)
    if not query_tokens:
        raise ValueError("Query has no searchable tokens")
    scored: list[tuple[float, str, dict[str, Any]]] = []
    for record in records:
        text = " ".join([record["id"], record.get("name", ""), record.get("description", ""), " ".join(record.get("categories", []))])
        candidate_tokens = tokenize(text)
        overlap = len(query_tokens & candidate_tokens)
        if overlap:
            score = overlap / len(query_tokens) + overlap / max(len(candidate_tokens), 1)
            scored.append((score, record["id"].casefold(), record))
    if not scored:
        raise ValueError("No external specialist matches the query")
    score, _, record = max(scored, key=lambda item: (item[0], item[1]))
    return record, round(score, 8)


def verify_body(record: dict[str, Any], vibe_root: Path) -> dict[str, Any]:
    source = record["source"]
    path = vibe_root / source["path"]
    if not path.is_file():
        raise ValueError(f"Missing selected skill body: {path}")
    raw = path.read_bytes()
    actual = hashlib.sha256(raw).hexdigest()
    if actual != source["sha256"]:
        raise ValueError(f"Selected skill body hash mismatch: {source['sha256']} != {actual}")
    return {"path": source["path"], "sha256": actual, "bytes": len(raw), "verified": True}


def build_decision(record: dict[str, Any], *, score: float, approved: bool, vibe_root: Path | None) -> dict[str, Any]:
    status = record["status"]
    decision: dict[str, Any] = {
        "schema_version": 1,
        "skill_id": record["id"],
        "registry_status": status,
        "match_score": score,
        "core_authority_preserved": True,
        "execution_authority": record["execution_authority"],
        "network_default": record["network_default"],
        "source": record["source"],
    }
    if status == "local_authority_alias":
        decision.update({"decision": "route_to_core", "local_skill_id": record["local_authority_alias"], "body_loaded": False})
        return decision
    if status in {"manual_review", "quarantined"}:
        decision.update({"decision": "blocked", "reason": status, "body_loaded": False})
        return decision
    if status != "eligible":
        raise ValueError(f"Unknown registry status: {status}")
    if not approved:
        decision.update({"decision": "approval_required", "body_loaded": False, "sandbox_required": True})
        return decision
    if vibe_root is None:
        raise ValueError("--approved requires --vibe-root for hash verification")
    decision.update({
        "decision": "binding_ready",
        "body_loaded": True,
        "body_verification": verify_body(record, vibe_root),
        "sandbox_required": True,
        "execution_route": ["kernel-capability-router", "risk-approval-policy", "Execution Fabric", "selected-external-specialist", "Graphify/Agnix", "Quorum", "completion-gate"],
    })
    return decision


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--registry", type=Path, required=True)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--query")
    group.add_argument("--skill-id")
    parser.add_argument("--approved", action="store_true")
    parser.add_argument("--vibe-root", type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    registry = load_registry(args.registry)
    record, score = choose_record(registry, query=args.query, skill_id=args.skill_id)
    decision = build_decision(record, score=score, approved=args.approved, vibe_root=args.vibe_root)
    rendered = json.dumps(decision, indent=2, sort_keys=True) + "\n"
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(rendered, encoding="utf-8")
    print(rendered, end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
