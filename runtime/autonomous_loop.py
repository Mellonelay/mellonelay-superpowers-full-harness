from __future__ import annotations

import json
import os
import uuid
from pathlib import Path
from typing import Any

from runtime.observatory.common import digest_json

_ZERO_HASH = "0" * 64
_ALLOWED_STATUS = {"completed", "failed", "retry", "blocked"}


class DurableAgentLoop:
    """Atomic checkpoint plus append-only, hash-chained stage history."""

    def __init__(self, checkpoint_path: str | Path, retry_budget: int = 3):
        if not isinstance(retry_budget, int) or isinstance(retry_budget, bool) or not 0 <= retry_budget <= 5:
            raise ValueError("retry budget must be 0..5")
        self.path = Path(checkpoint_path)
        self.journal_path = self.path.with_suffix(self.path.suffix + ".journal.jsonl")
        self.retry_budget = retry_budget

    def start(self, mission_id: str, stages: list[str]) -> dict[str, Any]:
        if not mission_id or not stages or len(stages) != len(set(stages)):
            raise ValueError("mission and unique stages are required")
        if self.path.exists() or self.journal_path.exists():
            raise ValueError("loop already initialized")
        state = {
            "schema_version": 1,
            "mission_id": mission_id,
            "stages": stages,
            "current_stage": stages[0],
            "retry_count": 0,
            "retry_budget": self.retry_budget,
            "record_count": 0,
            "last_record_hash": _ZERO_HASH,
            "execution_authority": "execution-fabric",
            "human_approval_required": True,
            "merge_authority": "human",
            "production_authority": "human",
        }
        self._save(state)
        return state

    def load(self) -> dict[str, Any]:
        if not self.path.exists():
            raise ValueError("checkpoint missing")
        state = json.loads(self.path.read_text(encoding="utf-8"))
        records = self.replay()
        expected_hash = records[-1]["record_hash"] if records else _ZERO_HASH
        if state.get("record_count") != len(records) or state.get("last_record_hash") != expected_hash:
            raise ValueError("checkpoint and journal are inconsistent")
        return state

    def replay(self) -> list[dict[str, Any]]:
        if not self.journal_path.exists():
            return []
        records: list[dict[str, Any]] = []
        previous = _ZERO_HASH
        seen: set[str] = set()
        for line_number, line in enumerate(self.journal_path.read_text(encoding="utf-8").splitlines(), 1):
            if not line.strip():
                continue
            record = json.loads(line)
            record_id = record.get("record_id")
            if not record_id or record_id in seen:
                raise ValueError(f"invalid or duplicate loop record at line {line_number}")
            seen.add(record_id)
            actual = record.get("record_hash")
            unsigned = dict(record)
            unsigned.pop("record_hash", None)
            if actual != digest_json(unsigned):
                raise ValueError(f"loop record hash mismatch at line {line_number}")
            if record.get("previous_record_hash") != previous:
                raise ValueError(f"loop record chain mismatch at line {line_number}")
            previous = actual
            records.append(record)
        return records

    def record(
        self,
        stage: str,
        status: str,
        evidence_refs: list[str],
        *,
        record_id: str | None = None,
    ) -> dict[str, Any]:
        state = self.load()
        if stage not in state["stages"]:
            raise ValueError("unknown stage")
        if status not in _ALLOWED_STATUS:
            raise ValueError("invalid status")
        records = self.replay()
        record_id = record_id or str(uuid.uuid4())
        existing = next((item for item in records if item["record_id"] == record_id), None)
        if existing:
            if existing["stage"] == stage and existing["status"] == status and existing["evidence_refs"] == list(dict.fromkeys(evidence_refs)):
                return state
            raise ValueError("record_id reused with different payload")
        next_retry = state["retry_count"] + (1 if status == "retry" else 0)
        if next_retry > state["retry_budget"]:
            raise ValueError("retry budget exhausted")
        unsigned = {
            "record_id": record_id,
            "sequence": len(records) + 1,
            "mission_id": state["mission_id"],
            "stage": stage,
            "status": status,
            "evidence_refs": list(dict.fromkeys(evidence_refs)),
            "previous_record_hash": state["last_record_hash"],
        }
        record = {**unsigned, "record_hash": digest_json(unsigned)}
        self.journal_path.parent.mkdir(parents=True, exist_ok=True)
        with self.journal_path.open("a", encoding="utf-8") as handle:
            handle.write(json.dumps(record, sort_keys=True) + "\n")
            handle.flush()
            os.fsync(handle.fileno())
        state["retry_count"] = next_retry
        state["record_count"] = len(records) + 1
        state["last_record_hash"] = record["record_hash"]
        if status == "completed":
            index = state["stages"].index(stage)
            state["current_stage"] = state["stages"][min(index + 1, len(state["stages"]) - 1)]
        elif status in {"failed", "blocked"}:
            state["current_stage"] = stage
        self._save(state)
        return state

    def _save(self, state: dict[str, Any]) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        temporary = self.path.with_suffix(self.path.suffix + ".tmp")
        temporary.write_text(json.dumps(state, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        os.replace(temporary, self.path)
