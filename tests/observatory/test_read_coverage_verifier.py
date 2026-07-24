#!/usr/bin/env python3
from __future__ import annotations

import copy
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from runtime.observatory.common import ContractError
from runtime.observatory.read_coverage import ReadCoverageVerifier
SCRIPT = ROOT / "scripts" / "verify_read_coverage.py"
FIXTURES = ROOT / "tests" / "observatory" / "fixtures"


def run(path: Path) -> tuple[int, dict]:
    environment = os.environ.copy()
    inherited = environment.get("PYTHONPATH")
    environment["PYTHONPATH"] = (
        str(ROOT) if not inherited else str(ROOT) + os.pathsep + inherited
    )
    process = subprocess.run(
        [sys.executable, str(SCRIPT), str(path)],
        capture_output=True,
        encoding="utf-8",
        errors="strict",
        check=False,
        cwd=ROOT,
        env=environment,
    )
    return process.returncode, json.loads(process.stdout)


def load_valid_ledger() -> dict:
    return json.loads(
        (FIXTURES / "valid-full-read.json").read_text(encoding="utf-8")
    )


@pytest.fixture
def valid_ledger() -> dict:
    return load_valid_ledger()


REGRESSIONS = {
    "invalid-falsey-nonlist-fields.json": {
        "unread_files_not_array",
        "failures_not_array",
    },
    "invalid-nonstring-path-entry.json": {
        "discovered_files_item_not_string",
        "read_files_item_not_string",
    },
    "invalid-unhashable-path-entry.json": {
        "discovered_files_item_not_string",
        "read_files_item_not_string",
    },
}


def error_codes(result: dict) -> set[str]:
    return {error["code"] for error in result["errors"]}


def test_schema_contract_is_enforced(valid_ledger: dict) -> None:
    invalid = copy.deepcopy(valid_ledger)
    invalid.pop("mission_id")
    with tempfile.TemporaryDirectory() as temp_dir:
        path = Path(temp_dir) / "missing-mission-id.json"
        path.write_text(json.dumps(invalid), encoding="utf-8")
        return_code, result = run(path)
    assert return_code != 0, result
    assert result["claim_state"] == "blocked", result
    assert result["schema_contract"]["valid"] is False, result
    assert "schema_contract_invalid" in error_codes(result), result


def test_schema_infrastructure_failure_is_fail_closed(valid_ledger: dict) -> None:
    class FailingRegistry:
        def validate(self, schema_name: str, value: object) -> None:
            raise ContractError(f"forced registry failure for {schema_name}")

    result = ReadCoverageVerifier(schema_registry=FailingRegistry()).validate(valid_ledger)
    assert not result["valid"], result
    assert result["claim_state"] == "blocked", result
    assert result["schema_contract"]["valid"] is False, result
    assert "schema_contract_invalid" in error_codes(result), result


def test_schema_invalid_nested_shapes_are_structurally_blocked(
    valid_ledger: dict,
) -> None:
    invalid = copy.deepcopy(valid_ledger)
    invalid["coverage_evidence"][0]["coverage"] = []
    result = ReadCoverageVerifier().validate(invalid)
    assert not result["valid"], result
    assert result["claim_state"] == "blocked", result
    assert result["schema_contract"]["valid"] is False, result
    assert "schema_contract_invalid" in error_codes(result), result
    assert "coverage_not_object" in error_codes(result), result


def main() -> None:
    valid_ledger = load_valid_ledger()
    return_code, result = run(FIXTURES / "valid-full-read.json")
    assert return_code == 0 and result["valid"], result
    assert result["claim_state"] == "verified", result
    assert result["schema_contract"] == {
        "schema": "read-coverage-ledger.schema.json",
        "valid": True,
    }, result

    for name, expected in REGRESSIONS.items():
        return_code, result = run(FIXTURES / name)
        assert return_code != 0 and not result["valid"], (name, result)
        assert result["claim_state"] == "blocked", (name, result)
        assert expected <= error_codes(result), (name, result)

    for path in sorted(FIXTURES.glob("invalid-*.json")):
        return_code, result = run(path)
        assert return_code != 0 and not result["valid"], (path, result)
        assert result["claim_state"] == "blocked", (path, result)

    test_schema_contract_is_enforced(valid_ledger)
    test_schema_infrastructure_failure_is_fail_closed(valid_ledger)
    test_schema_invalid_nested_shapes_are_structurally_blocked(valid_ledger)
    print("READ_COVERAGE_VERIFIER_PASS")


if __name__ == "__main__":
    main()
