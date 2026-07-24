#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
REPO_ROOT="$(cd "$SCRIPT_DIR/../.." && pwd)"
SCRIPT_UNDER_TEST="$REPO_ROOT/scripts/package-codex-plugin.sh"

FAILURES=0
TEST_ROOT="$(mktemp -d)"

cleanup() {
  rm -rf "$TEST_ROOT"
}
trap cleanup EXIT

pass() {
  echo "  [PASS] $1"
}

fail() {
  echo "  [FAIL] $1"
  FAILURES=$((FAILURES + 1))
}

assert_equals() {
  local actual="$1"
  local expected="$2"
  local description="$3"

  if [[ "$actual" == "$expected" ]]; then
    pass "$description"
  else
    fail "$description"
    echo "    expected: $expected"
    echo "    actual:   $actual"
  fi
}

assert_contains() {
  local haystack="$1"
  local needle="$2"
  local description="$3"

  if grep -Fq -- "$needle" <<<"$haystack"; then
    pass "$description"
  else
    fail "$description"
    echo "    expected to find: $needle"
  fi
}

assert_not_matches() {
  local haystack="$1"
  local pattern="$2"
  local description="$3"

  if grep -Eq -- "$pattern" <<<"$haystack"; then
    fail "$description"
    echo "    did not expect to match: $pattern"
  else
    pass "$description"
  fi
}

list_archive() {
  local archive_path="$1"

  case "$archive_path" in
    *.tar.gz|*.tgz)
      tar -tzf "$archive_path"
      ;;
    *.zip)
      unzip -Z1 "$archive_path"
      ;;
    *)
      unzip -Z1 "$archive_path"
      ;;
  esac
}

normalize_archive_paths() {
  sed 's#/$##' | LC_ALL=C sort
}

extract_archive() {
  local archive_path="$1"
  local destination="$2"

  mkdir -p "$destination"
  case "$archive_path" in
    *.tar.gz|*.tgz)
      tar -xzf "$archive_path" -C "$destination"
      ;;
    *.zip)
      unzip -q "$archive_path" -d "$destination"
      ;;
    *)
      unzip -q "$archive_path" -d "$destination"
      ;;
  esac
}

read_archive_file() {
  local archive_path="$1"
  local file_path="$2"

  case "$archive_path" in
    *.tar.gz|*.tgz)
      tar -xOf "$archive_path" "$file_path"
      ;;
    *.zip)
      unzip -p "$archive_path" "$file_path"
      ;;
    *)
      unzip -p "$archive_path" "$file_path"
      ;;
  esac
}

write_metadata_fixture() {
  local destination="$1"
  local skill

  while IFS= read -r skill; do
    mkdir -p "$destination/skills/$skill/agents"
    cat >"$destination/skills/$skill/agents/openai.yaml" <<EOF
interface:
  display_name: "$skill"
  short_description: "Fixture metadata for $skill"
EOF
  done < <(find "$REPO_ROOT/skills" -mindepth 1 -maxdepth 1 -type d -print | sed 's#.*/##' | sort)
}

echo "Codex package archive tests"

metadata_source="$TEST_ROOT/metadata-source"
archive="$TEST_ROOT/superpowers"
tar_archive="$TEST_ROOT/superpowers.tar.gz"
extracted="$TEST_ROOT/extracted"
tar_extracted="$TEST_ROOT/tar-extracted"
write_metadata_fixture "$metadata_source"

archive_without_seed="$TEST_ROOT/superpowers-without-seed.zip"
if output="$("$SCRIPT_UNDER_TEST" --allow-dirty --worktree --output "$archive_without_seed" 2>&1)"; then
  pass "package script uses checked-in metadata without a prior package"
else
  fail "package script uses checked-in metadata without a prior package"
  printf '%s\n' "$output" | sed 's/^/      /'
fi

source_has_hooks="$(python3 -c 'import json,sys; print("hooks" in json.load(open(sys.argv[1], encoding="utf-8")))' "$REPO_ROOT/.codex-plugin/plugin.json")"
assert_equals "$source_has_hooks" "False" "source Codex manifest uses default hook discovery"

if output="$("$SCRIPT_UNDER_TEST" --allow-dirty --worktree --metadata-source "$metadata_source" --output "$archive" 2>&1)"; then
  pass "package script exits successfully"
else
  fail "package script exits successfully"
  printf '%s\n' "$output" | sed 's/^/      /'
fi

if [[ -f "$archive" ]]; then
  pass "package script writes archive"
else
  fail "package script writes archive"
fi

assert_contains "$output" "Archive:" "reports archive path"
assert_contains "$output" "Format:  zip" "reports default zip format"
assert_contains "$output" "SHA-256:" "reports archive checksum"

extract_archive "$archive" "$extracted"

archive_paths="$(list_archive "$archive" | normalize_archive_paths)"
unexpected_pattern='(^superpowers/|^\.agents/|package\.json$|^\.git|^\.github/|^\.pytest_cache|^\.ruff_cache|^tests/|^lib/|^\.claude|^\.cursor|^\.kimi|^\.opencode|^\.pi|^graphify-out/|^reports/|^work/|^external-skills/vibe/(bundled|skills)/|^CLAUDE\.md$|^GEMINI\.md$|^CHANGELOG\.md$)'
assert_not_matches "$archive_paths" "$unexpected_pattern" "archive excludes source-only paths"
assert_contains "$archive_paths" ".codex-plugin/plugin.json" "archive includes Codex manifest"
assert_contains "$archive_paths" ".mcp.json" "archive includes Second Brain MCP declaration"
assert_contains "$archive_paths" "skills/brainstorming/SKILL.md" "archive includes skills"
assert_contains "$archive_paths" "skills/brainstorming/agents/openai.yaml" "archive includes OpenAI skill metadata"
assert_contains "$archive_paths" "assets/app-icon.png" "archive includes app icon"
assert_contains "$archive_paths" "assets/superpowers-small.svg" "archive includes composer icon"
assert_not_matches "$archive_paths" '^\.codex-plugin/hooks\.json$' "archive excludes undeclared Codex hook config"
assert_contains "$archive_paths" "hooks/hooks.json" "archive includes default lifecycle hook config"
assert_contains "$archive_paths" "hooks/codex_hook.py" "archive includes deterministic Codex hook dispatcher"
assert_contains "$archive_paths" "evals/manifest.json" "archive includes evaluation manifest"
assert_contains "$archive_paths" "AGENTS.md" "archive includes Codex operating policy"
assert_contains "$archive_paths" "ruff.toml" "archive includes repository Ruff policy"
assert_contains "$archive_paths" "skills/agent-skill-source-governance/SKILL.md" "archive includes source-governance skill"
assert_contains "$archive_paths" "skills/agent-skill-evaluation-engineering/SKILL.md" "archive includes evaluation-engineering skill"
assert_contains "$archive_paths" "skills/repository-knowledge-synthesis/SKILL.md" "archive includes repository-synthesis skill"
assert_contains "$archive_paths" "skills/technical-debt-assessment/SKILL.md" "archive includes technical-debt skill"
assert_contains "$archive_paths" "profiles/regulated-fullstack-app-builder.json" "archive includes regulated App Builder profile"
assert_contains "$archive_paths" "runtime/hardening_contracts.py" "archive includes RC3 hardening runtime"
assert_contains "$archive_paths" "schemas/termination-contract.schema.json" "archive includes termination contract schema"
assert_contains "$archive_paths" "schemas/typed-handoff.schema.json" "archive includes typed handoff schema"
assert_contains "$archive_paths" "docs/architecture/FULLSTACK_APP_BUILDER_RC3.md" "archive includes RC3 App Builder architecture"
assert_contains "$archive_paths" "docs/architecture/MELLONELAY_FULL_HARNESS_RC3_COMPLETE_USAGE_GUIDE.md" "archive includes complete RC3 usage guide"
assert_contains "$archive_paths" "docs/workflows/CODEBASE_ANALYSIS_AND_DOCUMENTATION.md" "archive includes codebase-analysis workflow"
assert_contains "$archive_paths" "docs/workflows/CODE_ANALYSIS_AND_CLEANUP.md" "archive includes cleanup workflow"
assert_contains "$archive_paths" "docs/workflows/CONTEXT_ENGINEERING.md" "archive includes context-engineering workflow"
assert_contains "$archive_paths" "docs/templates/progress/codebase-analysis-progress.md" "archive includes codebase-analysis progress template"
assert_contains "$archive_paths" "docs/templates/progress/code-analysis-progress.md" "archive includes cleanup progress template"
assert_contains "$archive_paths" "docs/templates/progress/context-engineering-progress.md" "archive includes context progress template"
assert_contains "$archive_paths" "profiles/codebase-analysis-documentation.json" "archive includes codebase-analysis profile"
assert_contains "$archive_paths" "profiles/conservative-code-analysis-cleanup.json" "archive includes cleanup profile"
assert_contains "$archive_paths" "profiles/project-context-engineering.json" "archive includes context-engineering profile"
assert_contains "$archive_paths" "profiles/full.json" "archive includes routing profiles"
assert_contains "$archive_paths" "catalog/external-skills.json" "archive includes governed external registry"
assert_contains "$archive_paths" "schemas/external-skill-approval.schema.json" "archive includes approval contract schema"
assert_contains "$archive_paths" "scripts/package-codex-plugin.sh" "archive includes package contract implementation"
assert_contains "$archive_paths" "scripts/select_external_specialist.py" "archive includes external selector"
assert_contains "$archive_paths" "runtime/integrations/serf_approval.py" "archive includes runtime integrations"
assert_contains "$archive_paths" "runtime/codex_executor.py" "archive includes bounded Codex executor contract"
assert_not_matches "$archive_paths" "^runtime/browser_executor/" "archive excludes VM-installed browser runtime"
assert_contains "$archive_paths" "integrations/serf/sandbox-policy.json" "archive includes integration policy"
assert_contains "$archive_paths" "external-skills/vibe/LICENSE" "archive includes external license"
assert_contains "$archive_paths" "provenance/imports.json" "archive includes provenance"
assert_contains "$archive_paths" "docs/CODEX_INSTALLATION_GUIDE.md" "archive includes current Codex guide"
assert_contains "$archive_paths" "docs/ROADMAP.md" "archive includes canonical roadmap"
assert_contains "$archive_paths" "docs/architecture/APP_BUILDER_WORKFLOW.md" "archive includes app-builder workflow"
assert_contains "$archive_paths" "docs/OPENAI_SKILL_PLUGIN_CONTRACT.md" "archive includes OpenAI authoring contract"
assert_contains "$archive_paths" "scripts/validate_openai_plugin_contract.py" "archive includes OpenAI contract validator"
assert_contains "$archive_paths" "scripts/sync_openai_skill_metadata.py" "archive includes OpenAI metadata synchronizer"
assert_contains "$archive_paths" "catalog/full-harness-roadmap.json" "archive includes machine-readable roadmap"
assert_contains "$archive_paths" "catalog/app-builder-workflow.json" "archive includes machine-readable app-builder workflow"
assert_contains "$archive_paths" "catalog/app-builder-sop.json" "archive includes phase-4 app-builder SOP"
assert_contains "$archive_paths" "scripts/compile_app_builder_sop.py" "archive includes app-builder SOP compiler"
assert_contains "$archive_paths" "scripts/validate_task_execution_contract.py" "archive includes task-contract validator"
assert_contains "$archive_paths" ".agent-prompts/mellonelay-fast-repo-execution.md" "archive includes fast execution prompt"
assert_contains "$archive_paths" "scripts/agent/run-quick-gate.sh" "archive includes fast quick gate"
assert_contains "$archive_paths" "scripts/agent/run-full-gate.sh" "archive includes fast full gate"

for explicit_skill in addy-shipping-and-launch matt-handoff matt-wayfinder security-lab-hack-agent-systems; do
  explicit_metadata="$(read_archive_file "$archive" "skills/$explicit_skill/agents/openai.yaml")"
  assert_contains "$explicit_metadata" "allow_implicit_invocation: false" "$explicit_skill remains explicit-invocation-only"
done

manifest_summary="$(read_archive_file "$archive" .codex-plugin/plugin.json | python3 -c 'import json,sys; data=json.load(sys.stdin); print("\t".join([data["name"], data["version"], data["skills"], str("hooks" in data)]))')"
expected_version="$(python3 -c 'import json,sys; print(json.load(open(sys.argv[1], encoding="utf-8"))["version"])' "$REPO_ROOT/.codex-plugin/plugin.json")"
expected_manifest_summary="$(printf '%s\t%s\t%s\t%s' 'mellonelay-superpowers-full-harness' "$expected_version" './skills/' 'False')"
assert_equals "$manifest_summary" "$expected_manifest_summary" "archive manifest preserves hook omission"

skill_count="$(find "$extracted/skills" -mindepth 1 -maxdepth 1 -type d | wc -l | tr -d ' ')"
metadata_count="$(find "$extracted/skills" -path '*/agents/openai.yaml' -type f | wc -l | tr -d ' ')"
assert_equals "$metadata_count" "$skill_count" "every packaged skill has OpenAI metadata"

if [[ -x "$extracted/skills/subagent-driven-development/scripts/task-brief" ]]; then
  pass "archive preserves executable script mode"
else
  fail "archive preserves executable script mode"
fi

zip_times="$(python3 - "$archive" <<'PY'
import sys
import zipfile

with zipfile.ZipFile(sys.argv[1]) as archive:
    print("\n".join(sorted({str(info.date_time) for info in archive.infolist()})))
PY
)"
assert_equals "$zip_times" "(1980, 1, 1, 0, 0, 0)" "zip archive normalizes entry timestamps"

repeat_archive="$TEST_ROOT/superpowers-repeat.zip"
"$SCRIPT_UNDER_TEST" --allow-dirty --worktree --metadata-source "$metadata_source"   --output "$repeat_archive" >/dev/null
if cmp -s "$archive" "$repeat_archive"; then
  pass "repeated zip build is byte-for-byte deterministic"
else
  fail "repeated zip build is byte-for-byte deterministic"
fi

if python3 "$REPO_ROOT/scripts/validate_observatory_package.py" "$archive" >/dev/null && (
  cd "$extracted"
  python3 scripts/skill_router.py validate-graph >/dev/null
); then
  pass "disposable extraction passes package-contract and router validation"
else
  fail "disposable extraction passes package-contract and router validation"
fi

if tar_output="$("$SCRIPT_UNDER_TEST" --allow-dirty --worktree --metadata-source "$metadata_source" --format tar.gz --output "$tar_archive" 2>&1)"; then
  pass "package script writes explicit tar.gz archive"
else
  fail "package script writes explicit tar.gz archive"
  printf '%s\n' "$tar_output" | sed 's/^/      /'
fi
assert_contains "$tar_output" "Format:  tar.gz" "reports explicit tar.gz format"

extract_archive "$tar_archive" "$tar_extracted"
tar_archive_paths="$(list_archive "$tar_archive" | normalize_archive_paths)"
assert_equals "$tar_archive_paths" "$archive_paths" "zip and tar.gz archives contain the same paths"

tar_task_brief_mode="$(python3 - "$tar_archive" <<'PYT'
import sys, tarfile
with tarfile.open(sys.argv[1], 'r:gz') as tf:
    print(oct(tf.getmember('skills/subagent-driven-development/scripts/task-brief').mode))
PYT
)"
assert_equals "$tar_task_brief_mode" "0o755" "tar.gz archive preserves executable script mode"

tar_metadata_times="$(python3 - "$tar_archive" <<'PYT'
import sys, tarfile
with tarfile.open(sys.argv[1], 'r:gz') as tf:
    print('\n'.join(str(x) for x in sorted({m.mtime for m in tf.getmembers()})))
PYT
)"
assert_equals "$tar_metadata_times" "0" "tar.gz archive normalizes entry timestamps"

metadata_archive="$TEST_ROOT/metadata-source.tar.gz"
metadata_zip="$TEST_ROOT/metadata-source.zip"
archive_from_tar_source="$TEST_ROOT/superpowers-from-tar-source.zip"
archive_from_zip_source="$TEST_ROOT/superpowers-from-zip-source.zip"
(
  cd "$metadata_source"
  tar -czf "$metadata_archive" .
  zip -X -q -r "$metadata_zip" .
)

if output="$("$SCRIPT_UNDER_TEST" --allow-dirty --worktree --metadata-source "$metadata_archive" --output "$archive_from_tar_source" 2>&1)"; then
  pass "package script accepts tarball metadata source"
else
  fail "package script accepts tarball metadata source"
  printf '%s\n' "$output" | sed 's/^/      /'
fi

if cmp -s "$archive" "$archive_from_tar_source"; then
  pass "tarball metadata source produces identical archive"
else
  fail "tarball metadata source produces identical archive"
fi

if output="$("$SCRIPT_UNDER_TEST" --allow-dirty --worktree --metadata-source "$metadata_zip" --output "$archive_from_zip_source" 2>&1)"; then
  pass "package script accepts zip metadata source"
else
  fail "package script accepts zip metadata source"
  printf '%s\n' "$output" | sed 's/^/      /'
fi

if cmp -s "$archive" "$archive_from_zip_source"; then
  pass "zip metadata source produces identical archive"
else
  fail "zip metadata source produces identical archive"
fi

prior_53_metadata="$TEST_ROOT/prior-53-metadata"
cp -a "$metadata_source" "$prior_53_metadata"
for promoted in tech-data-and-persistence tech-frontend-implementation tech-deployment-and-infra app-builder-orchestration defensive-red-team-governance browser-verification second-brain-orchestration durable-autonomous-agent-loop release-reconciliation-hardening agent-skill-source-governance agent-skill-evaluation-engineering repository-knowledge-synthesis technical-debt-assessment; do
  rm -rf "$prior_53_metadata/skills/$promoted"
done
archive_from_prior_53="$TEST_ROOT/superpowers-from-prior-53.zip"
if output="$("$SCRIPT_UNDER_TEST" --allow-dirty --worktree --metadata-source "$prior_53_metadata" --output "$archive_from_prior_53" 2>&1)"; then
  pass "53-skill prior package can seed a 66-skill package"
else
  fail "53-skill prior package can seed a 66-skill package"
  printf '%s\n' "$output" | sed 's/^/      /'
fi
if cmp -s "$archive" "$archive_from_prior_53"; then
  pass "53-to-66 metadata promotion preserves deterministic package bytes"
else
  fail "53-to-66 metadata promotion preserves deterministic package bytes"
fi
promoted_metadata="$(read_archive_file "$archive_from_prior_53" "skills/app-builder-orchestration/agents/openai.yaml")"
assert_contains "$promoted_metadata" "Artifact-Gated App Builder Orchestration" "promoted skills use checked-in metadata"

missing_repo="$TEST_ROOT/missing-metadata-repo"
git clone -q --no-local "$REPO_ROOT" "$missing_repo"
rm -f "$missing_repo/skills/brainstorming/agents/openai.yaml"
git -C "$missing_repo" add -u
git -C "$missing_repo" -c user.name=test -c user.email=test@example.invalid commit -q -m "test: remove metadata"
cp "$SCRIPT_UNDER_TEST" "$missing_repo/scripts/package-codex-plugin.sh"
set +e
missing_output="$(
  cd "$missing_repo"
  scripts/package-codex-plugin.sh --allow-dirty --output "$TEST_ROOT/missing.zip" 2>&1
)"
missing_status=$?
set -e
if [[ "$missing_status" -ne 0 ]]; then
  pass "package script rejects metadata missing from both sources"
else
  fail "package script rejects metadata missing from both sources"
fi
assert_contains "$missing_output" "metadata unavailable from both source control and prior package" "missing metadata reports both-source failure"

dirty_repo="$TEST_ROOT/dirty-repo"
git clone -q --no-local "$REPO_ROOT" "$dirty_repo"
printf '\n# dirty fixture\n' >>"$dirty_repo/README.md"
set +e
dirty_output="$(
  cd "$dirty_repo"
  scripts/package-codex-plugin.sh \
    --metadata-source "$metadata_source" \
    --output "$TEST_ROOT/dirty.zip" 2>&1
)"
dirty_status=$?
set -e
if [[ "$dirty_status" -ne 0 ]]; then
  pass "package script rejects dirty worktree by default"
else
  fail "package script rejects dirty worktree by default"
fi
assert_contains "$dirty_output" "Working tree has uncommitted changes:" "dirty worktree reports changed files"

if [[ "$FAILURES" -eq 0 ]]; then
  echo "All Codex package archive tests passed"
else
  echo "$FAILURES Codex package archive test(s) failed"
  exit 1
fi
