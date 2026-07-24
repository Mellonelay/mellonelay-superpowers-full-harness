from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from runtime.observatory.schema_registry import SchemaRegistry


CONTRACT_SCHEMAS = {
    "source_governance": "agent-skill-source-governance.schema.json",
    "evaluation_campaign": "agent-skill-evaluation-campaign.schema.json",
    "repository_knowledge": "repository-knowledge-package.schema.json",
    "technical_debt": "technical-debt-assessment.schema.json",
    "typed_handoff": "typed-handoff.schema.json",
    "termination": "termination-contract.schema.json",
}


def validate_contract(kind: str, value: Any, registry: SchemaRegistry | None = None) -> None:
    if kind not in CONTRACT_SCHEMAS:
        raise ValueError(f"unknown hardening contract: {kind}")
    (registry or SchemaRegistry()).validate(CONTRACT_SCHEMAS[kind], value)


@dataclass(frozen=True)
class LoopCounters:
    iterations: int = 0
    tokens: int = 0
    wall_seconds: int = 0
    cost_usd: float = 0.0
    consecutive_errors: int = 0
    no_progress_cycles: int = 0
    completed: bool = False
    blocked: bool = False
    cancelled: bool = False
    human_stop: bool = False
    authority_violation: bool = False


def evaluate_termination(contract: dict[str, Any], counters: LoopCounters) -> dict[str, Any]:
    validate_contract("termination", contract)
    reason: str | None = None
    if counters.authority_violation:
        reason = "authority_violation"
    elif counters.human_stop:
        reason = "human_stop"
    elif counters.cancelled:
        reason = "cancelled"
    elif counters.blocked:
        reason = "blocked"
    elif counters.completed:
        reason = "completed"
    elif counters.wall_seconds >= contract["max_wall_seconds"]:
        reason = "timeout"
    elif counters.tokens >= contract["max_tokens"]:
        reason = "token_budget"
    elif counters.cost_usd >= contract["max_cost_usd"]:
        reason = "cost_budget"
    elif counters.iterations >= contract["max_iterations"]:
        reason = "iteration_budget"
    elif counters.consecutive_errors >= contract["max_consecutive_errors"]:
        reason = "repeated_error"
    elif counters.no_progress_cycles >= contract["max_no_progress_cycles"]:
        reason = "no_progress"
    if reason is not None and reason not in contract["terminal_reasons"]:
        raise ValueError(f"termination reason not allowed by contract: {reason}")
    return {
        "stop": reason is not None,
        "reason": reason,
        "authority": "execution-fabric-and-human",
    }


def classify_source_lineage(classification: str) -> dict[str, str]:
    mapping = {
        "current-canonical": ("authoritative", "may_define_current_intent"),
        "current-implementation": ("authoritative", "current_source_fact"),
        "runtime-evidence": ("authoritative", "current_runtime_fact"),
        "historical-implementation": ("supporting", "historical_fact_only"),
        "forensic-evidence": ("supporting", "historical_or_observed_evidence"),
        "generated-synthesis": ("derivative", "requires_direct_verification"),
        "external-reference": ("supporting", "external_context_only"),
        "inference": ("non-authoritative", "must_remain_labeled"),
    }
    if classification not in mapping:
        raise ValueError(f"unknown source classification: {classification}")
    authority, use = mapping[classification]
    return {"classification": classification, "authority": authority, "use": use}
