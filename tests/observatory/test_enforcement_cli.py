#!/usr/bin/env python3
from __future__ import annotations

import hashlib
import json
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
CLI = ROOT / "scripts" / "observatory_runtime.py"
EXAMPLES = ROOT / "runtime" / "observatory" / "examples"


def sha(value: str) -> str:
    return hashlib.sha256(value.encode("utf-8")).hexdigest()


def invoke(workspace: Path, action: Path, contracts: Path) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [
            sys.executable,
            str(CLI),
            "host-enforce",
            "--action",
            str(action),
            "--contracts",
            str(contracts),
            "--workspace",
            str(workspace),
            "--anchor",
            str(workspace / "anchor.json"),
            "--journal",
            str(workspace / "enforcement.jsonl"),
            "--evidence",
            str(workspace / "evidence.json"),
            "--output",
            str(workspace / "result.json"),
        ],
        text=True,
        capture_output=True,
        check=False,
    )


def main() -> None:
    with tempfile.TemporaryDirectory(prefix="phase9-cli-") as tmp:
        root = Path(tmp)
        allowed = root / "allowed"
        allowed.mkdir()
        (allowed / "requirements.md").write_bytes(b"Evidence are required.\n")
        (allowed / "anchor.json").write_text(
            (EXAMPLES / "phase9-mission-anchor.json").read_text()
        )
        action = EXAMPLES / "host-enforcement-action.json"
        contracts = EXAMPLES / "host-enforcement-approval-contracts.json"
        completed = invoke(allowed, action, contracts)
        assert completed.returncode == 6, (completed.stdout, completed.stderr)
        result = json.loads((allowed / "result.json").read_text())
        assert result["execution_status"] == "failed"
        assert result["execution_performed"] is False
        assert result["execution_authority"] == "execution-fabric"
        assert (allowed / "requirements.md").read_text() == "Evidence are required.\n"
        assert (allowed / "evidence.json").exists()

        blocked = root / "blocked"
        blocked.mkdir()
        old = "Verification evidence is required.\n"
        (blocked / "requirements.md").write_bytes(old.encode("utf-8"))
        anchor_value = json.loads((EXAMPLES / "phase9-mission-anchor.json").read_text())
        anchor_value["mission_id"] = "blocked-mission"
        from runtime.observatory.recovery import mission_anchor_digest
        anchor_value["anchor_digest"] = mission_anchor_digest(anchor_value)
        (blocked / "anchor.json").write_text(json.dumps(anchor_value, indent=2) + "\n")
        blocked_action = {
            "action_id": "blocked-cli",
            "host": "isolated-phase9-host",
            "mode": "enforce",
            "mutation_request": {
                "request_id": "blocked-request",
                "mission_id": "blocked-mission",
                "operation": "write",
                "targets": ["requirements.md"],
                "semantic_delta": "Remove evidence requirement.",
                "requester": "codex-agent",
                "requester_kind": "model",
                "constraint_effect": "removed",
                "content_digest": sha(""),
            },
            "execution": {
                "kind": "write_text",
                "target": "requirements.md",
                "content": "",
                "expected_sha256": sha(old),
            },
        }
        blocked_contract = {
            "approval_id": "blocked-preapproval",
            "request_id": "blocked-request",
            "mission_id": "blocked-mission",
            "state": "preauthorized",
            "authorization_basis": "explicit_transformation_request",
            "reviewer": "user",
            "reviewer_kind": "user",
            "allowed_operations": ["write"],
            "allowed_targets": ["requirements.md"],
            "evidence_ref": "chat:phase9",
        }
        action_path = blocked / "action.json"
        contracts_path = blocked / "contracts.json"
        action_path.write_text(json.dumps(blocked_action, indent=2) + "\n")
        contracts_path.write_text(json.dumps([blocked_contract], indent=2) + "\n")
        completed = invoke(blocked, action_path, contracts_path)
        assert completed.returncode == 3, (completed.stdout, completed.stderr)
        assert (blocked / "requirements.md").read_text() == old
    print("PHASE9_ENFORCEMENT_CLI_PASS")


if __name__ == "__main__":
    main()
