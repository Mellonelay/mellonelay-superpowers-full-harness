#!/usr/bin/env python3
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import subprocess
from pathlib import Path
from typing import Any

from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parents[1]
SCHEMA = ROOT / "schemas" / "serf-attestation.schema.json"
HEX64 = re.compile(r"^[a-f0-9]{64}$")
LOCK_NAMES = {"go.mod", "go.sum", "go.work", "go.work.sum"}
REQUIRED_BUILD_FLAGS = {
    "-trimpath",
    "-buildvcs=false",
    "-mod=readonly",
    "CGO_ENABLED=0",
    "GOOS=linux",
    "GOARCH=amd64",
}


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def load_json(path: Path) -> dict[str, Any]:
    value = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise ValueError(f"{path} must contain a JSON object")
    return value


def git(source_root: Path, *args: str) -> str:
    return subprocess.check_output(
        ["git", "-C", str(source_root), *args],
        text=True,
        stderr=subprocess.STDOUT,
    ).strip()


def tracked_lock_files(source_root: Path) -> list[str]:
    tracked = git(source_root, "ls-files", "-z").split("\0")
    return sorted(
        path for path in tracked
        if path and Path(path).name in LOCK_NAMES
    )


def parse_lock_manifest(path: Path) -> dict[str, str]:
    entries: dict[str, str] = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line:
            continue
        try:
            expected, relative = line.split("  ", 1)
        except ValueError as exc:
            raise ValueError(f"malformed dependency lock line: {line!r}") from exc
        if not HEX64.fullmatch(expected):
            raise ValueError(f"invalid dependency lock digest: {expected!r}")
        if relative in entries:
            raise ValueError(f"duplicate dependency lock path: {relative}")
        entries[relative] = expected
    if not entries:
        raise ValueError("dependency lock manifest is empty")
    return entries


def verify_source(source_root: Path, approved_commit: str) -> str:
    actual_commit = git(source_root, "rev-parse", "HEAD")
    if actual_commit != approved_commit:
        raise ValueError(f"source checkout mismatch: {actual_commit} != {approved_commit}")
    if git(source_root, "status", "--porcelain"):
        raise ValueError(f"Serf source checkout is dirty: {source_root}")
    return git(source_root, "rev-parse", "HEAD^{tree}")


def verify_dependency_locks(
    source_a: Path,
    source_b: Path,
    lock_manifest: Path,
    manifest_files: list[str],
) -> int:
    entries = parse_lock_manifest(lock_manifest)
    expected_set = tracked_lock_files(source_a)
    if tracked_lock_files(source_b) != expected_set:
        raise ValueError("isolated source checkouts expose different lock-file sets")
    if sorted(entries) != expected_set:
        raise ValueError(
            "dependency lock manifest is not closed over tracked lock files: "
            f"manifest={sorted(entries)} tracked={expected_set}"
        )
    if sorted(manifest_files) != expected_set:
        raise ValueError("attestation dependency_lock_files differs from tracked lock set")
    for relative, expected in entries.items():
        for source_root in (source_a, source_b):
            path = source_root / relative
            if not path.is_file():
                raise ValueError(f"missing dependency lock file: {relative}")
            actual = sha256_file(path)
            if actual != expected:
                raise ValueError(
                    f"dependency lock hash mismatch for {relative}: {actual} != {expected}"
                )
    return len(entries)


def verify(
    *,
    policy_path: Path,
    manifest_path: Path,
    artifact_dir: Path,
    source_a: Path,
    source_b: Path,
) -> dict[str, Any]:
    policy = load_json(policy_path)
    manifest = load_json(manifest_path)
    schema = load_json(SCHEMA)
    errors = sorted(
        Draft202012Validator(schema, format_checker=FormatChecker()).iter_errors(manifest),
        key=lambda item: list(item.absolute_path),
    )
    if errors:
        rendered = "; ".join(
            f"{'/'.join(map(str, error.absolute_path)) or '<root>'}: {error.message}"
            for error in errors
        )
        raise ValueError(f"attestation schema validation failed: {rendered}")

    approved_commit = policy["approved_commit"]
    if manifest["source_commit"] != approved_commit:
        raise ValueError("attestation source commit does not match policy")
    tree_a = verify_source(source_a, approved_commit)
    tree_b = verify_source(source_b, approved_commit)
    if tree_a != tree_b or manifest["source_tree"] != tree_a:
        raise ValueError("isolated source trees or attested source tree differ")

    binary = artifact_dir / "serf"
    second_binary = artifact_dir / "serf.second"
    archive = artifact_dir / "serf-linux-amd64.tar.gz"
    lock_manifest = artifact_dir / "dependency-locks.sha256"
    build_dependencies = artifact_dir / "build-dependencies.txt"
    for path in (binary, second_binary, archive, lock_manifest, build_dependencies):
        if not path.is_file():
            raise ValueError(f"required attestation artifact is missing: {path.name}")

    expected_hashes = {
        "binary_sha256": sha256_file(binary),
        "second_build_sha256": sha256_file(second_binary),
        "archive_sha256": sha256_file(archive),
        "dependency_locks_sha256": sha256_file(lock_manifest),
        "build_dependencies_sha256": sha256_file(build_dependencies),
    }
    for field, actual in expected_hashes.items():
        if manifest[field] != actual:
            raise ValueError(f"{field} mismatch: {manifest[field]} != {actual}")
    if expected_hashes["binary_sha256"] != expected_hashes["second_build_sha256"]:
        raise ValueError("isolated Serf builds are not byte-identical")
    if manifest["reproducible"] is not True:
        raise ValueError("attestation does not claim reproducibility")

    lock_count = verify_dependency_locks(
        source_a,
        source_b,
        lock_manifest,
        manifest["dependency_lock_files"],
    )
    if set(manifest["build_flags"]) != REQUIRED_BUILD_FLAGS:
        raise ValueError("attested build flags do not match the required deterministic set")

    reported = subprocess.check_output(
        [str(binary), "--version"], text=True, stderr=subprocess.STDOUT
    ).strip()
    expected_version = f"serf {approved_commit} ({manifest['source_commit_time']})"
    if reported != manifest["reported_version"] or reported != expected_version:
        raise ValueError(f"binary version does not contain the approved build identity: {reported}")

    provenance = manifest["workflow_provenance"]
    github_sha = os.environ.get("GITHUB_SHA")
    if github_sha and provenance["harness_commit"] != github_sha:
        raise ValueError("attestation is not bound to the current workflow commit")
    if provenance["workflow"] != "Phase 11 Serf Attestation":
        raise ValueError("unexpected attestation workflow identity")

    authority = manifest["authority"]
    if not authority["execution_fabric_remains_authoritative"]:
        raise ValueError("Execution Fabric authority was not preserved")
    if authority["installed"] or authority["deployed"] or authority["provider_calls"]:
        raise ValueError("attestation crossed a prohibited runtime boundary")

    result = {
        "check_id": "serf-runtime-attestation",
        "status": "pass",
        "source_commit": approved_commit,
        "source_tree": tree_a,
        "reported_version": reported,
        "binary_sha256": expected_hashes["binary_sha256"],
        "archive_sha256": expected_hashes["archive_sha256"],
        "dependency_lock_files": lock_count,
        "reproducible": True,
        "isolated_checkouts": 2,
        "installed": False,
        "deployed": False,
    }
    print(json.dumps(result, indent=2, sort_keys=True))
    print("SERF_ATTESTATION_PASS")
    return result


def main() -> int:
    parser = argparse.ArgumentParser(description="Verify a pinned Serf runtime attestation")
    parser.add_argument("--policy", type=Path, required=True)
    parser.add_argument("--manifest", type=Path, required=True)
    parser.add_argument("--artifact-dir", type=Path, required=True)
    parser.add_argument("--source-a", type=Path, required=True)
    parser.add_argument("--source-b", type=Path, required=True)
    args = parser.parse_args()
    verify(
        policy_path=args.policy,
        manifest_path=args.manifest,
        artifact_dir=args.artifact_dir,
        source_a=args.source_a,
        source_b=args.source_b,
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
