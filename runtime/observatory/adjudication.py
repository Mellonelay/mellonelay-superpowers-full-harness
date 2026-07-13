from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Any, Iterable

from .common import ContractError, digest_json, utc_now
from .evidence import EvidenceRecord, InvariantRequirement, evidence_satisfies
from .models import ActorKind, EvidenceResult, Verdict


@dataclass(frozen=True)
class InvariantFinding:
    invariant_id: str
    status: str
    evidence_ids: tuple[str, ...]
    reasons: tuple[str, ...]
    critical: bool


@dataclass(frozen=True)
class AdjudicationRecord:
    adjudication_id: str
    claim_id: str
    verdict: Verdict
    reviewer: str
    reviewer_kind: ActorKind
    executor: str
    findings: tuple[InvariantFinding, ...]
    dissent: tuple[str, ...]
    generated_at: str

    def to_dict(self) -> dict[str, Any]:
        value = asdict(self)
        value["verdict"] = self.verdict.value
        value["reviewer_kind"] = self.reviewer_kind.value
        value["findings"] = [
            {
                **asdict(item),
                "evidence_ids": list(item.evidence_ids),
                "reasons": list(item.reasons),
            }
            for item in self.findings
        ]
        value["dissent"] = list(self.dissent)
        return value


class Adjudicator:
    """Independent invariant-to-evidence adjudication; exit code alone is never success."""

    def adjudicate(
        self,
        *,
        claim_id: str,
        requirements: Iterable[InvariantRequirement | dict[str, Any]],
        evidence: Iterable[EvidenceRecord | dict[str, Any]],
        reviewer: str,
        reviewer_kind: ActorKind | str,
        executor: str,
        dissent: Iterable[str] = (),
        now: str | None = None,
    ) -> AdjudicationRecord:
        reviewer_type = ActorKind(reviewer_kind)
        if reviewer_type not in {ActorKind.USER, ActorKind.QUORUM, ActorKind.EXTERNAL_POLICY}:
            raise ContractError("adjudicator must be user, quorum, or external_policy")
        if reviewer == executor:
            raise ContractError("executor cannot independently adjudicate its own claim")
        reqs = [
            item if isinstance(item, InvariantRequirement) else InvariantRequirement.from_dict(item)
            for item in requirements
        ]
        records = [
            item if isinstance(item, EvidenceRecord) else EvidenceRecord.from_dict(item)
            for item in evidence
        ]
        if not claim_id or not reqs:
            raise ContractError("claim_id and at least one invariant are required")
        findings: list[InvariantFinding] = []
        for requirement in reqs:
            candidates = [record for record in records if record.claim_id == claim_id]
            matching: list[EvidenceRecord] = []
            mismatch_reasons: list[str] = []
            for record in candidates:
                ok, reasons = evidence_satisfies(record, requirement, now=now)
                if ok:
                    matching.append(record)
                else:
                    mismatch_reasons.extend(reasons)
            failing = [
                record for record in candidates
                if record.proof_class == requirement.proof_class
                and set(requirement.scope).issubset(set(record.scope))
                and record.result == EvidenceResult.FAIL
            ]
            if failing:
                findings.append(InvariantFinding(requirement.invariant_id, "fail",
                                                 tuple(record.evidence_id for record in failing),
                                                 ("negative_evidence",), requirement.critical))
            elif matching:
                findings.append(
                    InvariantFinding(
                        requirement.invariant_id,
                        "pass",
                        tuple(record.evidence_id for record in matching),
                        (),
                        requirement.critical,
                    )
                )
            else:
                findings.append(InvariantFinding(requirement.invariant_id, "unproven", (),
                                                 tuple(dict.fromkeys(mismatch_reasons)) or ("missing_evidence",),
                                                 requirement.critical))
        dissent_items = tuple(dict.fromkeys(dissent))
        if dissent_items:
            verdict = Verdict.BLOCKED
        elif any(item.status == "fail" for item in findings):
            verdict = Verdict.REFUTED
        elif any(item.status == "unproven" and item.critical for item in findings):
            verdict = Verdict.BLOCKED
        elif any(item.status == "unproven" for item in findings):
            verdict = Verdict.INDETERMINATE
        else:
            verdict = Verdict.VERIFIED
        generated_at = now or utc_now()
        payload = {
            "claim_id": claim_id,
            "verdict": verdict.value,
            "reviewer": reviewer,
            "reviewer_kind": reviewer_type.value,
            "executor": executor,
            "findings": [asdict(item) for item in findings],
            "dissent": list(dissent_items),
            "generated_at": generated_at,
        }
        return AdjudicationRecord(
            adjudication_id=digest_json(payload),
            claim_id=claim_id,
            verdict=verdict,
            reviewer=reviewer,
            reviewer_kind=reviewer_type,
            executor=executor,
            findings=tuple(findings),
            dissent=dissent_items,
            generated_at=generated_at,
        )
