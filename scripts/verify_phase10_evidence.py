#!/usr/bin/env python3
from __future__ import annotations

import hashlib
import json
import re
import tarfile
import tempfile
from pathlib import Path, PurePosixPath

ROOT = Path(__file__).resolve().parents[1]
EVIDENCE = ROOT / "evidence" / "phase10"
ARCHIVE = EVIDENCE / "final-harness-synthesis.tar.gz"
CHECKSUM = EVIDENCE / "final-harness-synthesis.tar.gz.sha256"
IMPORT = EVIDENCE / "VM_EVIDENCE_IMPORT.json"
EXPECTED_FILES = 61
REQUIRED = {
    "final-harness-synthesis/FINAL_EXECUTIVE_SYNTHESIS.md",
    "final-harness-synthesis/FROZEN_PLAN_COMPLIANCE_AUDIT.json",
    "final-harness-synthesis/FROZEN_PLAN_COMPLIANCE_AUDIT.md",
    "final-harness-synthesis/PHASE_STATUS.json",
    "final-harness-synthesis/SHA256SUMS",
    "final-harness-synthesis/manifest.json",
    "final-harness-synthesis/plugin-eval-summary.json",
    "final-harness-synthesis/validation-report.json",
}


def fail(message: str) -> None:
    raise SystemExit(f"PHASE10_EVIDENCE_IMPORT_FAIL: {message}")


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


if not ARCHIVE.is_file() or not CHECKSUM.is_file() or not IMPORT.is_file():
    fail("required import files are missing")

checksum_text = CHECKSUM.read_text(encoding="utf-8").strip()
match = re.fullmatch(
    r"([0-9a-f]{64})\s+\*?final-harness-synthesis\.tar\.gz",
    checksum_text,
)
if not match:
    fail("external checksum format is invalid")
actual = sha256(ARCHIVE)
if actual != match.group(1):
    fail("archive hash does not match external checksum")

import_manifest = json.loads(IMPORT.read_text(encoding="utf-8"))
if import_manifest.get("archive_sha256") != actual:
    fail("import manifest archive hash mismatch")
if import_manifest.get("archive_expected_regular_files") != EXPECTED_FILES:
    fail("import manifest expected-file count mismatch")
if import_manifest.get("overall_status") != "COMPLETE_WITH_OPEN_FINDINGS":
    fail("unexpected overall status")

issue_map = import_manifest.get("phase11_issue_mapping")
if not isinstance(issue_map, list):
    fail("Phase 11 issue mapping is not an array")
if [row.get("issue") for row in issue_map] != list(range(13, 21)):
    fail("Phase 11 issue mapping must cover issues 13 through 20 exactly")

with tarfile.open(ARCHIVE, "r:gz") as tar:
    members = tar.getmembers()
    regular = [member for member in members if member.isfile()]
    if len(regular) != EXPECTED_FILES:
        fail(f"expected {EXPECTED_FILES} regular files, found {len(regular)}")
    names = {member.name for member in regular}
    missing = sorted(REQUIRED - names)
    if missing:
        fail(f"missing required archive members: {missing}")
    for member in members:
        path = PurePosixPath(member.name)
        if path.is_absolute() or ".." in path.parts:
            fail(f"unsafe archive path: {member.name}")
        if member.issym() or member.islnk() or member.isdev():
            fail(f"unsupported archive member type: {member.name}")

    with tempfile.TemporaryDirectory() as temp_dir:
        tar.extractall(temp_dir, filter="data")
        package = Path(temp_dir) / "final-harness-synthesis"
        for path in sorted(package.glob("*.json")):
            json.loads(path.read_text(encoding="utf-8"))

        compliance = json.loads(
            (package / "FROZEN_PLAN_COMPLIANCE_AUDIT.json").read_text(
                encoding="utf-8"
            )
        )
        if compliance.get("overall_status") != "COMPLETE_WITH_OPEN_FINDINGS":
            fail("frozen-plan compliance status mismatch")
        facts = compliance.get("phases", {}).get("phase_1", {}).get("facts", {})
        if facts.get("nodes") != 63485 or facts.get("edges") != 154369:
            fail("graph totals do not match the frozen audit")
        validation = json.loads(
            (package / "validation-report.json").read_text(encoding="utf-8")
        )
        if not validation.get("all_json_valid"):
            fail("package JSON validation is not clean")
        if validation.get("secret_scan", {}).get("confirmed_secret_values") != 0:
            fail("package records confirmed secret values")

        source_manifest = json.loads(
            (package / "manifest.json").read_text(encoding="utf-8")
        )
        if source_manifest.get("validation_verdict") != "PASS":
            fail("source manifest validation verdict mismatch")
        if not source_manifest.get("no_install_no_promotion_no_deploy"):
            fail("source manifest authority boundary mismatch")

print(
    json.dumps(
        {
            "status": "PASS",
            "archive_sha256": actual,
            "regular_files": EXPECTED_FILES,
            "phase11_issues": list(range(13, 21)),
            "graph_nodes": 63485,
            "graph_edges": 154369,
        },
        indent=2,
    )
)
