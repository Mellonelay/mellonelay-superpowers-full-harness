#!/usr/bin/env python3
from __future__ import annotations

import io
import json
import sys
import urllib.error
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts.collect_phase11_workflow_runs import request_runs
from scripts.verify_phase11_release_gate import verify


def synthetic_runs(expected_sha: str) -> list[dict[str, object]]:
    policy = json.loads((ROOT / "catalog/phase11-release-gate.json").read_text(encoding="utf-8"))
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


def response(runs: list[dict[str, object]] | None = None) -> io.BytesIO:
    return io.BytesIO(json.dumps({"workflow_runs": runs or []}).encode("utf-8"))


def http_error(code: int, retry_after: str | None = None) -> urllib.error.HTTPError:
    headers = {} if retry_after is None else {"Retry-After": retry_after}
    return urllib.error.HTTPError(
        "https://api.github.test/actions/runs",
        code,
        "temporary failure",
        headers,
        io.BytesIO(b'{"message":"temporary"}'),
    )


def sequenced_opener(sequence: list[object]):
    calls: list[int] = []

    def opener(_request, timeout=30):
        calls.append(timeout)
        value = sequence.pop(0)
        if isinstance(value, BaseException):
            raise value
        return value

    return opener, calls


def test_retry_after_503_recovers() -> None:
    opener, calls = sequenced_opener([http_error(503, "2"), response([{"id": 1}])])
    sleeps: list[float] = []
    runs = request_runs(
        "owner/repo", "a" * 40, "pull_request", "token",
        max_attempts=3, base_delay=0.1, max_delay=5.0,
        opener=opener, sleeper=sleeps.append,
    )
    assert runs == [{"id": 1}]
    assert len(calls) == 2
    assert sleeps == [2.0]


def test_repeated_503_fails_bounded() -> None:
    opener, calls = sequenced_opener([http_error(503), http_error(503), http_error(503)])
    sleeps: list[float] = []
    try:
        request_runs(
            "owner/repo", "a" * 40, "pull_request", "token",
            max_attempts=3, base_delay=0.25, max_delay=5.0,
            opener=opener, sleeper=sleeps.append,
        )
    except RuntimeError as exc:
        assert "after 3 attempt(s)" in str(exc)
    else:
        raise AssertionError("repeated 503 did not fail")
    assert len(calls) == 3
    assert sleeps == [0.25, 0.5]


def test_transport_failure_recovers() -> None:
    opener, calls = sequenced_opener([
        urllib.error.URLError("temporary timeout"),
        response([{"id": 2}]),
    ])
    sleeps: list[float] = []
    runs = request_runs(
        "owner/repo", "a" * 40, "pull_request", "token",
        max_attempts=3, base_delay=0.5, max_delay=5.0,
        opener=opener, sleeper=sleeps.append,
    )
    assert runs == [{"id": 2}]
    assert len(calls) == 2
    assert sleeps == [0.5]


def main() -> int:
    expected_sha = "a" * 40
    happy = verify(ROOT, synthetic_runs(expected_sha), expected_sha)
    assert happy["passed"] is True, happy
    assert happy["core_skill_count"] == 51
    assert happy["required_workflow_count"] == 10
    assert happy["successful_workflow_count"] == 10
    assert len(happy["required_check_ids"]) == 14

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

    test_retry_after_503_recovers()
    test_repeated_503_fails_bounded()
    test_transport_failure_recovers()

    print("phase11 release gate tests: 7/7 passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
