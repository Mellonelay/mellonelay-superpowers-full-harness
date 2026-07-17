#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT / "scripts") not in sys.path:
    sys.path.insert(0, str(ROOT / "scripts"))

from select_external_specialist import approval_binding, route
from skill_router import compile_route


def pick(records: list[dict], status: str) -> dict:
    return next(record for record in records if record["status"] == status)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--registry", type=Path, required=True)
    parser.add_argument("--policy", type=Path, required=True)
    parser.add_argument("--vibe-root", type=Path, required=True)
    args = parser.parse_args()
    registry = json.loads(args.registry.read_text(encoding="utf-8"))
    policy = json.loads(args.policy.read_text(encoding="utf-8"))
    records = registry["records"]
    eligible = pick(records, "eligible")
    manual = pick(records, "manual_review")
    quarantined = pick(records, "quarantined")
    alias = pick(records, "local_authority_alias")
    core_route = compile_route(
        candidates=[],
        mode="full",
        profile="engineering",
        stage="implementation",
    )
    core_digest = core_route["route_sha256"]

    def invoke(record, approval=None, body_output=None, vibe_root=None):
        return route(
            registry=registry,
            policy=policy,
            core_route_sha256=core_digest,
            query=record["name"],
            select_id=record["id"],
            approval=approval,
            vibe_root=args.vibe_root if vibe_root is None else vibe_root,
            body_output=body_output,
            max_results=5,
        )

    def approved(record, approval_id):
        return {
            "schema_version": 1,
            "approval_id": approval_id,
            "state": "approved",
            "binding": approval_binding(
                registry=registry,
                policy=policy,
                core_route_sha256=core_digest,
                query=record["name"],
                record=record,
            ),
        }

    discovery = route(
        registry=registry,
        policy=policy,
        core_route_sha256=core_digest,
        query=eligible["name"],
        select_id=None,
        approval=None,
        vibe_root=None,
        body_output=None,
        max_results=10,
    )
    assert discovery["decision"] == "discovery"
    assert discovery["body_loaded"] is False
    assert discovery["source_verified"] is False
    assert discovery["candidates"]

    missing_approval = invoke(eligible)
    assert missing_approval["decision"] == "denied"
    assert missing_approval["reason_codes"] == [
        "external_explicit_approval_required"
    ]
    assert missing_approval["approval_binding"]["selected_id"] == eligible["id"]
    assert missing_approval["body_loaded"] is False

    with tempfile.TemporaryDirectory() as temporary:
        body = Path(temporary) / "selected-SKILL.md"
        selected = invoke(
            eligible,
            approval=approved(eligible, "approval-test-001"),
            body_output=body,
        )
        assert selected["decision"] == "selected", selected
        assert selected["source_verified"] is True
        assert selected["body_loaded"] is True
        assert body.is_file()
        assert selected["body_sha256"] == eligible["source"]["sha256"]

    revoked = approved(eligible, "approval-test-revoked")
    revoked["state"] = "revoked"
    revoked_result = invoke(eligible, approval=revoked)
    assert revoked_result["decision"] == "denied"
    assert revoked_result["reason_codes"] == ["external_approval_not_active"]

    stale = approved(eligible, "approval-test-stale")
    stale["binding"]["registry_sha256"] = "0" * 64
    stale_result = invoke(eligible, approval=stale)
    assert stale_result["decision"] == "denied"
    assert stale_result["reason_codes"] == [
        "external_approval_binding_mismatch"
    ]

    manual_result = invoke(manual, approval=approved(manual, "approval-test-002"))
    assert manual_result["decision"] == "denied"
    assert manual_result["reason_codes"] == [
        "external_record_requires_manual_review"
    ]

    quarantine_result = invoke(
        quarantined,
        approval=approved(quarantined, "approval-test-003"),
    )
    assert quarantine_result["decision"] == "denied"
    assert quarantine_result["reason_codes"] == [
        "external_record_quarantined"
    ]

    alias_result = invoke(alias, approval=approved(alias, "approval-test-004"))
    assert alias_result["decision"] == "local_alias"
    assert alias_result["alias_target"] == alias["skill_id"]
    assert alias_result["body_loaded"] is False

    invalid_root = invoke(
        eligible,
        approval=approved(eligible, "approval-test-005"),
        vibe_root=ROOT,
    )
    assert invalid_root["decision"] == "denied"
    assert invalid_root["source_verified"] is False
    assert invalid_root["body_loaded"] is False

    print("external skill registry tests: 9/9 passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
