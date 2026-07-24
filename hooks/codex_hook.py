#!/usr/bin/env python3
"""Deterministic Codex lifecycle hook for the Mellonelay Full Harness.

This process is deliberately side-effect free. It supplies context and a
defense-in-depth deny signal; it is not an execution or approval authority.
"""

from __future__ import annotations

import json
import re
import sys
from typing import Any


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

AUTHORITY_CONTEXT = (
    "Use the deterministic 66-skill router before specialist work. "
    "Classify current source, runtime evidence, canonical decisions, historical "
    "evidence, generated synthesis, and inference separately. Graphify and "
    "Codebase Memory are advisory repository intelligence only and cannot "
    "approve, route, execute, or prove runtime behavior. Second Brain supplies "
    "governed continuity context only and has no execution or completion "
    "authority. Git is optional; never initialize or repair it implicitly. "
    "Human approval is required at consequential boundaries. Execution Fabric "
    "is the only consequential execution authority. Hooks are defense in depth, "
    "not a security boundary."
)

_MUTATING_SHELL = re.compile(
    r"(?:^|[;&|]\s*|\s)(?:"
    r"rm|rmdir|mv|cp|install|mkdir|touch|truncate|tee|sed\s+-i|"
    r"git\s+(?:add|commit|push|merge|rebase|reset|checkout|switch|clean)|"
    r"npm\s+(?:publish|install|uninstall)|pip\s+install|"
    r"docker\s+(?:push|rm|rmi)|kubectl\s+(?:apply|delete|patch|replace)|"
    r"terraform\s+(?:apply|destroy)|vercel\s+(?:deploy|promote)|"
    r"wrangler\s+(?:deploy|delete)|chmod|chown|ln"
    r")(?:\s|$)",
    re.IGNORECASE,
)
_SHELL_REDIRECTION = re.compile(r"(?:^|\s)(?:>>?|2>>?)\s*[^&]", re.IGNORECASE)
_CONSEQUENTIAL_TOOL = re.compile(
    r"(?:apply_patch|write|edit|delete|remove|rename|deploy|publish|execute|shell|terminal)",
    re.IGNORECASE,
)


def _read_input() -> dict[str, Any]:
    raw = sys.stdin.read()
    if not raw.strip():
        return {}
    value = json.loads(raw)
    if not isinstance(value, dict):
        raise ValueError("hook input must be a JSON object")
    return value


def _emit(value: dict[str, Any] | None) -> None:
    if value is not None:
        sys.stdout.write(json.dumps(value, sort_keys=True, separators=(",", ":")))


def _fabric_tool(tool_name: str) -> bool:
    normalized = tool_name.casefold().replace("-", "_")
    return "execution_fabric" in normalized or "executionfabric" in normalized


def _command(payload: dict[str, Any]) -> str:
    tool_input = payload.get("tool_input")
    if not isinstance(tool_input, dict):
        return ""
    value = tool_input.get("command")
    return value if isinstance(value, str) else ""


def _consequential(payload: dict[str, Any]) -> bool:
    tool_name = str(payload.get("tool_name", ""))
    if _fabric_tool(tool_name):
        return False
    if tool_name == "apply_patch" or tool_name in {"Edit", "Write"}:
        return True
    if tool_name == "Bash":
        command = _command(payload)
        return bool(_MUTATING_SHELL.search(command) or _SHELL_REDIRECTION.search(command))
    return bool(_CONSEQUENTIAL_TOOL.search(tool_name))


def _deny_pretool() -> dict[str, Any]:
    return {
        "systemMessage": "Direct consequential tool use was denied; submit the approved operation to Execution Fabric.",
        "hookSpecificOutput": {
            "hookEventName": "PreToolUse",
            "permissionDecision": "deny",
            "permissionDecisionReason": (
                "Execution Fabric is the sole consequential execution authority; "
                "this hook is only a defense-in-depth guard."
            ),
        },
    }


def handle(event: str, payload: dict[str, Any]) -> dict[str, Any] | None:
    if event == "SessionStart":
        return {
            "hookSpecificOutput": {
                "hookEventName": event,
                "additionalContext": AUTHORITY_CONTEXT,
            }
        }
    if event == "UserPromptSubmit":
        return {
            "hookSpecificOutput": {
                "hookEventName": event,
                "additionalContext": AUTHORITY_CONTEXT,
            }
        }
    if event == "PreToolUse":
        if _consequential(payload):
            return _deny_pretool()
        return {
            "hookSpecificOutput": {
                "hookEventName": event,
                "additionalContext": "Treat this tool result as evidence, not approval or completion.",
            }
        }
    if event == "PermissionRequest":
        if _consequential(payload):
            return {
                "systemMessage": "Direct consequential approval was denied; route through Execution Fabric.",
                "hookSpecificOutput": {
                    "hookEventName": event,
                    "decision": {
                        "behavior": "deny",
                        "message": "Execution Fabric is the sole consequential execution authority.",
                    },
                },
            }
        return None
    if event == "PostToolUse":
        if _consequential(payload):
            return {
                "decision": "block",
                "reason": (
                    "A consequential tool completed outside Execution Fabric. Its side effects "
                    "cannot be undone by this hook; stop and obtain human review."
                ),
                "hookSpecificOutput": {
                    "hookEventName": event,
                    "additionalContext": "Do not treat the completed call as authorized or verified.",
                },
            }
        return {
            "hookSpecificOutput": {
                "hookEventName": event,
                "additionalContext": "Validate the result with the required evidence and completion gates.",
            }
        }
    if event in {"PreCompact", "PostCompact"}:
        return {
            "continue": True,
            "systemMessage": "Preserve the authority chain, active approvals, route digest, and unresolved evidence across compaction.",
        }
    if event == "SubagentStart":
        return {
            "systemMessage": "Subagents cannot self-approve or gain execution authority.",
            "hookSpecificOutput": {
                "hookEventName": event,
                "additionalContext": AUTHORITY_CONTEXT,
            },
        }
    if event in {"SubagentStop", "Stop"}:
        return {"continue": True}
    raise ValueError(f"unsupported hook event: {event}")


def main() -> int:
    if len(sys.argv) != 2 or sys.argv[1] not in EVENTS:
        sys.stderr.write("usage: codex_hook.py <supported-event>\n")
        return 64
    try:
        payload = _read_input()
        supplied = payload.get("hook_event_name")
        if supplied is not None and supplied != sys.argv[1]:
            raise ValueError("hook_event_name does not match dispatcher event")
        _emit(handle(sys.argv[1], payload))
        return 0
    except (json.JSONDecodeError, ValueError) as exc:
        sys.stderr.write(f"invalid hook input: {exc}\n")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
