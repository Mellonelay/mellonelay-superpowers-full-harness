#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
python3 "$ROOT/scripts/validate_harness.py"
python3 -m json.tool "$ROOT/.codex-plugin/plugin.json" >/dev/null
printf 'HARNESS_SMOKE_PASS\n'
