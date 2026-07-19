#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
cd "$ROOT"
export PATH="$HOME/.local/bin:$PATH"

if [[ -n "$(git status --porcelain --untracked-files=all)" ]]; then
  echo "ERROR: full gate requires an exact committed, clean worktree" >&2
  git status --short >&2
  exit 2
fi
for command_name in graphify agnix jq zip unzip shellcheck; do
  command -v "$command_name" >/dev/null || {
    echo "ERROR: required full-gate tool is missing: $command_name" >&2
    exit 2
  }
done

printf 'FULL_GATE_HEAD=%s\n' "$(git rev-parse HEAD)"
python3 scripts/sync_skill_catalog.py --check
python3 scripts/sync_openai_skill_metadata.py --check
python3 scripts/validate_openai_plugin_contract.py
python3 scripts/validate_harness.py
python3 scripts/skill_router.py validate-graph
bash tests/routing/run-tests.sh
bash tests/observatory/run-tests.sh
bash tests/codex/test-package-codex-plugin.sh
bash scripts/lint-shell.sh \
  scripts/agent/bootstrap-worktree.sh \
  scripts/agent/run-quick-gate.sh \
  scripts/agent/run-full-gate.sh \
  scripts/agent/collect-pr-evidence.sh
python3 scripts/security_scan.py --json

graph_before="$(git status --porcelain -- graphify-out)"
[[ -z "$graph_before" ]] || {
  echo "ERROR: graphify-out must be clean before the full gate" >&2
  exit 2
}
graphify update . --no-cluster
python3 scripts/verify_observatory_graph.py graphify-out/graph.json
python3 scripts/verify_nanobot_authority_graph.py \
  graphify-out/graph.json --output /tmp/nanobot-authority-graph.json

git restore --worktree -- graphify-out
agnix_status=0
agnix --target codex --format json . >/tmp/mellonelay-fast-agnix.json || agnix_status=$?
python3 scripts/verify_agnix_codex_policy.py /tmp/mellonelay-fast-agnix.json
printf 'AGNIX_EXIT_STATUS=%s\n' "$agnix_status"

archive=/tmp/mellonelay-fast-desktop-execution.zip
scripts/package-codex-plugin.sh \
  --ref HEAD \
  --metadata-source . \
  --output "$archive"
python3 scripts/validate_observatory_package.py "$archive"

git diff --check
test -z "$(git status --porcelain --untracked-files=all)" || {
  echo "ERROR: full gate left the worktree dirty" >&2
  git status --short >&2
  exit 1
}
printf 'MELLONELAY_FULL_GATE_PASS\n'
