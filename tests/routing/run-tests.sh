#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
export PYTHONPATH="$ROOT/scripts${PYTHONPATH:+:$PYTHONPATH}"
python3 "$ROOT/tests/routing/test_skill_router.py"
python3 "$ROOT/tests/routing/test_external_router.py"
python3 "$ROOT/scripts/skill_router.py" validate-graph
printf 'DETERMINISTIC_SKILL_ROUTING_PASS\n'
