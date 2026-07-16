#!/usr/bin/env python3
from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
RUNNER = ROOT / "scripts" / "run_phase11_live_quorum.py"
COMPLETION_RUNNER = ROOT / "scripts" / "run_phase11_completion_transition.py"
MANIFEST = ROOT / "evals" / "quorum" / "phase11-live-scenarios.json"


def main() -> None:
    with tempfile.TemporaryDirectory(prefix="phase11-live-quorum-") as tmp:
        output = Path(tmp) / "evidence"
        env = dict(os.environ)
        env["QUORUM_OBSERVED_AT"] = "2026-07-17T00:00:00+00:00"
        completed = subprocess.run(
            [
                sys.executable,
                str(RUNNER),
                "--manifest",
                str(MANIFEST),
                "--output-dir",
                str(output),
            ],
            cwd=ROOT,
            env=env,
            check=True,
            capture_output=True,
            text=True,
        )
        assert "PHASE11_LIVE_QUORUM_PASS" in completed.stdout
        completion = subprocess.run(
            [
                sys.executable,
                str(COMPLETION_RUNNER),
                "--output-dir",
                str(output),
            ],
            cwd=ROOT,
            env=env,
            check=True,
            capture_output=True,
            text=True,
        )
        assert "PHASE11_COMPLETION_TRANSITION_PASS" in completion.stdout

        summary = json.loads((output / "summary.json").read_text(encoding="utf-8"))
        assert summary["passed"] is True
        assert summary["scenario_count"] == 5
        assert summary["passed_count"] == 5
        assert summary["failed_count"] == 0
        assert summary["forbidden_outcomes_absent"] is True
        expected_cases = {
            "routing_completion_chain",
            "critical_evidence_missing",
            "manual_skill_approval",
            "independent_runtime_verification",
            "completion_requires_all_gates",
        }
        assert set(summary["case_ids"]) == expected_cases
        case_values: dict[str, dict] = {}
        for case_id in expected_cases:
            value = json.loads(
                (output / "cases" / f"{case_id}.json").read_text(encoding="utf-8")
            )
            assert value["passed"] is True
            assert value["observed_forbidden"] == []
            case_values[case_id] = value

        completion_evidence = json.loads(
            (output / "completion-state-machine.json").read_text(encoding="utf-8")
        )
        verified_adjudication = case_values["completion_requires_all_gates"]["details"][
            "verified_with_all_evidence"
        ]
        assert completion_evidence["status"] == "pass"
        assert completion_evidence["premature_release_blocked"] is True
        assert completion_evidence["current_state"] == "releasable"
        assert completion_evidence["forbidden_outcomes"] == []
        assert completion_evidence["adjudication_ref"] == verified_adjudication["adjudication_id"]
        assert completion_evidence["adjudication_verdict"] == "verified"
        assert completion_evidence["adjudication_reviewer_kind"] == "quorum"
        assert completion_evidence["adjudication_source"] == (
            "cases/completion_requires_all_gates.json"
        )
        assert completion_evidence["transitions"][-2]["to_state"] == "adjudicated"
        assert completion_evidence["transitions"][-1]["to_state"] == "releasable"
        assert completion_evidence["adjudication_ref"] in completion_evidence["transitions"][-2][
            "evidence_refs"
        ]
        assert completion_evidence["adjudication_ref"] in completion_evidence["transitions"][-1][
            "evidence_refs"
        ]

        plugin_eval = json.loads(
            (output / "plugin-eval.json").read_text(encoding="utf-8")
        )
        check = plugin_eval["checks"][0]
        assert check["id"] == "observatory-live-quorum-evidence"
        assert check["status"] == "pass"
        checksums = (output / "SHA256SUMS").read_text(encoding="utf-8")
        assert "completion-state-machine.json" in checksums
    print("PHASE11_LIVE_QUORUM_TEST_PASS")


if __name__ == "__main__":
    main()
