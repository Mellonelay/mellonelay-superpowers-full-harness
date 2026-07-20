#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
cd "$ROOT"

run_target() {
  local rel="$1"
  [[ "$rel" != /* && "$rel" != *".."* ]] || {
    echo "ERROR: target must be a repository-relative path without '..': $rel" >&2
    return 2
  }
  [[ -f "$ROOT/$rel" ]] || {
    echo "ERROR: targeted test does not exist: $rel" >&2
    return 2
  }
  case "$rel" in
    *.py) python3 "$ROOT/$rel" ;;
    *.sh) bash "$ROOT/$rel" ;;
    *)
      echo "ERROR: targeted test must end in .py or .sh: $rel" >&2
      return 2
      ;;
  esac
}

printf 'QUICK_GATE_ROOT=%s\n' "$ROOT"
for target in "$@"; do
  printf 'TARGET_TEST=%s\n' "$target"
  run_target "$target"
done

python3 scripts/sync_skill_catalog.py --check
python3 scripts/sync_openai_skill_metadata.py --check
python3 scripts/validate_openai_plugin_contract.py
python3 scripts/validate_harness.py
python3 scripts/skill_router.py validate-graph
bash tests/routing/run-tests.sh
git diff --check
printf 'MELLONELAY_QUICK_GATE_PASS\n'
