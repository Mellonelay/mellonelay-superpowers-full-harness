#!/usr/bin/env python3
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILLS_ROOT = ROOT / "skills"
CATALOG_PATH = ROOT / "catalog" / "skills.json"
FRONTMATTER = re.compile(r"\A---\s*\n(?P<body>.*?)\n---\s*\n", re.DOTALL)
FIELD = re.compile(r"(?m)^(?P<key>[A-Za-z0-9_-]+):\s*(?P<value>.+?)\s*$")


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def metadata(path: Path) -> dict[str, str]:
    text = path.read_text(encoding="utf-8")
    match = FRONTMATTER.search(text)
    if not match:
        raise ValueError(f"missing YAML frontmatter: {path.relative_to(ROOT)}")
    fields = {item.group("key"): item.group("value").strip().strip('"').strip("'") for item in FIELD.finditer(match.group("body"))}
    name = fields.get("name")
    description = fields.get("description")
    if not name or not description:
        raise ValueError(f"frontmatter requires name and description: {path.relative_to(ROOT)}")
    return {"name": name, "description": description}


def expected_catalog(current: list[dict]) -> list[dict]:
    current_by_id = {entry.get("id"): entry for entry in current if isinstance(entry, dict)}
    expected: list[dict] = []
    for skill_file in sorted(SKILLS_ROOT.glob("*/SKILL.md")):
        skill_id = skill_file.parent.name
        meta = metadata(skill_file)
        if meta["name"] != skill_id:
            raise ValueError(f"name/path mismatch: {meta['name']} != {skill_id}")
        previous = current_by_id.get(skill_id, {})
        entry = {
            "id": skill_id,
            "native_name": skill_id,
            "path": f"skills/{skill_id}/SKILL.md",
            "description": meta["description"],
            "sha256": sha256(skill_file),
        }
        for key, value in previous.items():
            if key not in entry:
                entry[key] = value
        expected.append(entry)
    return expected


def main() -> int:
    parser = argparse.ArgumentParser(description="Synchronize catalog/skills.json from skill frontmatter and content hashes")
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--check", action="store_true")
    mode.add_argument("--write", action="store_true")
    args = parser.parse_args()

    try:
        current = json.loads(CATALOG_PATH.read_text(encoding="utf-8"))
        if not isinstance(current, list):
            raise ValueError("catalog/skills.json must be an array")
        expected = expected_catalog(current)
    except Exception as exc:
        print(json.dumps({"valid": False, "error": str(exc)}, indent=2))
        return 2

    normalized = json.dumps(expected, indent=2, ensure_ascii=False) + "\n"
    actual = CATALOG_PATH.read_text(encoding="utf-8")
    changed = actual != normalized

    if args.write:
        if changed:
            CATALOG_PATH.write_text(normalized, encoding="utf-8")
        print(json.dumps({"written": changed, "skills": len(expected), "path": str(CATALOG_PATH.relative_to(ROOT))}, indent=2))
        return 0

    if changed:
        current_by_id = {entry.get("id"): entry for entry in current if isinstance(entry, dict)}
        expected_by_id = {entry["id"]: entry for entry in expected}
        changed_ids = sorted(skill_id for skill_id in set(current_by_id) | set(expected_by_id) if current_by_id.get(skill_id) != expected_by_id.get(skill_id))
        print(json.dumps({"valid": False, "skills": len(expected), "changed_ids": changed_ids, "fix": "python3 scripts/sync_skill_catalog.py --write"}, indent=2))
        return 1

    print(json.dumps({"valid": True, "skills": len(expected)}, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
