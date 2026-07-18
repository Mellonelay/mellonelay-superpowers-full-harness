from __future__ import annotations

import concurrent.futures
import inspect
import threading
import weakref
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any, Callable

try:
    from concurrent.futures.thread import _worker

    _THREAD_WORKER = _worker if len(inspect.signature(_worker).parameters) == 4 else None
except (ImportError, TypeError, ValueError):
    _THREAD_WORKER = None

from runtime.observatory.common import ContractError, digest_json, load_json, parse_timestamp, utc_now
from runtime.observatory.schema_registry import SchemaRegistry


_POLICY_SCHEMA = "lobehub-permission-policy.schema.json"
_LOOKUP_SCHEMA = "lobehub-permission-lookup.schema.json"
_LOOKUP_EXECUTOR_MAX_WORKERS = 8
PermissionLookup = Callable[[], Any]


# Deliberately overrides CPython-internal `_adjust_thread_count`/`_worker` for daemon workers; guarded fallback remains until a public daemon-pool thread-factory API exists.
class _DaemonThreadPoolExecutor(concurrent.futures.ThreadPoolExecutor):
    """Bounded executor whose abandoned workers cannot hold up interpreter exit."""

    def _adjust_thread_count(self) -> None:
        if _THREAD_WORKER is None:
            super()._adjust_thread_count()
            return

        def weakref_cb(_, q=self._work_queue):
            q.put(None)

        try:
            if self._idle_semaphore.acquire(timeout=0):
                return
            num_threads = len(self._threads)
            if num_threads >= self._max_workers:
                return
            thread_name = "%s_%d" % (self._thread_name_prefix or self, num_threads)
            thread = threading.Thread(
                name=thread_name,
                target=_THREAD_WORKER,
                args=(
                    weakref.ref(self, weakref_cb),
                    self._work_queue,
                    self._initializer,
                    self._initargs,
                ),
                daemon=True,
            )
            thread.start()
            self._threads.add(thread)
        except (AttributeError, TypeError):
            super()._adjust_thread_count()


@dataclass(frozen=True)
class ConnectorPermissionDecision:
    decision_id: str
    decision: str
    allowed: bool
    approval_required: bool
    reason_codes: tuple[str, ...]
    source_permission: str | None
    grant_id: str | None
    evidence_refs: tuple[str, ...]
    telemetry: dict[str, Any]

    def to_dict(self) -> dict[str, Any]:
        value = asdict(self)
        value["reason_codes"] = list(self.reason_codes)
        value["evidence_refs"] = list(self.evidence_refs)
        return value


class LobeHubPermissionResolver:
    """Resolve connector permissions with uncertainty always mapped to denial."""

    def __init__(
        self,
        policy: dict[str, Any],
        *,
        registry: SchemaRegistry | None = None,
    ):
        self.registry = registry or SchemaRegistry()
        self.registry.validate(_POLICY_SCHEMA, policy)
        self.policy = policy
        # Long-lived singleton usage reuses this bounded pool; per-request usage
        # can deterministically release it with close() or a context manager.
        self._executor = _DaemonThreadPoolExecutor(
            max_workers=_LOOKUP_EXECUTOR_MAX_WORKERS,
            thread_name_prefix="lobehub-permission-lookup",
        )
        self._close_lock = threading.Lock()
        self._closed = False

    def close(self) -> None:
        """Release the bounded lookup executor and its worker threads."""
        with self._close_lock:
            if self._closed:
                return
            self._closed = True
            self._executor.shutdown(wait=False, cancel_futures=True)

    def __enter__(self) -> "LobeHubPermissionResolver":
        return self

    def __exit__(self, exc_type, exc_value, traceback) -> None:
        self.close()

    @classmethod
    def from_file(
        cls,
        path: str | Path,
        *,
        registry: SchemaRegistry | None = None,
    ) -> "LobeHubPermissionResolver":
        value = load_json(Path(path))
        if not isinstance(value, dict):
            raise ContractError("LobeHub permission policy must be a JSON object")
        return cls(value, registry=registry)

    def resolve(
        self,
        *,
        principal_id: str | None,
        connector_id: str | None,
        tool_name: str | None,
        lookup: PermissionLookup | None,
        now: str | None = None,
    ) -> ConnectorPermissionDecision:
        evaluated_at = now or utc_now()
        identity = {
            "principal_id": principal_id,
            "connector_id": connector_id,
            "tool_name": tool_name,
        }
        missing = [key for key, value in identity.items() if not isinstance(value, str) or not value.strip()]
        if missing:
            return self._decision(
                identity=identity,
                decision="denied",
                reason_codes=("missing_principal_or_target", *tuple(f"missing_{key}" for key in missing)),
                evaluated_at=evaluated_at,
                telemetry_extra={"lookup_attempted": False},
            )
        if not callable(lookup):
            return self._decision(
                identity=identity,
                decision="denied",
                reason_codes=("lookup_unavailable",),
                evaluated_at=evaluated_at,
                telemetry_extra={"lookup_attempted": False},
            )

        future = self._executor.submit(lookup)
        try:
            raw = future.result(timeout=self.policy["lookup_timeout_ms"] / 1000)
        except concurrent.futures.TimeoutError:
            future.cancel()
            return self._decision(
                identity=identity,
                decision="denied",
                reason_codes=("lookup_timeout",),
                evaluated_at=evaluated_at,
                telemetry_extra={"lookup_attempted": True, "lookup_timed_out": True},
            )
        except Exception as exc:
            return self._decision(
                identity=identity,
                decision="denied",
                reason_codes=("lookup_error",),
                evaluated_at=evaluated_at,
                telemetry_extra={
                    "lookup_attempted": True,
                    "lookup_error_type": type(exc).__name__,
                    "lookup_error_message_logged": False,
                },
            )

        if raw is None:
            return self._decision(
                identity=identity,
                decision="denied",
                reason_codes=("permission_missing",),
                evaluated_at=evaluated_at,
                telemetry_extra={"lookup_attempted": True, "lookup_result": "null"},
            )
        if not isinstance(raw, dict):
            return self._decision(
                identity=identity,
                decision="denied",
                reason_codes=("permission_malformed",),
                evaluated_at=evaluated_at,
                telemetry_extra={
                    "lookup_attempted": True,
                    "lookup_result_type": type(raw).__name__,
                },
            )
        try:
            self.registry.validate(_LOOKUP_SCHEMA, raw)
        except ContractError:
            return self._decision(
                identity=identity,
                decision="denied",
                reason_codes=("permission_malformed",),
                evaluated_at=evaluated_at,
                telemetry_extra={
                    "lookup_attempted": True,
                    "lookup_schema_valid": False,
                },
            )

        if any(raw[field] != identity[field] for field in ("principal_id", "connector_id", "tool_name")):
            return self._decision(
                identity=identity,
                decision="denied",
                reason_codes=("permission_identity_mismatch",),
                evaluated_at=evaluated_at,
                telemetry_extra={
                    "lookup_attempted": True,
                    "lookup_schema_valid": True,
                    "identity_match": False,
                },
            )
        if parse_timestamp(raw["observed_at"]) > parse_timestamp(evaluated_at):
            return self._decision(
                identity=identity,
                decision="denied",
                reason_codes=("permission_from_future",),
                evaluated_at=evaluated_at,
                telemetry_extra={
                    "lookup_attempted": True,
                    "lookup_schema_valid": True,
                    "identity_match": True,
                },
            )

        permission = raw["permission"]
        evidence_refs = (raw["evidence_ref"],)
        if permission == self.policy["allow_permission"]:
            return self._decision(
                identity=identity,
                decision="allowed",
                reason_codes=("explicit_validated_grant",),
                evaluated_at=evaluated_at,
                source_permission=permission,
                grant_id=raw["grant_id"],
                evidence_refs=evidence_refs,
                telemetry_extra={
                    "lookup_attempted": True,
                    "lookup_schema_valid": True,
                    "identity_match": True,
                },
            )
        if permission == self.policy["approval_permission"]:
            return self._decision(
                identity=identity,
                decision="approval_required",
                reason_codes=("connector_requires_approval",),
                evaluated_at=evaluated_at,
                source_permission=permission,
                grant_id=raw["grant_id"],
                evidence_refs=evidence_refs,
                telemetry_extra={
                    "lookup_attempted": True,
                    "lookup_schema_valid": True,
                    "identity_match": True,
                },
            )
        if permission == self.policy["deny_permission"]:
            return self._decision(
                identity=identity,
                decision="denied",
                reason_codes=("connector_explicitly_disabled",),
                evaluated_at=evaluated_at,
                source_permission=permission,
                grant_id=raw["grant_id"],
                evidence_refs=evidence_refs,
                telemetry_extra={
                    "lookup_attempted": True,
                    "lookup_schema_valid": True,
                    "identity_match": True,
                },
            )
        return self._decision(
            identity=identity,
            decision="denied",
            reason_codes=("permission_unknown",),
            evaluated_at=evaluated_at,
            telemetry_extra={"lookup_attempted": True},
        )

    def _decision(
        self,
        *,
        identity: dict[str, Any],
        decision: str,
        reason_codes: tuple[str, ...],
        evaluated_at: str,
        source_permission: str | None = None,
        grant_id: str | None = None,
        evidence_refs: tuple[str, ...] = (),
        telemetry_extra: dict[str, Any] | None = None,
    ) -> ConnectorPermissionDecision:
        allowed = decision == "allowed"
        approval_required = decision == "approval_required"
        telemetry = {
            "policy_id": self.policy["policy_id"],
            "source_commit": self.policy["source_commit"],
            "principal_sha256": digest_json(identity.get("principal_id")),
            "connector_id": identity.get("connector_id"),
            "tool_name": identity.get("tool_name"),
            "evaluated_at": evaluated_at,
            "default_decision": self.policy["default_decision"],
            "raw_lookup_response_logged": False,
            "secret_values_logged": False,
            **(telemetry_extra or {}),
        }
        material = {
            "identity": identity,
            "decision": decision,
            "reason_codes": list(reason_codes),
            "source_permission": source_permission,
            "grant_id": grant_id,
            "evidence_refs": list(evidence_refs),
            "evaluated_at": evaluated_at,
        }
        return ConnectorPermissionDecision(
            decision_id=digest_json(material),
            decision=decision,
            allowed=allowed,
            approval_required=approval_required,
            reason_codes=reason_codes,
            source_permission=source_permission,
            grant_id=grant_id,
            evidence_refs=evidence_refs,
            telemetry=telemetry,
        )
