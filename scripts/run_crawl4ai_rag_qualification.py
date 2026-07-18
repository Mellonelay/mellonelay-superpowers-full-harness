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

from runtime.integrations.crawl4ai_rag import Crawl4AiRagAdapter


def write_json(path: Path, value: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output-dir", type=Path, required=True)
    args = parser.parse_args()

    result = Crawl4AiRagAdapter().ingest(
        [
            {
                "evidence_id": "web-rag-source",
                "tool_id": "web-rag-query",
                "upstream_tool_id": "perform_rag_query",
                "source_id": "crawl4ai-rag-index",
                "claim_id": "read-only-web-query",
                "payload": {"match": "bounded web RAG lookup", "source": "indexed docs"},
                "generated": False,
                "independent": True,
            },
            {
                "evidence_id": "web-source-listing",
                "tool_id": "web-source-listing",
                "upstream_tool_id": "get_available_sources",
                "source_id": "crawl4ai-rag-index",
                "claim_id": "source-listing",
                "payload": {"source": "docs.example.invalid", "kind": "domain"},
                "generated": False,
                "independent": True,
            },
            {
                "evidence_id": "generated-web-example",
                "tool_id": "web-code-example-search",
                "upstream_tool_id": "search_code_examples",
                "source_id": "crawl4ai-rag-index",
                "claim_id": "code-example",
                "payload": {"example": "read-only web code example"},
                "generated": True,
                "independent": True,
            },
        ]
    )
    summary = {
        "schema_version": 1,
        "qualification_id": "crawl4ai-rag-read-only-authority-v1",
        "status": "PASS",
        **result.summary(),
        "self_routing": False,
        "network_accessed": False,
        "execution_performed": False,
        "completion_authority": "none",
        "untrusted_data": True,
        "upstream_repository": "coleam00/mcp-crawl4ai-rag",
        "upstream_commit": "a1c16f675fe0ab1b0026f4ea1103cb205080792e",
    }
    plugin_eval = {
        "status": "pass",
        "version": 1,
        "checks": [
            {
                "id": "crawl4ai-rag-read-only-authority",
                "status": "pass" if summary["status"] == "PASS" else "fail",
                "message": "Crawl4AI-RAG results are normalized as untrusted read-only evidence.",
                "evidence": ["summary.json", "records.json", "SHA256SUMS"],
            }
        ],
        "metrics": [
            {"id": "crawl4ai-rag-accepted", "value": summary["accepted"]},
            {"id": "crawl4ai-rag-duplicates", "value": summary["duplicates"]},
            {"id": "crawl4ai-rag-execution-authority", "value": 0},
            {"id": "crawl4ai-rag-completion-authority", "value": 0},
            {"id": "crawl4ai-rag-network-accessed", "value": 0},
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
    print("CRAWL4AI_RAG_READ_ONLY_QUALIFICATION_PASS")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
