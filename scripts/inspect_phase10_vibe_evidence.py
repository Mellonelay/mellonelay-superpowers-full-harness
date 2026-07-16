#!/usr/bin/env python3
from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import tarfile
from pathlib import Path, PurePosixPath
from typing import Any

STATUS_TOKENS = (
    "eligible",
    "candidate specialist addition",
    "manual_review",
    "requires review",
    "quarantined",
    "quarantine",
    "local_authority_alias",
    "keep local authority",
)
NAME_TOKENS = (
    "vibe",
    "registry",
    "routing",
    "adoption",
    "promotion",
    "quarantine",
    "shortlist",
)


def sha256_bytes(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest()


def safe_member(name: str) -> bool:
    path = PurePosixPath(name)
    return bool(name) and not path.is_absolute() and ".." not in path.parts


def json_profile(value: Any) -> dict[str, Any]:
    profile: dict[str, Any] = {"json_type": type(value).__name__}
    if isinstance(value, dict):
        profile["top_level_keys"] = sorted(str(key) for key in value)[:100]
        profile["top_level_key_count"] = len(value)
        for key, item in value.items():
            if isinstance(item, list):
                profile.setdefault("list_fields", {})[str(key)] = len(item)
            elif isinstance(item, dict):
                profile.setdefault("object_fields", {})[str(key)] = len(item)
    elif isinstance(value, list):
        profile["list_length"] = len(value)
        if value and isinstance(value[0], dict):
            profile["sample_keys"] = sorted(str(key) for key in value[0])[:100]
    return profile


def inspect_archive(archive: Path, output_dir: Path) -> list[dict[str, Any]]:
    selected_dir = output_dir / "selected"
    selected_dir.mkdir(parents=True, exist_ok=True)
    records: list[dict[str, Any]] = []
    with tarfile.open(archive, mode="r:gz") as stream:
        for member in stream.getmembers():
            if not member.isfile():
                continue
            if not safe_member(member.name):
                raise SystemExit(f"unsafe archive member: {member.name}")
            extracted = stream.extractfile(member)
            if extracted is None:
                raise SystemExit(f"unable to read archive member: {member.name}")
            raw = extracted.read()
            lower_name = member.name.lower()
            text = ""
            text_lower = ""
            parsed: Any = None
            parse_error: str | None = None
            if member.name.endswith((".json", ".md", ".txt")):
                try:
                    text = raw.decode("utf-8")
                    text_lower = text.lower()
                except UnicodeDecodeError as exc:
                    parse_error = f"utf8:{exc.start}"
            if member.name.endswith(".json") and text:
                try:
                    parsed = json.loads(text)
                except json.JSONDecodeError as exc:
                    parse_error = f"json:{exc.lineno}:{exc.colno}"
            matched_name_tokens = [token for token in NAME_TOKENS if token in lower_name]
            matched_status_tokens = [token for token in STATUS_TOKENS if token in text_lower]
            relevant = bool(matched_name_tokens or matched_status_tokens)
            if not relevant:
                continue
            record: dict[str, Any] = {
                "archive_path": member.name,
                "size": len(raw),
                "sha256": sha256_bytes(raw),
                "matched_name_tokens": matched_name_tokens,
                "matched_status_tokens": matched_status_tokens,
                "parse_error": parse_error,
            }
            if parsed is not None:
                record.update(json_profile(parsed))
            records.append(record)
            destination = selected_dir / PurePosixPath(member.name).name
            if destination.exists():
                destination = selected_dir / sha256_bytes(member.name.encode("utf-8"))[:12] / destination.name
            destination.parent.mkdir(parents=True, exist_ok=True)
            destination.write_bytes(raw)
    return records


def inspect_vibe(vibe_root: Path) -> dict[str, Any]:
    skill_files = sorted(vibe_root.glob("bundled/skills/*/SKILL.md"))
    records = []
    for path in skill_files:
        raw = path.read_bytes()
        records.append(
            {
                "skill_id": path.parent.name,
                "path": path.relative_to(vibe_root).as_posix(),
                "sha256": sha256_bytes(raw),
                "size": len(raw),
            }
        )
    license_candidates = [
        path.relative_to(vibe_root).as_posix()
        for path in sorted(vibe_root.glob("LICENSE*"))
        if path.is_file()
    ]
    return {
        "skill_count": len(records),
        "skills": records,
        "license_candidates": license_candidates,
    }


def write_json(path: Path, value: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--archive", type=Path, required=True)
    parser.add_argument("--vibe-root", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    args = parser.parse_args()

    args.output_dir.mkdir(parents=True, exist_ok=True)
    archive_sha = hashlib.sha256(args.archive.read_bytes()).hexdigest()
    evidence = inspect_archive(args.archive, args.output_dir)
    vibe = inspect_vibe(args.vibe_root)
    summary = {
        "schema_version": 1,
        "archive": args.archive.as_posix(),
        "archive_sha256": archive_sha,
        "relevant_archive_file_count": len(evidence),
        "vibe_skill_count": vibe["skill_count"],
        "vibe_license_candidates": vibe["license_candidates"],
        "passed": archive_sha == "b5477aab5f5b21610169fd0e726c3c4fd87421e55c015ef4d5a2bcb957291c42"
        and vibe["skill_count"] == 257,
    }
    write_json(args.output_dir / "archive-evidence-index.json", evidence)
    write_json(args.output_dir / "vibe-source-inventory.json", vibe)
    write_json(args.output_dir / "summary.json", summary)
    print(json.dumps(summary, sort_keys=True))
    return 0 if summary["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
