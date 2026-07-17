#!/usr/bin/env python3
from __future__ import annotations

import argparse
import hashlib
import json
import re
import subprocess
from pathlib import Path
from typing import Any

from jsonschema import Draft202012Validator

AUTHORITY = {
    "routing": "kernel-capability-router",
    "approval": "local-approval-gate",
    "execution": "execution-fabric",
    "verification": "claim-verification",
    "completion": "quorum",
}


def load_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def write_json(path: Path, value: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def canonical_json(value: Any) -> str:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def sha256_json(value: Any) -> str:
    return hashlib.sha256(canonical_json(value).encode("utf-8")).hexdigest()


def approval_binding(
    *,
    registry: dict[str, Any],
    policy: dict[str, Any],
    core_route_sha256: str,
    query: str,
    record: dict[str, Any],
) -> dict[str, Any]:
    return {
        "core_route_sha256": core_route_sha256,
        "registry_sha256": sha256_json(registry),
        "policy_sha256": sha256_json(policy),
        "policy_id": policy["policy_id"],
        "query": query,
        "selected_id": record["id"],
        "source_repository": policy["source_repository"],
        "source_commit": policy["source_commit"],
        "body_sha256": record["body_loading"]["expected_sha256"],
    }


def validate_approval(
    approval: dict[str, Any] | None, expected: dict[str, Any]
) -> tuple[bool, str]:
    if approval is None:
        return False, "external_explicit_approval_required"
    if approval.get("state") != "approved":
        return False, "external_approval_not_active"
    if approval.get("binding") != expected:
        return False, "external_approval_binding_mismatch"
    approval_id = approval.get("approval_id")
    if not isinstance(approval_id, str) or not approval_id:
        return False, "external_approval_id_invalid"
    return True, "explicit_approval_verified"


def tokens(value: str) -> set[str]:
    return {
        token.casefold()
        for token in re.findall(r"[A-Za-z0-9][A-Za-z0-9_-]{1,63}", value)
        if len(token) >= 2
    }


def score(record: dict[str, Any], query_tokens: set[str]) -> float:
    if not query_tokens:
        return 0.0
    fields = {
        "skill_id": (tokens(str(record.get("skill_id", ""))), 5.0),
        "name": (tokens(str(record.get("name", ""))), 4.0),
        "description": (tokens(str(record.get("description", ""))), 2.0),
        "categories": (
            tokens(" ".join(record.get("classification", {}).get("categories", []))),
            3.0,
        ),
    }
    total = 0.0
    for field_tokens, weight in fields.values():
        total += weight * len(query_tokens.intersection(field_tokens))
    return total


def candidate_view(record: dict[str, Any], value: float) -> dict[str, Any]:
    return {
        "id": record["id"],
        "name": record["name"],
        "status": record["status"],
        "score": value,
        "risk_score": record["classification"]["risk_score"],
        "categories": record["classification"]["categories"],
    }


def verified_source(
    record: dict[str, Any], vibe_root: Path, source_commit: str
) -> tuple[Path, str]:
    head = subprocess.check_output(
        ["git", "-C", str(vibe_root), "rev-parse", "HEAD"], text=True
    ).strip()
    if head != source_commit:
        raise ValueError("vibe_source_commit_mismatch")
    dirty = subprocess.check_output(
        ["git", "-C", str(vibe_root), "status", "--porcelain"], text=True
    ).strip()
    if dirty:
        raise ValueError("vibe_source_checkout_dirty")
    root = vibe_root.resolve()
    path = (vibe_root / record["body_loading"]["path"]).resolve()
    try:
        path.relative_to(root)
    except ValueError as exc:
        raise ValueError("vibe_source_path_escape") from exc
    if not path.is_file() or path.is_symlink():
        raise ValueError("vibe_source_file_missing_or_symlinked")
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    if digest != record["body_loading"]["expected_sha256"]:
        raise ValueError("vibe_source_file_hash_mismatch")
    return path, digest


def route(
    *,
    registry: dict[str, Any],
    policy: dict[str, Any],
    core_route_sha256: str,
    query: str,
    select_id: str | None,
    approval: dict[str, Any] | None,
    vibe_root: Path | None,
    body_output: Path | None,
    max_results: int,
) -> dict[str, Any]:
    records = registry["records"]
    query_tokens = tokens(query)
    ranked = sorted(
        ((score(record, query_tokens), record) for record in records),
        key=lambda item: (-item[0], item[1]["skill_id"].casefold()),
    )
    candidates = [candidate_view(record, value) for value, record in ranked[:max_results]]
    approval_id = approval.get("approval_id") if approval else None
    approval_state = approval.get("state") if approval else None
    request_material = canonical_json(
        {
            "query": query,
            "select_id": select_id,
            "approval_sha256": sha256_json(approval) if approval else None,
            "core_route_sha256": core_route_sha256,
        }
    ).encode("utf-8")
    result: dict[str, Any] = {
        "schema_version": 1,
        "request_id": "external-route-" + hashlib.sha256(request_material).hexdigest()[:24],
        "core_route_sha256": core_route_sha256,
        "registry_sha256": sha256_json(registry),
        "policy_sha256": sha256_json(policy),
        "query": query,
        "decision": "discovery",
        "reason_codes": ["external_metadata_discovery_only"],
        "selected_id": None,
        "selected_status": None,
        "alias_target": None,
        "approval_id": approval_id,
        "approval_state": approval_state,
        "approval_binding": None,
        "source_verified": False,
        "body_loaded": False,
        "body_sha256": None,
        "candidates": candidates,
        "authority": dict(AUTHORITY),
    }
    if (
        registry.get("source_repository") != policy.get("source_repository")
        or registry.get("source_commit") != policy.get("source_commit")
    ):
        result["decision"] = "denied"
        result["reason_codes"] = ["external_registry_policy_mismatch"]
        return result
    if select_id is None:
        return result

    by_id = {record["id"]: record for record in records}
    selected = by_id.get(select_id)
    result["selected_id"] = select_id
    if selected is None:
        result["decision"] = "denied"
        result["reason_codes"] = ["external_record_not_found"]
        return result
    status = selected["status"]
    result["selected_status"] = status
    result["alias_target"] = selected["alias_target"]
    if status == "local_authority_alias":
        result["decision"] = "local_alias"
        result["reason_codes"] = ["local_authority_alias_required"]
        return result
    if status == "manual_review":
        result["decision"] = "denied"
        result["reason_codes"] = ["external_record_requires_manual_review"]
        return result
    if status == "quarantined":
        result["decision"] = "denied"
        result["reason_codes"] = ["external_record_quarantined"]
        return result
    if status != "eligible":
        result["decision"] = "denied"
        result["reason_codes"] = ["external_record_unknown_status"]
        return result

    expected = approval_binding(
        registry=registry,
        policy=policy,
        core_route_sha256=core_route_sha256,
        query=query,
        record=selected,
    )
    result["approval_binding"] = expected
    approved, approval_reason = validate_approval(approval, expected)
    if not approved:
        result["decision"] = "denied"
        result["reason_codes"] = [approval_reason]
        return result
    if vibe_root is None:
        result["decision"] = "denied"
        result["reason_codes"] = ["verified_vibe_source_root_required"]
        return result
    try:
        path, digest = verified_source(selected, vibe_root, policy["source_commit"])
    except (OSError, subprocess.CalledProcessError, ValueError) as exc:
        result["decision"] = "denied"
        result["reason_codes"] = [str(exc) or "vibe_source_verification_failed"]
        return result
    result["source_verified"] = True
    result["body_sha256"] = digest
    if body_output is not None:
        body_output.parent.mkdir(parents=True, exist_ok=True)
        body_output.write_bytes(path.read_bytes())
        result["body_loaded"] = True
    result["decision"] = "selected"
    result["reason_codes"] = [
        "external_record_eligible",
        approval_reason,
        "version_bound_approval_verified",
        "pinned_source_verified",
        "execution_fabric_required",
        "verification_and_quorum_required",
    ]
    return result


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--registry", type=Path, required=True)
    parser.add_argument("--policy", type=Path, required=True)
    parser.add_argument("--route-schema", type=Path, required=True)
    parser.add_argument("--core-route-sha256", required=True)
    parser.add_argument("--query", required=True)
    parser.add_argument("--select-id")
    parser.add_argument("--approval", type=Path)
    parser.add_argument("--vibe-root", type=Path)
    parser.add_argument("--body-output", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--max-results", type=int, default=10)
    args = parser.parse_args()
    if args.max_results < 1 or args.max_results > 50:
        raise SystemExit("max-results must be between 1 and 50")
    registry = load_json(args.registry)
    policy = load_json(args.policy)
    approval = load_json(args.approval) if args.approval else None
    result = route(
        registry=registry,
        policy=policy,
        core_route_sha256=args.core_route_sha256,
        query=args.query,
        select_id=args.select_id,
        approval=approval,
        vibe_root=args.vibe_root,
        body_output=args.body_output,
        max_results=args.max_results,
    )
    schema = load_json(args.route_schema)
    errors = list(Draft202012Validator(schema).iter_errors(result))
    if errors:
        raise SystemExit("; ".join(error.message for error in errors))
    write_json(args.output, result)
    print(json.dumps(result, sort_keys=True))
    return 0 if result["decision"] in {"discovery", "selected", "local_alias"} else 2


if __name__ == "__main__":
    raise SystemExit(main())
