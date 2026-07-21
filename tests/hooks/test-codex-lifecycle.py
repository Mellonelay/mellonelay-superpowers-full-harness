#!/usr/bin/env python3
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
HOOK = ROOT / "hooks" / "codex_hook.py"
CONFIG = ROOT / "hooks" / "hooks.json"
EVENTS = {
    "SessionStart",
    "UserPromptSubmit",
    "PreToolUse",
    "PermissionRequest",
    "PostToolUse",
    "PreCompact",
    "PostCompact",
    "SubagentStart",
    "SubagentStop",
    "Stop",
}


def invoke(event: str, **extra: object) -> tuple[subprocess.CompletedProcess[str], object | None]:
    payload: dict[str, object] = {
        "session_id": "session-test",
        "turn_id": "turn-test",
        "cwd": str(ROOT),
        "hook_event_name": event,
        "model": "test-model",
        **extra,
    }
    completed = subprocess.run(
        [sys.executable, str(HOOK), event],
        input=json.dumps(payload),
        text=True,
        capture_output=True,
        check=False,
    )
    value = json.loads(completed.stdout) if completed.stdout else None
    return completed, value


def main() -> None:
    config = json.loads(CONFIG.read_text(encoding="utf-8"))
    assert set(config["hooks"]) == EVENTS
    manifest = json.loads((ROOT / ".codex-plugin" / "plugin.json").read_text())
    assert "hooks" not in manifest
    for event, groups in config["hooks"].items():
        assert groups
        for group in groups:
            for handler in group["hooks"]:
                assert handler["type"] == "command"
                assert "${PLUGIN_ROOT}/hooks/codex_hook.py" in handler["command"]
                assert "async" not in handler
                assert 0 < handler["timeout"] <= 10

    completed, value = invoke("SessionStart", source="startup")
    assert completed.returncode == 0
    assert value["hookSpecificOutput"]["hookEventName"] == "SessionStart"
    assert "Execution Fabric" in value["hookSpecificOutput"]["additionalContext"]
    assert "Graphify is advisory" in value["hookSpecificOutput"]["additionalContext"]

    completed, value = invoke("UserPromptSubmit", prompt="prepare a plan")
    assert completed.returncode == 0
    assert value["hookSpecificOutput"]["hookEventName"] == "UserPromptSubmit"

    completed, value = invoke(
        "PreToolUse",
        tool_name="Bash",
        tool_use_id="tool-safe",
        tool_input={"command": "git status --short"},
    )
    assert completed.returncode == 0
    assert value["hookSpecificOutput"].get("permissionDecision") is None

    completed, value = invoke(
        "PreToolUse",
        tool_name="apply_patch",
        tool_use_id="tool-write",
        tool_input={"command": "*** Begin Patch"},
    )
    assert completed.returncode == 0
    assert value["hookSpecificOutput"]["permissionDecision"] == "deny"

    completed, value = invoke(
        "PreToolUse",
        tool_name="mcp__execution_fabric__submit",
        tool_use_id="tool-fabric",
        tool_input={"request_id": "request-1"},
    )
    assert completed.returncode == 0
    assert value["hookSpecificOutput"].get("permissionDecision") is None

    completed, value = invoke(
        "PermissionRequest",
        tool_name="Bash",
        tool_input={"command": "rm generated.txt"},
    )
    assert completed.returncode == 0
    assert value["hookSpecificOutput"]["decision"]["behavior"] == "deny"

    completed, value = invoke(
        "PermissionRequest",
        tool_name="Bash",
        tool_input={"command": "git diff --stat"},
    )
    assert completed.returncode == 0 and value is None

    completed, value = invoke(
        "PostToolUse",
        tool_name="apply_patch",
        tool_use_id="tool-post",
        tool_input={"command": "*** Begin Patch"},
        tool_response={"status": "completed"},
    )
    assert completed.returncode == 0
    assert value["decision"] == "block"
    assert "cannot be undone" in value["reason"]

    for event in ("PreCompact", "PostCompact"):
        completed, value = invoke(event, trigger="auto")
        assert completed.returncode == 0 and value["continue"] is True

    completed, value = invoke(
        "SubagentStart",
        agent_id="agent-1",
        agent_type="worker",
        permission_mode="default",
    )
    assert completed.returncode == 0
    assert "cannot self-approve" in value["systemMessage"]

    completed, value = invoke(
        "SubagentStop",
        agent_id="agent-1",
        agent_type="worker",
        permission_mode="default",
        stop_hook_active=False,
        last_assistant_message="done",
    )
    assert completed.returncode == 0 and value == {"continue": True}

    completed, value = invoke(
        "Stop", stop_hook_active=False, last_assistant_message="done"
    )
    assert completed.returncode == 0 and value == {"continue": True}

    source = HOOK.read_text(encoding="utf-8")
    for forbidden in ("import subprocess", "import pathlib", "import os", "requests", "urllib"):
        assert forbidden not in source
    print("CODEX_LIFECYCLE_HOOKS_PASS events=10")


if __name__ == "__main__":
    main()
