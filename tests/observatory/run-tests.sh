#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
export PYTHONPATH="$ROOT${PYTHONPATH:+:$PYTHONPATH}"

PYTHON_TEST_RUNNER=(python3)
if [[ "${MELLONELAY_COVERAGE:-0}" == "1" ]]; then
  PYTHON_TEST_RUNNER=(python3 -m coverage run --parallel-mode)
fi

run_python_test() {
  "${PYTHON_TEST_RUNNER[@]}" "$1"
}
run_python_test "$ROOT/tests/observatory/test_agent_behavior_observatory.py"
run_python_test "$ROOT/tests/observatory/test_tech_backend_service_design.py"
run_python_test "$ROOT/tests/observatory/test_mellonelay_fast_desktop_execution.py"
run_python_test "$ROOT/tests/observatory/test_openai_plugin_contract.py"
run_python_test "$ROOT/tests/observatory/test_workflow_consolidation.py"
run_python_test "$ROOT/tests/observatory/test_full_harness_roadmap.py"
run_python_test "$ROOT/tests/observatory/test_phase4_9_integrated_build.py"
run_python_test "$ROOT/tests/observatory/test_matt_upstream_sync.py"
run_python_test "$ROOT/tests/observatory/test_phase8_codex_executor.py"
run_python_test "$ROOT/tests/observatory/test_app_builder_sop.py"
run_python_test "$ROOT/tests/observatory/test_task_execution_contract.py"
run_python_test "$ROOT/tests/observatory/test_task_contract_compiler.py"
run_python_test "$ROOT/tests/observatory/test_agnix_codex_policy.py"
run_python_test "$ROOT/tests/observatory/test_read_coverage_verifier.py"
run_python_test "$ROOT/tests/observatory/test_durable_runtime.py"
run_python_test "$ROOT/tests/observatory/test_runtime_schema_contracts.py"
run_python_test "$ROOT/tests/observatory/test_schema_registry.py"
run_python_test "$ROOT/tests/observatory/test_rc3_hardening_contracts.py"
run_python_test "$ROOT/tests/observatory/test_host_adapter.py"
run_python_test "$ROOT/tests/observatory/test_enforcement.py"
run_python_test "$ROOT/tests/observatory/test_enforcement_cli.py"
run_python_test "$ROOT/tests/observatory/test_phase9_behavioral_qualification.py"
run_python_test "$ROOT/tests/observatory/test_phase11_live_quorum.py"
run_python_test "$ROOT/tests/observatory/test_serf_policy.py"
run_python_test "$ROOT/tests/observatory/test_serf_approval_translation.py"
run_python_test "$ROOT/tests/observatory/test_gauntlet_redaction.py"
run_python_test "$ROOT/tests/observatory/test_lobehub_permission.py"
run_python_test "$ROOT/tests/observatory/test_nanobot_execution_authority.py"
run_python_test "$ROOT/tests/observatory/test_wandr_evidence_adapter.py"
run_python_test "$ROOT/tests/observatory/test_codebase_memory.py"
run_python_test "$ROOT/tests/observatory/test_crawl4ai_rag.py"
