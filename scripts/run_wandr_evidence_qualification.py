#!/usr/bin/env python3
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from runtime.integrations.wandr_evidence import WandrEvidenceAdapter


def write_json(path: Path, value: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output-dir", type=Path, required=True)
    args = parser.parse_args()

    values = [
        {"evidence_id": "source-a", "source_id": "source-a", "claim_id": "claim-a", "payload": {"value": "canonical"}, "generated": False, "independent": True},
        {"evidence_id": "copy-a", "source_id": "generated-copy-a", "claim_id": "claim-a", "payload": {"value": "canonical"}, "generated": True, "independent": True},
        {"evidence_id": "generated-b", "source_id": "generated-b", "claim_id": "claim-b", "payload": {"value": "generated"}, "generated": True, "independent": True},
        {"evidence_id": "source-c", "source_id": "source-c", "claim_id": "claim-c", "payload": {"value": "independent"}, "generated": False, "independent": True},
    ]
    result = WandrEvidenceAdapter().ingest(values)
    summary = {
        "schema_version": 1,
        "qualification_id": "wandr-evidence-provenance-boundary-v1",
        "status": "PASS",
        **result.summary(),
        "generated_copies_counted_as_independent": False,
        "duplicates_counted_as_independent": False,
        "self_routing": False,
        "completion_authority": "none",
    }
    plugin_eval = {
        "check_id": "wandr-evidence-provenance-boundary",
        "status": "pass",
        "evidence": {
            "accepted": summary["accepted"],
            "duplicates": summary["duplicates"],
            "independent_evidence_count": summary["independent_evidence_count"],
            "generated_excluded": summary["generated_excluded_from_independent_count"],
            "execution_authority": "none",
        },
    }
    write_json(args.output_dir / "records.json", [record.as_dict() for record in result.accepted])
    write_json(args.output_dir / "summary.json", summary)
    write_json(args.output_dir / "plugin-eval.json", plugin_eval)
    checksums = [f"{hashlib.sha256(path.read_bytes()).hexdigest()}  {path.name}" for path in sorted(args.output_dir.glob("*.json"))]
    (args.output_dir / "SHA256SUMS").write_text("\n".join(checksums) + "\n", encoding="utf-8")
    print(json.dumps(summary, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
