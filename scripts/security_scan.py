#!/usr/bin/env python3
from __future__ import annotations

import argparse
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SELF = Path(__file__).resolve()
BINARY_SUFFIXES = {
    ".png", ".jpg", ".jpeg", ".gif", ".webp", ".zip", ".gz", ".pdf",
    ".ico", ".woff", ".woff2", ".ttf", ".eot", ".pyc",
}
PATTERNS = {
    "private_key": re.compile(r"-----BEGIN (?:RSA |EC |DSA |OPENSSH )?PRIVATE KEY-----"),
    "github_token": re.compile(r"\bgh(?:p|o|u|s|r)_[A-Za-z0-9]{20,}\b"),
    "openai_key": re.compile(r"\bsk-(?:proj-)?[A-Za-z0-9_-]{20,}\b"),
    "aws_access_key": re.compile(r"\bAKIA[0-9A-Z]{16}\b"),
    "generic_secret_assignment": re.compile(
        r"(?i)\b(?:api[_-]?key|access[_-]?token|client[_-]?secret|password)\b"
        r"\s*[:=]\s*[\"']?[A-Za-z0-9_./+=-]{24,}"
    ),
}
PLACEHOLDERS = (
    "example", "placeholder", "replace_me", "changeme", "your_", "<", "${{",
)


def tracked_files() -> list[Path]:
    result = subprocess.run(
        ["git", "ls-files", "-z"],
        cwd=ROOT,
        check=True,
        capture_output=True,
    )
    return [ROOT / item.decode() for item in result.stdout.split(b"\0") if item]


def is_placeholder(line: str) -> bool:
    lowered = line.casefold()
    return any(marker in lowered for marker in PLACEHOLDERS)


def scan_file(path: Path) -> list[dict[str, object]]:
    if path.resolve() == SELF or path.suffix.casefold() in BINARY_SUFFIXES:
        return []
    try:
        text = path.read_text(errors="strict")
    except (UnicodeDecodeError, OSError):
        return []
    findings: list[dict[str, object]] = []
    for line_number, line in enumerate(text.splitlines(), start=1):
        if is_placeholder(line):
            continue
        for name, pattern in PATTERNS.items():
            if name == "generic_secret_assignment" and any(
                marker in line
                for marker in ("process.env", "os.environ", "getenv(", "secretRef", "valueFrom")
            ):
                continue
            if pattern.search(line):
                findings.append({
                    "path": str(path.relative_to(ROOT)),
                    "line": line_number,
                    "rule": name,
                })
    return findings


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Scan tracked text files for secret indicators")
    parser.add_argument("--json", action="store_true", dest="as_json")
    args = parser.parse_args(argv)
    files = tracked_files()
    findings: list[dict[str, object]] = []
    tracked_env = []
    for path in files:
        name = path.name.casefold()
        if name.startswith(".env") and not any(
            marker in name for marker in ("example", "sample", "template")
        ):
            tracked_env.append(str(path.relative_to(ROOT)))
        findings.extend(scan_file(path))
    result = {
        "files_scanned": len(files),
        "tracked_environment_files": tracked_env,
        "finding_count": len(findings) + len(tracked_env),
        "findings": findings,
        "passed": not findings and not tracked_env,
    }
    if args.as_json:
        import json

        print(json.dumps(result, indent=2, sort_keys=True))
    else:
        print(
            f"SECURITY_SCAN files={len(files)} "
            f"findings={result['finding_count']} passed={result['passed']}"
        )
        for item in tracked_env:
            print(f"tracked_environment_file: {item}")
        for item in findings:
            print(f"{item['path']}:{item['line']}: {item['rule']}")
    return 0 if result["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
