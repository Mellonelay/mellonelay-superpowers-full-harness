from __future__ import annotations
from dataclasses import asdict, dataclass
import json
from pathlib import Path
from typing import Any

_REQUIRED = (
    "task_id",
    "stage",
    "objective",
    "required_inputs",
    "expected_outputs",
    "expected_output_schema",
    "allowed_tools",
    "evidence_requirements",
    "retry_budget",
    "approval_gate",
    "execution_authority",
    "rollback",
)


@dataclass(frozen=True)
class TaskExecutionContract:
    task_id: str
    stage: str
    objective: str
    required_inputs: tuple[str, ...]
    expected_outputs: tuple[str, ...]
    expected_output_schema: Any
    allowed_tools: tuple[str, ...]
    evidence_requirements: tuple[str, ...]
    retry_budget: int
    approval_gate: str
    execution_authority: str
    rollback: str

    @classmethod
    def from_dict(cls, value: dict[str, Any]) -> "TaskExecutionContract":
        missing = [k for k in _REQUIRED if k not in value]
        if missing:
            raise ValueError(f"missing task contract fields: {missing}")
        budget = value["retry_budget"]
        if (
            not isinstance(budget, int)
            or isinstance(budget, bool)
            or not 0 <= budget <= 5
        ):
            raise ValueError("retry_budget must be an integer from 0 to 5")
        if value["execution_authority"] != "execution-fabric":
            raise ValueError("execution authority must be execution-fabric")
        tools = tuple(value["allowed_tools"])
        if not tools or any(
            str(x).lower() in {"*", "all", "unrestricted"} for x in tools
        ):
            raise ValueError("allowed_tools must be explicit and bounded")
        if "self" in str(value["approval_gate"]).lower():
            raise ValueError("self approval is forbidden")
        for field in ("required_inputs", "expected_outputs", "evidence_requirements"):
            if not isinstance(value[field], list):
                raise ValueError(f"{field} must be a list")
        return cls(
            value["task_id"],
            value["stage"],
            value["objective"],
            tuple(value["required_inputs"]),
            tuple(value["expected_outputs"]),
            value["expected_output_schema"],
            tools,
            tuple(value["evidence_requirements"]),
            budget,
            value["approval_gate"],
            value["execution_authority"],
            value["rollback"],
        )

    def to_dict(self) -> dict[str, Any]:
        value = asdict(self)
        for field in (
            "required_inputs",
            "expected_outputs",
            "expected_output_schema",
            "allowed_tools",
            "evidence_requirements",
        ):
            value[field] = list(value[field])
        return value


class AppBuilderSOP:
    REQUIRED_RC3_STAGES = {
        "intent-and-mission-anchor",
        "repository-evidence-and-current-state",
        "product-requirements-and-domain-model",
        "product-and-system-architecture",
        "risk-security-and-integrity-design",
        "task-contract-compilation",
        "backend-implementation",
        "data-and-persistence",
        "frontend-implementation",
        "deployment-preparation",
        "integrated-runtime-and-browser-verification",
        "independent-adjudication-and-release-candidate",
    }

    def __init__(self, value: dict[str, Any]):
        if value.get("schema_version") != 2:
            raise ValueError("App Builder SOP must be RC3 schema version 2")
        if value.get("execution_authority") != "execution-fabric":
            raise ValueError("invalid SOP execution authority")
        if value.get("completion_authority") != "quorum-and-human":
            raise ValueError("invalid SOP completion authority")
        if value.get("supports_non_git_workspace") is not True:
            raise ValueError("RC3 SOP must support an explicit non-Git workspace")
        expected_authority_order = [
            "current-runtime",
            "current-source",
            "canonical-decisions",
            "historical-evidence",
            "generated-synthesis",
        ]
        if value.get("source_authority_order") != expected_authority_order:
            raise ValueError("invalid source authority order")
        self.value = value
        self.stages = tuple(value.get("stages", []))
        orders = [x.get("order") for x in self.stages]
        if orders != list(range(1, len(self.stages) + 1)):
            raise ValueError("SOP stage order is not contiguous")
        stage_ids = {str(x.get("id")) for x in self.stages}
        missing = sorted(self.REQUIRED_RC3_STAGES - stage_ids)
        if missing:
            raise ValueError(f"RC3 SOP missing required stages: {missing}")

    @classmethod
    def from_file(cls, path: str | Path) -> "AppBuilderSOP":
        return cls(json.loads(Path(path).read_text(encoding="utf-8")))

    def validate_artifacts(self, artifacts: set[str]) -> dict[str, Any]:
        available = set(artifacts)
        missing = []
        for stage in self.stages:
            absent = sorted(set(stage.get("requires", [])) - available)
            if absent:
                missing.append({"stage": stage["id"], "missing": absent})
            else:
                available.update(stage.get("produces", []))
        return {
            "valid": not missing,
            "missing": missing,
            "execution_authority": "execution-fabric",
            "self_approval": False,
        }
