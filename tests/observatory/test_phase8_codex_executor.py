#!/usr/bin/env python3
from __future__ import annotations

import subprocess
import tempfile
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from runtime.autonomous_loop import DurableAgentLoop
from runtime.codex_executor import CodexCliTestExecutor


def fake_runner(command, **kwargs):
    output = Path(command[command.index("--output-last-message") + 1])
    output.write_text("PHASE8_CODEX_EXECUTOR_OK\n", encoding="utf-8")
    return subprocess.CompletedProcess(command, 0, "executor stdout\n", "")


def main() -> None:
    with tempfile.TemporaryDirectory(prefix="phase8-executor-test-") as tmp:
        root = Path(tmp)
        executor = CodexCliTestExecutor(runner=fake_runner, timeout_seconds=30)
        evidence = root / "executor-evidence.json"
        result = executor.execute(
            prompt="Reply with exactly: PHASE8_CODEX_EXECUTOR_OK",
            workdir=root,
            evidence_path=evidence,
        )
        assert result.ok is True
        assert result.model == "gemma4:31b-cloud"
        assert result.provider == "ollama"
        assert result.last_message == "PHASE8_CODEX_EXECUTOR_OK"
        assert result.execution_authority == "execution-fabric"
        assert evidence.is_file()

        checkpoint = root / "checkpoint.json"
        first_process = DurableAgentLoop(checkpoint, retry_budget=2)
        first_process.start("phase8-mission", ["plan", "build", "verify"])
        first_process.record("plan", "completed", ["evidence:plan"])

        restarted_process = DurableAgentLoop(checkpoint, retry_budget=2)
        resumed = restarted_process.load()
        assert resumed["current_stage"] == "build"
        assert resumed["record_count"] == 1
        restarted_process.record("build", "completed", ["evidence:build"])
        final = DurableAgentLoop(checkpoint, retry_budget=2).load()
        assert final["current_stage"] == "verify"
        assert final["record_count"] == 2
        assert [item["stage"] for item in restarted_process.replay()] == ["plan", "build"]

    print("PHASE8_CODEX_EXECUTOR_UNIT_PASS")
    print("PHASE8_RESTART_RESUME_UNIT_PASS")


if __name__ == "__main__":
    main()
