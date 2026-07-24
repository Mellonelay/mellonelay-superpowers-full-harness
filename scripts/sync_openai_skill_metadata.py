#!/usr/bin/env python3
from __future__ import annotations
import argparse
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILLS = ROOT / "skills"
FRONTMATTER = re.compile(r"\A---\s*\n(?P<body>.*?)\n---\s*\n", re.DOTALL)
FIELD = re.compile(r"(?m)^(?P<key>[A-Za-z0-9_-]+):\s*(?P<value>.+?)\s*$")
DISPLAY = re.compile(r'(?m)^\s*display_name:\s*["\']?(.*?)["\']?\s*$')


def frontmatter(path: Path) -> dict[str, str]:
    match = FRONTMATTER.search(path.read_text(encoding="utf-8"))
    if not match:
        raise ValueError(f"missing frontmatter: {path}")
    return {
        m.group("key"): m.group("value").strip().strip('"').strip("'")
        for m in FIELD.finditer(match.group("body"))
    }


def concise(text: str, limit: int = 100) -> str:
    text = " ".join(text.split())
    if len(text) <= limit:
        return text
    prefix = text[: limit - 1]
    cut = prefix.rsplit(" ", 1)[0].rstrip(" ,;:-")
    return (cut or prefix.rstrip()) + "…"


def _preserved_non_interface(text: str) -> str:
    lines = text.splitlines()
    kept: list[str] = []
    index = 0
    while index < len(lines):
        if lines[index].strip() == "interface:" and not lines[index].startswith(
            (" ", "\t")
        ):
            index += 1
            while index < len(lines) and (
                not lines[index].strip() or lines[index].startswith((" ", "\t"))
            ):
                index += 1
            continue
        kept.append(lines[index])
        index += 1
    return "\n".join(kept).strip()


def expected(path: Path) -> str:
    meta = frontmatter(path / "SKILL.md")
    current = path / "agents" / "openai.yaml"
    display = path.name.replace("-", " ").title()
    preserved = ""
    if current.is_file():
        current_text = current.read_text(encoding="utf-8")
        match = DISPLAY.search(current_text)
        if match and match.group(1).strip():
            display = match.group(1).strip()
        preserved = _preserved_non_interface(current_text)
    interface = (
        "interface:\n  display_name: "
        + json.dumps(display, ensure_ascii=False)
        + "\n  short_description: "
        + json.dumps(concise(meta["description"]), ensure_ascii=False)
    )
    return ((preserved + "\n\n") if preserved else "") + interface + "\n"


def main() -> int:
    parser = argparse.ArgumentParser()
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--check", action="store_true")
    group.add_argument("--write", action="store_true")
    args = parser.parse_args()
    changed = []
    for skill in sorted(
        p for p in SKILLS.iterdir() if p.is_dir() and (p / "SKILL.md").is_file()
    ):
        target = skill / "agents" / "openai.yaml"
        value = expected(skill)
        if not target.is_file() or target.read_text(encoding="utf-8") != value:
            changed.append(skill.name)
            if args.write:
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_text(value, encoding="utf-8")
    result = {
        "valid": not changed,
        "skills": len(list(SKILLS.glob("*/SKILL.md"))),
        "changed_ids": changed,
    }
    if args.write:
        result = {
            "written": bool(changed),
            "valid": True,
            "skills": result["skills"],
            "changed_ids": changed,
        }
    print(json.dumps(result, indent=2, ensure_ascii=False))
    return 0 if args.write or not changed else 1


if __name__ == "__main__":
    raise SystemExit(main())
