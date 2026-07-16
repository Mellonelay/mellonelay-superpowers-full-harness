#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import os
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any


def load_required(path: Path) -> list[str]:
    value = json.loads(path.read_text(encoding="utf-8"))
    names = value.get("required_workflows")
    if not isinstance(names, list) or not names or len(names) != len(set(names)):
        raise SystemExit("release policy has invalid required_workflows")
    return [str(name) for name in names]


def request_runs(repository: str, sha: str, event: str, token: str) -> list[dict[str, Any]]:
    query = urllib.parse.urlencode(
        {"head_sha": sha, "event": event, "per_page": 100}
    )
    url = f"https://api.github.com/repos/{repository}/actions/runs?{query}"
    request = urllib.request.Request(
        url,
        headers={
            "Accept": "application/vnd.github+json",
            "Authorization": f"Bearer {token}",
            "X-GitHub-Api-Version": "2022-11-28",
            "User-Agent": "phase11-release-gate",
        },
    )
    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            payload = json.load(response)
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"GitHub Actions query failed with HTTP {exc.code}: {body}") from exc
    runs = payload.get("workflow_runs", [])
    if not isinstance(runs, list):
        raise RuntimeError("GitHub Actions response did not contain workflow_runs")
    return runs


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
    args = parser.parse_args()

    token = os.environ.get("GITHUB_TOKEN", "")
    if not token:
        raise SystemExit("GITHUB_TOKEN is required")
    required = load_required(args.policy)
    deadline = time.monotonic() + args.timeout_seconds
    last_snapshot: list[dict[str, Any]] = []

    while True:
        runs = request_runs(args.repository, args.sha, args.event, token)
        selected = latest_by_name(runs, required)
        last_snapshot = [normalize(selected[name]) for name in required if name in selected]
        missing = [name for name in required if name not in selected]
        pending = [
            name
            for name in required
            if name in selected and selected[name].get("status") != "completed"
        ]
        failed = [
            name
            for name in required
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
            args.output.write_text(
                json.dumps(last_snapshot, indent=2, sort_keys=True) + "\n",
                encoding="utf-8",
            )
            return 1
        if not missing and not pending:
            args.output.parent.mkdir(parents=True, exist_ok=True)
            args.output.write_text(
                json.dumps(last_snapshot, indent=2, sort_keys=True) + "\n",
                encoding="utf-8",
            )
            return 0
        if time.monotonic() >= deadline:
            args.output.parent.mkdir(parents=True, exist_ok=True)
            args.output.write_text(
                json.dumps(last_snapshot, indent=2, sort_keys=True) + "\n",
                encoding="utf-8",
            )
            return 2
        time.sleep(args.poll_seconds)


if __name__ == "__main__":
    raise SystemExit(main())
