from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Iterable

from runtime.observatory.common import ContractError, digest_json


READ_ONLY_TOOL_IDS = frozenset(
    {"web-rag-query", "web-source-listing", "web-code-example-search"}
)


@dataclass(frozen=True)
class Crawl4AiRagEvidenceRecord:
    evidence_id: str
    source_id: str
    claim_id: str
    tool_id: str
    upstream_tool_id: str
    content_sha256: str
    generated: bool
    independent: bool
    untrusted_data: bool
    payload: dict[str, Any]

    def as_dict(self) -> dict[str, Any]:
        return {
            "evidence_id": self.evidence_id,
            "source_id": self.source_id,
            "claim_id": self.claim_id,
            "tool_id": self.tool_id,
            "upstream_tool_id": self.upstream_tool_id,
            "content_sha256": self.content_sha256,
            "generated": self.generated,
            "independent": self.independent,
            "untrusted_data": self.untrusted_data,
            "payload": self.payload,
        }


@dataclass(frozen=True)
class Crawl4AiRagEvidenceResult:
    accepted: tuple[Crawl4AiRagEvidenceRecord, ...]
    duplicates: tuple[str, ...]
    generated_excluded_from_independent_count: tuple[str, ...]

    def summary(self) -> dict[str, Any]:
        return {
            "accepted": len(self.accepted),
            "duplicates": len(self.duplicates),
            "generated_excluded_from_independent_count": len(
                self.generated_excluded_from_independent_count
            ),
            "independent_evidence_count": sum(
                1 for record in self.accepted if record.independent
            ),
            "execution_authority": "none",
            "completion_authority": "none",
            "untrusted_data": all(record.untrusted_data for record in self.accepted),
        }


class Crawl4AiRagAdapter:
    """Normalize read-only crawl4ai-rag results without authority."""

    required_fields = ("tool_id", "upstream_tool_id", "source_id", "claim_id", "payload")

    def ingest(self, values: Iterable[dict[str, Any]]) -> Crawl4AiRagEvidenceResult:
        accepted: list[Crawl4AiRagEvidenceRecord] = []
        duplicates: list[str] = []
        generated_excluded: list[str] = []
        seen_hashes: set[str] = set()

        for index, value in enumerate(values):
            if not isinstance(value, dict):
                raise ContractError(f"crawl4ai-rag evidence item {index} must be an object")
            missing = [field for field in self.required_fields if field not in value]
            if missing:
                raise ContractError(
                    f"crawl4ai-rag evidence item {index} missing required fields: {missing}"
                )
            tool_id = value["tool_id"]
            upstream_tool_id = value["upstream_tool_id"]
            source_id = value["source_id"]
            claim_id = value["claim_id"]
            payload = value["payload"]
            if tool_id not in READ_ONLY_TOOL_IDS:
                raise ContractError(
                    f"crawl4ai-rag evidence item {index} uses non-read-only tool_id: {tool_id!r}"
                )
            if not isinstance(upstream_tool_id, str) or not upstream_tool_id:
                raise ContractError(
                    f"crawl4ai-rag evidence item {index} has invalid upstream_tool_id"
                )
            if not isinstance(source_id, str) or not source_id:
                raise ContractError(
                    f"crawl4ai-rag evidence item {index} has invalid source_id"
                )
            if not isinstance(claim_id, str) or not claim_id:
                raise ContractError(
                    f"crawl4ai-rag evidence item {index} has invalid claim_id"
                )
            if not isinstance(payload, dict):
                raise ContractError(
                    f"crawl4ai-rag evidence item {index} payload must be an object"
                )

            content_sha256 = digest_json(payload)
            evidence_id = value.get("evidence_id") or digest_json(
                {
                    "tool_id": tool_id,
                    "upstream_tool_id": upstream_tool_id,
                    "source_id": source_id,
                    "claim_id": claim_id,
                    "content_sha256": content_sha256,
                }
            )
            if not isinstance(evidence_id, str) or not evidence_id:
                raise ContractError(
                    f"crawl4ai-rag evidence item {index} has invalid evidence_id"
                )
            generated = bool(value.get("generated", False))
            if content_sha256 in seen_hashes:
                duplicates.append(evidence_id)
                continue
            seen_hashes.add(content_sha256)
            independent = bool(value.get("independent", True)) and not generated
            if generated:
                generated_excluded.append(evidence_id)
            accepted.append(
                Crawl4AiRagEvidenceRecord(
                    evidence_id,
                    source_id,
                    claim_id,
                    tool_id,
                    upstream_tool_id,
                    content_sha256,
                    generated,
                    independent,
                    True,
                    payload,
                )
            )

        return Crawl4AiRagEvidenceResult(
            tuple(accepted),
            tuple(duplicates),
            tuple(generated_excluded),
        )
