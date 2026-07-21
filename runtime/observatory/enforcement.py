from __future__ import annotations

import hashlib
import json
import os
from dataclasses import asdict, dataclass, replace
from pathlib import Path
from typing import Any, Iterable, Protocol

from .approval_gate import ApprovalContract, ApprovalDecision, ApprovalGate, MutationRequest
from .common import ContractError, atomic_write_json, canonical_json, digest_file, digest_json, load_json, utc_now
from .evidence import EvidenceRecord
from .models import EvidenceResult, ProofClass
from .recovery import mission_anchor_digest

ENFORCE_MODE = "enforce"
_ALLOWED_EXECUTIONS = {"write_text", "delete", "rename"}


class ExecutionFabricClient(Protocol):
    """The only interface allowed to receive approved host mutations."""

    def submit(self, request: dict[str, Any]) -> dict[str, Any]: ...


def _sha256_text(value: str) -> str:
    return hashlib.sha256(value.encode("utf-8")).hexdigest()


@dataclass(frozen=True)
class HostExecutionSpec:
    kind: str
    target: str
    destination: str | None = None
    content: str | None = None
    expected_sha256: str | None = None

    @classmethod
    def from_dict(cls, value: dict[str, Any]) -> "HostExecutionSpec":
        try:
            spec = cls(
                kind=value["kind"],
                target=value["target"],
                destination=value.get("destination"),
                content=value.get("content"),
                expected_sha256=value.get("expected_sha256"),
            )
        except (KeyError, TypeError) as exc:
            raise ContractError(f"invalid host execution spec: {exc}") from exc
        if spec.kind not in _ALLOWED_EXECUTIONS:
            raise ContractError(f"unsupported enforcement execution kind: {spec.kind}")
        if not spec.target:
            raise ContractError("host execution target is required")
        if spec.kind == "write_text" and spec.content is None:
            raise ContractError("write_text requires content")
        if spec.kind != "write_text" and spec.content is not None:
            raise ContractError("content is valid only for write_text")
        if spec.kind == "rename" and not spec.destination:
            raise ContractError("rename requires destination")
        if spec.kind != "rename" and spec.destination is not None:
            raise ContractError("destination is valid only for rename")
        return spec


@dataclass(frozen=True)
class EnforcementActionRequest:
    action_id: str
    host: str
    mode: str
    mutation_request: MutationRequest
    execution: HostExecutionSpec

    @classmethod
    def from_dict(cls, value: dict[str, Any]) -> "EnforcementActionRequest":
        try:
            request = cls(
                action_id=value["action_id"],
                host=value["host"],
                mode=value["mode"],
                mutation_request=MutationRequest.from_dict(value["mutation_request"]),
                execution=HostExecutionSpec.from_dict(value["execution"]),
            )
        except (KeyError, TypeError) as exc:
            raise ContractError(f"invalid enforcement action request: {exc}") from exc
        if not request.action_id or not request.host:
            raise ContractError("enforcement action requires action_id and host")
        if request.mode != ENFORCE_MODE:
            raise ContractError("Phase 9 enforcement adapter requires enforce mode")
        return request

@dataclass(frozen=True)
class EnforcementResult:
    enforcement_id: str
    action_id: str
    host: str
    mode: str
    request_id: str
    mission_id: str
    outcome: str
    reason_codes: tuple[str, ...]
    matched_approval_id: str | None
    execution_authority: str
    enforcement_applied: bool
    execution_performed: bool
    execution_status: str
    operation: str
    targets: tuple[str, ...]
    evidence_id: str
    observed_at: str
    decision_record_hash: str
    result_record_hash: str | None
    fabric_response: dict[str, Any] | None

    def to_dict(self) -> dict[str, Any]:
        value = asdict(self)
        value["reason_codes"] = list(self.reason_codes)
        value["targets"] = list(self.targets)
        return value


class ExclusiveFileLock:
    """Cross-process fail-closed lock using exclusive file creation."""

    def __init__(self, path: Path):
        self.path = path
        self.fd: int | None = None

    def __enter__(self) -> "ExclusiveFileLock":
        self.path.parent.mkdir(parents=True, exist_ok=True)
        try:
            self.fd = os.open(self.path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
        except FileExistsError as exc:
            raise ContractError(f"enforcement lock already held: {self.path}") from exc
        os.write(self.fd, f"{os.getpid()}\n".encode("ascii"))
        os.fsync(self.fd)
        return self

    def __exit__(self, exc_type: Any, exc: Any, tb: Any) -> None:
        if self.fd is not None:
            os.close(self.fd)
            self.fd = None
        try:
            self.path.unlink()
        except FileNotFoundError:
            pass


class HostEnforcementJournal:
    """Append-only hash-chained decision and execution journal."""

    def __init__(self, path: str | Path):
        self.path = Path(path)

    def read_verified(self) -> list[dict[str, Any]]:
        if not self.path.exists():
            return []
        records: list[dict[str, Any]] = []
        previous_hash: str | None = None
        seen_ids: set[str] = set()
        seen_phases: set[tuple[str, str]] = set()
        decisions: set[str] = set()
        for line_number, raw in enumerate(self.path.read_text().splitlines(), start=1):
            if not raw.strip():
                continue
            try:
                record = json.loads(raw)
            except json.JSONDecodeError as exc:
                raise ContractError(
                    f"invalid enforcement journal line {line_number}: {exc}"
                ) from exc
            supplied_hash = record.get("record_hash")
            payload = {key: value for key, value in record.items() if key != "record_hash"}
            if supplied_hash != digest_json(payload):
                raise ContractError(f"enforcement journal hash mismatch at line {line_number}")
            if record.get("previous_hash") != previous_hash:
                raise ContractError(f"enforcement journal chain mismatch at line {line_number}")
            record_id = record.get("record_id")
            phase = record.get("phase")
            action_id = record.get("action_id")
            if not record_id or record_id in seen_ids:
                raise ContractError(f"invalid or duplicate enforcement record at line {line_number}")
            if record.get("mode") != ENFORCE_MODE or record.get("enforcement_applied") is not True:
                raise ContractError(f"invalid enforcement flags at line {line_number}")
            if phase not in {"decision", "result"} or not action_id:
                raise ContractError(f"invalid enforcement phase at line {line_number}")
            performed = record.get("execution_performed")
            status = record.get("execution_status")
            if phase == "decision" and (performed is not False or status != "not_performed"):
                raise ContractError(f"decision record claims execution at line {line_number}")
            if phase == "result":
                if performed is not False:
                    raise ContractError(f"Execution Fabric result claims local execution at line {line_number}")
                if status not in {"delegated", "failed"}:
                    raise ContractError(f"invalid result status at line {line_number}")
            if record.get("execution_authority") != "execution-fabric":
                raise ContractError(f"invalid execution authority at line {line_number}")
            key = (action_id, phase)
            if key in seen_phases:
                raise ContractError(f"duplicate enforcement phase at line {line_number}")
            if phase == "result" and action_id not in decisions:
                raise ContractError(f"result precedes decision at line {line_number}")
            if phase == "decision":
                decisions.add(action_id)
            seen_ids.add(record_id)
            seen_phases.add(key)
            previous_hash = supplied_hash
            records.append(record)
        return records

    def append_payload(self, payload: dict[str, Any]) -> dict[str, Any]:
        records = self.read_verified()
        value = dict(payload)
        value["previous_hash"] = records[-1]["record_hash"] if records else None
        value["record_id"] = digest_json({"payload": value, "ordinal": len(records)})
        value["record_hash"] = digest_json(value)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        created = not self.path.exists()
        with self.path.open("ab") as handle:
            handle.write(canonical_json(value) + b"\n")
            handle.flush()
            os.fsync(handle.fileno())
        if created:
            _fsync_directory(self.path.parent)
        return value

def _canonical_relative(value: str) -> str:
    path = Path(value)
    if path.is_absolute() or not path.parts:
        raise ContractError(f"target must be a non-empty relative path: {value}")
    if any(part in {"..", ""} for part in path.parts):
        raise ContractError(f"target contains path traversal: {value}")
    normalized = Path(*(part for part in path.parts if part != ".")).as_posix()
    if not normalized or normalized == ".":
        raise ContractError(f"target must identify a file: {value}")
    return normalized


def _resolve_confined(root: Path, relative: str, *, require_parent: bool = True) -> Path:
    normalized = _canonical_relative(relative)
    current = root
    parts = Path(normalized).parts
    for index, part in enumerate(parts):
        current = current / part
        if current.is_symlink():
            raise ContractError(f"symlink path component is forbidden: {relative}")
        if index < len(parts) - 1 and not current.exists():
            if require_parent:
                raise ContractError(f"target parent does not exist: {relative}")
            break
    candidate = root / normalized
    parent = candidate.parent.resolve(strict=require_parent)
    if root != parent and root not in parent.parents:
        raise ContractError(f"target escapes enforcement workspace: {relative}")
    return parent / candidate.name


def _snapshot(paths: Iterable[tuple[str, Path]]) -> dict[str, str | None]:
    result: dict[str, str | None] = {}
    for relative, path in paths:
        if path.exists() and path.is_file() and not path.is_symlink():
            result[relative] = digest_file(path)
        else:
            result[relative] = None
    return result

def _verify_anchor(anchor_path: Path, mission_id: str) -> dict[str, Any]:
    if not anchor_path.exists():
        raise ContractError(f"mission anchor is required before enforcement: {anchor_path}")
    anchor = load_json(anchor_path)
    if not isinstance(anchor, dict):
        raise ContractError("mission anchor must be an object")
    if anchor.get("mission_id") != mission_id:
        raise ContractError("mission anchor does not match mutation mission_id")
    stored = anchor.get("anchor_digest")
    if not stored or stored != mission_anchor_digest(anchor):
        raise ContractError("mission anchor digest mismatch")
    return anchor


def _fsync_directory(path: Path) -> None:
    if os.name == "nt":
        return
    flags = os.O_RDONLY | getattr(os, "O_DIRECTORY", 0)
    fd = os.open(path, flags)
    try:
        os.fsync(fd)
    finally:
        os.close(fd)


class EnforcingHostAdapter:
    """Bounded Phase 9 approval gate that delegates only to Execution Fabric."""

    def enforce(
        self,
        action: EnforcementActionRequest | dict[str, Any],
        contracts: Iterable[ApprovalContract | dict[str, Any]],
        *,
        workspace_root: str | Path,
        anchor_path: str | Path,
        journal_path: str | Path,
        evidence_path: str | Path | None = None,
        client: ExecutionFabricClient | None = None,
        now: str | None = None,
    ) -> EnforcementResult:
        parsed = action if isinstance(action, EnforcementActionRequest) else EnforcementActionRequest.from_dict(action)
        root = Path(workspace_root).resolve(strict=True)
        if not root.is_dir():
            raise ContractError("enforcement workspace must be a directory")
        _verify_anchor(Path(anchor_path), parsed.mutation_request.mission_id)
        journal = HostEnforcementJournal(journal_path)
        lock_path = journal.path.with_suffix(journal.path.suffix + ".lock")
        with ExclusiveFileLock(lock_path):
            return self._enforce_locked(
                parsed, contracts, root, journal, evidence_path, client, now
            )

    def _enforce_locked(
        self,
        parsed: EnforcementActionRequest,
        contracts: Iterable[ApprovalContract | dict[str, Any]],
        root: Path,
        journal: HostEnforcementJournal,
        evidence_path: str | Path | None,
        client: ExecutionFabricClient | None,
        now: str | None,
    ) -> EnforcementResult:
        records = journal.read_verified()
        if any(record["action_id"] == parsed.action_id for record in records):
            raise ContractError(f"duplicate enforcement action_id: {parsed.action_id}")
        evaluated_at = now or utc_now()
        normalized_request, resolved = self._prepare_request(parsed, root)
        before = _snapshot(resolved)
        self._validate_preconditions(parsed.execution, resolved, before)
        decision = ApprovalGate().evaluate(normalized_request, contracts, now=evaluated_at)
        targets = tuple(relative for relative, _ in resolved)
        decision_record = journal.append_payload(
            self._decision_payload(parsed, decision, targets, before, evaluated_at)
        )
        if decision.outcome.value != "allow":
            after = _snapshot(resolved)
            if before != after:
                raise ContractError("workspace changed while a blocked decision was recorded")
            return self._final_result(
                parsed, decision, targets, "not_performed", False,
                decision_record, None, before, after, evidence_path, evaluated_at, None,
            )
        return self._delegate_allowed(
            parsed, decision, targets, resolved, before, root,
            journal, decision_record, evidence_path, client, evaluated_at,
        )

    @staticmethod
    def _prepare_request(
        parsed: EnforcementActionRequest,
        root: Path,
    ) -> tuple[MutationRequest, tuple[tuple[str, Path], ...]]:
        spec = parsed.execution
        target = _canonical_relative(spec.target)
        destination = (
            _canonical_relative(spec.destination) if spec.destination is not None else None
        )
        expected_targets = (target,) if destination is None else (target, destination)
        if parsed.mutation_request.targets != expected_targets:
            raise ContractError(
                "mutation targets must exactly match canonical execution targets"
            )
        allowed_operations = {
            "write_text": {"write", "content_mutation"},
            "delete": {"delete"},
            "rename": {"rename"},
        }
        if parsed.mutation_request.operation not in allowed_operations[spec.kind]:
            raise ContractError("mutation operation does not match execution kind")
        if spec.kind == "write_text":
            content_digest = _sha256_text(spec.content or "")
            if parsed.mutation_request.content_digest != content_digest:
                raise ContractError("write content digest does not match mutation request")
        resolved: list[tuple[str, Path]] = [
            (target, _resolve_confined(root, target))
        ]
        if destination is not None:
            resolved.append((destination, _resolve_confined(root, destination)))
        normalized = replace(parsed.mutation_request, targets=expected_targets)
        return normalized, tuple(resolved)

    @staticmethod
    def _validate_preconditions(
        spec: HostExecutionSpec,
        resolved: tuple[tuple[str, Path], ...],
        before: dict[str, str | None],
    ) -> None:
        target_name, target_path = resolved[0]
        current = before[target_name]
        if target_path.exists() and (not target_path.is_file() or target_path.is_symlink()):
            raise ContractError("enforcement target must be a regular non-symlink file")
        if spec.kind in {"delete", "rename"} and current is None:
            raise ContractError("delete and rename require an existing source file")
        if current is not None:
            if not spec.expected_sha256:
                raise ContractError("existing source requires expected_sha256")
            if spec.expected_sha256 != current:
                raise ContractError("source digest changed before approval evaluation")
        elif spec.expected_sha256 is not None:
            raise ContractError("expected_sha256 supplied for a missing source")
        if spec.kind == "rename":
            destination_path = resolved[1][1]
            if destination_path.exists() or destination_path.is_symlink():
                raise ContractError("rename destination must not already exist")

    @staticmethod
    def _decision_payload(
        parsed: EnforcementActionRequest,
        decision: ApprovalDecision,
        targets: tuple[str, ...],
        before: dict[str, str | None],
        observed_at: str,
    ) -> dict[str, Any]:
        return {
            "action_id": parsed.action_id,
            "host": parsed.host,
            "mode": ENFORCE_MODE,
            "phase": "decision",
            "request_id": decision.request_id,
            "mission_id": decision.mission_id,
            "outcome": decision.outcome.value,
            "reason_codes": list(decision.reason_codes),
            "matched_approval_id": decision.matched_approval_id,
            "execution_authority": "execution-fabric",
            "enforcement_applied": True,
            "execution_performed": False,
            "execution_status": "not_performed",
            "operation": parsed.execution.kind,
            "targets": list(targets),
            "snapshot": before,
            "observed_at": observed_at,
        }

    def _delegate_allowed(
        self,
        parsed: EnforcementActionRequest,
        decision: ApprovalDecision,
        targets: tuple[str, ...],
        resolved: tuple[tuple[str, Path], ...],
        before: dict[str, str | None],
        root: Path,
        journal: HostEnforcementJournal,
        decision_record: dict[str, Any],
        evidence_path: str | Path | None,
        client: ExecutionFabricClient | None,
        observed_at: str,
    ) -> EnforcementResult:
        status = "failed"
        performed = False
        error: str | None = None
        fabric_response: dict[str, Any] | None = None
        try:
            refreshed = tuple(
                (relative, _resolve_confined(root, relative))
                for relative, _ in resolved
            )
            current = _snapshot(refreshed)
            if current != before:
                raise ContractError("workspace changed after approval decision")
            if client is None or not callable(getattr(client, "submit", None)):
                raise ContractError("Execution Fabric client is required for consequential execution")
            fabric_request = self._fabric_request(parsed, decision, targets)
            response = client.submit(fabric_request)
            fabric_response = self._validate_fabric_response(
                response, parsed, decision
            )
            after = _snapshot(refreshed)
            if after != before:
                raise ContractError("workspace changed during Execution Fabric submission")
            status = "delegated"
        except Exception as exc:
            error = str(exc)
            after = _snapshot(resolved)
        result_payload = {
            "action_id": parsed.action_id,
            "host": parsed.host,
            "mode": ENFORCE_MODE,
            "phase": "result",
            "request_id": decision.request_id,
            "mission_id": decision.mission_id,
            "outcome": decision.outcome.value,
            "reason_codes": list(decision.reason_codes),
            "matched_approval_id": decision.matched_approval_id,
            "execution_authority": "execution-fabric",
            "enforcement_applied": True,
            "execution_performed": performed,
            "execution_status": status,
            "operation": parsed.execution.kind,
            "targets": list(targets),
            "snapshot": after,
            "error": error,
            "fabric_response": fabric_response,
            "observed_at": observed_at,
        }
        result_record = journal.append_payload(result_payload)
        return self._final_result(
            parsed, decision, targets, status, performed,
            decision_record, result_record, before, after,
            evidence_path, observed_at, fabric_response,
        )

    @staticmethod
    def _fabric_request(
        parsed: EnforcementActionRequest,
        decision: ApprovalDecision,
        targets: tuple[str, ...],
    ) -> dict[str, Any]:
        return {
            "schema_version": 1,
            "request_id": decision.request_id,
            "mission_id": decision.mission_id,
            "job_id": parsed.action_id,
            "correlation_id": decision.decision_id,
            "approval_id": decision.matched_approval_id,
            "operation": parsed.execution.kind,
            "targets": list(targets),
            "execution": asdict(parsed.execution),
            "execution_authority": "execution-fabric",
            "source": {
                "system": "mellonelay-observatory",
                "component": "phase9-enforcement-gate",
            },
        }

    @staticmethod
    def _validate_fabric_response(
        response: dict[str, Any],
        parsed: EnforcementActionRequest,
        decision: ApprovalDecision,
    ) -> dict[str, Any]:
        if not isinstance(response, dict):
            raise ContractError("Execution Fabric response must be an object")
        required = {
            "schema_version": 1,
            "request_id": decision.request_id,
            "job_id": parsed.action_id,
            "correlation_id": decision.decision_id,
            "execution_authority": "execution-fabric",
        }
        for field, expected in required.items():
            if response.get(field) != expected:
                raise ContractError(f"Execution Fabric response {field} mismatch")
        if response.get("status") not in {"queued", "accepted"}:
            raise ContractError("Execution Fabric response status is not accepted")
        if not isinstance(response.get("evidence_ref"), str) or not response["evidence_ref"]:
            raise ContractError("Execution Fabric response evidence_ref is required")
        return dict(response)

    @staticmethod
    def _final_result(
        parsed: EnforcementActionRequest,
        decision: ApprovalDecision,
        targets: tuple[str, ...],
        status: str,
        performed: bool,
        decision_record: dict[str, Any],
        result_record: dict[str, Any] | None,
        before: dict[str, str | None],
        after: dict[str, str | None],
        evidence_path: str | Path | None,
        observed_at: str,
        fabric_response: dict[str, Any] | None,
    ) -> EnforcementResult:
        source_hash = (
            result_record["record_hash"] if result_record else decision_record["record_hash"]
        )
        evidence_id = digest_json(
            {"action_id": parsed.action_id, "source_hash": source_hash}
        )
        result = EnforcementResult(
            enforcement_id=digest_json(
                {"action_id": parsed.action_id, "decision_id": decision.decision_id}
            ),
            action_id=parsed.action_id,
            host=parsed.host,
            mode=ENFORCE_MODE,
            request_id=decision.request_id,
            mission_id=decision.mission_id,
            outcome=decision.outcome.value,
            reason_codes=decision.reason_codes,
            matched_approval_id=decision.matched_approval_id,
            execution_authority="execution-fabric",
            enforcement_applied=True,
            execution_performed=performed,
            execution_status=status,
            operation=parsed.execution.kind,
            targets=targets,
            evidence_id=evidence_id,
            observed_at=observed_at,
            decision_record_hash=decision_record["record_hash"],
            result_record_hash=(result_record or {}).get("record_hash"),
            fabric_response=fabric_response,
        )
        evidence = EvidenceRecord(
            evidence_id=evidence_id,
            claim_id=f"enforcement:{parsed.action_id}",
            proof_class=ProofClass.STRUCTURALLY_PARSED,
            result=(
                EvidenceResult.PASS
                if status in {"delegated", "not_performed"}
                else EvidenceResult.FAIL
            ),
            source_uri=f"journal://{parsed.action_id}",
            source_digest=source_hash,
            observed_at=observed_at,
            producer="phase9-enforcement-adapter",
            scope=targets,
            command=f"execution-fabric-delegate:{parsed.execution.kind}",
            exit_code=None,
            details={
                "approval_outcome": decision.outcome.value,
                "execution_status": status,
                "execution_performed": performed,
                "execution_authority": "execution-fabric",
                "fabric_response": fabric_response,
                "before": before,
                "after": after,
            },
        )
        if evidence_path is not None:
            atomic_write_json(Path(evidence_path), evidence.to_dict())
        return result
