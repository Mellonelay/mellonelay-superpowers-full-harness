#!/usr/bin/env python3
import json
from pathlib import Path

repo = Path(__file__).resolve().parents[1]
state = json.loads((repo / "catalog/current-state.json").read_text())
errors = []
if state.get("core_skills") != len(
    [p for p in (repo / "skills").iterdir() if p.is_dir()]
):
    errors.append("core skill count mismatch")
if state.get("core_skills") != 66:
    errors.append("core skill count must be 66")
if state.get("external_records", 0) < 257:
    errors.append("external record count below 257")
print(
    json.dumps(
        {
            "valid": not errors,
            "errors": errors,
            "core_skills": state.get("core_skills"),
            "external_records": state.get("external_records"),
        },
        indent=2,
    )
)
raise SystemExit(1 if errors else 0)
