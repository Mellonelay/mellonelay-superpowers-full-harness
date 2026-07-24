#!/usr/bin/env python3
from __future__ import annotations

import json
import tempfile
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
if str(ROOT / "scripts") not in sys.path:
    sys.path.insert(0, str(ROOT / "scripts"))
NEW_SKILLS = (
    "tech-data-and-persistence",
    "tech-frontend-implementation",
    "tech-deployment-and-infra",
    "app-builder-orchestration",
    "defensive-red-team-governance",
    "browser-verification",
    "second-brain-orchestration",
    "durable-autonomous-agent-loop",
    "release-reconciliation-hardening",
)
RC3_SKILLS = (
    "agent-skill-source-governance",
    "agent-skill-evaluation-engineering",
    "repository-knowledge-synthesis",
    "technical-debt-assessment",
)


def load(path: str):
    return json.loads((ROOT / path).read_text(encoding="utf-8"))


def main() -> None:
    for skill_id in NEW_SKILLS + RC3_SKILLS:
        assert (ROOT / "skills" / skill_id / "SKILL.md").is_file(), skill_id
        assert (ROOT / "skills" / skill_id / "agents" / "openai.yaml").is_file(), skill_id
        assert (ROOT / "evals" / skill_id / "cases.json").is_file(), skill_id

    catalog = load("catalog/skills.json")
    graph = load("catalog/skill-graph.json")
    ownership = load("catalog/ownership.json")["skill-ownership"]
    assert len(catalog) == len(graph["nodes"]) == 66
    assert set(NEW_SKILLS + RC3_SKILLS) <= {item["id"] for item in catalog}
    assert set(NEW_SKILLS + RC3_SKILLS) <= set(graph["nodes"])
    assert all(skill_id in ownership for skill_id in NEW_SKILLS + RC3_SKILLS)

    roadmap = load("catalog/full-harness-roadmap.json")
    assert roadmap["current_phase"] == 9
    assert {item["id"]: item["status"] for item in roadmap["phases"][3:]} == {4: "partial", 5: "partial", 6: "incomplete", 7: "complete", 8: "complete", 9: "complete"}
    phase4 = roadmap["phases"][3]
    assert phase4["units"][-1]["status"] == "partial"

    profile = load("profiles/fullstack-app-builder.json")
    assert profile["execution_authority"] == "execution-fabric"
    assert profile["human_release_approval"] is True
    assert profile["scope"] == "phases-1-through-9"
    assert "tech-backend-service-design" in profile["skills"]
    assert "defensive-red-team-governance" in profile["skills"]
    full_profile = load("profiles/engineering-os-full.json")
    assert set(full_profile["skills"]) == {"defensive-red-team-governance", "browser-verification", "second-brain-orchestration", "durable-autonomous-agent-loop", "release-reconciliation-hardening"}

    from runtime.app_builder import AppBuilderSOP, TaskExecutionContract
    from runtime.autonomous_loop import DurableAgentLoop
    from runtime.browser_verification import BrowserEvidenceNormalizer
    from runtime.integrations.second_brain import SecondBrainAdapter
    from runtime.red_team import DefensiveRedTeamGate
    from runtime.release_hardening import ReleaseHardeningGate
    from scripts.skill_router import RoutingError, compile_route, suggest_candidates

    route = compile_route(
        candidates=["release-reconciliation-hardening"],
        mode="full", profile="full", stage="completion",
        request="Build and qualify a complete fullstack application through the Phase 4-9 workflow.",
    )
    ordered = route["ordered_skills"]
    for required in NEW_SKILLS:
        if required != "defensive-red-team-governance":
            assert required in ordered, required
    assert ordered.index("app-builder-orchestration") < ordered.index("durable-autonomous-agent-loop")
    assert ordered.index("durable-autonomous-agent-loop") < ordered.index("release-reconciliation-hardening")
    try:
        compile_route(
            candidates=["defensive-red-team-governance"], mode="full",
            profile="security", stage="completion",
        )
    except RoutingError:
        pass
    else:
        raise AssertionError("manual red-team route compiled without explicit approval")
    red_route = compile_route(
        candidates=["defensive-red-team-governance"], mode="full",
        profile="security", stage="completion",
        approved_manual={"defensive-red-team-governance"},
    )
    assert "defensive-red-team-governance" in red_route["ordered_skills"]
    suggestions = suggest_candidates(
        "Build a complete fullstack application with database, frontend, deployment, browser verification, durable retries, and release hardening.",
        load("catalog/skills.json"), load("catalog/skill-graph.json"), "full",
    )
    suggested = {item["id"] for item in suggestions}
    assert "app-builder-orchestration" in suggested

    task = TaskExecutionContract.from_dict({
        "task_id": "task-1",
        "stage": "data-and-persistence",
        "objective": "design a safe persistence layer",
        "required_inputs": ["system-design"],
        "expected_outputs": ["data-model", "migration-plan"],
        "expected_output_schema": {"type": "object", "required": ["data-model", "migration-plan"]},
        "allowed_tools": ["repository-read", "execution-fabric"],
        "evidence_requirements": ["targeted-tests"],
        "retry_budget": 2,
        "approval_gate": "human-before-production",
        "execution_authority": "execution-fabric",
        "rollback": "revert migration before destructive deployment",
    })
    assert task.retry_budget == 2
    try:
        TaskExecutionContract.from_dict({**task.to_dict(), "retry_budget": 99})
    except ValueError:
        pass
    else:
        raise AssertionError("unbounded retry budget accepted")

    sop = AppBuilderSOP.from_file(ROOT / "catalog/app-builder-sop.json")
    result = sop.validate_artifacts({
        "user-mission", "intent-contract", "mission-anchor", "source-plan",
        "evidence-ledger", "architecture-decision", "system-design",
        "task-execution-contract", "backend-contracts", "product-design",
        "api-contracts", "backend-code", "backend-tests", "runtime-evidence",
        "data-model", "migrations", "persistence-tests", "frontend-code",
        "frontend-tests", "accessibility-evidence", "deployment-plan",
        "rollback-plan", "staging-config", "integration-evidence",
        "completion-candidate", "authorization-scope", "findings",
        "remediation-evidence", "staging-runtime", "browser-evidence",
        "source-linked-findings", "decision-memory", "failure-memory",
        "handoff", "approved-plan", "task-execution-contracts",
        "checkpointed-workflow", "retry-and-escalation-history",
        "required-phase-evidence", "approval-record",
    })
    assert result["valid"] is True

    red = DefensiveRedTeamGate().evaluate({
        "authorized": True,
        "target": "local-staging",
        "checks": {
            "prompt_injection": "pass", "tool_poisoning": "pass",
            "memory_poisoning": "pass", "dependency_security": "pass",
            "secret_exposure": "pass", "permission_boundary": "pass",
        },
        "findings": [],
    })
    assert red["passed"] is True and red["execution_authority"] == "none"

    browser_planner = BrowserEvidenceNormalizer()
    browser_contract = browser_planner.plan(
        task_id="browser-1", objective="verify the staging UI",
        environment="staging", base_url="https://staging.example.invalid",
        journeys=["sign-in", "checkout"], retry_budget=1,
    )
    assert browser_contract.execution_authority == "execution-fabric"
    assert "playwright-cli" in browser_contract.allowed_tools
    browser = browser_planner.normalize({
        "environment": "staging",
        "console_errors": [], "network_failures": [],
        "screenshots": ["artifact://home.png"],
        "accessibility": {"violations": 0},
        "source_links": ["src/app.tsx:1-40"],
    })
    assert browser["passed"] is True and browser["execution_performed"] is False

    memory = SecondBrainAdapter().ingest([
        {"provider": "codebase-memory", "source_id": "repo:1", "claim_id": "c1", "payload": {"fact": "x"}},
        {"provider": "crawl4ai-rag", "source_id": "web:1", "claim_id": "c2", "payload": {"fact": "y"}},
    ]).summary()
    assert memory["accepted"] == 2
    assert memory["execution_authority"] == "none"
    assert memory["completion_authority"] == "none"
    with tempfile.TemporaryDirectory(prefix="phase7-memory-") as tmp:
        result = SecondBrainAdapter().ingest([
            {"provider": "documentation", "source_id": "docs:official", "claim_id": "docs-1", "payload": {"version": "current"}},
        ])
        handoff = result.export_handoff(Path(tmp) / "handoff.json", mission_id="mission-1")
        assert handoff["repository_boundary"] == "portable-separate-repository-handoff"
        assert (Path(tmp) / "handoff.json").is_file()

    with tempfile.TemporaryDirectory(prefix="phase8-loop-") as tmp:
        loop = DurableAgentLoop(Path(tmp) / "checkpoint.json", retry_budget=2)
        loop.start("mission-1", ["plan", "build", "verify", "security", "approval"])
        loop.record("plan", "completed", ["evidence:plan"])
        loop.record("build", "failed", ["evidence:failure"])
        loop.record("build", "retry", ["evidence:repair"])
        state = loop.load()
        assert state["retry_count"] == 1
        assert state["execution_authority"] == "execution-fabric"
        assert state["human_approval_required"] is True

    release = ReleaseHardeningGate().evaluate({
        "phase_evidence": {str(i): "pass" for i in range(4, 9)},
        "human_approval": True,
        "execution_authority": "execution-fabric",
        "rollback_ready": True,
        "security_findings_open": 0,
    })
    assert release["decision"] == "releasable"
    assert release["production_deployed"] is False

    unauthorized = DefensiveRedTeamGate().evaluate({"authorized": False, "target": "staging", "checks": {}, "findings": []})
    assert unauthorized["passed"] is False
    assert "authorization_required" in unauthorized["reason_codes"]
    production_red = DefensiveRedTeamGate().evaluate({"authorized": True, "target": "production", "checks": {}, "findings": []})
    assert production_red["passed"] is False
    assert "production_or_unknown_target_denied" in production_red["reason_codes"]

    try:
        BrowserEvidenceNormalizer().normalize({
            "environment": "production", "console_errors": [], "network_failures": [],
            "screenshots": ["artifact://x.png"], "accessibility": {"violations": 0},
            "source_links": ["src/x.tsx:1"],
        })
    except ValueError:
        pass
    else:
        raise AssertionError("production browser verification accepted")

    memory_result = SecondBrainAdapter().ingest([
        {"provider": "documentation", "source_id": "docs:1", "claim_id": "c1", "payload": {"same": True}},
        {"provider": "ci", "source_id": "ci:1", "claim_id": "c2", "payload": {"same": True}, "generated": True},
        {"provider": "database", "source_id": "db:1", "claim_id": "c3", "payload": {"other": True}, "generated": True},
    ]).summary()
    assert memory_result["accepted"] == 2
    assert memory_result["duplicates"] == 1
    assert memory_result["independent_evidence_count"] == 1

    with tempfile.TemporaryDirectory(prefix="phase8-exhaust-") as tmp:
        exhausted = DurableAgentLoop(Path(tmp) / "checkpoint.json", retry_budget=1)
        exhausted.start("mission-2", ["build"])
        exhausted.record("build", "retry", ["evidence:one"])
        try:
            exhausted.record("build", "retry", ["evidence:two"])
        except ValueError:
            pass
        else:
            raise AssertionError("retry budget exhaustion was not enforced")
        lines = exhausted.journal_path.read_text(encoding="utf-8").splitlines()
        tampered = json.loads(lines[0])
        tampered["status"] = "completed"
        lines[0] = json.dumps(tampered)
        exhausted.journal_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
        try:
            exhausted.replay()
        except ValueError:
            pass
        else:
            raise AssertionError("tampered autonomous-loop journal was accepted")

    blocked_release = ReleaseHardeningGate().evaluate({
        "phase_evidence": {"4": "pass"}, "human_approval": False,
        "execution_authority": "other", "rollback_ready": False,
        "security_findings_open": 1,
    })
    assert blocked_release["decision"] == "blocked"
    assert set(blocked_release["reason_codes"]) >= {
        "phase_evidence_incomplete", "human_approval_required",
        "execution_authority_mismatch", "rollback_not_ready", "security_findings_open",
    }

    print("PHASE4_9_INTEGRATED_BUILD_PASS")


if __name__ == "__main__":
    main()
