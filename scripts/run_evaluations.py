#!/usr/bin/env python3
import json
from pathlib import Path

repo = Path(__file__).resolve().parents[1]
manifest = json.loads((repo / "evals/manifest.json").read_text())
errors = []
case_files = 0
for suite in manifest.get("suites", []):
    if not (repo / suite["path"]).exists():
        errors.append(f"missing suite path: {suite['path']}")
    for rel in suite.get("case_files", []):
        case_files += 1
        p = repo / rel
        if not p.exists():
            errors.append(f"missing case file: {rel}")
            continue
        try:
            json.loads(p.read_text())
        except Exception as exc:
            errors.append(f"invalid json {rel}: {exc}")
print(
    json.dumps(
        {
            "valid": not errors,
            "suites": len(manifest.get("suites", [])),
            "case_files": case_files,
            "errors": errors,
        },
        indent=2,
    )
)
raise SystemExit(1 if errors else 0)
