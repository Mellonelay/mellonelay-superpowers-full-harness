#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
PYTHON="${PYTHON:-$ROOT/.venv/bin/python}"
MODEL="${OLLAMA_CLOUD_MODEL:-gemma4:31b-cloud}"
STAMP="$(date -u +%Y%m%dT%H%M%SZ)"
EVIDENCE_DIR="${1:-/tmp/phase8-codex-acceptance-$STAMP}"
mkdir -p "$EVIDENCE_DIR"
export PYTHONPATH="$ROOT${PYTHONPATH:+:$PYTHONPATH}"

"$PYTHON" - "$ROOT" "$MODEL" "$EVIDENCE_DIR" <<'PY'
import json
import sys
from pathlib import Path
from runtime.codex_executor import CodexCliTestExecutor

root = Path(sys.argv[1]).resolve()
model = sys.argv[2]
evidence_dir = Path(sys.argv[3]).resolve()
executor = CodexCliTestExecutor(model=model, provider="ollama", timeout_seconds=300)
result = executor.execute(
    prompt="Reply with exactly: PHASE8_CODEX_EXECUTOR_OK",
    workdir=root,
    evidence_path=evidence_dir / "codex-executor.json",
)
print(json.dumps({
    "ok": result.ok,
    "returncode": result.returncode,
    "timed_out": result.timed_out,
    "model": result.model,
    "provider": result.provider,
    "last_message": result.last_message,
}, sort_keys=True))
if not result.ok or result.last_message != "PHASE8_CODEX_EXECUTOR_OK":
    raise SystemExit(1)
PY

CHECKPOINT="$EVIDENCE_DIR/checkpoint.json"
"$PYTHON" - "$CHECKPOINT" <<'PY'
import sys
from runtime.autonomous_loop import DurableAgentLoop
path = sys.argv[1]
loop = DurableAgentLoop(path, retry_budget=2)
loop.start("phase8-live-acceptance", ["plan", "build", "verify"])
loop.record("plan", "completed", ["evidence:plan"])
print("PHASE8_PROCESS_ONE_CHECKPOINT_PASS")
PY

"$PYTHON" - "$CHECKPOINT" "$EVIDENCE_DIR/resume-evidence.json" <<'PY'
import json
import sys
from pathlib import Path
from runtime.autonomous_loop import DurableAgentLoop
checkpoint = sys.argv[1]
evidence = Path(sys.argv[2])
loop = DurableAgentLoop(checkpoint, retry_budget=2)
state = loop.load()
if state["current_stage"] != "build" or state["record_count"] != 1:
    raise SystemExit("resume state mismatch")
loop.record("build", "completed", ["evidence:build"])
final = DurableAgentLoop(checkpoint, retry_budget=2).load()
evidence.write_text(json.dumps(final, indent=2, sort_keys=True) + "\n", encoding="utf-8")
if final["current_stage"] != "verify" or final["record_count"] != 2:
    raise SystemExit("post-resume state mismatch")
print("PHASE8_RESTART_RESUME_ACCEPTANCE_PASS")
PY

printf 'PHASE8_CODEX_EXECUTOR_ACCEPTANCE_PASS\n'
printf 'EVIDENCE_DIR=%s\n' "$EVIDENCE_DIR"
