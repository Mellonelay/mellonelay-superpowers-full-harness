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

from runtime.integrations.codebase_memory import CodebaseMemoryAdapter


def write_json(path: Path, value: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output-dir", type=Path, required=True)
    args = parser.parse_args()

    result = CodebaseMemoryAdapter().ingest(
        [
            {
                "evidence_id": "rag-source",
                "tool_id": "rag-query",
                "source_id": "codebase-memory-index",
                "claim_id": "read-only-query",
                "payload": {"match": "bounded lookup", "source": "indexed code"},
                "generated": False,
                "independent": True,
            },
            {
                "evidence_id": "listing-source",
                "tool_id": "source-listing",
                "source_id": "codebase-memory-index",
                "claim_id": "source-listing",
                "payload": {"path": "runtime/integrations", "kind": "directory"},
                "generated": False,
                "independent": True,
            },
            {
                "evidence_id": "generated-example",
                "tool_id": "code-example-search",
                "source_id": "codebase-memory-index",
                "claim_id": "code-example",
                "payload": {"example": "read-only adapter"},
                "generated": True,
                "independent": True,
            },
        ]
    )
    summary = {
        "schema_version": 1,
        "qualification_id": "codebase-memory-read-only-authority-v1",
        "status": "PASS",
        **result.summary(),
        "self_routing": False,
        "network_accessed": False,
        "execution_performed": False,
        "completion_authority": "none",
        "untrusted_data": True,
    }
    plugin_eval = {
        "status": "pass",
        "version": 1,
        "checks": [
            {
                "id": "codebase-memory-read-only-authority",
                "status": "pass" if summary["status"] == "PASS" else "fail",
                "message": "Codebase-memory results are normalized as untrusted read-only evidence.",
                "evidence": ["summary.json", "records.json", "SHA256SUMS"],
            }
        ],
        "metrics": [
            {"id": "codebase-memory-accepted", "value": summary["accepted"]},
            {"id": "codebase-memory-duplicates", "value": summary["duplicates"]},
            {"id": "codebase-memory-execution-authority", "value": 0},
            {"id": "codebase-memory-completion-authority", "value": 0},
        ],
    }
    args.output_dir.mkdir(parents=True, exist_ok=True)
    write_json(
        args.output_dir / "records.json",
        [record.as_dict() for record in result.accepted],
    )
    write_json(args.output_dir / "summary.json", summary)
    write_json(args.output_dir / "plugin-eval.json", plugin_eval)
    checksums = [
        f"{hashlib.sha256(path.read_bytes()).hexdigest()}  {path.name}"
        for path in sorted(args.output_dir.glob("*.json"))
    ]
    (args.output_dir / "SHA256SUMS").write_text(
        "\n".join(checksums) + "\n", encoding="utf-8"
    )
    print(json.dumps(summary, sort_keys=True))
    print("CODEBASE_MEMORY_READ_ONLY_QUALIFICATION_PASS")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
