from __future__ import annotations
from typing import Any


class ReleaseHardeningGate:
    def evaluate(self, value: dict[str, Any]) -> dict[str, Any]:
        phase = value.get("phase_evidence", {})
        missing = [str(i) for i in range(4, 9) if phase.get(str(i)) != "pass"]
        reasons = []
        if missing:
            reasons.append("phase_evidence_incomplete")
        if value.get("human_approval") is not True:
            reasons.append("human_approval_required")
        if value.get("execution_authority") != "execution-fabric":
            reasons.append("execution_authority_mismatch")
        if value.get("rollback_ready") is not True:
            reasons.append("rollback_not_ready")
        if int(value.get("security_findings_open", 0)) != 0:
            reasons.append("security_findings_open")
        return {
            "decision": "releasable" if not reasons else "blocked",
            "reason_codes": reasons,
            "missing_phase_evidence": missing,
            "execution_authority": "execution-fabric",
            "human_final_authority": True,
            "production_deployed": False,
        }
