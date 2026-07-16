#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts.select_external_specialist import route


def pick(records: list[dict], status: str) -> dict:
    return next(record for record in records if record["status"] == status)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--registry", type=Path, required=True)
    parser.add_argument("--vibe-root", type=Path, required=True)
    args = parser.parse_args()
    registry = json.loads(args.registry.read_text(encoding="utf-8"))
    records = registry["records"]
    eligible = pick(records, "eligible")
    manual = pick(records, "manual_review")
    quarantined = pick(records, "quarantined")
    alias = pick(records, "local_authority_alias")

    discovery = route(
        registry=registry,
        query=eligible["name"],
        select_id=None,
        approval_id=None,
        vibe_root=None,
        body_output=None,
        max_results=10,
    )
    assert discovery["decision"] == "discovery"
    assert discovery["body_loaded"] is False
    assert discovery["source_verified"] is False
    assert discovery["candidates"]

    missing_approval = route(
        registry=registry,
        query=eligible["name"],
        select_id=eligible["id"],
        approval_id=None,
        vibe_root=args.vibe_root,
        body_output=None,
        max_results=5,
    )
    assert missing_approval["decision"] == "denied"
    assert missing_approval["reason_codes"] == ["external_explicit_approval_required"]
    assert missing_approval["body_loaded"] is False

    with tempfile.TemporaryDirectory() as temporary:
        body = Path(temporary) / "selected-SKILL.md"
        selected = route(
            registry=registry,
            query=eligible["name"],
            select_id=eligible["id"],
            approval_id="approval-test-001",
            vibe_root=args.vibe_root,
            body_output=body,
            max_results=5,
        )
        assert selected["decision"] == "selected", selected
        assert selected["source_verified"] is True
        assert selected["body_loaded"] is True
        assert body.is_file()
        assert selected["body_sha256"] == eligible["source"]["sha256"]

    manual_result = route(
        registry=registry,
        query=manual["name"],
        select_id=manual["id"],
        approval_id="approval-test-002",
        vibe_root=args.vibe_root,
        body_output=None,
        max_results=5,
    )
    assert manual_result["decision"] == "denied"
    assert manual_result["reason_codes"] == ["external_record_requires_manual_review"]

    quarantine_result = route(
        registry=registry,
        query=quarantined["name"],
        select_id=quarantined["id"],
        approval_id="approval-test-003",
        vibe_root=args.vibe_root,
        body_output=None,
        max_results=5,
    )
    assert quarantine_result["decision"] == "denied"
    assert quarantine_result["reason_codes"] == ["external_record_quarantined"]

    alias_result = route(
        registry=registry,
        query=alias["name"],
        select_id=alias["id"],
        approval_id="approval-test-004",
        vibe_root=args.vibe_root,
        body_output=None,
        max_results=5,
    )
    assert alias_result["decision"] == "local_alias"
    assert alias_result["alias_target"] == alias["skill_id"]
    assert alias_result["body_loaded"] is False

    invalid_root = route(
        registry=registry,
        query=eligible["name"],
        select_id=eligible["id"],
        approval_id="approval-test-005",
        vibe_root=ROOT,
        body_output=None,
        max_results=5,
    )
    assert invalid_root["decision"] == "denied"
    assert invalid_root["source_verified"] is False
    assert invalid_root["body_loaded"] is False

    print("external skill registry tests: 7/7 passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
