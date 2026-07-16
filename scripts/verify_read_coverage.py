#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from runtime.observatory.read_coverage import ReadCoverageVerifier


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Fail-closed verifier for whole-scope read claims."
    )
    parser.add_argument("ledger", type=Path)
    parser.add_argument("--pretty", action="store_true")
    args = parser.parse_args()

    try:
        ledger = json.loads(args.ledger.read_text(encoding="utf-8"))
    except Exception as exc:
        print(
            json.dumps(
                {
                    "valid": False,
                    "claim_state": "blocked",
                    "schema_contract": {
                        "schema": ReadCoverageVerifier.SCHEMA_NAME,
                        "valid": False,
                    },
                    "errors": [{"code": "invalid_json", "detail": str(exc)}],
                },
                indent=2 if args.pretty else None,
                sort_keys=True,
            )
        )
        return 2

    result = ReadCoverageVerifier().validate(ledger)
    print(
        json.dumps(
            result,
            indent=2 if args.pretty else None,
            sort_keys=True,
        )
    )
    return 0 if result["valid"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
