#!/usr/bin/env python3
from __future__ import annotations

import copy
import sys
import threading
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from runtime.integrations.lobehub_permission import (
    LobeHubPermissionResolver,
    _LOOKUP_EXECUTOR_MAX_WORKERS,
)

POLICY = ROOT / "integrations" / "lobehub" / "permission-policy.json"
NOW = "2026-07-17T00:00:00+00:00"


def grant(permission: str = "auto") -> dict:
    return {
        "schema_version": 1,
        "principal_id": "user-mellonelay",
        "connector_id": "github",
        "tool_name": "create_issue",
        "permission": permission,
        "grant_id": f"grant-{permission}",
        "evidence_ref": f"lobehub-permission:{permission}:001",
        "observed_at": "2026-07-16T23:59:00+00:00",
    }


def resolve(resolver: LobeHubPermissionResolver, lookup, **overrides):
    arguments = {
        "principal_id": "user-mellonelay",
        "connector_id": "github",
        "tool_name": "create_issue",
        "lookup": lookup,
        "now": NOW,
    }
    arguments.update(overrides)
    return resolver.resolve(**arguments)


LOOKUP_THREAD_PREFIX = "lobehub-permission-lookup"


def lookup_thread_count() -> int:
    return sum(
        thread.name.startswith(LOOKUP_THREAD_PREFIX)
        for thread in threading.enumerate()
    )


def wait_for_lookup_threads(target: int, timeout: float = 1.0) -> int:
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        current = lookup_thread_count()
        if current <= target:
            return current
        time.sleep(0.01)
    return lookup_thread_count()


def main() -> None:
    with LobeHubPermissionResolver.from_file(POLICY) as context_resolver:
        context_allowed = resolve(context_resolver, lambda: grant("auto"))
        context_denied = resolve(context_resolver, lambda: grant("disabled"))
        assert context_allowed.decision == "allowed"
        assert context_denied.decision == "denied"
        assert context_denied.reason_codes == ("connector_explicitly_disabled",)
    assert wait_for_lookup_threads(0) == 0

    resolver = LobeHubPermissionResolver.from_file(POLICY)

    allowed = resolve(resolver, lambda: grant("auto"))
    assert allowed.decision == "allowed"
    assert allowed.allowed is True
    assert allowed.approval_required is False
    assert allowed.reason_codes == ("explicit_validated_grant",)
    assert allowed.grant_id == "grant-auto"

    approval = resolve(resolver, lambda: grant("needs_approval"))
    assert approval.decision == "approval_required"
    assert approval.allowed is False
    assert approval.approval_required is True

    disabled = resolve(resolver, lambda: grant("disabled"))
    assert disabled.decision == "denied"
    assert disabled.allowed is False
    assert disabled.reason_codes == ("connector_explicitly_disabled",)

    missing = resolve(resolver, lambda: None)
    assert missing.decision == "denied"
    assert missing.reason_codes == ("permission_missing",)

    malformed = resolve(resolver, lambda: {"permission": "auto"})
    assert malformed.decision == "denied"
    assert malformed.reason_codes == ("permission_malformed",)

    wrong_identity = grant("auto")
    wrong_identity["principal_id"] = "other-user"
    mismatch = resolve(resolver, lambda: wrong_identity)
    assert mismatch.decision == "denied"
    assert mismatch.reason_codes == ("permission_identity_mismatch",)

    future = grant("auto")
    future["observed_at"] = "2026-07-17T00:01:00+00:00"
    future_decision = resolve(resolver, lambda: future)
    assert future_decision.decision == "denied"
    assert future_decision.reason_codes == ("permission_from_future",)

    invalid_permission = grant("auto")
    invalid_permission["permission"] = "implicit_allow"
    invalid_decision = resolve(resolver, lambda: invalid_permission)
    assert invalid_decision.decision == "denied"
    assert invalid_decision.reason_codes == ("permission_malformed",)

    error_secret = "db-password=" + "runtime-only-canary"

    def failed_lookup():
        raise RuntimeError(error_secret)

    failed = resolve(resolver, failed_lookup)
    assert failed.decision == "denied"
    assert failed.reason_codes == ("lookup_error",)
    assert failed.telemetry["lookup_error_type"] == "RuntimeError"
    assert failed.telemetry["lookup_error_message_logged"] is False
    assert error_secret not in str(failed.to_dict())

    timed_out = resolve(
        resolver,
        lambda: (time.sleep(0.15), grant("auto"))[1],
    )
    assert timed_out.decision == "denied"
    assert timed_out.reason_codes == ("lookup_timeout",)

    unavailable = resolve(resolver, None)
    assert unavailable.decision == "denied"
    assert unavailable.reason_codes == ("lookup_unavailable",)

    missing_principal = resolve(resolver, lambda: grant("auto"), principal_id=None)
    assert missing_principal.decision == "denied"
    assert "missing_principal_or_target" in missing_principal.reason_codes
    assert missing_principal.telemetry["lookup_attempted"] is False

    non_object = resolve(resolver, lambda: "auto")
    assert non_object.decision == "denied"
    assert non_object.reason_codes == ("permission_malformed",)

    for decision in (
        allowed,
        approval,
        disabled,
        missing,
        malformed,
        mismatch,
        future_decision,
        invalid_decision,
        failed,
        timed_out,
        unavailable,
        missing_principal,
        non_object,
    ):
        assert decision.telemetry["raw_lookup_response_logged"] is False
        assert decision.telemetry["secret_values_logged"] is False

    for _ in range(_LOOKUP_EXECUTOR_MAX_WORKERS * 4):
        repeated = resolve(resolver, lambda: grant("auto"))
        assert repeated.decision == "allowed"
    assert lookup_thread_count() <= _LOOKUP_EXECUTOR_MAX_WORKERS
    resolver.close()
    assert wait_for_lookup_threads(0) == 0

    print("LOBEHUB_PERMISSION_FAIL_CLOSED_TEST_PASS")


if __name__ == "__main__":
    main()
