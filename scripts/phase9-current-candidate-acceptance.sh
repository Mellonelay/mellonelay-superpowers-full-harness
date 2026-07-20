#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
MODEL="${OLLAMA_CLOUD_MODEL:-gemma4:31b-cloud}"
EXPECTED_VERSION="$(python3 -c 'import json; print(json.load(open(".codex-plugin/plugin.json"))["version"])' 2>/dev/null || true)"
EXPECTED_SKILLS="$(find "$ROOT/skills" -mindepth 1 -maxdepth 1 -type d | wc -l | tr -d ' ')"
STAMP="$(date -u +%Y%m%dT%H%M%SZ)"
EVIDENCE_DIR="${1:-/tmp/phase9-current-candidate-$STAMP}"
CODEX_HOME_DIR="$(mktemp -d /root/phase9-codex-home.XXXXXX)"
PLUGIN_ID="mellonelay-superpowers-full-harness@mellonelay-harness-dev"
MARKETPLACE="mellonelay-harness-dev"
ARCHIVE="$EVIDENCE_DIR/mellonelay-superpowers-full-harness-$EXPECTED_VERSION.zip"

cleanup() {
  rm -rf "$CODEX_HOME_DIR"
}
trap cleanup EXIT

mkdir -p "$EVIDENCE_DIR"
cd "$ROOT"

if [[ -n "$(git status --porcelain)" ]]; then
  echo "ERROR: exact-head acceptance requires a clean worktree" >&2
  git status --short >&2
  exit 2
fi

HEAD_SHA="$(git rev-parse HEAD)"
BRANCH="$(git branch --show-current)"

bash tests/codex/test-marketplace-manifest.sh >"$EVIDENCE_DIR/marketplace-manifest.log" 2>&1
bash tests/codex/test-package-codex-plugin.sh >"$EVIDENCE_DIR/package-tests.log" 2>&1
scripts/package-codex-plugin.sh --ref "$HEAD_SHA" --output "$ARCHIVE" >"$EVIDENCE_DIR/package-build.log" 2>&1
python3 scripts/validate_observatory_package.py "$ARCHIVE" >"$EVIDENCE_DIR/package-validation.json"
sha256sum "$ARCHIVE" >"$EVIDENCE_DIR/package.sha256"

export CODEX_HOME="$CODEX_HOME_DIR"
codex plugin marketplace add "$ROOT" --json >"$EVIDENCE_DIR/marketplace-add.json"
codex plugin list --available --json >"$EVIDENCE_DIR/plugins-available.json"
codex plugin add "$PLUGIN_ID" --json >"$EVIDENCE_DIR/plugin-install.json"
codex plugin list --json >"$EVIDENCE_DIR/plugins-installed.json"

INSTALL_PATH="$(python3 - "$EVIDENCE_DIR/plugin-install.json" <<'PY'
import json, sys
print(json.load(open(sys.argv[1]))["installedPath"])
PY
)"
INSTALLED_SKILLS="$(find "$INSTALL_PATH/skills" -mindepth 1 -maxdepth 1 -type d | wc -l | tr -d ' ')"
[[ "$INSTALLED_SKILLS" == "$EXPECTED_SKILLS" ]]
for skill in using-superpowers durable-autonomous-agent-loop release-reconciliation-hardening; do
  test -f "$INSTALL_PATH/skills/$skill/SKILL.md"
done

TRIGGER_OUT="$EVIDENCE_DIR/trigger-last-message.txt"
TRIGGER_LOG="$EVIDENCE_DIR/trigger-events.jsonl"
codex exec \
  --oss \
  --local-provider ollama \
  --model "$MODEL" \
  --ephemeral \
  --sandbox read-only \
  -C "$ROOT" \
  --json \
  -o "$TRIGGER_OUT" \
  'Use the installed using-superpowers skill. For a request to build and release a fullstack application with checkpointed retries, identify the dependency-closed route. Return exactly PHASE9_TRIGGER_OK only when the installed skill catalog contains both durable-autonomous-agent-loop and release-reconciliation-hardening; otherwise return PHASE9_TRIGGER_FAIL.' \
  </dev/null >"$TRIGGER_LOG" 2>&1

grep -qx 'PHASE9_TRIGGER_OK' "$TRIGGER_OUT"
codex plugin remove "$PLUGIN_ID" --json >"$EVIDENCE_DIR/plugin-remove.json"
codex plugin list --json >"$EVIDENCE_DIR/plugins-after-remove.json"

python3 - "$EVIDENCE_DIR" "$HEAD_SHA" "$BRANCH" "$EXPECTED_VERSION" "$EXPECTED_SKILLS" "$INSTALLED_SKILLS" "$MODEL" "$ARCHIVE" <<'PY'
import hashlib, json, sys
from pathlib import Path

dir_path = Path(sys.argv[1])
archive = Path(sys.argv[8])
installed = json.load(open(dir_path / "plugins-installed.json"))
after = json.load(open(dir_path / "plugins-after-remove.json"))
result = {
    "status": "PHASE9_CURRENT_CANDIDATE_ACCEPTANCE_PASS",
    "head_sha": sys.argv[2],
    "branch": sys.argv[3],
    "version": sys.argv[4],
    "expected_skills": int(sys.argv[5]),
    "installed_skills": int(sys.argv[6]),
    "model": sys.argv[7],
    "provider": "ollama",
    "package": str(archive),
    "package_sha256": hashlib.sha256(archive.read_bytes()).hexdigest(),
    "marketplace": "mellonelay-harness-dev",
    "plugin_id": "mellonelay-superpowers-full-harness@mellonelay-harness-dev",
    "install_passed": len(installed.get("installed", [])) == 1,
    "discovery_passed": int(sys.argv[5]) == int(sys.argv[6]),
    "trigger_passed": (dir_path / "trigger-last-message.txt").read_text().strip() == "PHASE9_TRIGGER_OK",
    "uninstall_passed": len(after.get("installed", [])) == 0,
    "production_deployed": False,
    "release_tag_created": False,
}
if not all(result[key] for key in ("install_passed", "discovery_passed", "trigger_passed", "uninstall_passed")):
    raise SystemExit("Phase 9 acceptance assertion failed")
(dir_path / "acceptance-summary.json").write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
print(json.dumps(result, sort_keys=True))
PY

printf '%s\n' 'PHASE9_PACKAGE_PASS'
printf '%s\n' 'PHASE9_MARKETPLACE_INSTALL_PASS'
printf '%s\n' 'PHASE9_SKILL_DISCOVERY_PASS'
printf '%s\n' 'PHASE9_TRIGGER_EVALUATION_PASS'
printf '%s\n' 'PHASE9_UNINSTALL_PASS'
printf 'EVIDENCE_DIR=%s\n' "$EVIDENCE_DIR"
