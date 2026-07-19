#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
cd "$ROOT"
BASE_REF="${1:-origin/main}"

git rev-parse --verify "$BASE_REF^{commit}" >/dev/null || {
  echo "ERROR: base ref does not resolve: $BASE_REF" >&2
  exit 2
}

printf 'HOST=%s\n' "$(hostname)"
printf 'REPOSITORY=%s\n' "$(git remote get-url origin)"
printf 'BRANCH=%s\n' "$(git branch --show-current)"
printf 'HEAD=%s\n' "$(git rev-parse HEAD)"
printf 'BASE_REF=%s\n' "$BASE_REF"
printf 'BASE_SHA=%s\n' "$(git rev-parse "$BASE_REF")"
printf 'MERGE_BASE=%s\n' "$(git merge-base HEAD "$BASE_REF")"
printf 'WORKTREE_CLEAN=%s\n' "$([[ -z "$(git status --porcelain --untracked-files=all)" ]] && echo YES || echo NO)"

python3 - <<'PY'
import json
from pathlib import Path
root = Path.cwd()
skills = json.loads((root / 'catalog/skills.json').read_text())
graph = json.loads((root / 'catalog/skill-graph.json').read_text())
systems = json.loads((root / 'catalog/external-systems.json').read_text())
print(f'CORE_SKILLS={len(skills)}')
print(f'GRAPH_NODES={len(graph.get("nodes", {}))}')
print(f'GOVERNED_SYSTEMS={len(systems.get("systems", systems if isinstance(systems, list) else []))}')
print(f'WORKFLOW_FILES={len(list((root / ".github/workflows").glob("*.yml"))) + len(list((root / ".github/workflows").glob("*.yaml")))}')
PY

printf 'CHANGED_FILES_BEGIN\n'
git diff --name-status "$BASE_REF"...HEAD
printf 'CHANGED_FILES_END\n'
printf 'DIFF_STAT_BEGIN\n'
git diff --stat "$BASE_REF"...HEAD
printf 'DIFF_STAT_END\n'
printf 'COMMITS_BEGIN\n'
git log --oneline --decorate "$BASE_REF"..HEAD
printf 'COMMITS_END\n'

archive=/tmp/mellonelay-fast-desktop-execution.zip
if [[ -f "$archive" ]]; then
  printf 'PACKAGE=%s\n' "$archive"
  printf 'PACKAGE_SHA256=%s\n' "$(sha256sum "$archive" | awk '{print $1}')"
fi
