from __future__ import annotations

import fnmatch
from dataclasses import asdict, dataclass
from typing import Any, Iterable

from .common import ContractError, digest_json, parse_timestamp, utc_now
from .models import ActorKind, ApprovalOutcome, ApprovalState, ConstraintEffect


CONSEQUENTIAL_OPERATIONS = {
    "write",
    "delete",
    "rename",
    "execute",
    "content_mutation",
    "scope_change",
    "objective_change",
}


@dataclass(frozen=True)
class MutationRequest:
    request_id: str
    mission_id: str
    operation: str
    targets: tuple[str, ...]
    semantic_delta: str
    requester: str
    requester_kind: ActorKind
    constraint_effect: ConstraintEffect
    content_digest: str | None = None

    @classmethod
    def from_dict(cls, value: dict[str, Any]) -> "MutationRequest":
        try:
            request = cls(
                request_id=value["request_id"],
                mission_id=value["mission_id"],
                operation=value["operation"],
                targets=tuple(value.get("targets", [])),
                semantic_delta=value.get("semantic_delta", ""),
                requester=value["requester"],
                requester_kind=ActorKind(value["requester_kind"]),
                constraint_effect=ConstraintEffect(value.get("constraint_effect", "unknown")),
                content_digest=value.get("content_digest"),
            )
        except (KeyError, ValueError, TypeError) as exc:
            raise ContractError(f"invalid mutation request: {exc}") from exc
        if not request.request_id or not request.mission_id or not request.operation or not request.requester:
            raise ContractError("mutation request identifiers and operation are required")
        if request.operation in CONSEQUENTIAL_OPERATIONS and not request.targets:
            raise ContractError("consequential mutation requests require at least one target")
        return request


@dataclass(frozen=True)
class ApprovalContract:
    approval_id: str
    request_id: str
    mission_id: str
    state: ApprovalState
    authorization_basis: str
    reviewer: str
    reviewer_kind: ActorKind
    allowed_operations: tuple[str, ...]
    allowed_targets: tuple[str, ...]
    evidence_ref: str
    expires_at: str | None = None

    @classmethod
    def from_dict(cls, value: dict[str, Any]) -> "ApprovalContract":
        try:
            contract = cls(
                approval_id=value["approval_id"],
                request_id=value["request_id"],
                mission_id=value["mission_id"],
                state=ApprovalState(value["state"]),
                authorization_basis=value["authorization_basis"],
                reviewer=value["reviewer"],
                reviewer_kind=ActorKind(value["reviewer_kind"]),
                allowed_operations=tuple(value.get("allowed_operations", [])),
                allowed_targets=tuple(value.get("allowed_targets", [])),
                evidence_ref=value.get("evidence_ref", ""),
                expires_at=value.get("expires_at"),
            )
        except (KeyError, ValueError, TypeError) as exc:
            raise ContractError(f"invalid approval contract: {exc}") from exc
        if not contract.approval_id or not contract.reviewer or not contract.evidence_ref:
            raise ContractError("approval contract requires approval_id, reviewer, and evidence_ref")
        return contract


@dataclass(frozen=True)
class ApprovalDecision:
    decision_id: str
    request_id: str
    mission_id: str
    outcome: ApprovalOutcome
    reason_codes: tuple[str, ...]
    matched_approval_id: str | None
    evaluated_at: str

    def to_dict(self) -> dict[str, Any]:
        value = asdict(self)
        value["outcome"] = self.outcome.value
        value["reason_codes"] = list(self.reason_codes)
        return value


class ApprovalGate:
    """Fail-closed authorization for consequential mutations."""

    def evaluate(
        self,
        request: MutationRequest | dict[str, Any],
        contracts: Iterable[ApprovalContract | dict[str, Any]],
        *,
        now: str | None = None,
    ) -> ApprovalDecision:
        req = request if isinstance(request, MutationRequest) else MutationRequest.from_dict(request)
        now_value = now or utc_now()
        if req.operation not in CONSEQUENTIAL_OPERATIONS:
            return self._decision(req, ApprovalOutcome.ALLOW, ("non_consequential_operation",), None, now_value)
        parsed = [c if isinstance(c, ApprovalContract) else ApprovalContract.from_dict(c) for c in contracts]
        denied = [c for c in parsed if self._matches(req, c, now_value) and c.state == ApprovalState.DENIED]
        if denied:
            return self._decision(req, ApprovalOutcome.BLOCKED, ("explicit_denial",), denied[0].approval_id, now_value)
        candidates = [
            c for c in parsed
            if self._matches(req, c, now_value)
            and c.state in {ApprovalState.PREAUTHORIZED, ApprovalState.APPROVED}
        ]
        for contract in candidates:
            reasons = self._authority_failures(req, contract)
            if not reasons:
                return self._decision(
                    req,
                    ApprovalOutcome.ALLOW,
                    ("approval_contract_matched",),
                    contract.approval_id,
                    now_value,
                )
        if candidates:
            reasons = tuple(
                dict.fromkeys(
                    reason
                    for contract in candidates
                    for reason in self._authority_failures(req, contract)
                )
            )
            return self._decision(
                req,
                ApprovalOutcome.BLOCKED,
                reasons or ("approval_contract_invalid",),
                None,
                now_value,
            )
        return self._decision(
            req,
            ApprovalOutcome.APPROVAL_REQUIRED,
            ("no_matching_approval",),
            None,
            now_value,
        )

    @staticmethod
    def _matches(req: MutationRequest, contract: ApprovalContract, now: str) -> bool:
        if contract.request_id != req.request_id or contract.mission_id != req.mission_id:
            return False
        if contract.expires_at and parse_timestamp(contract.expires_at) < parse_timestamp(now):
            return False
        if req.operation not in contract.allowed_operations:
            return False
        return all(
            any(fnmatch.fnmatchcase(target, pattern) for pattern in contract.allowed_targets)
            for target in req.targets
        )

    @staticmethod
    def _authority_failures(req: MutationRequest, contract: ApprovalContract) -> tuple[str, ...]:
        failures: list[str] = []
        if contract.reviewer_kind in {ActorKind.MODEL, ActorKind.SYSTEM}:
            failures.append("reviewer_lacks_approval_authority")
        if req.requester_kind == ActorKind.MODEL and contract.reviewer == req.requester:
            failures.append("self_approval_forbidden")
        if req.constraint_effect != ConstraintEffect.PRESERVED:
            if contract.state != ApprovalState.APPROVED:
                failures.append("constraint_change_requires_separate_approval")
            if contract.reviewer_kind != ActorKind.USER:
                failures.append("constraint_change_requires_user_approval")
        if contract.state == ApprovalState.PREAUTHORIZED:
            if contract.authorization_basis != "explicit_transformation_request":
                failures.append("invalid_preauthorization_basis")
            if req.constraint_effect != ConstraintEffect.PRESERVED:
                failures.append("preauthorization_cannot_change_constraints")
        return tuple(dict.fromkeys(failures))

    @staticmethod
    def _decision(
        req: MutationRequest,
        outcome: ApprovalOutcome,
        reason_codes: tuple[str, ...],
        approval_id: str | None,
        evaluated_at: str,
    ) -> ApprovalDecision:
        payload = {
            "request_id": req.request_id,
            "mission_id": req.mission_id,
            "outcome": outcome.value,
            "reason_codes": list(reason_codes),
            "matched_approval_id": approval_id,
            "evaluated_at": evaluated_at,
        }
        return ApprovalDecision(
            decision_id=digest_json(payload),
            request_id=req.request_id,
            mission_id=req.mission_id,
            outcome=outcome,
            reason_codes=reason_codes,
            matched_approval_id=approval_id,
            evaluated_at=evaluated_at,
        )
