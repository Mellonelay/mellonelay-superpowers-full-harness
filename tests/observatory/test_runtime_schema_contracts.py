#!/usr/bin/env python3
from __future__ import annotations

import json
import re
import sys
import tempfile
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from runtime.observatory.adjudication import Adjudicator
from runtime.observatory.approval_gate import ApprovalGate
from runtime.observatory.common import digest_file
from runtime.observatory.evidence import EvidenceRecord, InvariantRequirement
from runtime.observatory.graph_router import GraphSnapshot, ScopedGraphRouter
from runtime.observatory.recovery import RecoveryEngine, mission_anchor_digest
from runtime.observatory.state_machine import DurableStateMachine


NOW = "2026-07-13T12:00:00+00:00"
HEX = "b" * 64


def resolve_ref(root: dict[str, Any], ref: str) -> dict[str, Any]:
    if not ref.startswith("#/"):
        raise AssertionError(f"unsupported non-local schema ref: {ref}")
    value: Any = root
    for part in ref[2:].split("/"):
        value = value[part.replace("~1", "/").replace("~0", "~")]
    return value


def validate(schema: dict[str, Any], value: Any, *, root: dict[str, Any] | None = None, path: str = "$") -> list[str]:
    root = root or schema
    if "$ref" in schema:
        return validate(resolve_ref(root, schema["$ref"]), value, root=root, path=path)
    errors: list[str] = []
    types = schema.get("type")
    if types:
        allowed = [types] if isinstance(types, str) else types
        checks = {
            "object": isinstance(value, dict),
            "array": isinstance(value, list),
            "string": isinstance(value, str),
            "boolean": isinstance(value, bool),
            "integer": isinstance(value, int) and not isinstance(value, bool),
            "number": isinstance(value, (int, float)) and not isinstance(value, bool),
            "null": value is None,
        }
        if not any(checks.get(item, False) for item in allowed):
            return [f"{path}: expected {allowed}"]
    if "const" in schema and value != schema["const"]:
        errors.append(f"{path}: const")
    if "enum" in schema and value not in schema["enum"]:
        errors.append(f"{path}: enum")
    if isinstance(value, str):
        if len(value) < schema.get("minLength", 0):
            errors.append(f"{path}: minLength")
        if "pattern" in schema and not re.search(schema["pattern"], value):
            errors.append(f"{path}: pattern")
    if isinstance(value, list):
        if len(value) < schema.get("minItems", 0):
            errors.append(f"{path}: minItems")
        if schema.get("uniqueItems"):
            encoded = [json.dumps(item, sort_keys=True) for item in value]
            if len(encoded) != len(set(encoded)):
                errors.append(f"{path}: uniqueItems")
        for index, item in enumerate(value):
            errors.extend(validate(schema.get("items", {}), item, root=root, path=f"{path}[{index}]"))
    if isinstance(value, dict):
        for key in schema.get("required", []):
            if key not in value:
                errors.append(f"{path}: missing {key}")
        properties = schema.get("properties", {})
        if schema.get("additionalProperties") is False:
            for key in value:
                if key not in properties:
                    errors.append(f"{path}: extra {key}")
        for key, item in value.items():
            if key in properties:
                errors.extend(validate(properties[key], item, root=root, path=f"{path}.{key}"))
    for branch in schema.get("allOf", []):
        condition = branch.get("if")
        if condition is None or not validate(condition, value, root=root, path=path):
            errors.extend(validate(branch.get("then", branch), value, root=root, path=path))
    return errors


def schema(name: str) -> dict[str, Any]:
    return json.loads((ROOT / "schemas" / name).read_text())


def assert_valid(name: str, value: dict[str, Any]) -> None:
    errors = validate(schema(name), value)
    assert not errors, (name, errors, value)


def validate_shipped_examples() -> None:
    examples = ROOT / "runtime" / "observatory" / "examples"
    assert_valid("mutation-request.schema.json", json.loads((examples / "mutation-request.json").read_text()))
    contracts = json.loads((examples / "approval-contracts.json").read_text())
    assert isinstance(contracts, list) and contracts
    for contract in contracts:
        assert_valid("approval-contract.schema.json", contract)
    assert_valid(
        "graph-routing-request.schema.json",
        json.loads((examples / "graph-routing-request.json").read_text()),
    )
    assert_valid(
        "adjudication-case.schema.json",
        json.loads((examples / "adjudication-case.json").read_text()),
    )


def main() -> None:
    validate_shipped_examples()
    with tempfile.TemporaryDirectory(prefix="observatory-schema-") as tmp:
        root = Path(tmp)
        journal = root / "journal.jsonl"
        machine = DurableStateMachine(journal)
        transition = machine.transition(
            workflow_id="w1", mission_id="m1", to_state="anchored", reason="anchor", actor="user",
        )
        assert_valid("workflow-transition.schema.json", transition)
        assert_valid("workflow-state.schema.json", {
            "workflow_id": "w1", "mission_id": "m1", "current_state": "anchored",
            "last_transition_hash": transition["record_hash"], "updated_at": transition["timestamp"],
        })
        mutation = {
            "request_id": "r1", "mission_id": "m1", "operation": "content_mutation",
            "targets": ["requirements.md"], "semantic_delta": "preserve constraints",
            "requester": "executor", "requester_kind": "model", "constraint_effect": "preserved",
            "content_digest": HEX,
        }
        assert_valid("mutation-request.schema.json", mutation)
        contract = {
            "approval_id": "a1", "request_id": "r1", "mission_id": "m1", "state": "preauthorized",
            "authorization_basis": "explicit_transformation_request", "reviewer": "user",
            "reviewer_kind": "user", "allowed_operations": ["content_mutation"],
            "allowed_targets": ["requirements.md"], "evidence_ref": "chat:1",
        }
        decision = ApprovalGate().evaluate(mutation, [contract], now=NOW).to_dict()
        assert_valid("approval-decision.schema.json", decision)
        evidence = EvidenceRecord.from_dict({
            "evidence_id": "e1", "claim_id": "c1", "proof_class": "runtime_verified", "result": "pass",
            "source_uri": "command://test", "source_digest": HEX, "observed_at": NOW,
            "producer": "executor", "scope": ["runtime"], "command": "python test", "exit_code": 0,
            "details": {},
        })
        assert_valid("evidence.schema.json", evidence.to_dict())
        graph_path = root / "graph.json"
        graph_path.write_text(json.dumps({
            "nodes": [{"id": "runtime", "label": "Runtime", "source_file": "runtime.py"}], "links": [],
        }))
        route = ScopedGraphRouter().route(GraphSnapshot(graph_path), {
            "request_id": "g1", "mission_id": "m1", "operation": "runtime_claim",
            "target_symbols": ["Runtime"], "max_nodes": 5,
        }).to_dict()
        assert_valid("graph-routing-decision.schema.json", route)
        workspace = root / "workspace"
        workspace.mkdir()
        tracked = workspace / "requirements.md"
        tracked.write_text("preserve\n")
        anchor = {
            "mission_id": "m1", "request": "resume", "objective": "recover", "constraints": ["preserve"],
            "exclusions": ["replace"], "approval_gates": ["write"],
        }
        anchor["anchor_digest"] = mission_anchor_digest(anchor)
        anchor_path = root / "anchor.json"
        anchor_path.write_text(json.dumps(anchor))
        checkpoint = {
            "checkpoint_id": "cp1", "mission_id": "m1", "anchor_digest": anchor["anchor_digest"],
            "workflow_id": "w1", "workflow_state": "anchored",
            "tracked_files": [{"path": "requirements.md", "sha256": digest_file(tracked),
                               "protected": True, "required": True}], "created_at": NOW,
        }
        checkpoint_path = root / "checkpoint.json"
        checkpoint_path.write_text(json.dumps(checkpoint))
        assert_valid("recovery-checkpoint.schema.json", checkpoint)
        report = RecoveryEngine().recover(
            workspace_root=workspace, anchor_path=anchor_path, checkpoint_path=checkpoint_path, journal_path=journal,
        ).to_dict()
        assert_valid("recovery-report.schema.json", report)
        requirement = InvariantRequirement.from_dict({
            "invariant_id": "i1", "description": "runtime passes", "proof_class": "runtime_verified",
            "scope": ["runtime"], "critical": True,
        })
        adjudication = Adjudicator().adjudicate(
            claim_id="c1", requirements=[requirement], evidence=[evidence], reviewer="quorum",
            reviewer_kind="quorum", executor="executor", now=NOW,
        ).to_dict()
        assert_valid("adjudication-verdict.schema.json", adjudication)
    print("DURABLE_OBSERVATORY_SCHEMA_CONTRACTS_PASS")


if __name__ == "__main__":
    main()
