#!/usr/bin/env python3
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from runtime.integrations.wandr_evidence import WandrEvidenceAdapter
from runtime.observatory.common import ContractError


def expect_contract_error(callback, phrase: str) -> None:
    try:
        callback()
    except ContractError as exc:
        assert phrase in str(exc), str(exc)
    else:
        raise AssertionError(f"expected ContractError containing {phrase!r}")


def main() -> None:
    adapter = WandrEvidenceAdapter()
    result = adapter.ingest(
        [
            {
                "evidence_id": "source-a",
                "source_id": "paper-a",
                "claim_id": "claim-1",
                "payload": {"finding": "bounded", "score": 0.9},
                "generated": False,
                "independent": True,
            },
            {
                "evidence_id": "duplicate-a",
                "source_id": "copied-task",
                "claim_id": "claim-1",
                "payload": {"finding": "bounded", "score": 0.9},
                "generated": True,
                "independent": True,
            },
            {
                "evidence_id": "generated-b",
                "source_id": "generated-task-b",
                "claim_id": "claim-2",
                "payload": {"finding": "generated-only"},
                "generated": True,
                "independent": True,
            },
            {
                "evidence_id": "source-c",
                "source_id": "paper-c",
                "claim_id": "claim-3",
                "payload": {"finding": "independent"},
                "generated": False,
                "independent": True,
            },
        ]
    )
    summary = result.summary()
    assert summary == {
        "accepted": 3,
        "duplicates": 1,
        "generated_excluded_from_independent_count": 1,
        "independent_evidence_count": 2,
        "execution_authority": "none",
    }, summary
    assert result.duplicates == ("duplicate-a",)
    assert result.generated_excluded_from_independent_count == ("generated-b",)
    assert [record.evidence_id for record in result.accepted] == ["source-a", "generated-b", "source-c"]
    assert result.accepted[1].generated is True
    assert result.accepted[1].independent is False
    assert all(record.content_sha256 for record in result.accepted)

    expect_contract_error(
        lambda: adapter.ingest([{"source_id": "missing", "payload": {}}]),
        "missing required fields",
    )
    expect_contract_error(
        lambda: adapter.ingest([{"source_id": "bad", "claim_id": "claim", "payload": []}]),
        "payload must be an object",
    )
    expect_contract_error(lambda: adapter.ingest(["not-an-object"]), "must be an object")
    print("WANDR evidence adapter tests passed")


if __name__ == "__main__":
    main()
