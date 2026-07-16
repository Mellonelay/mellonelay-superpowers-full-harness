from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Iterable
from urllib.parse import urlsplit

from runtime.observatory.common import ContractError, load_json
from runtime.observatory.schema_registry import SchemaRegistry


_SCHEMA_NAME = "serf-sandbox-policy.schema.json"
_RESERVED_FLAGS = ("--sandbox", "--sandbox-net")
_EXCEPTION_FIELDS = {
    "approval_ref",
    "allowed_destinations",
    "network_guard",
    "expires_at",
}


def _canonical_json(value: Any) -> str:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def _sha256(value: Any) -> str:
    return hashlib.sha256(_canonical_json(value).encode("utf-8")).hexdigest()


def _parse_datetime(value: str, *, field: str) -> datetime:
    candidate = value[:-1] + "+00:00" if value.endswith("Z") else value
    try:
        parsed = datetime.fromisoformat(candidate)
    except ValueError as exc:
        raise ContractError(f"{field} must be an RFC3339 timestamp") from exc
    if parsed.tzinfo is None:
        raise ContractError(f"{field} must include a timezone")
    return parsed.astimezone(timezone.utc)


def _validate_destination(destination: str) -> str:
    if any(marker in destination for marker in ("*", "?", "[", "]")):
        raise ContractError("network exception destinations must be exact, not wildcarded")
    parsed = urlsplit(destination)
    if parsed.scheme != "https" or not parsed.hostname:
        raise ContractError("network exception destinations must be exact HTTPS URLs")
    if parsed.username or parsed.password or parsed.query or parsed.fragment:
        raise ContractError(
            "network exception destinations cannot contain credentials, query strings, or fragments"
        )
    if parsed.hostname in {"0.0.0.0", "::"}:
        raise ContractError("network exception destination cannot represent all interfaces")
    return destination


@dataclass(frozen=True)
class SerfLaunchPlan:
    policy_id: str
    sandbox_mode: str
    network_mode: str
    argv: tuple[str, ...]
    approval_ref: str | None
    allowed_destinations: tuple[str, ...]
    network_guard: str | None
    audit_record: dict[str, Any]
    plan_sha256: str

    def to_dict(self) -> dict[str, Any]:
        return {
            "policy_id": self.policy_id,
            "sandbox_mode": self.sandbox_mode,
            "network_mode": self.network_mode,
            "argv": list(self.argv),
            "approval_ref": self.approval_ref,
            "allowed_destinations": list(self.allowed_destinations),
            "network_guard": self.network_guard,
            "audit_record": self.audit_record,
            "plan_sha256": self.plan_sha256,
        }


class SerfPolicyCompiler:
    """Compile a validated Serf launch plan without executing Serf."""

    def __init__(self, registry: SchemaRegistry | None = None):
        self.registry = registry or SchemaRegistry()

    @staticmethod
    def load_policy(path: Path | str) -> dict[str, Any]:
        value = load_json(Path(path))
        if not isinstance(value, dict):
            raise ContractError("Serf sandbox policy must be a JSON object")
        return value

    def compile(
        self,
        policy: dict[str, Any] | None,
        *,
        binary: str = "serf",
        extra_args: Iterable[str] = (),
        now: datetime | None = None,
    ) -> SerfLaunchPlan:
        if policy is None:
            raise ContractError("explicit Serf sandbox policy is required")
        if not isinstance(policy, dict):
            raise ContractError("Serf sandbox policy must be an object")
        self.registry.validate(_SCHEMA_NAME, policy)

        if not isinstance(binary, str) or not binary.strip():
            raise ContractError("Serf binary path is required")
        args = tuple(extra_args)
        if any(not isinstance(arg, str) for arg in args):
            raise ContractError("Serf invocation arguments must be strings")
        for arg in args:
            if any(arg == flag or arg.startswith(f"{flag}=") for flag in _RESERVED_FLAGS):
                raise ContractError(f"Serf invocation cannot override governed flag: {arg}")

        authority = policy["authority"]
        if not authority["execution_fabric_remains_authoritative"]:
            raise ContractError("Execution Fabric authority must remain enabled")
        if authority["direct_serf_execution_allowed"]:
            raise ContractError("direct Serf execution is forbidden")

        sandbox_mode = policy["sandbox_mode"]
        network = policy["network"]
        network_mode = network["mode"]
        approval_ref: str | None = None
        allowed_destinations: tuple[str, ...] = ()
        network_guard: str | None = None

        if network_mode == "deny":
            unexpected = sorted(_EXCEPTION_FIELDS.intersection(network))
            if unexpected:
                raise ContractError(
                    "deny-mode network policy cannot carry exception fields: "
                    + ", ".join(unexpected)
                )
            sandbox_net = "off"
        elif network_mode == "approved_exception":
            approval_ref = network["approval_ref"]
            network_guard = network["network_guard"]
            if network_guard != "execution-fabric-egress-policy":
                raise ContractError("network exception requires the Execution Fabric egress guard")
            allowed_destinations = tuple(
                _validate_destination(item) for item in network["allowed_destinations"]
            )
            current = now or datetime.now(timezone.utc)
            if current.tzinfo is None:
                current = current.replace(tzinfo=timezone.utc)
            expires_at = _parse_datetime(network["expires_at"], field="network.expires_at")
            if expires_at <= current.astimezone(timezone.utc):
                raise ContractError("network exception approval has expired")
            sandbox_net = "on"
        else:
            raise ContractError(f"unsupported Serf network policy mode: {network_mode}")

        argv = (
            binary,
            "--sandbox",
            sandbox_mode,
            "--sandbox-net",
            sandbox_net,
            *args,
        )
        safe_plan = {
            "policy_id": policy["policy_id"],
            "sandbox_mode": sandbox_mode,
            "network_mode": network_mode,
            "sandbox_net": sandbox_net,
            "approval_ref": approval_ref,
            "allowed_destinations": list(allowed_destinations),
            "network_guard": network_guard,
            "extra_args_count": len(args),
            "extra_args_sha256": _sha256(list(args)),
            "execution_fabric_remains_authoritative": True,
            "direct_execution": False,
        }
        plan_sha256 = _sha256(safe_plan)
        audit_record = {
            **safe_plan,
            "plan_sha256": plan_sha256,
            "raw_arguments_logged": False,
            "secret_values_logged": False,
        }
        return SerfLaunchPlan(
            policy_id=policy["policy_id"],
            sandbox_mode=sandbox_mode,
            network_mode=network_mode,
            argv=argv,
            approval_ref=approval_ref,
            allowed_destinations=allowed_destinations,
            network_guard=network_guard,
            audit_record=audit_record,
            plan_sha256=plan_sha256,
        )
