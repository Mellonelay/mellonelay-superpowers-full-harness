#!/usr/bin/env python3
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts.verify_phase11_release_gate import verify


def synthetic_runs(expected_sha: str) -> list[dict[str, object]]:
    policy = json.loads(
        (ROOT / "catalog/phase11-release-gate.json").read_text(encoding="utf-8")
    )
    return [
        {
            "id": index + 1,
            "name": name,
            "status": "completed",
            "conclusion": "success",
            "head_sha": expected_sha,
            "event": "pull_request",
            "html_url": f"https://example.invalid/runs/{index + 1}",
        }
        for index, name in enumerate(policy["required_workflows"])
    ]


def main() -> int:
    expected_sha = "a" * 40
    happy = verify(ROOT, synthetic_runs(expected_sha), expected_sha)
    assert happy["passed"] is True, happy
    assert happy["core_skill_count"] == 51
    assert happy["successful_workflow_count"] == 9

    failed_runs = synthetic_runs(expected_sha)
    failed_runs[0]["conclusion"] = "failure"
    failed = verify(ROOT, failed_runs, expected_sha)
    assert failed["passed"] is False
    assert any("did not succeed" in error for error in failed["errors"])

    stale_runs = synthetic_runs(expected_sha)
    stale_runs[1]["head_sha"] = "b" * 40
    stale = verify(ROOT, stale_runs, expected_sha)
    assert stale["passed"] is False
    assert any("not bound" in error for error in stale["errors"])

    missing_runs = synthetic_runs(expected_sha)[:-1]
    missing = verify(ROOT, missing_runs, expected_sha)
    assert missing["passed"] is False
    assert any("matching runs" in error for error in missing["errors"])

    print("phase11 release gate tests: 4/4 passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
