#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import tarfile
from pathlib import Path
from typing import Any

TARGETS = (
    "vibe-adoption-decisions.json",
    "vibe-to-frontier-node-map.json",
    "vibe-to-local-51-routing.json",
    "vibe-god-node-preservation.json",
    "recommended-registry-final.json",
    "quarantine-registry-final.json",
    "promotion-shortlist-final.json",
)


def summarize(value: Any) -> dict[str, Any]:
    result: dict[str, Any] = {"type": type(value).__name__}
    if isinstance(value, dict):
        result["keys"] = list(value)[:50]
        result["size"] = len(value)
        result["sample"] = {key: summarize(value[key]) for key in list(value)[:5]}
    elif isinstance(value, list):
        result["size"] = len(value)
        result["sample"] = [summarize(item) for item in value[:3]]
    else:
        result["value"] = str(value)[:300]
    return result


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--archive", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--extract-dir", type=Path)
    args = parser.parse_args()

    if args.extract_dir:
        args.extract_dir.mkdir(parents=True, exist_ok=True)

    report: dict[str, Any] = {"archive": str(args.archive), "files": {}}
    with tarfile.open(args.archive, "r:gz") as archive:
        members = {Path(member.name).name: member for member in archive.getmembers() if member.isfile()}
        for name in TARGETS:
            member = members.get(name)
            if member is None:
                report["files"][name] = {"present": False}
                continue
            extracted = archive.extractfile(member)
            if extracted is None:
                raise RuntimeError(f"Unable to read {member.name}")
            raw = extracted.read()
            value = json.loads(raw)
            if args.extract_dir:
                (args.extract_dir / name).write_bytes(raw)
            report["files"][name] = {
                "present": True,
                "member": member.name,
                "sha256_source": "evidence/phase10/SHA256SUMS",
                "summary": summarize(value),
            }

    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
