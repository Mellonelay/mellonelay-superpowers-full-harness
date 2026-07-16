#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
export PYTHONPATH="$ROOT${PYTHONPATH:+:$PYTHONPATH}"
python3 "$ROOT/tests/observatory/test_agent_behavior_observatory.py"
python3 "$ROOT/tests/observatory/test_read_coverage_verifier.py"
python3 "$ROOT/tests/observatory/test_durable_runtime.py"
python3 "$ROOT/tests/observatory/test_runtime_schema_contracts.py"
python3 "$ROOT/tests/observatory/test_schema_registry.py"
python3 "$ROOT/tests/observatory/test_host_adapter.py"
python3 "$ROOT/tests/observatory/test_enforcement.py"
python3 "$ROOT/tests/observatory/test_enforcement_cli.py"
python3 "$ROOT/tests/observatory/test_phase9_behavioral_qualification.py"
python3 "$ROOT/tests/observatory/test_phase11_live_quorum.py"
