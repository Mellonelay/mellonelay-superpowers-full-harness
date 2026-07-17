#!/usr/bin/env python3
from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
from collections import Counter
from pathlib import Path
from typing import Any

from jsonschema import Draft202012Validator

EXPECTED_COUNTS = {
    "eligible": 152,
    "manual_review": 77,
    "quarantined": 21,
    "local_authority_alias": 7,
}
EXPECTED_ALIASES = {
    "brainstorming",
    "receiving-code-review",
    "requesting-code-review",
    "subagent-driven-development",
    "systematic-debugging",
    "verification-before-completion",
    "writing-plans",
}
SOURCE_COMMIT = "34429a82c37a2105d9a3802052d88850a3eb2790"


def load_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def write_json(path: Path, value: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def validate_schema(name: str, value: Any, schema: Any, errors: list[str]) -> None:
    validator = Draft202012Validator(schema)
    for error in sorted(validator.iter_errors(value), key=lambda item: list(item.absolute_path)):
        location = "/".join(str(part) for part in error.absolute_path) or "$"
        errors.append(f"{name}:{location}: {error.message}")


def source_head(root: Path) -> str:
    return subprocess.check_output(
        ["git", "-C", str(root), "rev-parse", "HEAD"], text=True
    ).strip()


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--registry", type=Path, required=True)
    parser.add_argument("--policy", type=Path, required=True)
    parser.add_argument("--schemas", type=Path, required=True)
    parser.add_argument("--core-catalog", type=Path, required=True)
    parser.add_argument("--provenance", type=Path, required=True)
    parser.add_argument("--vibe-root", type=Path)
    parser.add_argument("--repository-root", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--output-dir", type=Path, required=True)
    args = parser.parse_args()

    errors: list[str] = []
    registry = load_json(args.registry)
    policy = load_json(args.policy)
    provenance = load_json(args.provenance)
    core = load_json(args.core_catalog)
    registry_schema = load_json(args.schemas / "external-skill-registry.schema.json")
    record_schema = load_json(args.schemas / "external-skill-record.schema.json")
    policy_schema = load_json(args.schemas / "external-skill-policy.schema.json")

    validate_schema("registry", registry, registry_schema, errors)
    validate_schema("policy", policy, policy_schema, errors)
    records = registry.get("records", []) if isinstance(registry, dict) else []
    if isinstance(records, list):
        for index, record in enumerate(records):
            validate_schema(f"record[{index}]", record, record_schema, errors)
    else:
        errors.append("registry records are not a list")
        records = []

    core_ids = {
        str(item.get("id")) for item in core if isinstance(item, dict) and item.get("id")
    }
    if len(core) != 51 or len(core_ids) != 51:
        errors.append(f"core catalog must contain 51 unique skills, got {len(core_ids)}")

    ids = [record.get("id") for record in records if isinstance(record, dict)]
    skill_ids = [record.get("skill_id") for record in records if isinstance(record, dict)]
    paths = [record.get("source", {}).get("path") for record in records if isinstance(record, dict)]
    if len(ids) != len(set(ids)):
        errors.append("external record IDs are not unique")
    if len(skill_ids) != len(set(skill_ids)):
        errors.append("external skill IDs are not unique")
    if len(paths) != len(set(paths)):
        errors.append("external source paths are not unique")

    counts = Counter(str(record.get("status")) for record in records if isinstance(record, dict))
    if dict(counts) != EXPECTED_COUNTS:
        errors.append(f"external status counts mismatch: {dict(counts)}")

    aliases = {
        str(record.get("skill_id"))
        for record in records
        if isinstance(record, dict) and record.get("status") == "local_authority_alias"
    }
    if aliases != EXPECTED_ALIASES:
        errors.append(f"local authority aliases mismatch: {sorted(aliases)}")

    policy_by_status = policy.get("status_policy", {}) if isinstance(policy, dict) else {}
    for record in records:
        if not isinstance(record, dict):
            continue
        skill_id = str(record.get("skill_id"))
        status = str(record.get("status"))
        expected = policy_by_status.get(status)
        selection = record.get("selection_policy", {})
        body = record.get("body_loading", {})
        if not isinstance(expected, dict):
            errors.append(f"{skill_id}: missing status policy for {status}")
            continue
        for source_key, record_key in {
            "selection_allowed": "selection_allowed",
            "explicit_approval_required": "explicit_approval_required",
            "execution_allowed_after_approval": "execution_allowed_after_approval",
        }.items():
            if selection.get(record_key) != expected.get(source_key):
                errors.append(f"{skill_id}: {record_key} disagrees with status policy")
        if body.get("load_after_selection") != expected.get("body_loading_allowed_after_selection"):
            errors.append(f"{skill_id}: body loading disagrees with status policy")
        eligible = status == "eligible"
        if selection.get("sandbox_required") is not eligible:
            errors.append(f"{skill_id}: sandbox invariant mismatch")
        if selection.get("verification_required") is not eligible:
            errors.append(f"{skill_id}: verification invariant mismatch")
        if selection.get("quorum_required") is not eligible:
            errors.append(f"{skill_id}: Quorum invariant mismatch")
        if body.get("mode") != ("verified_external_root" if eligible else "disabled"):
            errors.append(f"{skill_id}: body-loading mode mismatch")
        alias_target = record.get("alias_target")
        if status == "local_authority_alias":
            if alias_target not in core_ids or alias_target != skill_id:
                errors.append(f"{skill_id}: invalid local authority alias target {alias_target!r}")
        elif alias_target is not None:
            errors.append(f"{skill_id}: non-alias record has alias target")
        best_local = record.get("local_routing", {}).get("best_local_id")
        if best_local not in core_ids:
            errors.append(f"{skill_id}: unknown best local route {best_local!r}")
        source = record.get("source", {})
        if source.get("sha256") != body.get("expected_sha256"):
            errors.append(f"{skill_id}: body/source hash mismatch")
        authority = record.get("authority", {})
        if any(authority.get(key) is not False for key in (
            "may_self_route", "may_self_approve", "may_execute_directly", "may_self_complete"
        )):
            errors.append(f"{skill_id}: external authority bypass enabled")

    expected_provenance_hash = hashlib.sha256(args.registry.read_bytes()).hexdigest()
    if provenance.get("registry_sha256") != expected_provenance_hash:
        errors.append("provenance registry SHA-256 mismatch")
    if provenance.get("record_count") != 257 or provenance.get("status_counts") != EXPECTED_COUNTS:
        errors.append("provenance counts mismatch")
    if provenance.get("source_bodies_vendored") is not False:
        errors.append("provenance claims source bodies are vendored")

    vendored_root = args.repository_root / "external-skills/vibe/skills"
    if vendored_root.exists() and any(vendored_root.rglob("SKILL.md")):
        errors.append("Vibe source bodies were vendored into the core repository")

    source_verified = 0
    if args.vibe_root is not None:
        if source_head(args.vibe_root) != SOURCE_COMMIT:
            errors.append("Vibe source root is not pinned to the approved commit")
        dirty = subprocess.check_output(
            ["git", "-C", str(args.vibe_root), "status", "--porcelain"], text=True
        ).strip()
        if dirty:
            errors.append("Vibe source root is dirty")
        resolved_root = args.vibe_root.resolve()
        for record in records:
            source = record.get("source", {})
            candidate = (args.vibe_root / str(source.get("path", ""))).resolve()
            try:
                candidate.relative_to(resolved_root)
            except ValueError:
                errors.append(f"{record.get('skill_id')}: source path escapes Vibe root")
                continue
            if not candidate.is_file() or candidate.is_symlink():
                errors.append(f"{record.get('skill_id')}: source file missing or symlinked")
                continue
            if sha256(candidate) != source.get("sha256"):
                errors.append(f"{record.get('skill_id')}: source file SHA-256 mismatch")
                continue
            if candidate.stat().st_size != source.get("size"):
                errors.append(f"{record.get('skill_id')}: source file size mismatch")
                continue
            source_verified += 1

    summary = {
        "schema_version": 1,
        "passed": not errors,
        "errors": errors,
        "core_skill_count": len(core_ids),
        "external_record_count": len(records),
        "status_counts": dict(counts),
        "alias_count": len(aliases),
        "source_verified_count": source_verified,
        "registry_sha256": hashlib.sha256(args.registry.read_bytes()).hexdigest(),
        "provenance_sha256": hashlib.sha256(args.provenance.read_bytes()).hexdigest(),
        "policy_sha256": hashlib.sha256(args.policy.read_bytes()).hexdigest(),
        "source_bodies_vendored": False,
    }
    plugin_eval = {
        "schema_version": 1,
        "checks": [
            {
                "id": "vibe-governed-external-registry",
                "status": "pass" if summary["passed"] else "fail",
                "evidence": "summary.json",
            }
        ],
        "metrics": [
            {"id": "vibe-external-records", "value": len(records)},
            {"id": "vibe-external-eligible", "value": counts.get("eligible", 0)},
            {"id": "vibe-external-manual-review", "value": counts.get("manual_review", 0)},
            {"id": "vibe-external-quarantined", "value": counts.get("quarantined", 0)},
            {"id": "vibe-external-local-aliases", "value": counts.get("local_authority_alias", 0)},
            {"id": "vibe-external-core-skills", "value": len(core_ids)},
            {"id": "vibe-external-source-files-verified", "value": source_verified},
            {"id": "vibe-external-errors", "value": len(errors)},
        ],
    }
    write_json(args.output_dir / "summary.json", summary)
    write_json(args.output_dir / "plugin-eval.json", plugin_eval)
    print(json.dumps(summary, sort_keys=True))
    return 0 if summary["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
