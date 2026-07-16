#!/usr/bin/env python3
from __future__ import annotations

import copy
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from runtime.integrations.serf_policy import SerfPolicyCompiler
from runtime.observatory.common import ContractError

POLICY_PATH = ROOT / "integrations" / "serf" / "sandbox-policy.json"
NOW = datetime(2026, 7, 17, 0, 0, tzinfo=timezone.utc)


def expect_blocked(callback, phrase: str) -> None:
    try:
        callback()
    except ContractError as exc:
        assert phrase in str(exc), str(exc)
    else:
        raise AssertionError(f"expected policy failure containing {phrase!r}")


def canonical_policy() -> dict:
    return SerfPolicyCompiler.load_policy(POLICY_PATH)


def main() -> None:
    compiler = SerfPolicyCompiler()

    plan = compiler.compile(
        canonical_policy(),
        extra_args=("--model", "openai/example", "bounded task"),
        now=NOW,
    )
    assert plan.argv[:5] == (
        "serf",
        "--sandbox",
        "restricted",
        "--sandbox-net",
        "off",
    )
    assert plan.network_mode == "deny"
    assert plan.audit_record["raw_arguments_logged"] is False
    assert plan.audit_record["secret_values_logged"] is False
    assert "bounded task" not in str(plan.audit_record)

    expect_blocked(
        lambda: compiler.compile(None, now=NOW),
        "explicit Serf sandbox policy is required",
    )

    missing_sandbox = canonical_policy()
    missing_sandbox.pop("sandbox_mode")
    expect_blocked(
        lambda: compiler.compile(missing_sandbox, now=NOW),
        "sandbox_mode",
    )

    missing_network = canonical_policy()
    missing_network.pop("network")
    expect_blocked(
        lambda: compiler.compile(missing_network, now=NOW),
        "network",
    )

    sandbox_off = canonical_policy()
    sandbox_off["sandbox_mode"] = "off"
    expect_blocked(
        lambda: compiler.compile(sandbox_off, now=NOW),
        "sandbox_mode",
    )

    expect_blocked(
        lambda: compiler.compile(
            canonical_policy(), extra_args=("--sandbox=off",), now=NOW
        ),
        "cannot override governed flag",
    )
    expect_blocked(
        lambda: compiler.compile(
            canonical_policy(), extra_args=("--sandbox-net", "on"), now=NOW
        ),
        "cannot override governed flag",
    )

    deny_with_exception = canonical_policy()
    deny_with_exception["network"]["approval_ref"] = "approval:unexpected"
    expect_blocked(
        lambda: compiler.compile(deny_with_exception, now=NOW),
        "deny-mode network policy cannot carry exception fields",
    )

    exception = canonical_policy()
    exception["policy_id"] = "serf.reviewed-api-exception-v1"
    exception["network"] = {
        "mode": "approved_exception",
        "approval_ref": "approval:phase11-serf-network-001",
        "allowed_destinations": ["https://api.example.test/v1"],
        "network_guard": "execution-fabric-egress-policy",
        "expires_at": "2026-07-18T00:00:00Z",
    }
    exception_plan = compiler.compile(exception, now=NOW)
    assert exception_plan.argv[4] == "on"
    assert exception_plan.network_guard == "execution-fabric-egress-policy"
    assert exception_plan.allowed_destinations == ("https://api.example.test/v1",)
    assert exception_plan.approval_ref == "approval:phase11-serf-network-001"

    missing_approval = copy.deepcopy(exception)
    missing_approval["network"].pop("approval_ref")
    expect_blocked(
        lambda: compiler.compile(missing_approval, now=NOW),
        "approval_ref",
    )

    wildcard = copy.deepcopy(exception)
    wildcard["network"]["allowed_destinations"] = ["https://*.example.test"]
    expect_blocked(
        lambda: compiler.compile(wildcard, now=NOW),
        "must be exact",
    )

    credential_url = copy.deepcopy(exception)
    credential_url["network"]["allowed_destinations"] = [
        "https://token@example.test/v1"
    ]
    expect_blocked(
        lambda: compiler.compile(credential_url, now=NOW),
        "cannot contain credentials",
    )

    expired = copy.deepcopy(exception)
    expired["network"]["expires_at"] = "2026-07-16T23:59:59Z"
    expect_blocked(
        lambda: compiler.compile(expired, now=NOW),
        "has expired",
    )

    wrong_guard = copy.deepcopy(exception)
    wrong_guard["network"]["network_guard"] = "serf-native-default"
    expect_blocked(
        lambda: compiler.compile(wrong_guard, now=NOW),
        "network_guard",
    )

    print("SERF_SANDBOX_POLICY_TEST_PASS")


if __name__ == "__main__":
    main()
