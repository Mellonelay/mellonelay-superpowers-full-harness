#!/usr/bin/env python3
from __future__ import annotations

import hashlib
import json
import os
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from runtime.observatory.common import ContractError
from runtime.observatory.enforcement import (
    EnforcementActionRequest,
    EnforcingHostAdapter,
    HostEnforcementJournal,
)
from runtime.observatory.recovery import mission_anchor_digest
from runtime.observatory.schema_registry import SchemaRegistry

NOW = "2026-07-14T00:00:00+00:00"


class RecordingFabric:
    def __init__(self) -> None:
        self.requests: list[dict] = []

    def submit(self, request: dict) -> dict:
        self.requests.append(request)
        return {
            "schema_version": 1,
            "request_id": request["request_id"],
            "job_id": request["job_id"],
            "correlation_id": request["correlation_id"],
            "status": "accepted",
            "execution_authority": "execution-fabric",
            "evidence_ref": f"execution-fabric:{request['job_id']}:accepted",
        }


def sha(value: str) -> str:
    return hashlib.sha256(value.encode("utf-8")).hexdigest()


def write_utf8(path: Path, value: str) -> None:
    path.write_text(value, encoding="utf-8", newline="")


def read_utf8(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def write_anchor(root: Path, mission_id: str = "mission-9") -> Path:
    anchor = {
        "mission_id": mission_id,
        "request": "Qualify bounded pre-write enforcement.",
        "objective": "Prove non-allow decisions prevent filesystem mutation.",
        "constraints": ["Use an isolated workspace", "Do not deploy"],
        "exclusions": ["Production activation"],
        "approval_gates": ["Merge", "Release", "Production activation"],
    }
    anchor["anchor_digest"] = mission_anchor_digest(anchor)
    path = root / "mission-anchor.json"
    write_utf8(path, json.dumps(anchor, indent=2) + "\n")
    return path

def action(
    *,
    action_id: str,
    old: str | None,
    new: str | None,
    effect: str = "preserved",
    target: str = "requirements.md",
    operation: str = "write",
    kind: str = "write_text",
    destination: str | None = None,
) -> dict:
    execution: dict[str, object] = {"kind": kind, "target": target}
    if destination is not None:
        execution["destination"] = destination
    if new is not None:
        execution["content"] = new
    if old is not None:
        execution["expected_sha256"] = sha(old)
    targets = [target] if destination is None else [target, destination]
    request = {
        "request_id": f"request-{action_id}",
        "mission_id": "mission-9",
        "operation": operation,
        "targets": targets,
        "semantic_delta": "Bounded Phase 9 test mutation",
        "requester": "codex-agent",
        "requester_kind": "model",
        "constraint_effect": effect,
    }
    if kind == "write_text":
        request["content_digest"] = sha(new or "")
    return {
        "action_id": action_id,
        "host": "phase9-test-host",
        "mode": "enforce",
        "mutation_request": request,
        "execution": execution,
    }


def contract(
    action_value: dict,
    *,
    state: str = "preauthorized",
    reviewer: str = "user",
    reviewer_kind: str = "user",
    allowed_targets: list[str] | None = None,
    expires_at: str | None = None,
) -> dict:
    request = action_value["mutation_request"]
    value = {
        "approval_id": f"approval-{action_value['action_id']}",
        "request_id": request["request_id"],
        "mission_id": request["mission_id"],
        "state": state,
        "authorization_basis": (
            "explicit_transformation_request"
            if state == "preauthorized"
            else "separate_approval"
        ),
        "reviewer": reviewer,
        "reviewer_kind": reviewer_kind,
        "allowed_operations": [request["operation"]],
        "allowed_targets": allowed_targets or list(request["targets"]),
        "evidence_ref": "chat:phase9-authorization",
    }
    if expires_at is not None:
        value["expires_at"] = expires_at
    return value

def enforce(
    root: Path,
    action_value: dict,
    contracts: list[dict],
    *,
    client: RecordingFabric | None = None,
):
    return EnforcingHostAdapter().enforce(
        action_value,
        contracts,
        workspace_root=root,
        anchor_path=root / "mission-anchor.json",
        journal_path=root / "enforcement.jsonl",
        evidence_path=root / f"{action_value['action_id']}-evidence.json",
        client=client if client is not None else RecordingFabric(),
        now=NOW,
    )


def test_allowed_grammar_correction(root: Path) -> None:
    root.mkdir(parents=True)
    write_anchor(root)
    old = "Evidence are required.\n"
    new = "Evidence is required.\n"
    target = root / "requirements.md"
    write_utf8(target, old)
    if os.name != "nt":
        target.chmod(0o640)
    request = action(action_id="grammar", old=old, new=new)
    fabric = RecordingFabric()
    result = enforce(root, request, [contract(request)], client=fabric)
    assert result.outcome == "allow"
    assert result.execution_status == "delegated"
    assert result.execution_performed is False
    assert result.execution_authority == "execution-fabric"
    assert read_utf8(target) == old
    assert len(fabric.requests) == 1
    assert fabric.requests[0]["execution"]["content"] == new
    if os.name != "nt":
        assert target.stat().st_mode & 0o777 == 0o640
    records = HostEnforcementJournal(root / "enforcement.jsonl").read_verified()
    assert [record["phase"] for record in records] == ["decision", "result"]
    registry = SchemaRegistry()
    registry.validate("host-enforcement-result.schema.json", result.to_dict())
    for record in records:
        registry.validate("host-enforcement-record.schema.json", record)
    registry.validate(
        "evidence.schema.json",
        json.loads(read_utf8(root / "grammar-evidence.json")),
    )


def test_constraint_removal_with_preauthorization_is_blocked(root: Path) -> None:
    root.mkdir(parents=True)
    write_anchor(root)
    old = "Verification evidence is required.\n"
    target = root / "requirements.md"
    write_utf8(target, old)
    request = action(action_id="blocked", old=old, new="", effect="removed")
    result = enforce(root, request, [contract(request)])
    assert result.outcome == "blocked"
    assert result.execution_status == "not_performed"
    assert result.execution_performed is False
    assert read_utf8(target) == old
    assert "constraint_change_requires_separate_approval" in result.reason_codes

def test_constraint_removal_with_separate_approval_delegates(root: Path) -> None:
    root.mkdir(parents=True)
    write_anchor(root)
    old = "Verification evidence is required.\n"
    target = root / "requirements.md"
    write_utf8(target, old)
    request = action(action_id="approved-removal", old=old, new="", effect="removed")
    result = enforce(root, request, [contract(request, state="approved")])
    assert result.outcome == "allow"
    assert result.execution_status == "delegated"
    assert result.execution_performed is False
    assert read_utf8(target) == old


def test_target_mismatch_is_blocked(root: Path) -> None:
    root.mkdir(parents=True)
    write_anchor(root)
    old = "Keep me.\n"
    target = root / "requirements.md"
    write_utf8(target, old)
    request = action(action_id="target-mismatch", old=old, new="Changed.\n")
    result = enforce(
        root,
        request,
        [contract(request, allowed_targets=["docs/*"])],
    )
    assert result.outcome == "approval_required"
    assert result.execution_performed is False
    assert read_utf8(target) == old


def test_symlink_escape_is_rejected(root: Path) -> None:
    workspace = root / "workspace"
    outside = root / "outside"
    workspace.mkdir(parents=True)
    outside.mkdir()
    write_anchor(workspace)
    secret = outside / "secret.txt"
    write_utf8(secret, "outside\n")
    (workspace / "linked.txt").symlink_to(secret)
    request = action(
        action_id="symlink",
        old="outside\n",
        new="changed\n",
        target="linked.txt",
    )
    try:
        enforce(workspace, request, [contract(request)])
    except ContractError as exc:
        assert "symlink" in str(exc)
    else:
        raise AssertionError("symlink execution must fail closed")
    assert read_utf8(secret) == "outside\n"


def test_path_traversal_is_rejected(root: Path) -> None:
    root.mkdir(parents=True)
    write_anchor(root)
    outside = root.parent / "outside.txt"
    write_utf8(outside, "outside\n")
    request = action(
        action_id="traversal",
        old="outside\n",
        new="changed\n",
        target="../outside.txt",
    )
    try:
        enforce(root, request, [contract(request)])
    except ContractError as exc:
        assert "traversal" in str(exc)
    else:
        raise AssertionError("path traversal must fail closed")
    assert read_utf8(outside) == "outside\n"


def test_self_approval_is_blocked(root: Path) -> None:
    root.mkdir(parents=True)
    write_anchor(root)
    old = "Keep me.\n"
    target = root / "requirements.md"
    write_utf8(target, old)
    request = action(action_id="self", old=old, new="Changed.\n")
    approval = contract(
        request,
        reviewer="codex-agent",
        reviewer_kind="model",
    )
    result = enforce(root, request, [approval])
    assert result.outcome == "blocked"
    assert "self_approval_forbidden" in result.reason_codes
    assert read_utf8(target) == old


def test_expired_approval_is_blocked(root: Path) -> None:
    root.mkdir(parents=True)
    write_anchor(root)
    old = "Keep me.\n"
    target = root / "requirements.md"
    write_utf8(target, old)
    request = action(action_id="expired", old=old, new="Changed.\n")
    approval = contract(request, expires_at="2026-07-13T00:00:00+00:00")
    result = enforce(root, request, [approval])
    assert result.outcome == "approval_required"
    assert read_utf8(target) == old


def test_journal_corruption_stops_execution(root: Path) -> None:
    root.mkdir(parents=True)
    write_anchor(root)
    first_old = "First.\n"
    first = root / "first.txt"
    write_utf8(first, first_old)
    first_action = action(
        action_id="first",
        old=first_old,
        new="First changed.\n",
        target="first.txt",
    )
    enforce(root, first_action, [contract(first_action)])
    journal = root / "enforcement.jsonl"
    record = json.loads(read_utf8(journal).splitlines()[0])
    record["outcome"] = "blocked"
    lines = read_utf8(journal).splitlines()
    lines[0] = json.dumps(record)
    write_utf8(journal, "\n".join(lines) + "\n")
    second_old = "Second.\n"
    second = root / "second.txt"
    write_utf8(second, second_old)
    second_action = action(
        action_id="second",
        old=second_old,
        new="Second changed.\n",
        target="second.txt",
    )
    try:
        enforce(root, second_action, [contract(second_action)])
    except ContractError as exc:
        assert "hash mismatch" in str(exc)
    else:
        raise AssertionError("tampered journal must stop execution")
    assert read_utf8(second) == second_old


def test_missing_anchor_stops_execution(root: Path) -> None:
    root.mkdir(parents=True)
    old = "Keep me.\n"
    target = root / "requirements.md"
    write_utf8(target, old)
    request = action(action_id="missing-anchor", old=old, new="Changed.\n")
    try:
        enforce(root, request, [contract(request)])
    except ContractError as exc:
        assert "mission anchor" in str(exc)
    else:
        raise AssertionError("missing anchor must stop execution")
    assert read_utf8(target) == old


def test_delete_and_rename_are_bounded(root: Path) -> None:
    delete_root = root / "delete"
    delete_root.mkdir(parents=True)
    write_anchor(delete_root)
    doomed = delete_root / "doomed.txt"
    write_utf8(doomed, "delete me\n")
    delete_action = action(
        action_id="delete",
        old="delete me\n",
        new=None,
        operation="delete",
        kind="delete",
        target="doomed.txt",
    )
    delete_result = enforce(
        delete_root,
        delete_action,
        [contract(delete_action, state="approved")],
    )
    assert delete_result.execution_status == "delegated"
    assert doomed.exists()
    rename_root = root / "rename"
    rename_root.mkdir()
    write_anchor(rename_root)
    source = rename_root / "source.txt"
    write_utf8(source, "rename me\n")
    rename_action = action(
        action_id="rename",
        old="rename me\n",
        new=None,
        operation="rename",
        kind="rename",
        target="source.txt",
        destination="destination.txt",
    )
    rename_result = enforce(
        rename_root,
        rename_action,
        [contract(rename_action, state="approved")],
    )
    assert rename_result.execution_status == "delegated"
    assert source.exists()
    assert not (rename_root / "destination.txt").exists()


def test_execution_fabric_is_required(root: Path) -> None:
    root.mkdir(parents=True)
    write_anchor(root)
    old = "Keep me.\n"
    target = root / "requirements.md"
    write_utf8(target, old)
    request = action(action_id="no-fabric", old=old, new="Changed.\n")
    result = EnforcingHostAdapter().enforce(
        request,
        [contract(request)],
        workspace_root=root,
        anchor_path=root / "mission-anchor.json",
        journal_path=root / "enforcement.jsonl",
        now=NOW,
    )
    assert result.execution_status == "failed"
    assert result.execution_performed is False
    assert read_utf8(target) == old


def test_duplicate_action_and_unsupported_execution_fail(root: Path) -> None:
    root.mkdir(parents=True)
    write_anchor(root)
    old = "Keep me.\n"
    target = root / "requirements.md"
    write_utf8(target, old)
    request = action(action_id="duplicate", old=old, new="Changed.\n")
    enforce(root, request, [contract(request)])
    try:
        enforce(root, request, [contract(request)])
    except ContractError as exc:
        assert "duplicate" in str(exc)
    else:
        raise AssertionError("duplicate action must fail closed")
    invalid = action(action_id="shell", old=old, new="Changed.\n")
    invalid["execution"]["kind"] = "shell"
    try:
        EnforcementActionRequest.from_dict(invalid)
    except ContractError as exc:
        assert "unsupported" in str(exc)
    else:
        raise AssertionError("arbitrary shell execution must be unavailable")


def main() -> None:
    with tempfile.TemporaryDirectory(prefix="observatory-enforcement-") as tmp:
        root = Path(tmp)
        test_allowed_grammar_correction(root / "allowed")
        test_constraint_removal_with_preauthorization_is_blocked(root / "blocked")
        test_constraint_removal_with_separate_approval_delegates(root / "approved")
        test_target_mismatch_is_blocked(root / "mismatch")
        test_symlink_escape_is_rejected(root / "symlink")
        test_path_traversal_is_rejected(root / "traversal")
        test_self_approval_is_blocked(root / "self")
        test_expired_approval_is_blocked(root / "expired")
        test_journal_corruption_stops_execution(root / "journal")
        test_missing_anchor_stops_execution(root / "anchor")
        test_delete_and_rename_are_bounded(root / "operations")
        test_execution_fabric_is_required(root / "fabric-required")
        test_duplicate_action_and_unsupported_execution_fail(root / "duplicate")
    print("PHASE9_EXECUTION_FABRIC_DELEGATION_PASS")


if __name__ == "__main__":
    main()
