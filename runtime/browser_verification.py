from __future__ import annotations

from typing import Any

from runtime.app_builder import TaskExecutionContract


class BrowserEvidenceNormalizer:
    """Plan governed browser work and normalize source-linked results."""

    def plan(
        self,
        *,
        task_id: str,
        objective: str,
        environment: str,
        base_url: str,
        journeys: list[str],
        retry_budget: int = 1,
    ) -> TaskExecutionContract:
        if environment not in {"local", "test", "staging"}:
            raise ValueError("browser verification is limited to local, test, or staging")
        if not base_url or not journeys:
            raise ValueError("base_url and at least one browser journey are required")
        return TaskExecutionContract.from_dict({
            "task_id": task_id,
            "stage": "browser-verification",
            "objective": objective,
            "required_inputs": ["frontend-code", "staging-runtime", base_url, *journeys],
            "expected_outputs": ["browser-evidence", "source-linked-findings"],
            "expected_output_schema": "schemas/browser-evidence.schema.json",
            "allowed_tools": ["playwright-cli", "chrome-devtools-mcp-readonly", "execution-fabric"],
            "evidence_requirements": ["console", "network", "screenshots", "accessibility", "source-links"],
            "retry_budget": retry_budget,
            "approval_gate": "human-before-production",
            "execution_authority": "execution-fabric",
            "rollback": "discard browser mutations and restore the isolated test state",
        })

    def normalize(self, value: dict[str, Any]) -> dict[str, Any]:
        if value.get("environment") not in {"local", "test", "staging"}:
            raise ValueError("browser verification is limited to local, test, or staging")
        required = ("console_errors", "network_failures", "screenshots", "accessibility", "source_links")
        missing = [item for item in required if item not in value]
        if missing:
            raise ValueError(f"missing browser evidence: {missing}")
        if not value["source_links"]:
            raise ValueError("source-linked findings are required")
        violations = int(value["accessibility"].get("violations", 0))
        passed = (
            not value["console_errors"]
            and not value["network_failures"]
            and bool(value["screenshots"])
            and violations == 0
        )
        return {
            "passed": passed,
            "environment": value["environment"],
            "console_error_count": len(value["console_errors"]),
            "network_failure_count": len(value["network_failures"]),
            "screenshot_count": len(value["screenshots"]),
            "accessibility_violations": violations,
            "source_links": list(value["source_links"]),
            "execution_performed": False,
            "execution_authority": "none",
        }
