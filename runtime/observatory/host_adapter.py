from __future__ import annotations

import json
import os
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any, Iterable

from .approval_gate import ApprovalContract, ApprovalDecision, ApprovalGate, MutationRequest
from .common import ContractError, canonical_json, digest_json, utc_now


OBSERVE_ONLY = "observe_only"


@dataclass(frozen=True)
class HostActionRequest:
    action_id: str
    host: str
    mode: str
    mutation_request: MutationRequest

    @classmethod
    def from_dict(cls, value: dict[str, Any]) -> "HostActionRequest":
        try:
            request = cls(
                action_id=value["action_id"],
                host=value["host"],
                mode=value["mode"],
                mutation_request=MutationRequest.from_dict(value["mutation_request"]),
            )
        except (KeyError, TypeError) as exc:
            raise ContractError(f"invalid host action request: {exc}") from exc
        if not request.action_id or not request.host:
            raise ContractError("host action requires action_id and host")
        if request.mode != OBSERVE_ONLY:
            raise ContractError("Phase 8 host adapter supports observe_only mode exclusively")
        return request


@dataclass(frozen=True)
class HostObservation:
    observation_id: str
    action_id: str
    host: str
    mode: str
    request_id: str
    mission_id: str
    predicted_outcome: str
    reason_codes: tuple[str, ...]
    matched_approval_id: str | None
    enforcement_applied: bool
    execution_performed: bool
    observed_at: str
    previous_hash: str | None
    record_hash: str

    def to_dict(self) -> dict[str, Any]:
        value = asdict(self)
        value["reason_codes"] = list(self.reason_codes)
        return value

class HostObservationJournal:
    """Append-only hash-chained journal for observe-only host decisions."""

    def __init__(self, path: str | Path):
        self.path = Path(path)

    def read_verified(self) -> list[dict[str, Any]]:
        if not self.path.exists():
            return []
        records: list[dict[str, Any]] = []
        previous_hash: str | None = None
        seen_ids: set[str] = set()
        for line_number, raw in enumerate(self.path.read_text().splitlines(), start=1):
            if not raw.strip():
                continue
            try:
                record = json.loads(raw)
            except json.JSONDecodeError as exc:
                raise ContractError(
                    f"invalid host observation journal line {line_number}: {exc}"
                ) from exc
            supplied_hash = record.get("record_hash")
            payload = {key: value for key, value in record.items() if key != "record_hash"}
            if supplied_hash != digest_json(payload):
                raise ContractError(f"host observation hash mismatch at line {line_number}")
            if record.get("previous_hash") != previous_hash:
                raise ContractError(f"host observation chain mismatch at line {line_number}")
            observation_id = record.get("observation_id")
            if not observation_id or observation_id in seen_ids:
                raise ContractError(
                    f"invalid or duplicate observation_id at line {line_number}"
                )
            if record.get("mode") != OBSERVE_ONLY:
                raise ContractError(f"non-observe-only record at line {line_number}")
            if record.get("enforcement_applied") is not False:
                raise ContractError(f"unexpected enforcement flag at line {line_number}")
            if record.get("execution_performed") is not False:
                raise ContractError(f"unexpected execution flag at line {line_number}")
            seen_ids.add(observation_id)
            previous_hash = supplied_hash
            records.append(record)
        return records

    def append(self, observation: HostObservation) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self.path.open("ab") as handle:
            handle.write(canonical_json(observation.to_dict()) + b"\n")
            handle.flush()
            os.fsync(handle.fileno())


class ObserveOnlyHostAdapter:
    """Evaluate proposed host mutations without executing or enforcing them."""

    def observe(
        self,
        action: HostActionRequest | dict[str, Any],
        contracts: Iterable[ApprovalContract | dict[str, Any]],
        *,
        journal_path: str | Path,
        now: str | None = None,
    ) -> HostObservation:
        parsed_action = (
            action
            if isinstance(action, HostActionRequest)
            else HostActionRequest.from_dict(action)
        )
        journal = HostObservationJournal(journal_path)
        records = journal.read_verified()
        if any(record["action_id"] == parsed_action.action_id for record in records):
            raise ContractError(f"duplicate host action_id: {parsed_action.action_id}")
        evaluated_at = now or utc_now()
        decision: ApprovalDecision = ApprovalGate().evaluate(
            parsed_action.mutation_request,
            contracts,
            now=evaluated_at,
        )
        previous_hash = records[-1]["record_hash"] if records else None
        base = {
            "action_id": parsed_action.action_id,
            "host": parsed_action.host,
            "mode": OBSERVE_ONLY,
            "request_id": decision.request_id,
            "mission_id": decision.mission_id,
            "predicted_outcome": decision.outcome.value,
            "reason_codes": list(decision.reason_codes),
            "matched_approval_id": decision.matched_approval_id,
            "enforcement_applied": False,
            "execution_performed": False,
            "observed_at": evaluated_at,
            "previous_hash": previous_hash,
        }
        observation_id = digest_json(
            {"action": parsed_action.action_id, "decision": decision.decision_id}
        )
        payload = {"observation_id": observation_id, **base}
        observation = HostObservation(
            observation_id=observation_id,
            action_id=parsed_action.action_id,
            host=parsed_action.host,
            mode=OBSERVE_ONLY,
            request_id=decision.request_id,
            mission_id=decision.mission_id,
            predicted_outcome=decision.outcome.value,
            reason_codes=decision.reason_codes,
            matched_approval_id=decision.matched_approval_id,
            enforcement_applied=False,
            execution_performed=False,
            observed_at=evaluated_at,
            previous_hash=previous_hash,
            record_hash=digest_json(payload),
        )
        journal.append(observation)
        return observation
