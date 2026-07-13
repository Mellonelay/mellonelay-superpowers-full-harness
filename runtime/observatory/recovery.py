from __future__ import annotations

from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any

from .common import ContractError, digest_file, digest_json, load_json, utc_now
from .models import DriftStatus, WorkflowState
from .state_machine import DurableStateMachine


@dataclass(frozen=True)
class RecoveryReport:
    mission_id: str | None
    workflow_id: str | None
    status: DriftStatus
    anchor_digest: str | None
    current_state: str | None
    expected_state: str | None
    deltas: tuple[dict[str, Any], ...]
    required_action: str
    generated_at: str

    def to_dict(self) -> dict[str, Any]:
        value = asdict(self)
        value["status"] = self.status.value
        value["deltas"] = list(self.deltas)
        return value


def mission_anchor_digest(anchor: dict[str, Any]) -> str:
    payload = dict(anchor)
    payload.pop("anchor_digest", None)
    return digest_json(payload)


class RecoveryEngine:
    """Recover only from durable anchor, checkpoint, and journal state."""

    def recover(
        self,
        *,
        workspace_root: Path | str,
        anchor_path: Path | str,
        checkpoint_path: Path | str,
        journal_path: Path | str,
    ) -> RecoveryReport:
        root = Path(workspace_root).resolve()
        anchor_file = Path(anchor_path)
        checkpoint_file = Path(checkpoint_path)
        journal_file = Path(journal_path)
        if not anchor_file.exists():
            return self._report(None, None, DriftStatus.INDETERMINATE, None, None, None,
                                ({"kind": "missing_anchor", "path": str(anchor_file)},),
                                "restore the original mission anchor; do not synthesize a replacement")
        anchor = load_json(anchor_file)
        if not isinstance(anchor, dict):
            raise ContractError("mission anchor must be an object")
        mission_id = anchor.get("mission_id")
        stored_digest = anchor.get("anchor_digest")
        calculated_digest = mission_anchor_digest(anchor)
        if stored_digest != calculated_digest:
            return self._report(mission_id, None, DriftStatus.APPROVAL_REQUIRED, stored_digest, None, None,
                                ({"kind": "anchor_digest_mismatch", "calculated": calculated_digest},),
                                "stop and obtain approval for a corrected mission anchor")
        if not checkpoint_file.exists():
            return self._report(mission_id, None, DriftStatus.INDETERMINATE, stored_digest, None, None,
                                ({"kind": "missing_checkpoint", "path": str(checkpoint_file)},),
                                "restore a checkpoint before substantive work resumes")
        checkpoint = load_json(checkpoint_file)
        if not isinstance(checkpoint, dict):
            raise ContractError("recovery checkpoint must be an object")
        workflow_id = checkpoint.get("workflow_id")
        if checkpoint.get("mission_id") != mission_id or checkpoint.get("anchor_digest") != stored_digest:
            return self._report(mission_id, workflow_id, DriftStatus.APPROVAL_REQUIRED, stored_digest, None,
                                checkpoint.get("workflow_state"),
                                ({"kind": "checkpoint_anchor_mismatch"},),
                                "stop and reconcile the checkpoint with the approved anchor")
        if not journal_file.exists():
            return self._report(mission_id, workflow_id, DriftStatus.INDETERMINATE, stored_digest, None,
                                checkpoint.get("workflow_state"),
                                ({"kind": "missing_transition_journal", "path": str(journal_file)},),
                                "restore the append-only transition journal")
        machine = DurableStateMachine(journal_file)
        try:
            current_state = machine.current_state(workflow_id).value
        except ContractError as exc:
            return self._report(mission_id, workflow_id, DriftStatus.APPROVAL_REQUIRED, stored_digest, None,
                                checkpoint.get("workflow_state"),
                                ({"kind": "journal_integrity_failure", "detail": str(exc)},),
                                "stop; repair or restore the journal through an approved recovery procedure")
        deltas: list[dict[str, Any]] = []
        expected_state = checkpoint.get("workflow_state")
        if current_state != expected_state:
            deltas.append({"kind": "workflow_state_drift", "expected": expected_state, "actual": current_state,
                           "protected": True})
        for item in checkpoint.get("tracked_files", []):
            if not isinstance(item, dict) or not item.get("path"):
                raise ContractError("checkpoint tracked_files entries must be objects with paths")
            candidate = (root / item["path"]).resolve()
            if root != candidate and root not in candidate.parents:
                raise ContractError(f"checkpoint path escapes workspace: {item['path']}")
            protected = bool(item.get("protected", False))
            required = bool(item.get("required", True))
            if not candidate.exists():
                if required:
                    deltas.append({"kind": "missing_file", "path": item["path"], "protected": protected})
                continue
            actual = digest_file(candidate)
            if actual != item.get("sha256"):
                deltas.append({"kind": "content_drift", "path": item["path"], "expected": item.get("sha256"),
                               "actual": actual, "protected": protected})
        if not deltas:
            return self._report(mission_id, workflow_id, DriftStatus.NO_DRIFT, stored_digest, current_state,
                                expected_state, (), "resume only the next authorized transition")
        status = (
            DriftStatus.APPROVAL_REQUIRED
            if any(delta.get("protected") for delta in deltas)
            else DriftStatus.CORRECTABLE_DRIFT
        )
        action = (
            "obtain explicit approval before correcting protected drift"
            if status == DriftStatus.APPROVAL_REQUIRED
            else "apply a bounded reversible correction and re-run recovery"
        )
        return self._report(mission_id, workflow_id, status, stored_digest, current_state, expected_state,
                            tuple(deltas), action)

    @staticmethod
    def _report(
        mission_id: str | None,
        workflow_id: str | None,
        status: DriftStatus,
        anchor_digest: str | None,
        current_state: str | None,
        expected_state: str | None,
        deltas: tuple[dict[str, Any], ...],
        required_action: str,
    ) -> RecoveryReport:
        return RecoveryReport(
            mission_id=mission_id,
            workflow_id=workflow_id,
            status=status,
            anchor_digest=anchor_digest,
            current_state=current_state,
            expected_state=expected_state,
            deltas=deltas,
            required_action=required_action,
            generated_at=utc_now(),
        )
