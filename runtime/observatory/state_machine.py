from __future__ import annotations

import json
import os
import uuid

try:
    import fcntl
except ImportError:  # non-POSIX platforms (e.g. Windows) lack fcntl
    fcntl = None
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any, Iterable

from .common import ContractError, digest_json, utc_now
from .models import WorkflowState


TERMINAL_STATES = {
    WorkflowState.RELEASABLE,
    WorkflowState.BLOCKED,
    WorkflowState.INDETERMINATE,
    WorkflowState.FAILED,
    WorkflowState.CANCELLED,
    WorkflowState.SUPERSEDED,
}

ALLOWED_TRANSITIONS: dict[WorkflowState, set[WorkflowState]] = {
    WorkflowState.CREATED: {WorkflowState.ANCHORED, WorkflowState.BLOCKED, WorkflowState.CANCELLED},
    WorkflowState.ANCHORED: {WorkflowState.DISCOVERED, WorkflowState.BLOCKED, WorkflowState.INDETERMINATE},
    WorkflowState.DISCOVERED: {WorkflowState.MEASURED, WorkflowState.BLOCKED, WorkflowState.INDETERMINATE},
    WorkflowState.MEASURED: {
        WorkflowState.CORRECTION_REQUIRED,
        WorkflowState.VERIFICATION_REQUIRED,
        WorkflowState.BLOCKED,
        WorkflowState.INDETERMINATE,
    },
    WorkflowState.CORRECTION_REQUIRED: {
        WorkflowState.AWAITING_APPROVAL,
        WorkflowState.CORRECTED,
        WorkflowState.BLOCKED,
    },
    WorkflowState.AWAITING_APPROVAL: {
        WorkflowState.CORRECTED,
        WorkflowState.BLOCKED,
        WorkflowState.CANCELLED,
    },
    WorkflowState.CORRECTED: {WorkflowState.VERIFICATION_REQUIRED, WorkflowState.BLOCKED},
    WorkflowState.VERIFICATION_REQUIRED: {
        WorkflowState.VERIFIED,
        WorkflowState.CORRECTION_REQUIRED,
        WorkflowState.BLOCKED,
        WorkflowState.FAILED,
    },
    WorkflowState.VERIFIED: {WorkflowState.ADJUDICATION_REQUIRED, WorkflowState.BLOCKED},
    WorkflowState.ADJUDICATION_REQUIRED: {
        WorkflowState.ADJUDICATED,
        WorkflowState.CORRECTION_REQUIRED,
        WorkflowState.BLOCKED,
        WorkflowState.INDETERMINATE,
    },
    WorkflowState.ADJUDICATED: {
        WorkflowState.RELEASABLE,
        WorkflowState.CORRECTION_REQUIRED,
        WorkflowState.BLOCKED,
    },
}


@dataclass(frozen=True)
class TransitionRecord:
    transition_id: str
    workflow_id: str
    mission_id: str
    from_state: str
    to_state: str
    reason: str
    actor: str
    evidence_refs: tuple[str, ...]
    timestamp: str
    previous_record_hash: str
    metadata: dict[str, Any] = field(default_factory=dict)
    record_hash: str = ""

    def unsigned(self) -> dict[str, Any]:
        value = asdict(self)
        value.pop("record_hash", None)
        value["evidence_refs"] = list(self.evidence_refs)
        return value

    def to_dict(self) -> dict[str, Any]:
        value = self.unsigned()
        value["record_hash"] = self.record_hash
        return value


class DurableStateMachine:
    """Append-only, hash-chained workflow state machine."""

    def __init__(self, journal_path: Path | str):
        self.journal_path = Path(journal_path)

    def _records(self) -> list[dict[str, Any]]:
        if not self.journal_path.exists():
            return []
        records: list[dict[str, Any]] = []
        for line_number, line in enumerate(self.journal_path.read_text().splitlines(), start=1):
            if not line.strip():
                continue
            try:
                value = json.loads(line)
            except json.JSONDecodeError as exc:
                raise ContractError(f"invalid journal JSON at line {line_number}: {exc}") from exc
            if not isinstance(value, dict):
                raise ContractError(f"journal line {line_number} is not an object")
            records.append(value)
        return records

    def replay(self, workflow_id: str | None = None) -> list[dict[str, Any]]:
        previous_hash: dict[str, str] = {}
        previous_state: dict[str, WorkflowState] = {}
        seen_transition_ids: set[str] = set()
        verified: list[dict[str, Any]] = []
        for record in self._records():
            required = {
                "transition_id", "workflow_id", "mission_id", "from_state", "to_state", "reason",
                "actor", "evidence_refs", "timestamp", "previous_record_hash", "metadata", "record_hash",
            }
            missing = required - set(record)
            if missing:
                raise ContractError(f"transition record missing fields: {sorted(missing)}")
            transition_id = record["transition_id"]
            if transition_id in seen_transition_ids:
                raise ContractError(f"duplicate transition_id: {transition_id}")
            seen_transition_ids.add(transition_id)
            unsigned = dict(record)
            actual_hash = unsigned.pop("record_hash")
            expected_hash = digest_json(unsigned)
            if actual_hash != expected_hash:
                raise ContractError(f"transition hash mismatch: {transition_id}")
            wid = record["workflow_id"]
            expected_previous_hash = previous_hash.get(wid, "0" * 64)
            if record["previous_record_hash"] != expected_previous_hash:
                raise ContractError(f"transition chain mismatch: {transition_id}")
            from_state = WorkflowState(record["from_state"])
            to_state = WorkflowState(record["to_state"])
            expected_from = previous_state.get(wid, WorkflowState.CREATED)
            if from_state != expected_from:
                raise ContractError(
                    f"state continuity mismatch for {wid}: expected {expected_from.value}, got {from_state.value}"
                )
            allowed = ALLOWED_TRANSITIONS.get(from_state, set())
            if to_state not in allowed:
                raise ContractError(f"illegal transition in journal: {from_state.value} -> {to_state.value}")
            previous_hash[wid] = actual_hash
            previous_state[wid] = to_state
            if workflow_id is None or workflow_id == wid:
                verified.append(record)
        return verified

    def current_state(self, workflow_id: str) -> WorkflowState:
        records = self.replay(workflow_id)
        return WorkflowState(records[-1]["to_state"]) if records else WorkflowState.CREATED

    def transition(
        self,
        *,
        workflow_id: str,
        mission_id: str,
        to_state: WorkflowState | str,
        reason: str,
        actor: str,
        evidence_refs: Iterable[str] = (),
        metadata: dict[str, Any] | None = None,
        transition_id: str | None = None,
        expected_state: WorkflowState | str | None = None,
    ) -> dict[str, Any]:
        if not workflow_id or not mission_id or not reason or not actor:
            raise ContractError("workflow_id, mission_id, reason, and actor are required")
        target = WorkflowState(to_state)
        records = self.replay(workflow_id)
        transition_id = transition_id or str(uuid.uuid4())
        for existing in records:
            if existing["transition_id"] != transition_id:
                continue
            expected_payload = {
                "workflow_id": workflow_id,
                "mission_id": mission_id,
                "to_state": target.value,
                "reason": reason,
                "actor": actor,
                "evidence_refs": list(dict.fromkeys(evidence_refs)),
                "metadata": metadata or {},
            }
            if any(existing[key] != value for key, value in expected_payload.items()):
                raise ContractError(f"transition_id reused with different payload: {transition_id}")
            return existing
        current = WorkflowState(records[-1]["to_state"]) if records else WorkflowState.CREATED
        if expected_state is not None and current != WorkflowState(expected_state):
            raise ContractError(f"stale state: expected {WorkflowState(expected_state).value}, current {current.value}")
        if current in TERMINAL_STATES:
            raise ContractError(f"terminal state cannot transition: {current.value}")
        if target not in ALLOWED_TRANSITIONS.get(current, set()):
            raise ContractError(f"illegal transition: {current.value} -> {target.value}")
        previous_hash = records[-1]["record_hash"] if records else "0" * 64
        record = TransitionRecord(
            transition_id=transition_id,
            workflow_id=workflow_id,
            mission_id=mission_id,
            from_state=current.value,
            to_state=target.value,
            reason=reason,
            actor=actor,
            evidence_refs=tuple(dict.fromkeys(evidence_refs)),
            timestamp=utc_now(),
            previous_record_hash=previous_hash,
            metadata=metadata or {},
        )
        value = record.unsigned()
        value["record_hash"] = digest_json(value)
        self.journal_path.parent.mkdir(parents=True, exist_ok=True)
        with self.journal_path.open("a", encoding="utf-8") as handle:
            if fcntl is not None:
                fcntl.flock(handle.fileno(), fcntl.LOCK_EX)
            try:
                handle.write(json.dumps(value, sort_keys=True, ensure_ascii=False) + "\n")
                handle.flush()
                os.fsync(handle.fileno())
            finally:
                if fcntl is not None:
                    fcntl.flock(handle.fileno(), fcntl.LOCK_UN)
        return value
