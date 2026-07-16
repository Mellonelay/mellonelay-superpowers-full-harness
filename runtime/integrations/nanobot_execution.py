from __future__ import annotations

import hashlib
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any, Iterable, Protocol

from runtime.observatory.approval_gate import (
    ApprovalContract,
    ApprovalGate,
    MutationRequest,
)
from runtime.observatory.common import ContractError, digest_json, load_json, utc_now
from runtime.observatory.models import ApprovalOutcome
from runtime.observatory.schema_registry import SchemaRegistry


_POLICY_SCHEMA = "nanobot-execution-policy.schema.json"
_REQUEST_SCHEMA = "nanobot-execution-request.schema.json"
_RESPONSE_SCHEMA = "execution-fabric-delegation-response.schema.json"
_FABRIC_TARGET = "execution-fabric:shell"


class ExecutionFabricClient(Protocol):
    """The only interface allowed to receive governed shell delegations."""

    def submit(self, request: dict[str, Any]) -> dict[str, Any]: ...


@dataclass(frozen=True)
class NanobotExecutionDecision:
    decision_id: str
    decision: str
    allowed: bool
    delegated: bool
    reason_codes: tuple[str, ...]
    request_id: str | None
    job_id: str | None
    correlation_id: str | None
    approval_id: str | None
    evidence_refs: tuple[str, ...]
    execution_authority: str
    fabric_response: dict[str, Any] | None
    telemetry: dict[str, Any]

    def to_dict(self) -> dict[str, Any]:
        value = asdict(self)
        value["reason_codes"] = list(self.reason_codes)
        value["evidence_refs"] = list(self.evidence_refs)
        return value


class NanobotExecutionBoundary:
    """Deny direct nanobot execution and delegate approved work to Execution Fabric."""

    def __init__(
        self,
        policy: dict[str, Any],
        *,
        registry: SchemaRegistry | None = None,
        approval_gate: ApprovalGate | None = None,
    ):
        self.registry = registry or SchemaRegistry()
        self.registry.validate(_POLICY_SCHEMA, policy)
        self.policy = policy
        self.approval_gate = approval_gate or ApprovalGate()
        self.approved_components = frozenset(policy["approved_pattern_components"])
        self.denied_components = frozenset(
            item["source_component"] for item in policy["denied_entry_points"]
        )
        if self.approved_components.intersection(self.denied_components):
            raise ContractError("nanobot approved and denied component sets overlap")
        if policy["execution_authority"] != "execution-fabric":
            raise ContractError("Execution Fabric must be the sole execution authority")
        if policy["direct_execution_allowed"] is not False:
            raise ContractError("direct nanobot execution must remain disabled")

    @classmethod
    def from_file(
        cls,
        path: str | Path,
        *,
        registry: SchemaRegistry | None = None,
        approval_gate: ApprovalGate | None = None,
    ) -> "NanobotExecutionBoundary":
        value = load_json(Path(path))
        if not isinstance(value, dict):
            raise ContractError("nanobot execution policy must be a JSON object")
        return cls(value, registry=registry, approval_gate=approval_gate)

    def deny_direct(
        self,
        *,
        source_component: str,
        request_id: str | None = None,
        job_id: str | None = None,
        correlation_id: str | None = None,
        evidence_refs: Iterable[str] = (),
        now: str | None = None,
    ) -> NanobotExecutionDecision:
        reason = (
            "nanobot_direct_execution_surface_denied"
            if source_component in self.denied_components
            else "nanobot_unknown_execution_surface_denied"
        )
        return self._decision(
            decision="denied",
            reason_codes=(reason,),
            request_id=request_id,
            job_id=job_id,
            correlation_id=correlation_id,
            approval_id=None,
            evidence_refs=tuple(evidence_refs),
            fabric_response=None,
            telemetry_extra={
                "source_component": source_component,
                "direct_execution_attempted": True,
                "fabric_submit_called": False,
                "evaluated_at": now or utc_now(),
            },
        )

    def delegate(
        self,
        request: dict[str, Any],
        contracts: Iterable[ApprovalContract | dict[str, Any]],
        *,
        client: ExecutionFabricClient | None,
        now: str | None = None,
    ) -> NanobotExecutionDecision:
        self.registry.validate(_REQUEST_SCHEMA, request)
        evaluated_at = now or utc_now()
        source_component = request["source_component"]
        if source_component in self.denied_components:
            return self.deny_direct(
                source_component=source_component,
                request_id=request["request_id"],
                job_id=request["job_id"],
                correlation_id=request["correlation_id"],
                evidence_refs=request["evidence_refs"],
                now=evaluated_at,
            )
        if source_component not in self.approved_components:
            return self._decision(
                decision="denied",
                reason_codes=("nanobot_component_not_approved_for_reuse",),
                request_id=request["request_id"],
                job_id=request["job_id"],
                correlation_id=request["correlation_id"],
                approval_id=None,
                evidence_refs=tuple(request["evidence_refs"]),
                fabric_response=None,
                telemetry_extra={
                    "source_component": source_component,
                    "direct_execution_attempted": False,
                    "fabric_submit_called": False,
                    "evaluated_at": evaluated_at,
                },
            )
        authority = request["authority"]
        if authority["execution_fabric_only"] is not True or authority["direct_execution"] is not False:
            raise ContractError("nanobot delegation authority flags are invalid")

        mutation = MutationRequest.from_dict(request["mutation_request"])
        if mutation.request_id != request["request_id"]:
            raise ContractError("nanobot request_id does not match mutation request")
        if mutation.mission_id != request["mission_id"]:
            raise ContractError("nanobot mission_id does not match mutation request")
        if mutation.operation != "execute":
            raise ContractError("nanobot shell delegation requires operation=execute")
        if mutation.targets != (_FABRIC_TARGET,):
            raise ContractError(
                "nanobot shell delegation target must be execution-fabric:shell"
            )

        parsed_contracts = [
            item if isinstance(item, ApprovalContract) else ApprovalContract.from_dict(item)
            for item in contracts
        ]
        approval = self.approval_gate.evaluate(
            mutation,
            parsed_contracts,
            now=evaluated_at,
        )
        evidence_refs = list(request["evidence_refs"])
        if approval.outcome != ApprovalOutcome.ALLOW:
            return self._decision(
                decision=(
                    "approval_required"
                    if approval.outcome == ApprovalOutcome.APPROVAL_REQUIRED
                    else "denied"
                ),
                reason_codes=approval.reason_codes,
                request_id=request["request_id"],
                job_id=request["job_id"],
                correlation_id=request["correlation_id"],
                approval_id=approval.matched_approval_id,
                evidence_refs=tuple(evidence_refs),
                fabric_response=None,
                telemetry_extra={
                    "source_component": source_component,
                    "approval_outcome": approval.outcome.value,
                    "direct_execution_attempted": False,
                    "fabric_submit_called": False,
                    "command_sha256": self._command_digest(request["command"]),
                    "raw_command_logged": False,
                    "evaluated_at": evaluated_at,
                },
            )
        if approval.matched_approval_id != request["approval_id"]:
            return self._decision(
                decision="denied",
                reason_codes=("approval_id_mismatch",),
                request_id=request["request_id"],
                job_id=request["job_id"],
                correlation_id=request["correlation_id"],
                approval_id=approval.matched_approval_id,
                evidence_refs=tuple(evidence_refs),
                fabric_response=None,
                telemetry_extra={
                    "source_component": source_component,
                    "approval_outcome": approval.outcome.value,
                    "direct_execution_attempted": False,
                    "fabric_submit_called": False,
                    "command_sha256": self._command_digest(request["command"]),
                    "raw_command_logged": False,
                    "evaluated_at": evaluated_at,
                },
            )
        matched_contract = next(
            contract
            for contract in parsed_contracts
            if contract.approval_id == approval.matched_approval_id
        )
        evidence_refs.append(matched_contract.evidence_ref)
        evidence_refs = list(dict.fromkeys(evidence_refs))
        if client is None or not callable(getattr(client, "submit", None)):
            return self._decision(
                decision="denied",
                reason_codes=("execution_fabric_client_unavailable",),
                request_id=request["request_id"],
                job_id=request["job_id"],
                correlation_id=request["correlation_id"],
                approval_id=approval.matched_approval_id,
                evidence_refs=tuple(evidence_refs),
                fabric_response=None,
                telemetry_extra={
                    "source_component": source_component,
                    "approval_outcome": approval.outcome.value,
                    "direct_execution_attempted": False,
                    "fabric_submit_called": False,
                    "command_sha256": self._command_digest(request["command"]),
                    "raw_command_logged": False,
                    "evaluated_at": evaluated_at,
                },
            )

        fabric_request = {
            "schema_version": 1,
            "request_id": request["request_id"],
            "mission_id": request["mission_id"],
            "job_id": request["job_id"],
            "correlation_id": request["correlation_id"],
            "command": request["command"],
            "working_dir": request["working_dir"],
            "approval_id": approval.matched_approval_id,
            "evidence_refs": evidence_refs,
            "execution_authority": "execution-fabric",
            "source": {
                "system": "nanobot-pattern-adapter",
                "component": source_component,
                "source_commit": self.policy["source_commit"],
            },
        }
        try:
            response = client.submit(fabric_request)
        except Exception as exc:
            return self._decision(
                decision="denied",
                reason_codes=("execution_fabric_submission_failed",),
                request_id=request["request_id"],
                job_id=request["job_id"],
                correlation_id=request["correlation_id"],
                approval_id=approval.matched_approval_id,
                evidence_refs=tuple(evidence_refs),
                fabric_response=None,
                telemetry_extra={
                    "source_component": source_component,
                    "approval_outcome": approval.outcome.value,
                    "fabric_error_type": type(exc).__name__,
                    "fabric_error_message_logged": False,
                    "direct_execution_attempted": False,
                    "fabric_submit_called": True,
                    "command_sha256": self._command_digest(request["command"]),
                    "raw_command_logged": False,
                    "evaluated_at": evaluated_at,
                },
            )
        if not isinstance(response, dict):
            raise ContractError("Execution Fabric delegation response must be an object")
        self.registry.validate(_RESPONSE_SCHEMA, response)
        for field in ("request_id", "job_id", "correlation_id"):
            if response[field] != request[field]:
                raise ContractError(f"Execution Fabric response {field} mismatch")
        if response["execution_authority"] != "execution-fabric":
            raise ContractError("Execution Fabric response authority mismatch")
        evidence_refs.append(response["evidence_ref"])
        evidence_refs = list(dict.fromkeys(evidence_refs))
        return self._decision(
            decision="delegated",
            reason_codes=("execution_fabric_delegation_accepted",),
            request_id=request["request_id"],
            job_id=request["job_id"],
            correlation_id=request["correlation_id"],
            approval_id=approval.matched_approval_id,
            evidence_refs=tuple(evidence_refs),
            fabric_response=response,
            telemetry_extra={
                "source_component": source_component,
                "approval_outcome": approval.outcome.value,
                "direct_execution_attempted": False,
                "fabric_submit_called": True,
                "command_sha256": self._command_digest(request["command"]),
                "raw_command_logged": False,
                "evaluated_at": evaluated_at,
                "authority_path": [
                    "NanobotExecutionBoundary",
                    "ApprovalGate",
                    "ExecutionFabricClient",
                ],
            },
        )

    @staticmethod
    def _command_digest(command: str) -> str:
        return hashlib.sha256(command.encode("utf-8")).hexdigest()

    def _decision(
        self,
        *,
        decision: str,
        reason_codes: tuple[str, ...],
        request_id: str | None,
        job_id: str | None,
        correlation_id: str | None,
        approval_id: str | None,
        evidence_refs: tuple[str, ...],
        fabric_response: dict[str, Any] | None,
        telemetry_extra: dict[str, Any],
    ) -> NanobotExecutionDecision:
        allowed = decision == "delegated"
        material = {
            "decision": decision,
            "reason_codes": list(reason_codes),
            "request_id": request_id,
            "job_id": job_id,
            "correlation_id": correlation_id,
            "approval_id": approval_id,
            "evidence_refs": list(evidence_refs),
            "execution_authority": "execution-fabric",
            "telemetry": telemetry_extra,
        }
        return NanobotExecutionDecision(
            decision_id=digest_json(material),
            decision=decision,
            allowed=allowed,
            delegated=allowed,
            reason_codes=reason_codes,
            request_id=request_id,
            job_id=job_id,
            correlation_id=correlation_id,
            approval_id=approval_id,
            evidence_refs=evidence_refs,
            execution_authority="execution-fabric",
            fabric_response=fabric_response,
            telemetry={
                "policy_id": self.policy["policy_id"],
                "source_commit": self.policy["source_commit"],
                "direct_execution_allowed": False,
                "single_execution_authority": True,
                "secret_values_logged": False,
                **telemetry_extra,
            },
        )
