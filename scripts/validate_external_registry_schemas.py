#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from runtime.observatory.common import load_json
from runtime.observatory.schema_registry import SchemaRegistry


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--registry", type=Path, required=True)
    parser.add_argument("--systems", type=Path, required=True)
    parser.add_argument("--routes", type=Path, nargs="*")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()

    schema_registry = SchemaRegistry()
    external = load_json(args.registry)
    systems = load_json(args.systems)
    schema_registry.validate("external-skill-registry.schema.json", external)
    for record in external["records"]:
        schema_registry.validate("external-skill-record.schema.json", record)
    schema_registry.validate("external-system-registry.schema.json", systems)
    route_count = 0
    for route_path in args.routes or []:
        schema_registry.validate("external-skill-route.schema.json", load_json(route_path))
        route_count += 1

    result = {
        "status": "PASS",
        "registry_records": len(external["records"]),
        "system_records": len(systems["systems"]),
        "route_records": route_count,
        "schemas": [
            "external-skill-registry.schema.json",
            "external-skill-record.schema.json",
            "external-system-registry.schema.json",
            "external-skill-route.schema.json",
        ],
    }
    rendered = json.dumps(result, indent=2, sort_keys=True) + "\n"
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(rendered, encoding="utf-8")
    print(rendered, end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
