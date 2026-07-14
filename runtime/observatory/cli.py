from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

from .adjudication import Adjudicator
from .approval_gate import ApprovalGate
from .common import ContractError, atomic_write_json, load_json
from .enforcement import EnforcingHostAdapter, HostEnforcementJournal
from .graph_router import GraphSnapshot, ScopedGraphRouter
from .host_adapter import ObserveOnlyHostAdapter
from .recovery import RecoveryEngine
from .schema_registry import SchemaRegistry
from .state_machine import DurableStateMachine


def emit(value: Any, output: str | None = None) -> None:
    if hasattr(value, "to_dict"):
        value = value.to_dict()
    if output:
        atomic_write_json(Path(output), value)
    print(json.dumps(value, indent=2, sort_keys=True, ensure_ascii=False))


def parser() -> argparse.ArgumentParser:
    root = argparse.ArgumentParser(description="Hybrid Durable Observatory runtime")
    sub = root.add_subparsers(dest="command", required=True)

    transition = sub.add_parser("transition")
    transition.add_argument("--journal", required=True)
    transition.add_argument("--workflow-id", required=True)
    transition.add_argument("--mission-id", required=True)
    transition.add_argument("--to-state", required=True)
    transition.add_argument("--reason", required=True)
    transition.add_argument("--actor", required=True)
    transition.add_argument("--expected-state")
    transition.add_argument("--evidence-ref", action="append", default=[])
    transition.add_argument("--output")

    approval = sub.add_parser("approval")
    approval.add_argument("--request", required=True)
    approval.add_argument("--contracts", required=True)
    approval.add_argument("--output")

    route = sub.add_parser("route")
    route.add_argument("--graph", required=True)
    route.add_argument("--request", required=True)
    route.add_argument("--output")

    recover = sub.add_parser("recover")
    recover.add_argument("--workspace", required=True)
    recover.add_argument("--anchor", required=True)
    recover.add_argument("--checkpoint", required=True)
    recover.add_argument("--journal", required=True)
    recover.add_argument("--output")

    adjudicate = sub.add_parser("adjudicate")
    adjudicate.add_argument("--case", required=True)
    adjudicate.add_argument("--evidence", required=True)
    adjudicate.add_argument("--reviewer", required=True)
    adjudicate.add_argument("--reviewer-kind", required=True)
    adjudicate.add_argument("--executor", required=True)
    adjudicate.add_argument("--output")

    host_observe = sub.add_parser("host-observe")
    host_observe.add_argument("--action", required=True)
    host_observe.add_argument("--contracts", required=True)
    host_observe.add_argument("--journal", required=True)
    host_observe.add_argument("--output")

    host_enforce = sub.add_parser("host-enforce")
    host_enforce.add_argument("--action", required=True)
    host_enforce.add_argument("--contracts", required=True)
    host_enforce.add_argument("--workspace", required=True)
    host_enforce.add_argument("--anchor", required=True)
    host_enforce.add_argument("--journal", required=True)
    host_enforce.add_argument("--evidence", required=True)
    host_enforce.add_argument("--output")
    return root


def main(argv: list[str] | None = None) -> int:
    args = parser().parse_args(argv)
    registry = SchemaRegistry()
    try:
        if args.command == "transition":
            value = DurableStateMachine(args.journal).transition(
                workflow_id=args.workflow_id,
                mission_id=args.mission_id,
                to_state=args.to_state,
                reason=args.reason,
                actor=args.actor,
                evidence_refs=args.evidence_ref,
                expected_state=args.expected_state,
            )
            registry.validate("workflow-transition.schema.json", value)
            emit(value, args.output)
            return 0
        if args.command == "approval":
            request = load_json(Path(args.request))
            contracts = load_json(Path(args.contracts))
            registry.validate("mutation-request.schema.json", request)
            if not isinstance(contracts, list):
                raise ContractError("approval contracts file must contain an array")
            for contract in contracts:
                registry.validate("approval-contract.schema.json", contract)
            decision = ApprovalGate().evaluate(request, contracts)
            registry.validate("approval-decision.schema.json", decision.to_dict())
            emit(decision, args.output)
            return 0 if decision.outcome.value == "allow" else 3
        if args.command == "route":
            request = load_json(Path(args.request))
            registry.validate("graph-routing-request.schema.json", request)
            decision = ScopedGraphRouter().route(GraphSnapshot(args.graph), request)
            registry.validate("graph-routing-decision.schema.json", decision.to_dict())
            emit(decision, args.output)
            return 3 if decision.decision.startswith("blocked") or decision.decision == "unsupported_operation" else 0
        if args.command == "recover":
            checkpoint = load_json(Path(args.checkpoint))
            registry.validate("recovery-checkpoint.schema.json", checkpoint)
            report = RecoveryEngine().recover(
                workspace_root=args.workspace,
                anchor_path=args.anchor,
                checkpoint_path=args.checkpoint,
                journal_path=args.journal,
            )
            registry.validate("recovery-report.schema.json", report.to_dict())
            emit(report, args.output)
            return 0 if report.status.value == "no_drift" else 4
        if args.command == "host-observe":
            action = load_json(Path(args.action))
            contracts = load_json(Path(args.contracts))
            registry.validate("host-action-request.schema.json", action)
            if not isinstance(contracts, list):
                raise ContractError("approval contracts file must contain an array")
            for contract in contracts:
                registry.validate("approval-contract.schema.json", contract)
            observation = ObserveOnlyHostAdapter().observe(
                action,
                contracts,
                journal_path=args.journal,
            )
            registry.validate("host-observation.schema.json", observation.to_dict())
            emit(observation, args.output)
            return 0
        if args.command == "host-enforce":
            action = load_json(Path(args.action))
            contracts = load_json(Path(args.contracts))
            anchor = load_json(Path(args.anchor))
            registry.validate("host-enforcement-action.schema.json", action)
            registry.validate("mission-anchor.schema.json", anchor)
            if not isinstance(contracts, list):
                raise ContractError("approval contracts file must contain an array")
            for contract in contracts:
                registry.validate("approval-contract.schema.json", contract)
            result = EnforcingHostAdapter().enforce(
                action,
                contracts,
                workspace_root=args.workspace,
                anchor_path=args.anchor,
                journal_path=args.journal,
                evidence_path=args.evidence,
            )
            registry.validate("host-enforcement-result.schema.json", result.to_dict())
            for record in HostEnforcementJournal(args.journal).read_verified():
                registry.validate("host-enforcement-record.schema.json", record)
            registry.validate("evidence.schema.json", load_json(Path(args.evidence)))
            emit(result, args.output)
            if result.outcome != "allow":
                return 3
            return 0 if result.execution_status == "succeeded" else 6
        if args.command == "adjudicate":
            case = load_json(Path(args.case))
            evidence = load_json(Path(args.evidence))
            registry.validate("adjudication-case.schema.json", case)
            if not isinstance(case, dict) or not isinstance(evidence, list):
                raise ContractError("case must be an object and evidence must be an array")
            for item in evidence:
                registry.validate("evidence.schema.json", item)
            record = Adjudicator().adjudicate(
                claim_id=case["claim_id"],
                requirements=case["invariants"],
                evidence=evidence,
                reviewer=args.reviewer,
                reviewer_kind=args.reviewer_kind,
                executor=args.executor,
                dissent=case.get("dissent", []),
            )
            registry.validate("adjudication-verdict.schema.json", record.to_dict())
            emit(record, args.output)
            return 0 if record.verdict.value == "verified" else 5
    except ContractError as exc:
        print(json.dumps({"error": str(exc), "type": "contract_error"}, indent=2), file=sys.stderr)
        return 2
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
