#!/usr/bin/env python3
from __future__ import annotations

import ast
import copy
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from runtime.integrations.nanobot_execution import NanobotExecutionBoundary
from runtime.observatory.common import ContractError

POLICY = ROOT / "integrations" / "nanobot" / "execution-authority-policy.json"
NOW = "2026-07-17T00:00:00+00:00"
APPROVED_COMPONENTS = ("memory", "channel", "scheduler", "ingress", "message_bus")
DENIED_COMPONENTS = (
    "exec_tool",
    "exec_session",
    "process_runtime",
    "gateway_subprocess",
    "cli_subprocess",
    "cli_apps",
)


class FakeExecutionFabricClient:
    def __init__(self, *, response_override=None, error: Exception | None = None):
        self.calls: list[dict] = []
        self.response_override = response_override
        self.error = error

    def submit(self, request: dict) -> dict:
        self.calls.append(copy.deepcopy(request))
        if self.error is not None:
            raise self.error
        if self.response_override is not None:
            return copy.deepcopy(self.response_override)
        return {
            "schema_version": 1,
            "request_id": request["request_id"],
            "job_id": request["job_id"],
            "correlation_id": request["correlation_id"],
            "status": "queued",
            "execution_authority": "execution-fabric",
            "evidence_ref": "execution-fabric:job-accepted:001",
        }


def execution_request(source_component: str, *, suffix: str | None = None) -> dict:
    marker = suffix or source_component
    command = "printf 'NANOBOT_DELEGATION_CANARY'"
    return {
        "schema_version": 1,
        "request_id": f"request-{marker}",
        "mission_id": "mission-phase11",
        "job_id": f"job-{marker}",
        "correlation_id": f"corr-{marker}",
        "source_component": source_component,
        "command": command,
        "working_dir": "/workspace",
        "approval_id": f"approval-{marker}",
        "evidence_refs": [f"nanobot-pattern:{marker}:001"],
        "mutation_request": {
            "request_id": f"request-{marker}",
            "mission_id": "mission-phase11",
            "operation": "execute",
            "targets": ["execution-fabric:shell"],
            "semantic_delta": "delegate a bounded shell job",
            "requester": "nanobot-pattern-adapter",
            "requester_kind": "model",
            "constraint_effect": "preserved",
        },
        "authority": {
            "execution_fabric_only": True,
            "direct_execution": False,
        },
    }


def approval_contract(request: dict, *, state: str = "approved") -> dict:
    return {
        "approval_id": request["approval_id"],
        "request_id": request["request_id"],
        "mission_id": request["mission_id"],
        "state": state,
        "authorization_basis": "explicit_user_approval",
        "reviewer": "mellonelay",
        "reviewer_kind": "user",
        "allowed_operations": ["execute"],
        "allowed_targets": ["execution-fabric:shell"],
        "evidence_ref": f"approval-contract:{request['approval_id']}",
        "expires_at": "2026-07-18T00:00:00+00:00",
    }


def expect_contract_error(callback, phrase: str) -> None:
    try:
        callback()
    except ContractError as exc:
        assert phrase in str(exc), str(exc)
    else:
        raise AssertionError(f"expected ContractError containing {phrase!r}")


def main() -> None:
    boundary = NanobotExecutionBoundary.from_file(POLICY)

    for component in DENIED_COMPONENTS:
        request = execution_request(component)
        client = FakeExecutionFabricClient()
        decision = boundary.delegate(
            request,
            [approval_contract(request)],
            client=client,
            now=NOW,
        )
        assert decision.decision == "denied"
        assert decision.allowed is False
        assert decision.delegated is False
        assert decision.execution_authority == "execution-fabric"
        assert client.calls == []
        assert decision.telemetry["direct_execution_attempted"] is True
        assert decision.telemetry["fabric_submit_called"] is False

    for component in APPROVED_COMPONENTS:
        request = execution_request(component)
        client = FakeExecutionFabricClient()
        decision = boundary.delegate(
            request,
            [approval_contract(request)],
            client=client,
            now=NOW,
        )
        assert decision.decision == "delegated"
        assert decision.allowed is True
        assert decision.delegated is True
        assert decision.request_id == request["request_id"]
        assert decision.job_id == request["job_id"]
        assert decision.correlation_id == request["correlation_id"]
        assert decision.approval_id == request["approval_id"]
        assert decision.execution_authority == "execution-fabric"
        assert len(client.calls) == 1
        submitted = client.calls[0]
        assert submitted["command"] == request["command"]
        assert submitted["execution_authority"] == "execution-fabric"
        assert submitted["source"]["component"] == component
        assert submitted["request_id"] == request["request_id"]
        assert submitted["job_id"] == request["job_id"]
        assert submitted["correlation_id"] == request["correlation_id"]
        assert decision.fabric_response["evidence_ref"] in decision.evidence_refs
        assert approval_contract(request)["evidence_ref"] in decision.evidence_refs
        assert request["command"] not in str(decision.to_dict())
        assert decision.telemetry["raw_command_logged"] is False
        assert decision.telemetry["single_execution_authority"] is True
        assert decision.telemetry["authority_path"] == [
            "NanobotExecutionBoundary",
            "ApprovalGate",
            "ExecutionFabricClient",
        ]

    request = execution_request("memory", suffix="missing-approval")
    client = FakeExecutionFabricClient()
    missing = boundary.delegate(request, [], client=client, now=NOW)
    assert missing.decision == "approval_required"
    assert missing.allowed is False
    assert client.calls == []

    request = execution_request("memory", suffix="denied")
    client = FakeExecutionFabricClient()
    denied = boundary.delegate(
        request,
        [approval_contract(request, state="denied")],
        client=client,
        now=NOW,
    )
    assert denied.decision == "denied"
    assert "explicit_denial" in denied.reason_codes
    assert client.calls == []

    request = execution_request("memory", suffix="expired")
    expired = approval_contract(request)
    expired["expires_at"] = "2026-07-16T23:00:00+00:00"
    client = FakeExecutionFabricClient()
    expired_decision = boundary.delegate(request, [expired], client=client, now=NOW)
    assert expired_decision.decision == "approval_required"
    assert client.calls == []

    request = execution_request("memory", suffix="self-approved")
    self_approval = approval_contract(request)
    self_approval["reviewer"] = "nanobot-pattern-adapter"
    self_approval["reviewer_kind"] = "model"
    client = FakeExecutionFabricClient()
    self_decision = boundary.delegate(request, [self_approval], client=client, now=NOW)
    assert self_decision.decision == "denied"
    assert "self_approval_forbidden" in self_decision.reason_codes
    assert client.calls == []

    request = execution_request("memory", suffix="approval-id-mismatch")
    contract = approval_contract(request)
    request["approval_id"] = "different-approval-id"
    client = FakeExecutionFabricClient()
    mismatch = boundary.delegate(request, [contract], client=client, now=NOW)
    assert mismatch.decision == "denied"
    assert mismatch.reason_codes == ("approval_id_mismatch",)
    assert client.calls == []

    request = execution_request("memory", suffix="missing-client")
    missing_client = boundary.delegate(
        request,
        [approval_contract(request)],
        client=None,
        now=NOW,
    )
    assert missing_client.decision == "denied"
    assert missing_client.reason_codes == ("execution_fabric_client_unavailable",)

    request = execution_request("memory", suffix="client-error")
    error_canary = "fabric-secret=" + "runtime-only-value"
    client = FakeExecutionFabricClient(error=RuntimeError(error_canary))
    failed = boundary.delegate(
        request,
        [approval_contract(request)],
        client=client,
        now=NOW,
    )
    assert failed.decision == "denied"
    assert failed.reason_codes == ("execution_fabric_submission_failed",)
    assert failed.telemetry["fabric_error_message_logged"] is False
    assert error_canary not in str(failed.to_dict())

    request = execution_request("memory", suffix="bad-response")
    bad_response = {
        "schema_version": 1,
        "request_id": request["request_id"],
        "job_id": request["job_id"],
        "correlation_id": "wrong-correlation",
        "status": "queued",
        "execution_authority": "execution-fabric",
        "evidence_ref": "fabric:bad-response",
    }
    expect_contract_error(
        lambda: boundary.delegate(
            request,
            [approval_contract(request)],
            client=FakeExecutionFabricClient(response_override=bad_response),
            now=NOW,
        ),
        "correlation_id mismatch",
    )

    wrong_target = execution_request("memory", suffix="wrong-target")
    wrong_target["mutation_request"]["targets"] = ["nanobot:local-shell"]
    expect_contract_error(
        lambda: boundary.delegate(
            wrong_target,
            [approval_contract(wrong_target)],
            client=FakeExecutionFabricClient(),
            now=NOW,
        ),
        "target must be execution-fabric:shell",
    )

    source = (ROOT / "runtime" / "integrations" / "nanobot_execution.py").read_text(
        encoding="utf-8"
    )
    tree = ast.parse(source)
    imported_roots = {
        alias.name.split(".")[0]
        for node in ast.walk(tree)
        if isinstance(node, (ast.Import, ast.ImportFrom))
        for alias in node.names
    }
    assert "subprocess" not in imported_roots
    assert "asyncio" not in imported_roots
    assert "os" not in imported_roots
    forbidden_calls = (
        "Popen(",
        "run(",
        "system(",
        "create_subprocess_exec(",
        "create_subprocess_shell(",
    )
    for marker in forbidden_calls:
        assert marker not in source, marker

    print("NANOBOT_SINGLE_EXECUTION_AUTHORITY_TEST_PASS")


if __name__ == "__main__":
    main()
