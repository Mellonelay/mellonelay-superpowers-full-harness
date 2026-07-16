#!/usr/bin/env python3
from __future__ import annotations

import argparse
import hashlib
import json
import re
import subprocess
import tarfile
from collections import Counter
from pathlib import Path
from typing import Any

SOURCE_REPOSITORY = "foryourhealth111-pixel/Vibe-Skills"
SOURCE_COMMIT = "34429a82c37a2105d9a3802052d88850a3eb2790"
DECISION_FILE = "vibe-adoption-decisions.json"
FRONTIER_FILE = "vibe-to-frontier-node-map.json"
ROUTING_FILE = "vibe-to-local-51-routing.json"
EXPECTED_COUNTS = {
    "eligible": 152,
    "manual_review": 77,
    "quarantined": 21,
    "local_authority_alias": 7,
}
STATUS_MAP = {
    "candidate-add-specialist": "eligible",
    "review": "manual_review",
    "quarantine-manual-review": "quarantined",
    "keep-local-authority": "local_authority_alias",
}


def sha256_bytes(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest()


def parse_sha256sums(path: Path) -> dict[str, str]:
    result: dict[str, str] = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.strip():
            digest, name = line.split(maxsplit=1)
            result[name.strip()] = digest
    return result


def read_archive_json(archive_path: Path, target: str, hashes: dict[str, str]) -> Any:
    with tarfile.open(archive_path, "r:gz") as archive:
        members = [m for m in archive.getmembers() if m.isfile() and Path(m.name).name == target]
        if len(members) != 1:
            raise RuntimeError(f"Expected exactly one {target}, found {len(members)}")
        extracted = archive.extractfile(members[0])
        if extracted is None:
            raise RuntimeError(f"Unable to read {members[0].name}")
        raw = extracted.read()
    expected = hashes.get(target)
    actual = sha256_bytes(raw)
    if expected is None or expected != actual:
        raise RuntimeError(f"Frozen evidence hash mismatch for {target}: {expected} != {actual}")
    return json.loads(raw)


def git_head(root: Path) -> str:
    completed = subprocess.run(
        ["git", "-C", str(root), "rev-parse", "HEAD"],
        check=True,
        capture_output=True,
        text=True,
    )
    return completed.stdout.strip()


def parse_frontmatter(raw: str) -> dict[str, Any]:
    empty = {"name": None, "description": "", "allowed_tools": None, "license": None, "version": None, "author": None}
    if not raw.startswith("---\n"):
        return empty
    lines = raw.splitlines()
    try:
        end = lines.index("---", 1)
    except ValueError:
        return empty
    values: dict[str, Any] = {}
    index = 0
    front = lines[1:end]
    while index < len(front):
        match = re.match(r"^([A-Za-z0-9_-]+):\s*(.*)$", front[index])
        if not match:
            index += 1
            continue
        key, value = match.groups()
        if value in {"|", ">"}:
            block: list[str] = []
            index += 1
            while index < len(front) and (front[index].startswith(" ") or not front[index].strip()):
                block.append(front[index].strip())
                index += 1
            values[key] = " ".join(part for part in block if part)
            continue
        values[key] = value.strip().strip('"').strip("'")
        index += 1
    return {
        "name": values.get("name"),
        "description": values.get("description", ""),
        "allowed_tools": values.get("allowed-tools"),
        "license": values.get("license"),
        "version": values.get("version"),
        "author": values.get("author"),
    }


def index_by(records: list[dict[str, Any]], key: str) -> dict[str, dict[str, Any]]:
    result: dict[str, dict[str, Any]] = {}
    for record in records:
        value = record.get(key)
        if not isinstance(value, str) or not value or value in result:
            raise RuntimeError(f"Invalid or duplicate {key}: {value!r}")
        result[value] = record
    return result


def build_registry(archive_path: Path, sums_path: Path, vibe_root: Path, core_path: Path) -> tuple[dict[str, Any], dict[str, Any], dict[str, Any]]:
    hashes = parse_sha256sums(sums_path)
    adoption = read_archive_json(archive_path, DECISION_FILE, hashes)
    frontier = read_archive_json(archive_path, FRONTIER_FILE, hashes)
    routing = read_archive_json(archive_path, ROUTING_FILE, hashes)
    if git_head(vibe_root) != SOURCE_COMMIT:
        raise RuntimeError("Vibe checkout is not pinned to the approved commit")

    core = json.loads(core_path.read_text(encoding="utf-8"))
    core_ids = {entry["id"] for entry in core}
    if len(core) != 51 or len(core_ids) != 51:
        raise RuntimeError("Core catalog must remain exactly 51 unique skills")

    decisions = index_by(adoption["items"], "skill_id")
    mappings = index_by(frontier["mappings"], "skill_id")
    routes = index_by(routing["all_similarity_routes"], "vibe_id")
    skill_root = vibe_root / "bundled" / "skills"
    files = {path.parent.name: path for path in skill_root.glob("*/SKILL.md")}
    if len(files) != 257 or set(files) != set(decisions):
        raise RuntimeError("Vibe decision records and bundled skill bodies do not reconcile to 257")

    records: list[dict[str, Any]] = []
    for skill_id in sorted(decisions, key=str.casefold):
        decision = decisions[skill_id]
        mapping = mappings[skill_id]
        route = routes[skill_id]
        path = files[skill_id]
        raw = path.read_bytes()
        front = parse_frontmatter(raw.decode("utf-8-sig", errors="strict"))
        status = STATUS_MAP[decision["decision"]]
        alias = route.get("exact_local_id")
        if status == "local_authority_alias":
            if alias not in core_ids:
                raise RuntimeError(f"Alias {skill_id} has invalid local target {alias!r}")
        elif skill_id in core_ids:
            raise RuntimeError(f"Non-alias external record collides with core skill {skill_id}")

        records.append({
            "id": skill_id,
            "name": decision["name"],
            "status": status,
            "discoverable": True,
            "selection_allowed": status == "eligible",
            "body_load_allowed": status == "eligible",
            "execution_authority": "execution-fabric-only" if status == "eligible" else "none",
            "approval_required": status == "eligible",
            "sandbox_required": status == "eligible",
            "network_default": "deny",
            "local_authority_alias": alias if status == "local_authority_alias" else None,
            "best_local_skill": decision.get("best_local_id"),
            "similarity": decision.get("similarity"),
            "risk_score": decision.get("risk_score"),
            "risk_flags": decision.get("risk_flags", []),
            "categories": decision.get("categories", []),
            "rationale": decision.get("rationale"),
            "frontier_mapping": {
                "status": mapping.get("mapping_status"),
                "match_count": mapping.get("frontier_match_count"),
                "matches": mapping.get("frontier_matches", []),
            },
            "top_local_matches": route.get("top_local_matches", []),
            "source": {
                "repository": SOURCE_REPOSITORY,
                "commit": SOURCE_COMMIT,
                "path": str(path.relative_to(vibe_root)).replace("\\", "/"),
                "sha256": sha256_bytes(raw),
                "version": front.get("version"),
                "license": front.get("license"),
                "author": front.get("author"),
            },
            "description": front.get("description", ""),
            "declared_allowed_tools": front.get("allowed_tools"),
            "pilot_eligible": status == "eligible" and decision.get("risk_score") == 0 and not decision.get("risk_flags"),
        })

    counts = Counter(record["status"] for record in records)
    if dict(counts) != EXPECTED_COUNTS:
        raise RuntimeError(f"Classification drift: {dict(counts)}")

    registry = {
        "schema_version": 1,
        "registry_id": "vibe-skills-governed-external-v1",
        "authority": {
            "core_catalog": "catalog/skills.json",
            "core_skill_count": 51,
            "router": "kernel-capability-router",
            "approval": "content-mutation-approval",
            "execution": "Execution Fabric",
            "verification": ["Graphify", "Agnix", "Quorum", "verification-before-completion"],
        },
        "source": {
            "repository": SOURCE_REPOSITORY,
            "commit": SOURCE_COMMIT,
            "bundled_root": "bundled/skills",
            "decision_evidence": DECISION_FILE,
            "decision_evidence_sha256": hashes[DECISION_FILE],
        },
        "summary": {"total": 257, **EXPECTED_COUNTS, "pilot_eligible": sum(1 for r in records if r["pilot_eligible"])},
        "records": records,
    }
    policy = {
        "schema_version": 1,
        "policy_id": "external-skill-governance-v1",
        "core_authority_immutable": True,
        "rules": {
            "eligible": {"discoverable": True, "selection_allowed": True, "approval_required": True, "sandbox_required": True, "network_default": "deny", "execution_authority": "execution-fabric-only"},
            "manual_review": {"discoverable": True, "selection_allowed": False, "body_load_allowed": False, "execution_authority": "none"},
            "quarantined": {"discoverable": True, "selection_allowed": False, "body_load_allowed": False, "execution_authority": "none"},
            "local_authority_alias": {"discoverable": True, "selection_allowed": False, "route_to_core": True, "execution_authority": "none"},
        },
        "forbidden": ["external-skill-self-routing", "external-skill-direct-shell", "external-skill-direct-network", "external-skill-completion-claim", "quarantine-or-review-body-loading"],
    }
    canonical = (json.dumps(registry, sort_keys=True) + "\n").encode()
    provenance = {
        "schema_version": 1,
        "source_repository": SOURCE_REPOSITORY,
        "source_commit": SOURCE_COMMIT,
        "source_head_verified": True,
        "skill_body_count": len(files),
        "registry_record_count": len(records),
        "core_skill_count": len(core),
        "evidence_hashes": {DECISION_FILE: hashes[DECISION_FILE], FRONTIER_FILE: hashes[FRONTIER_FILE], ROUTING_FILE: hashes[ROUTING_FILE]},
        "registry_sha256": sha256_bytes(canonical),
    }
    return registry, policy, provenance


def write_json(path: Path, value: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--archive", type=Path, required=True)
    parser.add_argument("--sha256sums", type=Path, required=True)
    parser.add_argument("--vibe-root", type=Path, required=True)
    parser.add_argument("--core-catalog", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    args = parser.parse_args()
    registry, policy, provenance = build_registry(args.archive, args.sha256sums, args.vibe_root, args.core_catalog)
    write_json(args.output_dir / "catalog" / "external-skills.json", registry)
    write_json(args.output_dir / "catalog" / "external-skill-policy.json", policy)
    write_json(args.output_dir / "external-skills" / "vibe" / "provenance.json", provenance)
    print(json.dumps({"status": "PASS", "summary": registry["summary"], "source_commit": SOURCE_COMMIT}, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
