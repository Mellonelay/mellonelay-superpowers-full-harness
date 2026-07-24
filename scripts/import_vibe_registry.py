#!/usr/bin/env python3
from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
import tarfile
from pathlib import Path, PurePosixPath
from typing import Any

SOURCE_REPOSITORY = "foryourhealth111-pixel/Vibe-Skills"
SOURCE_COMMIT = "34429a82c37a2105d9a3802052d88850a3eb2790"
ARCHIVE_SHA256 = "b5477aab5f5b21610169fd0e726c3c4fd87421e55c015ef4d5a2bcb957291c42"
DECISION_TO_STATUS = {
    "candidate-add-specialist": "eligible",
    "review": "manual_review",
    "quarantine-manual-review": "quarantined",
    "keep-local-authority": "local_authority_alias",
}
EXPECTED_COUNTS = {
    "eligible": 152,
    "manual_review": 77,
    "quarantined": 21,
    "local_authority_alias": 7,
}
AUTHORITY = {
    "routing": "kernel-capability-router",
    "approval": "local-approval-gate",
    "execution": "execution-fabric",
    "verification": "claim-verification",
    "completion": "quorum",
}


def sha256_bytes(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest()


def write_json(path: Path, value: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    payload = (json.dumps(value, indent=2, sort_keys=True, ensure_ascii=False) + "\n").encode("utf-8")
    path.write_bytes(payload)


def archive_json(archive: Path, basename: str) -> Any:
    matches = []
    with tarfile.open(archive, mode="r:gz") as stream:
        for member in stream.getmembers():
            path = PurePosixPath(member.name)
            if member.isfile() and path.name == basename:
                matches.append(member)
        if len(matches) != 1:
            raise SystemExit(f"expected one {basename} in archive, found {len(matches)}")
        extracted = stream.extractfile(matches[0])
        if extracted is None:
            raise SystemExit(f"unable to read {matches[0].name}")
        return json.loads(extracted.read().decode("utf-8"))


def unquote(value: str) -> str:
    value = value.strip()
    if len(value) >= 2 and value[0] == value[-1] and value[0] in {"'", '"'}:
        return value[1:-1]
    return value


def parse_frontmatter(raw: bytes, fallback_name: str) -> tuple[str, str]:
    text = raw.decode("utf-8-sig")
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return fallback_name, fallback_name
    end = None
    for index in range(1, len(lines)):
        if lines[index].strip() == "---":
            end = index
            break
    if end is None:
        return fallback_name, fallback_name
    fields: dict[str, str] = {}
    index = 1
    while index < end:
        line = lines[index]
        if not line or line[0].isspace() or ":" not in line:
            index += 1
            continue
        key, value = line.split(":", 1)
        key = key.strip()
        value = value.strip()
        if value in {">", ">-", "|", "|-"}:
            chunks = []
            index += 1
            while index < end and (not lines[index] or lines[index][0].isspace()):
                chunks.append(lines[index].strip())
                index += 1
            fields[key] = " ".join(chunk for chunk in chunks if chunk).strip()
            continue
        fields[key] = unquote(value)
        index += 1
    name = fields.get("name") or fallback_name
    description = fields.get("description") or name
    return name.strip(), description.strip()


def source_tree(vibe_root: Path) -> str:
    return subprocess.check_output(
        ["git", "-C", str(vibe_root), "rev-parse", "HEAD^{tree}"], text=True
    ).strip()


def source_commit(vibe_root: Path) -> str:
    return subprocess.check_output(
        ["git", "-C", str(vibe_root), "rev-parse", "HEAD"], text=True
    ).strip()


def index_by(items: list[dict[str, Any]], key: str) -> dict[str, dict[str, Any]]:
    output: dict[str, dict[str, Any]] = {}
    for item in items:
        value = str(item.get(key, ""))
        if not value or value in output:
            raise SystemExit(f"missing or duplicate {key}: {value!r}")
        output[value] = item
    return output


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--archive", type=Path, required=True)
    parser.add_argument("--vibe-root", type=Path, required=True)
    parser.add_argument("--registry-output", type=Path, required=True)
    parser.add_argument("--provenance-output", type=Path, required=True)
    args = parser.parse_args()

    if sha256_bytes(args.archive.read_bytes()) != ARCHIVE_SHA256:
        raise SystemExit("Phase 10 archive hash mismatch")
    if source_commit(args.vibe_root) != SOURCE_COMMIT:
        raise SystemExit("Vibe source commit mismatch")
    if subprocess.check_output(
        ["git", "-C", str(args.vibe_root), "status", "--porcelain"], text=True
    ).strip():
        raise SystemExit("Vibe source checkout is dirty")

    adoption = archive_json(args.archive, "vibe-adoption-decisions.json")
    frontier = archive_json(args.archive, "vibe-to-frontier-node-map.json")
    routing = archive_json(args.archive, "vibe-to-local-51-routing.json")
    quarantine = archive_json(args.archive, "quarantine-registry-final.json")

    adoption_items = adoption.get("items", [])
    frontier_items = frontier.get("mappings", [])
    routing_items = routing.get("all_similarity_routes", [])
    exact_overlaps = routing.get("exact_overlaps", [])
    if not all(isinstance(value, list) for value in (adoption_items, frontier_items, routing_items, exact_overlaps)):
        raise SystemExit("Phase 10 Vibe evidence has malformed list fields")

    adoption_by = index_by(adoption_items, "skill_id")
    frontier_by = index_by(frontier_items, "skill_id")
    routing_by = index_by(routing_items, "vibe_id")
    alias_by = index_by(exact_overlaps, "vibe_id")
    quarantine_ids = {
        str(item.get("skill_id"))
        for item in quarantine.get("vibe_skills", [])
        if isinstance(item, dict)
    }

    source_files = sorted(args.vibe_root.glob("bundled/skills/*/SKILL.md"))
    source_ids = {path.parent.name for path in source_files}
    expected_ids = set(adoption_by)
    if len(source_files) != 257 or len(expected_ids) != 257:
        raise SystemExit(
            f"expected 257 Vibe skills, source={len(source_files)} evidence={len(expected_ids)}"
        )
    for label, ids in {
        "source": source_ids,
        "frontier": set(frontier_by),
        "routing": set(routing_by),
    }.items():
        if ids != expected_ids:
            raise SystemExit(
                f"{label} ID mismatch missing={sorted(expected_ids - ids)[:10]} "
                f"extra={sorted(ids - expected_ids)[:10]}"
            )

    records = []
    status_counts = {key: 0 for key in EXPECTED_COUNTS}
    for path in source_files:
        skill_id = path.parent.name
        raw = path.read_bytes()
        item = adoption_by[skill_id]
        source_decision = str(item["decision"])
        status = DECISION_TO_STATUS.get(source_decision)
        if status is None:
            raise SystemExit(f"unsupported Vibe decision for {skill_id}: {source_decision}")
        status_counts[status] += 1
        route = routing_by[skill_id]
        frontier_item = frontier_by[skill_id]
        alias = alias_by.get(skill_id)
        if (status == "local_authority_alias") != (alias is not None):
            raise SystemExit(f"alias evidence mismatch for {skill_id}")
        if (status == "quarantined") != (skill_id in quarantine_ids):
            raise SystemExit(f"quarantine evidence mismatch for {skill_id}")
        name, description = parse_frontmatter(raw, skill_id)
        source_path = path.relative_to(args.vibe_root).as_posix()
        eligible = status == "eligible"
        record = {
            "schema_version": 1,
            "id": f"vibe:{skill_id}",
            "skill_id": skill_id,
            "name": name,
            "description": description,
            "status": status,
            "discoverable": True,
            "source": {
                "repository": SOURCE_REPOSITORY,
                "commit": SOURCE_COMMIT,
                "path": source_path,
                "sha256": sha256_bytes(raw),
                "size": len(raw),
            },
            "classification": {
                "source_decision": source_decision,
                "rationale": item.get("rationale"),
                "risk_score": item.get("risk_score"),
                "risk_flags": item.get("risk_flags", []),
                "categories": item.get("categories", []),
            },
            "local_routing": {
                "best_local_id": route.get("best_local_id"),
                "similarity": route.get("similarity"),
                "top_local_matches": route.get("top_local_matches", []),
            },
            "frontier_mapping": {
                "status": frontier_item.get("mapping_status"),
                "match_count": frontier_item.get("frontier_match_count"),
                "matches": frontier_item.get("frontier_matches", []),
            },
            "alias_target": alias.get("exact_local_id") if alias else None,
            "selection_policy": {
                "selection_allowed": eligible,
                "explicit_approval_required": eligible,
                "execution_allowed_after_approval": eligible,
                "sandbox_required": eligible,
                "verification_required": eligible,
                "quorum_required": eligible,
            },
            "body_loading": {
                "mode": "verified_external_root" if eligible else "disabled",
                "load_after_selection": eligible,
                "path": source_path,
                "expected_sha256": sha256_bytes(raw),
            },
            "authority": {
                **AUTHORITY,
                "may_self_route": False,
                "may_self_approve": False,
                "may_execute_directly": False,
                "may_self_complete": False,
            },
        }
        records.append(record)

    records.sort(key=lambda item: item["skill_id"].casefold())
    if status_counts != EXPECTED_COUNTS:
        raise SystemExit(f"classification counts mismatch: {status_counts}")
    if set(alias_by) != {
        "brainstorming",
        "receiving-code-review",
        "requesting-code-review",
        "subagent-driven-development",
        "systematic-debugging",
        "verification-before-completion",
        "writing-plans",
    }:
        raise SystemExit("local authority aliases do not match the frozen seven")

    license_path = args.vibe_root / "LICENSE"
    license_raw = license_path.read_bytes()
    registry = {
        "schema_version": 1,
        "registry_id": f"vibe.external.{SOURCE_COMMIT}",
        "source_repository": SOURCE_REPOSITORY,
        "source_commit": SOURCE_COMMIT,
        "source_tree": source_tree(args.vibe_root),
        "license": {
            "spdx": "Apache-2.0",
            "path": "external-skills/vibe/LICENSE",
            "source_path": "LICENSE",
            "sha256": sha256_bytes(license_raw),
        },
        "core_skill_count": 66,
        "record_count": len(records),
        "status_counts": status_counts,
        "authority_chain": [
            "using-superpowers",
            "kernel-using-full-harness",
            "kernel-intent-contract",
            "kernel-capability-router",
            "local-approval-gate",
            "execution-fabric",
            "claim-verification",
            "quorum",
        ],
        "records": records,
    }
    provenance = {
        "schema_version": 1,
        "registry_id": registry["registry_id"],
        "source_repository": SOURCE_REPOSITORY,
        "source_commit": SOURCE_COMMIT,
        "source_tree": registry["source_tree"],
        "phase10_archive_sha256": ARCHIVE_SHA256,
        "classification_sources": {
            "adoption": "vibe-adoption-decisions.json",
            "frontier": "vibe-to-frontier-node-map.json",
            "local_routing": "vibe-to-local-51-routing.json",
            "quarantine": "quarantine-registry-final.json",
        },
        "record_count": len(records),
        "status_counts": status_counts,
        "license_sha256": registry["license"]["sha256"],
        "registry_sha256": sha256_bytes(
            (json.dumps(registry, indent=2, sort_keys=True, ensure_ascii=False) + "\n").encode("utf-8")
        ),
        "generated_deterministically": True,
        "source_bodies_vendored": False,
    }
    write_json(args.registry_output, registry)
    write_json(args.provenance_output, provenance)
    print(json.dumps({"record_count": len(records), "status_counts": status_counts}, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
