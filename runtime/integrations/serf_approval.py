from __future__ import annotations

import json
import os
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any, Iterable

from runtime.observatory.approval_gate import (
    ApprovalContract,
    ApprovalDecision,
    ApprovalGate,
    MutationRequest,
)
from runtime.observatory.common import (
    ContractError,
    canonical_json,
    digest_json,
    parse_timestamp,
    utc_now,
)
from runtime.observatory.models import ApprovalOutcome
from runtime.observatory.schema_registry import SchemaRegistry


_SCHEMA_NAME = "serf-approval-event.schema.json"
_TERMINAL_RESOLUTIONS = {
    "deny": ("blocked", ("resolution_denied",)),
    "cancel": ("cancelled", ("resolution_cancelled",)),
    "timeout": ("timed_out", ("resolution_timed_out",)),
}


@dataclass(frozen=True)
class SerfApprovalRecord:
    record_id: str
    event_id: str
    resolution_event_id: str | None
    job_id: str
    correlation_id: str
    request_id: str
    mission_id: str
    decision: str
    state: str
    approval_outcome: str | None
    reason_codes: tuple[str, ...]
    matched_approval_id: str | None
    evidence_refs: tuple[str, ...]
    diagnostic_digest: str | None
    execution_allowed: bool
    observed_at: str
    previous_hash: str | None
    record_hash: str

    def to_dict(self) -> dict[str, Any]:
        value = asdict(self)
        value["reason_codes"] = list(self.reason_codes)
        value["evidence_refs"] = list(self.evidence_refs)
        return value


class SerfApprovalJournal:
    """Append-only hash-chained record of translated Serf approval events."""

    def __init__(self, path: str | Path):
        self.path = Path(path)

    def read_verified(self) -> list[dict[str, Any]]:
        if not self.path.exists():
            return []
        records: list[dict[str, Any]] = []
        previous_hash: str | None = None
        seen_ids: set[str] = set()
        for line_number, raw in enumerate(self.path.read_text(encoding="utf-8").splitlines(), 1):
            if not raw.strip():
                continue
            try:
                record = json.loads(raw)
            except json.JSONDecodeError as exc:
                raise ContractError(
                    f"invalid Serf approval journal line {line_number}: {exc}"
                ) from exc
            supplied_hash = record.get("record_hash")
            payload = {key: value for key, value in record.items() if key != "record_hash"}
            if supplied_hash != digest_json(payload):
                raise ContractError(f"Serf approval journal hash mismatch at line {line_number}")
            if record.get("previous_hash") != previous_hash:
                raise ContractError(f"Serf approval journal chain mismatch at line {line_number}")
            record_id = record.get("record_id")
            if not record_id or record_id in seen_ids:
                raise ContractError(f"invalid or duplicate Serf approval record at line {line_number}")
            if record.get("execution_allowed") is True and record.get("state") != "allowed":
                raise ContractError(
                    f"Serf approval journal allows execution outside allowed state at line {line_number}"
                )
            seen_ids.add(record_id)
            previous_hash = supplied_hash
            records.append(record)
        return records

    def append(self, record: SerfApprovalRecord) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self.path.open("ab") as handle:
            handle.write(canonical_json(record.to_dict()) + b"\n")
            handle.flush()
            os.fsync(handle.fileno())


class SerfApprovalTranslator:
    """Translate Serf ask/defer events into the existing approval authority."""

    def __init__(
        self,
        *,
        registry: SchemaRegistry | None = None,
        approval_gate: ApprovalGate | None = None,
    ):
        self.registry = registry or SchemaRegistry()
        self.approval_gate = approval_gate or ApprovalGate()

    def translate(
        self,
        request_event: dict[str, Any],
        contracts: Iterable[ApprovalContract | dict[str, Any]],
        *,
        journal_path: str | Path,
        resolution_event: dict[str, Any] | None = None,
        now: str | None = None,
    ) -> SerfApprovalRecord:
        self.registry.validate(_SCHEMA_NAME, request_event)
        if request_event["event_type"] != "request":
            raise ContractError("Serf approval translation requires a request event")
        resolution = None
        if resolution_event is not None:
            self.registry.validate(_SCHEMA_NAME, resolution_event)
            if resolution_event["event_type"] != "resolution":
                raise ContractError("Serf approval resolution must have event_type=resolution")
            resolution = resolution_event

        evaluated_at = now or utc_now()
        if parse_timestamp(request_event["occurred_at"]) > parse_timestamp(evaluated_at):
            raise ContractError("Serf approval request event cannot occur in the future")

        mutation = MutationRequest.from_dict(request_event["mutation_request"])
        self._assert_request_identity(request_event, mutation)
        if resolution is not None:
            self._assert_resolution_identity(request_event, resolution)
            if parse_timestamp(resolution["occurred_at"]) < parse_timestamp(
                request_event["occurred_at"]
            ):
                raise ContractError("Serf approval resolution predates its request")
            if parse_timestamp(resolution["occurred_at"]) > parse_timestamp(evaluated_at):
                raise ContractError("Serf approval resolution cannot occur in the future")

        parsed_contracts = [
            item if isinstance(item, ApprovalContract) else ApprovalContract.from_dict(item)
            for item in contracts
        ]
        decision = request_event["decision"]
        state: str
        outcome: ApprovalDecision | None = None
        reason_codes: tuple[str, ...]

        if resolution is not None and resolution["outcome"] in _TERMINAL_RESOLUTIONS:
            state, reason_codes = _TERMINAL_RESOLUTIONS[resolution["outcome"]]
        elif decision == "defer" and resolution is None:
            denial = self.approval_gate.evaluate(
                mutation, parsed_contracts, now=evaluated_at
            )
            if denial.outcome == ApprovalOutcome.BLOCKED:
                state = "blocked"
                outcome = denial
                reason_codes = denial.reason_codes
            else:
                state = "deferred"
                reason_codes = ("valid_resume_event_required",)
        else:
            if decision == "defer":
                if resolution is None or resolution["outcome"] != "resume":
                    raise ContractError("defer requires a valid resume resolution")
            elif decision == "ask" and resolution is not None:
                if resolution["outcome"] != "resume":
                    raise ContractError("ask resolution must be resume, deny, cancel, or timeout")
            outcome = self.approval_gate.evaluate(
                mutation, parsed_contracts, now=evaluated_at
            )
            if outcome.outcome == ApprovalOutcome.ALLOW:
                state = "allowed"
            elif outcome.outcome == ApprovalOutcome.APPROVAL_REQUIRED:
                state = "approval_required"
            else:
                state = "blocked"
            reason_codes = outcome.reason_codes

        matched_approval_id = outcome.matched_approval_id if outcome else None
        evidence_refs = [request_event["evidence_ref"]]
        if resolution is not None:
            evidence_refs.append(resolution["evidence_ref"])
        if matched_approval_id:
            matched = next(
                contract
                for contract in parsed_contracts
                if contract.approval_id == matched_approval_id
            )
            evidence_refs.append(matched.evidence_ref)
        evidence_refs = list(dict.fromkeys(evidence_refs))

        diagnostic = request_event.get("diagnostic_message")
        diagnostic_digest = digest_json(diagnostic) if diagnostic else None
        journal = SerfApprovalJournal(journal_path)
        records = journal.read_verified()
        previous_hash = records[-1]["record_hash"] if records else None
        record_identity = {
            "event_id": request_event["event_id"],
            "resolution_event_id": resolution["event_id"] if resolution else None,
            "state": state,
            "matched_approval_id": matched_approval_id,
            "evaluated_at": evaluated_at,
        }
        record_id = digest_json(record_identity)
        if any(record["record_id"] == record_id for record in records):
            raise ContractError(f"duplicate Serf approval translation: {record_id}")
        base = {
            "record_id": record_id,
            "event_id": request_event["event_id"],
            "resolution_event_id": resolution["event_id"] if resolution else None,
            "job_id": request_event["job_id"],
            "correlation_id": request_event["correlation_id"],
            "request_id": mutation.request_id,
            "mission_id": mutation.mission_id,
            "decision": decision,
            "state": state,
            "approval_outcome": outcome.outcome.value if outcome else None,
            "reason_codes": list(reason_codes),
            "matched_approval_id": matched_approval_id,
            "evidence_refs": evidence_refs,
            "diagnostic_digest": diagnostic_digest,
            "execution_allowed": state == "allowed",
            "observed_at": evaluated_at,
            "previous_hash": previous_hash,
        }
        record = SerfApprovalRecord(
            record_id=record_id,
            event_id=request_event["event_id"],
            resolution_event_id=resolution["event_id"] if resolution else None,
            job_id=request_event["job_id"],
            correlation_id=request_event["correlation_id"],
            request_id=mutation.request_id,
            mission_id=mutation.mission_id,
            decision=decision,
            state=state,
            approval_outcome=outcome.outcome.value if outcome else None,
            reason_codes=reason_codes,
            matched_approval_id=matched_approval_id,
            evidence_refs=tuple(evidence_refs),
            diagnostic_digest=diagnostic_digest,
            execution_allowed=state == "allowed",
            observed_at=evaluated_at,
            previous_hash=previous_hash,
            record_hash=digest_json(base),
        )
        journal.append(record)
        return record

    @staticmethod
    def _assert_request_identity(
        event: dict[str, Any], mutation: MutationRequest
    ) -> None:
        if event["request_id"] != mutation.request_id:
            raise ContractError("Serf approval request_id does not match mutation request")
        if event["mission_id"] != mutation.mission_id:
            raise ContractError("Serf approval mission_id does not match mutation request")

    @staticmethod
    def _assert_resolution_identity(
        request: dict[str, Any], resolution: dict[str, Any]
    ) -> None:
        for field in ("job_id", "correlation_id", "request_id", "mission_id"):
            if resolution[field] != request[field]:
                raise ContractError(f"Serf approval resolution {field} mismatch")
