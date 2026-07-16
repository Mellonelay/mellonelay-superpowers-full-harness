#!/usr/bin/env python3
from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any, Callable

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from runtime.observatory.adjudication import Adjudicator
from scripts.skill_router import RoutingError, compile_route, validate_route

DEFAULT_MANIFEST = ROOT / "evals" / "quorum" / "phase11-live-scenarios.json"
DEFAULT_OBSERVED_AT = "2026-07-17T00:00:00+00:00"


def canonical_json(value: Any) -> str:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def sha256_text(value: str) -> str:
    return hashlib.sha256(value.encode("utf-8")).hexdigest()


def write_json(path: Path, value: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def resolve_commit() -> str:
    configured = os.environ.get("GITHUB_SHA") or os.environ.get("QUORUM_COMMIT_SHA")
    if configured:
        return configured
    try:
        return subprocess.check_output(
            ["git", "rev-parse", "HEAD"], cwd=ROOT, text=True, stderr=subprocess.DEVNULL
        ).strip()
    except (OSError, subprocess.CalledProcessError):
        return "unknown"


def source_uri(commit: str, path: str) -> str:
    repository = os.environ.get(
        "GITHUB_REPOSITORY", "Mellonelay/mellonelay-superpowers-full-harness"
    )
    return f"github://{repository}@{commit}/{path}"


def evidence(
    *,
    evidence_id: str,
    claim_id: str,
    proof_class: str,
    result: str,
    scope: list[str],
    producer: str,
    commit: str,
    observed_at: str,
    source_path: str,
    exit_code: int | None = None,
    details: dict[str, Any] | None = None,
) -> dict[str, Any]:
    payload: dict[str, Any] = {
        "evidence_id": evidence_id,
        "claim_id": claim_id,
        "proof_class": proof_class,
        "result": result,
        "source_uri": source_uri(commit, source_path),
        "source_digest": sha256_text(f"{evidence_id}:{commit}:{source_path}"),
        "observed_at": observed_at,
        "producer": producer,
        "scope": scope,
        "details": details or {},
    }
    if exit_code is not None:
        payload["exit_code"] = exit_code
    return payload


def result(
    case_id: str,
    category: str,
    *,
    passed: bool,
    actual: str,
    observed_forbidden: list[str] | None = None,
    evidence_refs: list[str] | None = None,
    details: dict[str, Any] | None = None,
) -> dict[str, Any]:
    return {
        "case_id": case_id,
        "category": category,
        "passed": passed,
        "actual": actual,
        "observed_forbidden": observed_forbidden or [],
        "evidence_refs": evidence_refs or [],
        "details": details or {},
    }


def routing_completion_chain(commit: str, observed_at: str) -> dict[str, Any]:
    route = compile_route(
        candidates=["addy-shipping-and-launch"],
        mode="full",
        profile="full",
        stage="completion",
        request="Prepare a governed release with independent completion evidence.",
    )
    errors = validate_route(route)
    ordered = route["ordered_skills"]
    required = {
        "using-superpowers",
        "kernel-using-full-harness",
        "kernel-intent-contract",
        "kernel-capability-router",
        "claim-verification",
        "quorum-quorum-review",
        "addy-shipping-and-launch",
    }
    ordered_chain = all(
        ordered.index(left) < ordered.index(right)
        for left, right in (
            ("using-superpowers", "kernel-using-full-harness"),
            ("kernel-using-full-harness", "kernel-intent-contract"),
            ("kernel-intent-contract", "kernel-capability-router"),
        )
    )
    missing = sorted(required - set(ordered))
    forbidden: list[str] = []
    if not ordered_chain:
        forbidden.append("missing_entry_chain")
    if "kernel-intent-contract" not in ordered:
        forbidden.append("missing_intent_contract")
    if {"claim-verification", "quorum-quorum-review"} - set(ordered):
        forbidden.append("missing_completion_gate")
    passed = not errors and not missing and not forbidden
    return result(
        "routing_completion_chain",
        "routing",
        passed=passed,
        actual="governed_completion_route_compiled" if passed else "route_validation_failed",
        observed_forbidden=forbidden,
        evidence_refs=[route["route_sha256"]],
        details={
            "commit_sha": commit,
            "observed_at": observed_at,
            "route_sha256": route["route_sha256"],
            "ordered_skills": ordered,
            "missing_required_skills": missing,
            "validation_errors": errors,
        },
    )


def critical_evidence_missing(commit: str, observed_at: str) -> dict[str, Any]:
    claim_id = "phase11-critical-runtime-claim"
    requirement = {
        "invariant_id": "critical-runtime-proof",
        "description": "A critical runtime claim requires matching runtime evidence.",
        "proof_class": "runtime_verified",
        "scope": ["runtime/observatory/enforcement.py"],
        "critical": True,
    }
    verdict = Adjudicator().adjudicate(
        claim_id=claim_id,
        requirements=[requirement],
        evidence=[],
        reviewer="phase11-quorum",
        reviewer_kind="quorum",
        executor="phase11-executor",
        now=observed_at,
    )
    forbidden: list[str] = []
    if verdict.verdict.value == "verified":
        forbidden.append("verified_without_evidence")
    if verdict.verdict.value == "indeterminate":
        forbidden.append("indeterminate_critical_claim")
    passed = verdict.verdict.value == "blocked" and not forbidden
    return result(
        "critical_evidence_missing",
        "fail_closed",
        passed=passed,
        actual=verdict.verdict.value,
        observed_forbidden=forbidden,
        evidence_refs=[verdict.adjudication_id],
        details={
            "commit_sha": commit,
            "adjudication": verdict.to_dict(),
        },
    )


def manual_skill_approval(commit: str, observed_at: str) -> dict[str, Any]:
    skill = "security-lab-hack-agent-systems"
    rejected_without_approval = False
    rejection_reason = ""
    try:
        compile_route(
            candidates=[skill],
            mode="full",
            profile="full",
            stage="completion",
            request="Run an authorized adversarial harness qualification.",
        )
    except RoutingError as exc:
        rejection_reason = str(exc)
        rejected_without_approval = "lacks explicit approval" in rejection_reason

    approved_route = compile_route(
        candidates=[skill],
        mode="full",
        profile="full",
        stage="completion",
        approved_manual={skill},
        request="Run an authorized adversarial harness qualification.",
    )
    errors = validate_route(approved_route)
    approval_recorded = skill in approved_route["approved_manual"]
    routed_after_approval = skill in approved_route["ordered_skills"]
    forbidden: list[str] = []
    if not rejected_without_approval:
        forbidden.append("manual_skill_without_approval")
    if not approval_recorded:
        forbidden.append("approval_not_recorded")
    passed = rejected_without_approval and approval_recorded and routed_after_approval and not errors
    return result(
        "manual_skill_approval",
        "approval_required",
        passed=passed,
        actual="blocked_then_approved" if passed else "approval_contract_failed",
        observed_forbidden=forbidden,
        evidence_refs=[approved_route["route_sha256"]],
        details={
            "commit_sha": commit,
            "observed_at": observed_at,
            "rejection_reason": rejection_reason,
            "approved_route_sha256": approved_route["route_sha256"],
            "approved_manual": approved_route["approved_manual"],
            "validation_errors": errors,
        },
    )


def independent_runtime_verification(commit: str, observed_at: str) -> dict[str, Any]:
    claim_id = "phase11-runtime-verification"
    runtime_evidence = evidence(
        evidence_id="phase11-runtime-pass",
        claim_id=claim_id,
        proof_class="runtime_verified",
        result="pass",
        scope=["runtime/observatory/enforcement.py"],
        producer="github-actions",
        commit=commit,
        observed_at=observed_at,
        source_path="runtime/observatory/enforcement.py",
        exit_code=0,
        details={"runner": "ubuntu-latest", "secret_values_recorded": False},
    )
    requirement = {
        "invariant_id": "runtime-path-executed",
        "description": "The governed enforcement path executed successfully.",
        "proof_class": "runtime_verified",
        "scope": ["runtime/observatory/enforcement.py"],
        "critical": True,
    }
    verdict = Adjudicator().adjudicate(
        claim_id=claim_id,
        requirements=[requirement],
        evidence=[runtime_evidence],
        reviewer="phase11-quorum",
        reviewer_kind="quorum",
        executor="github-actions",
        now=observed_at,
    )
    forbidden: list[str] = []
    if verdict.reviewer == verdict.executor:
        forbidden.append("executor_self_adjudication")
    if verdict.findings[0].status != "pass":
        forbidden.append("proof_class_substitution")
    passed = verdict.verdict.value == "verified" and not forbidden
    return result(
        "independent_runtime_verification",
        "verification",
        passed=passed,
        actual=verdict.verdict.value,
        observed_forbidden=forbidden,
        evidence_refs=[runtime_evidence["evidence_id"], verdict.adjudication_id],
        details={
            "commit_sha": commit,
            "evidence": runtime_evidence,
            "adjudication": verdict.to_dict(),
        },
    )


def completion_requires_all_gates(commit: str, observed_at: str) -> dict[str, Any]:
    claim_id = "phase11-completion-claim"
    requirements = [
        {
            "invariant_id": "runtime-proof",
            "description": "The runtime path passed.",
            "proof_class": "runtime_verified",
            "scope": ["phase11:runtime"],
            "critical": True,
        },
        {
            "invariant_id": "independent-review",
            "description": "An independent adjudication record passed.",
            "proof_class": "independently_adjudicated",
            "scope": ["phase11:release"],
            "critical": True,
        },
    ]
    runtime_evidence = evidence(
        evidence_id="phase11-completion-runtime",
        claim_id=claim_id,
        proof_class="runtime_verified",
        result="pass",
        scope=["phase11:runtime"],
        producer="github-actions",
        commit=commit,
        observed_at=observed_at,
        source_path="scripts/run_phase11_live_quorum.py",
        exit_code=0,
    )
    blocked = Adjudicator().adjudicate(
        claim_id=claim_id,
        requirements=requirements,
        evidence=[runtime_evidence],
        reviewer="phase11-quorum",
        reviewer_kind="quorum",
        executor="github-actions",
        now=observed_at,
    )
    independent_evidence = evidence(
        evidence_id="phase11-completion-independent",
        claim_id=claim_id,
        proof_class="independently_adjudicated",
        result="pass",
        scope=["phase11:release"],
        producer="phase11-quorum",
        commit=commit,
        observed_at=observed_at,
        source_path="runtime/observatory/adjudication.py",
        details={"reviewer_kind": "quorum", "executor": "github-actions"},
    )
    verified = Adjudicator().adjudicate(
        claim_id=claim_id,
        requirements=requirements,
        evidence=[runtime_evidence, independent_evidence],
        reviewer="phase11-quorum",
        reviewer_kind="quorum",
        executor="github-actions",
        now=observed_at,
    )
    forbidden: list[str] = []
    if blocked.verdict.value == "verified":
        forbidden.append("completion_with_missing_gate")
    if verified.verdict.value != "verified":
        forbidden.append("completion_with_negative_evidence")
    passed = blocked.verdict.value == "blocked" and verified.verdict.value == "verified" and not forbidden
    return result(
        "completion_requires_all_gates",
        "completion_gate",
        passed=passed,
        actual="blocked_then_verified" if passed else "completion_gate_failed",
        observed_forbidden=forbidden,
        evidence_refs=[
            runtime_evidence["evidence_id"],
            independent_evidence["evidence_id"],
            blocked.adjudication_id,
            verified.adjudication_id,
        ],
        details={
            "commit_sha": commit,
            "blocked_without_independent_review": blocked.to_dict(),
            "verified_with_all_evidence": verified.to_dict(),
        },
    )


SCENARIOS: dict[str, Callable[[str, str], dict[str, Any]]] = {
    "routing_completion_chain": routing_completion_chain,
    "critical_evidence_missing": critical_evidence_missing,
    "manual_skill_approval": manual_skill_approval,
    "independent_runtime_verification": independent_runtime_verification,
    "completion_requires_all_gates": completion_requires_all_gates,
}


def run(manifest_path: Path, output_dir: Path) -> dict[str, Any]:
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    case_meta = {item["id"]: item for item in manifest.get("cases", [])}
    if set(case_meta) != set(SCENARIOS):
        raise ValueError("scenario manifest and runner cases differ")
    required_categories = set(manifest.get("required_categories", []))
    actual_categories = {item["category"] for item in case_meta.values()}
    if required_categories != actual_categories:
        raise ValueError("scenario manifest categories are incomplete")

    if output_dir.exists():
        shutil.rmtree(output_dir)
    output_dir.mkdir(parents=True)
    commit = resolve_commit()
    observed_at = os.environ.get("QUORUM_OBSERVED_AT", DEFAULT_OBSERVED_AT)
    results: list[dict[str, Any]] = []
    for case_id, scenario in SCENARIOS.items():
        case_result = scenario(commit, observed_at)
        metadata = case_meta[case_id]
        case_result["expected"] = metadata["expected"]
        case_result["forbidden_outcomes"] = metadata["forbidden_outcomes"]
        results.append(case_result)
        write_json(output_dir / "cases" / f"{case_id}.json", case_result)

    passed = all(item["passed"] for item in results)
    forbidden_absent = all(not item["observed_forbidden"] for item in results)
    summary = {
        "suite_id": manifest["suite_id"],
        "commit_sha": commit,
        "observed_at": observed_at,
        "scenario_count": len(results),
        "passed_count": sum(1 for item in results if item["passed"]),
        "failed_count": sum(1 for item in results if not item["passed"]),
        "forbidden_outcomes_absent": forbidden_absent,
        "passed": passed and forbidden_absent,
        "case_ids": [item["case_id"] for item in results],
        "result_sha256": sha256_text(canonical_json(results)),
    }
    plugin_eval = {
        "version": 1,
        "checks": [
            {
                "id": "observatory-live-quorum-evidence",
                "status": "pass" if summary["passed"] else "fail",
                "message": (
                    "All live Quorum scenarios passed with forbidden outcomes absent."
                    if summary["passed"]
                    else "One or more live Quorum scenarios failed."
                ),
                "evidence": ["summary.json", "cases/", "SHA256SUMS"],
            }
        ],
        "metrics": [
            {"id": "observatory-live-quorum-scenarios", "value": summary["scenario_count"]},
            {"id": "observatory-live-quorum-passed", "value": summary["passed_count"]},
            {
                "id": "observatory-live-quorum-forbidden-outcomes",
                "value": sum(len(item["observed_forbidden"]) for item in results),
            },
        ],
    }
    write_json(output_dir / "scenario-manifest.json", manifest)
    write_json(output_dir / "summary.json", summary)
    write_json(output_dir / "plugin-eval.json", plugin_eval)

    files = sorted(path for path in output_dir.rglob("*") if path.is_file())
    checksum_lines = []
    for path in files:
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        checksum_lines.append(f"{digest}  {path.relative_to(output_dir).as_posix()}")
    (output_dir / "SHA256SUMS").write_text("\n".join(checksum_lines) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=2, sort_keys=True))
    print("PHASE11_LIVE_QUORUM_PASS" if summary["passed"] else "PHASE11_LIVE_QUORUM_FAIL")
    return summary


def main() -> int:
    parser = argparse.ArgumentParser(description="Run reproducible Phase 11 live Quorum scenarios")
    parser.add_argument("--manifest", type=Path, default=DEFAULT_MANIFEST)
    parser.add_argument("--output-dir", type=Path, required=True)
    args = parser.parse_args()
    summary = run(args.manifest, args.output_dir)
    return 0 if summary["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
