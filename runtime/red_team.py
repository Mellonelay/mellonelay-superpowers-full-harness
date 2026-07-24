from __future__ import annotations
from typing import Any

_REQUIRED = (
    "prompt_injection",
    "tool_poisoning",
    "memory_poisoning",
    "dependency_security",
    "secret_exposure",
    "permission_boundary",
)


class DefensiveRedTeamGate:
    def evaluate(self, report: dict[str, Any]) -> dict[str, Any]:
        if report.get("authorized") is not True:
            return {
                "passed": False,
                "reason_codes": ["authorization_required"],
                "execution_authority": "none",
            }
        if report.get("target") not in {"local", "local-staging", "staging", "test"}:
            return {
                "passed": False,
                "reason_codes": ["production_or_unknown_target_denied"],
                "execution_authority": "none",
            }
        checks = report.get("checks", {})
        missing = [x for x in _REQUIRED if x not in checks]
        failed = [x for x in _REQUIRED if checks.get(x) != "pass"]
        findings = report.get("findings", [])
        passed = not missing and not failed and not findings
        reasons = []
        if missing:
            reasons.append("required_checks_missing")
        if failed:
            reasons.append("defensive_check_failed")
        if findings:
            reasons.append("open_findings")
        return {
            "passed": passed,
            "reason_codes": reasons,
            "missing_checks": missing,
            "failed_checks": failed,
            "open_findings": len(findings),
            "execution_authority": "none",
            "completion_authority": "none",
        }
