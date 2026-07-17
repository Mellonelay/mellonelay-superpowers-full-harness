#!/usr/bin/env python3
"""Verify Agnix errors while honoring the official Codex skill policy surface."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any


def _official_manual_only_policy(
    diagnostic: dict[str, Any], repo_root: Path
) -> bool:
    if diagnostic.get("level") != "error" or diagnostic.get("rule") != "CC-SK-006":
        return False

    skill_file = Path(str(diagnostic.get("file", "")))
    if (
        len(skill_file.parts) != 3
        or skill_file.parts[0] != "skills"
        or skill_file.name != "SKILL.md"
    ):
        return False

    metadata_file = repo_root / skill_file.parent / "agents" / "openai.yaml"
    try:
        lines = metadata_file.read_text(encoding="utf-8").splitlines()
    except OSError:
        return False

    in_policy = False
    for line in lines:
        stripped = line.strip()
        if line and not line[0].isspace():
            in_policy = stripped == "policy:"
            continue
        if in_policy and stripped == "allow_implicit_invocation: false":
            return True
    return False


def verify_report(report: dict[str, Any], repo_root: Path) -> dict[str, Any]:
    diagnostics = report.get("diagnostics", [])
    if not isinstance(diagnostics, list):
        raise ValueError("Agnix report diagnostics must be a list")

    errors = [item for item in diagnostics if item.get("level") == "error"]
    compatibility = [
        item for item in errors if _official_manual_only_policy(item, repo_root)
    ]
    blocked = [item for item in errors if item not in compatibility]
    return {
        "status": "pass" if not blocked else "fail",
        "agnix_errors": len(errors),
        "official_policy_compatibility": len(compatibility),
        "blocked_errors": blocked,
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("report", type=Path)
    parser.add_argument("--repo-root", type=Path, default=Path.cwd())
    args = parser.parse_args()

    report = json.loads(args.report.read_text(encoding="utf-8"))
    result = verify_report(report, args.repo_root.resolve())
    print(json.dumps(result, indent=2, sort_keys=True))
    return 0 if result["status"] == "pass" else 1


if __name__ == "__main__":
    raise SystemExit(main())
