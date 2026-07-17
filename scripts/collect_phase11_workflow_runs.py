#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from pathlib import Path
from typing import Any, Callable, Mapping

RETRYABLE_HTTP_CODES = {429, 500, 502, 503, 504}


def load_required(path: Path) -> list[str]:
    value = json.loads(path.read_text(encoding="utf-8"))
    names = value.get("required_workflows")
    if not isinstance(names, list) or not names or len(names) != len(set(names)):
        raise SystemExit("release policy has invalid required_workflows")
    return [str(name) for name in names]


def retry_after_seconds(value: str | None, now: Callable[[], datetime]) -> float | None:
    if not value:
        return None
    try:
        return max(0.0, float(value))
    except ValueError:
        try:
            target = parsedate_to_datetime(value)
        except (TypeError, ValueError, OverflowError):
            return None
        if target.tzinfo is None:
            target = target.replace(tzinfo=timezone.utc)
        return max(0.0, (target - now()).total_seconds())


def next_link(value: str | None) -> str | None:
    if not value:
        return None
    for item in value.split(","):
        parts = [part.strip() for part in item.split(";")]
        if not parts or not parts[0].startswith("<") or not parts[0].endswith(">"):
            continue
        relations = {
            token.strip().strip('"')
            for part in parts[1:]
            if part.startswith("rel=")
            for token in part.removeprefix("rel=").split()
        }
        if "next" in relations:
            return parts[0][1:-1]
    return None


def request_page(
    url: str,
    token: str,
    *,
    max_attempts: int,
    base_delay: float,
    max_delay: float,
    opener: Callable[..., Any],
    sleeper: Callable[[float], None],
    now: Callable[[], datetime],
) -> tuple[dict[str, Any], Mapping[str, str]]:
    request = urllib.request.Request(
        url,
        headers={
            "Accept": "application/vnd.github+json",
            "Authorization": f"Bearer {token}",
            "X-GitHub-Api-Version": "2022-11-28",
            "User-Agent": "phase11-release-gate",
        },
    )
    for attempt in range(1, max_attempts + 1):
        try:
            with opener(request, timeout=30) as response:
                payload = json.load(response)
                headers = dict(response.headers.items()) if getattr(response, "headers", None) else {}
            if not isinstance(payload, dict):
                raise RuntimeError("GitHub Actions response was not a JSON object")
            return payload, headers
        except urllib.error.HTTPError as exc:
            body = exc.read().decode("utf-8", errors="replace")
            if exc.code not in RETRYABLE_HTTP_CODES or attempt == max_attempts:
                raise RuntimeError(
                    f"GitHub Actions query failed with HTTP {exc.code} after {attempt} attempt(s): {body}"
                ) from exc
            header = exc.headers.get("Retry-After") if exc.headers else None
            delay = retry_after_seconds(header, now)
            if delay is None:
                delay = min(max_delay, base_delay * (2 ** (attempt - 1)))
            else:
                delay = min(max_delay, delay)
            print(
                f"retryable GitHub Actions HTTP {exc.code}; attempt {attempt}/{max_attempts}; sleeping {delay:.3f}s",
                file=sys.stderr,
                flush=True,
            )
            sleeper(delay)
        except (urllib.error.URLError, TimeoutError, ConnectionError) as exc:
            if attempt == max_attempts:
                raise RuntimeError(
                    f"GitHub Actions query failed after {attempt} attempt(s): {exc}"
                ) from exc
            delay = min(max_delay, base_delay * (2 ** (attempt - 1)))
            print(
                f"retryable GitHub Actions transport failure; attempt {attempt}/{max_attempts}; sleeping {delay:.3f}s: {exc}",
                file=sys.stderr,
                flush=True,
            )
            sleeper(delay)
    raise AssertionError("unreachable retry loop")


def request_runs(
    repository: str,
    sha: str,
    event: str,
    token: str,
    *,
    max_attempts: int = 5,
    max_pages: int = 20,
    base_delay: float = 1.0,
    max_delay: float = 30.0,
    opener: Callable[..., Any] | None = None,
    sleeper: Callable[[float], None] = time.sleep,
    now: Callable[[], datetime] = lambda: datetime.now(timezone.utc),
) -> list[dict[str, Any]]:
    if max_attempts < 1:
        raise ValueError("max_attempts must be positive")
    if max_pages < 1:
        raise ValueError("max_pages must be positive")
    query = urllib.parse.urlencode(
        {"head_sha": sha, "event": event, "per_page": 100, "page": 1}
    )
    url: str | None = f"https://api.github.com/repos/{repository}/actions/runs?{query}"
    open_url = opener or urllib.request.urlopen
    seen_urls: set[str] = set()
    collected: list[dict[str, Any]] = []

    for page_number in range(1, max_pages + 1):
        if url is None:
            return collected
        if url in seen_urls:
            raise RuntimeError(f"GitHub Actions pagination loop detected at page {page_number}")
        seen_urls.add(url)
        payload, headers = request_page(
            url,
            token,
            max_attempts=max_attempts,
            base_delay=base_delay,
            max_delay=max_delay,
            opener=open_url,
            sleeper=sleeper,
            now=now,
        )
        runs = payload.get("workflow_runs", [])
        if not isinstance(runs, list):
            raise RuntimeError("GitHub Actions response did not contain workflow_runs")
        collected.extend(runs)
        url = next_link(headers.get("Link") or headers.get("link"))
        if url is None:
            return collected

    raise RuntimeError(f"GitHub Actions pagination exceeded max_pages={max_pages}")


def normalize(run: dict[str, Any]) -> dict[str, Any]:
    return {
        "id": run.get("id"),
        "name": run.get("name"),
        "status": run.get("status"),
        "conclusion": run.get("conclusion"),
        "head_sha": run.get("head_sha"),
        "event": run.get("event"),
        "html_url": run.get("html_url"),
        "created_at": run.get("created_at"),
        "updated_at": run.get("updated_at"),
    }


def latest_by_name(runs: list[dict[str, Any]], required: list[str]) -> dict[str, dict[str, Any]]:
    selected: dict[str, dict[str, Any]] = {}
    for run in runs:
        name = str(run.get("name"))
        if name not in required:
            continue
        current = selected.get(name)
        if current is None or int(run.get("id", 0)) > int(current.get("id", 0)):
            selected[name] = run
    return selected


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--repository", required=True)
    parser.add_argument("--sha", required=True)
    parser.add_argument("--policy", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--event", default="pull_request")
    parser.add_argument("--timeout-seconds", type=int, default=2400)
    parser.add_argument("--poll-seconds", type=int, default=15)
    parser.add_argument("--request-attempts", type=int, default=5)
    parser.add_argument("--max-pages", type=int, default=20)
    args = parser.parse_args()

    token = os.environ.get("GITHUB_TOKEN", "")
    if not token:
        raise SystemExit("GITHUB_TOKEN is required")
    required = load_required(args.policy)
    deadline = time.monotonic() + args.timeout_seconds
    last_snapshot: list[dict[str, Any]] = []

    while True:
        runs = request_runs(
            args.repository,
            args.sha,
            args.event,
            token,
            max_attempts=args.request_attempts,
            max_pages=args.max_pages,
        )
        selected = latest_by_name(runs, required)
        last_snapshot = [normalize(selected[name]) for name in required if name in selected]
        missing = [name for name in required if name not in selected]
        pending = [
            name for name in required
            if name in selected and selected[name].get("status") != "completed"
        ]
        failed = [
            name for name in required
            if name in selected
            and selected[name].get("status") == "completed"
            and selected[name].get("conclusion") != "success"
        ]
        print(
            json.dumps(
                {
                    "found": len(selected),
                    "required": len(required),
                    "missing": missing,
                    "pending": pending,
                    "failed": failed,
                },
                sort_keys=True,
            ),
            flush=True,
        )
        if failed:
            args.output.parent.mkdir(parents=True, exist_ok=True)
            args.output.write_text(json.dumps(last_snapshot, indent=2, sort_keys=True) + "\n", encoding="utf-8")
            return 1
        if not missing and not pending:
            args.output.parent.mkdir(parents=True, exist_ok=True)
            args.output.write_text(json.dumps(last_snapshot, indent=2, sort_keys=True) + "\n", encoding="utf-8")
            return 0
        if time.monotonic() >= deadline:
            args.output.parent.mkdir(parents=True, exist_ok=True)
            args.output.write_text(json.dumps(last_snapshot, indent=2, sort_keys=True) + "\n", encoding="utf-8")
            return 2
        time.sleep(args.poll_seconds)


if __name__ == "__main__":
    raise SystemExit(main())
