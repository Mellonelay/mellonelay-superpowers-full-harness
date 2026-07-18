#!/usr/bin/env python3
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from runtime.integrations.crawl4ai_rag import Crawl4AiRagAdapter
from runtime.observatory.common import ContractError


def expect_contract_error(callback, phrase: str) -> None:
    try:
        callback()
    except ContractError as exc:
        assert phrase in str(exc), str(exc)
    else:
        raise AssertionError(f"expected ContractError containing {phrase!r}")


def main() -> None:
    adapter = Crawl4AiRagAdapter()
    result = adapter.ingest(
        [
            {
                "evidence_id": "web-rag-source",
                "tool_id": "web-rag-query",
                "upstream_tool_id": "perform_rag_query",
                "source_id": "crawl4ai-rag-index",
                "claim_id": "claim-1",
                "payload": {"finding": "bounded web RAG lookup", "score": 0.9},
                "generated": False,
                "independent": True,
            },
            {
                "evidence_id": "duplicate",
                "tool_id": "web-source-listing",
                "upstream_tool_id": "get_available_sources",
                "source_id": "crawl4ai-rag-index-copy",
                "claim_id": "claim-1",
                "payload": {"finding": "bounded web RAG lookup", "score": 0.9},
                "generated": True,
                "independent": True,
            },
            {
                "evidence_id": "generated-example",
                "tool_id": "web-code-example-search",
                "upstream_tool_id": "search_code_examples",
                "source_id": "crawl4ai-rag-index",
                "claim_id": "claim-2",
                "payload": {"example": "read-only web code example"},
                "generated": True,
                "independent": True,
            },
        ]
    )
    assert result.summary() == {
        "accepted": 2,
        "duplicates": 1,
        "generated_excluded_from_independent_count": 1,
        "independent_evidence_count": 1,
        "execution_authority": "none",
        "completion_authority": "none",
        "untrusted_data": True,
    }
    assert result.duplicates == ("duplicate",)
    assert result.generated_excluded_from_independent_count == ("generated-example",)
    assert all(record.untrusted_data for record in result.accepted)
    assert result.accepted[1].independent is False

    for tool_id in (
        "crawl_single_page",
        "smart_crawl_url",
        "parse_github_repository",
        "check_ai_script_hallucinations",
        "query_knowledge_graph",
        "index_repository",
        "crawl",
        "mutate",
        "write",
    ):
        expect_contract_error(
            lambda tool_id=tool_id: adapter.ingest(
                [
                    {
                        "tool_id": tool_id,
                        "upstream_tool_id": tool_id,
                        "source_id": "unsafe",
                        "claim_id": "claim",
                        "payload": {},
                    }
                ]
            ),
            "non-read-only tool_id",
        )
    expect_contract_error(
        lambda: adapter.ingest(
            [
                {
                    "tool_id": "web-rag-query",
                    "source_id": "missing",
                }
            ]
        ),
        "missing required fields",
    )
    expect_contract_error(
        lambda: adapter.ingest(
            [
                {
                    "tool_id": "web-rag-query",
                    "upstream_tool_id": "perform_rag_query",
                    "source_id": "bad",
                    "claim_id": "claim",
                    "payload": [],
                }
            ]
        ),
        "payload must be an object",
    )
    print("CRAWL4AI_RAG_READ_ONLY_ADAPTER_PASS")


if __name__ == "__main__":
    main()
