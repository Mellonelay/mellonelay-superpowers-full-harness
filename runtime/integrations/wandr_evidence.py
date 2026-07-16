from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Iterable

from runtime.observatory.common import ContractError, digest_json


@dataclass(frozen=True)
class WandrEvidenceRecord:
    evidence_id: str
    source_id: str
    claim_id: str
    content_sha256: str
    generated: bool
    independent: bool
    payload: dict[str, Any]

    def as_dict(self) -> dict[str, Any]:
        return {
            "evidence_id": self.evidence_id,
            "source_id": self.source_id,
            "claim_id": self.claim_id,
            "content_sha256": self.content_sha256,
            "generated": self.generated,
            "independent": self.independent,
            "payload": self.payload,
        }


@dataclass(frozen=True)
class WandrEvidenceResult:
    accepted: tuple[WandrEvidenceRecord, ...]
    duplicates: tuple[str, ...]
    generated_excluded_from_independent_count: tuple[str, ...]

    def summary(self) -> dict[str, Any]:
        return {
            "accepted": len(self.accepted),
            "duplicates": len(self.duplicates),
            "generated_excluded_from_independent_count": len(self.generated_excluded_from_independent_count),
            "independent_evidence_count": sum(1 for record in self.accepted if record.independent),
            "execution_authority": "none",
        }


class WandrEvidenceAdapter:
    """Normalize WANDR evidence without granting execution or duplicate weight."""

    required_fields = ("source_id", "claim_id", "payload")

    def ingest(self, values: Iterable[dict[str, Any]]) -> WandrEvidenceResult:
        accepted: list[WandrEvidenceRecord] = []
        duplicates: list[str] = []
        generated_excluded: list[str] = []
        seen_hashes: set[str] = set()

        for index, value in enumerate(values):
            if not isinstance(value, dict):
                raise ContractError(f"WANDR evidence item {index} must be an object")
            missing = [field for field in self.required_fields if field not in value]
            if missing:
                raise ContractError(f"WANDR evidence item {index} missing required fields: {missing}")
            source_id = value["source_id"]
            claim_id = value["claim_id"]
            payload = value["payload"]
            if not isinstance(source_id, str) or not source_id:
                raise ContractError(f"WANDR evidence item {index} has invalid source_id")
            if not isinstance(claim_id, str) or not claim_id:
                raise ContractError(f"WANDR evidence item {index} has invalid claim_id")
            if not isinstance(payload, dict):
                raise ContractError(f"WANDR evidence item {index} payload must be an object")

            content_sha256 = digest_json(payload)
            evidence_id = value.get("evidence_id") or digest_json({"source_id": source_id, "claim_id": claim_id, "content_sha256": content_sha256})
            if not isinstance(evidence_id, str) or not evidence_id:
                raise ContractError(f"WANDR evidence item {index} has invalid evidence_id")
            generated = bool(value.get("generated", False))
            if content_sha256 in seen_hashes:
                duplicates.append(evidence_id)
                continue
            seen_hashes.add(content_sha256)
            independent = bool(value.get("independent", True)) and not generated
            if generated:
                generated_excluded.append(evidence_id)
            accepted.append(WandrEvidenceRecord(evidence_id, source_id, claim_id, content_sha256, generated, independent, payload))

        return WandrEvidenceResult(tuple(accepted), tuple(duplicates), tuple(generated_excluded))
