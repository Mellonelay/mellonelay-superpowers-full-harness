from __future__ import annotations

import re
from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from typing import Any

from .common import ContractError, parse_timestamp
from .models import EvidenceResult, ProofClass


HEX64 = re.compile(r"^[a-f0-9]{64}$")


@dataclass(frozen=True)
class EvidenceRecord:
    evidence_id: str
    claim_id: str
    proof_class: ProofClass
    result: EvidenceResult
    source_uri: str
    source_digest: str
    observed_at: str
    producer: str
    scope: tuple[str, ...]
    command: str | None = None
    exit_code: int | None = None
    details: dict[str, Any] = field(default_factory=dict)

    @classmethod
    def from_dict(cls, value: dict[str, Any]) -> "EvidenceRecord":
        try:
            record = cls(
                evidence_id=value["evidence_id"],
                claim_id=value["claim_id"],
                proof_class=ProofClass(value["proof_class"]),
                result=EvidenceResult(value["result"]),
                source_uri=value["source_uri"],
                source_digest=value["source_digest"],
                observed_at=value["observed_at"],
                producer=value["producer"],
                scope=tuple(value.get("scope", [])),
                command=value.get("command"),
                exit_code=value.get("exit_code"),
                details=value.get("details", {}),
            )
        except (KeyError, TypeError, ValueError) as exc:
            raise ContractError(f"invalid evidence record: {exc}") from exc
        record.validate()
        return record

    def validate(self) -> None:
        if not all((self.evidence_id, self.claim_id, self.source_uri, self.producer)):
            raise ContractError("evidence identifiers, source_uri, and producer are required")
        if not HEX64.fullmatch(self.source_digest):
            raise ContractError("source_digest must be a lowercase SHA-256 digest")
        parse_timestamp(self.observed_at)
        if not self.scope:
            raise ContractError("evidence scope cannot be empty")
        if self.proof_class == ProofClass.RUNTIME_VERIFIED and self.exit_code is None:
            raise ContractError("runtime_verified evidence requires exit_code")

    def to_dict(self) -> dict[str, Any]:
        value = asdict(self)
        value["proof_class"] = self.proof_class.value
        value["result"] = self.result.value
        value["scope"] = list(self.scope)
        return value


@dataclass(frozen=True)
class InvariantRequirement:
    invariant_id: str
    description: str
    proof_class: ProofClass
    scope: tuple[str, ...]
    critical: bool = True
    max_age_seconds: int | None = None

    @classmethod
    def from_dict(cls, value: dict[str, Any]) -> "InvariantRequirement":
        try:
            requirement = cls(
                invariant_id=value["invariant_id"],
                description=value["description"],
                proof_class=ProofClass(value["proof_class"]),
                scope=tuple(value.get("scope", [])),
                critical=bool(value.get("critical", True)),
                max_age_seconds=value.get("max_age_seconds"),
            )
        except (KeyError, TypeError, ValueError) as exc:
            raise ContractError(f"invalid invariant requirement: {exc}") from exc
        if not requirement.invariant_id or not requirement.description or not requirement.scope:
            raise ContractError("invariant id, description, and scope are required")
        return requirement


def evidence_satisfies(
    evidence: EvidenceRecord,
    requirement: InvariantRequirement,
    *,
    now: str | None = None,
) -> tuple[bool, tuple[str, ...]]:
    """Require exact proof-class identity; stronger-looking classes never substitute."""
    reasons: list[str] = []
    if evidence.proof_class != requirement.proof_class:
        reasons.append("proof_class_mismatch")
    if evidence.result != EvidenceResult.PASS:
        reasons.append("evidence_result_not_pass")
    if not set(requirement.scope).issubset(set(evidence.scope)):
        reasons.append("scope_mismatch")
    if requirement.max_age_seconds is not None:
        reference = parse_timestamp(now) if now else datetime.now(timezone.utc)
        age = (reference - parse_timestamp(evidence.observed_at)).total_seconds()
        if age < 0 or age > requirement.max_age_seconds:
            reasons.append("stale_evidence")
    return not reasons, tuple(reasons)
