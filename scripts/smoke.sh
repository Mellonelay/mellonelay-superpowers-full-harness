#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
python3 "$ROOT/scripts/validate_harness.py"
bash "$ROOT/tests/routing/run-tests.sh"
bash "$ROOT/tests/observatory/run-tests.sh"
python3 -m json.tool "$ROOT/.codex-plugin/plugin.json" >/dev/null
printf 'HARNESS_SMOKE_PASS\n'
