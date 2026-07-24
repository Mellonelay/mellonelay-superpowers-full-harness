#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
cd "$ROOT"
export PYTHONPATH="$ROOT${PYTHONPATH:+:$PYTHONPATH}"
export PATH="$HOME/.local/bin:$PATH"

VIBE_COMMIT="${VIBE_COMMIT:-34429a82c37a2105d9a3802052d88850a3eb2790}"
VIBE_ROOT="${VIBE_ROOT:?VIBE_ROOT is required}"
ARTIFACT_ROOT="${ARTIFACT_ROOT:?ARTIFACT_ROOT is required}"

if [[ -e "$VIBE_ROOT" ]]; then
  echo "Vibe checkout path already exists: $VIBE_ROOT" >&2
  exit 1
fi
rm -rf "$ARTIFACT_ROOT"
mkdir -p "$ARTIFACT_ROOT"

git init --quiet "$VIBE_ROOT"
git -C "$VIBE_ROOT" config core.autocrlf false
git -C "$VIBE_ROOT" config core.eol lf
git -C "$VIBE_ROOT" remote add origin https://github.com/foryourhealth111-pixel/Vibe-Skills.git
git -C "$VIBE_ROOT" fetch --quiet --depth 1 origin "$VIBE_COMMIT"
git -C "$VIBE_ROOT" checkout --quiet --detach FETCH_HEAD
[[ "$(git -C "$VIBE_ROOT" rev-parse HEAD)" == "$VIBE_COMMIT" ]]
[[ -z "$(git -C "$VIBE_ROOT" status --porcelain)" ]]
skill_count="$(find "$VIBE_ROOT/bundled/skills" \
  -mindepth 2 -maxdepth 2 -type f -name SKILL.md -printf '.' | wc -c | tr -d ' ')"
[[ "$skill_count" == "257" ]]
echo "VIBE_BUNDLED_SKILL_RECORDS=$skill_count"

python3 scripts/inspect_phase10_vibe_evidence.py \
  --archive evidence/phase10/final-harness-synthesis.tar.gz \
  --vibe-root "$VIBE_ROOT" \
  --output-dir "$ARTIFACT_ROOT/inspection"

mkdir -p "$ARTIFACT_ROOT/generated/catalog" "$ARTIFACT_ROOT/generated/external-skills/vibe"
python3 scripts/import_vibe_registry.py \
  --archive evidence/phase10/final-harness-synthesis.tar.gz \
  --vibe-root "$VIBE_ROOT" \
  --registry-output "$ARTIFACT_ROOT/generated/catalog/external-skills.json" \
  --provenance-output "$ARTIFACT_ROOT/generated/external-skills/vibe/provenance.json"
cp "$VIBE_ROOT/LICENSE" "$ARTIFACT_ROOT/generated/external-skills/vibe/LICENSE"
cp catalog/external-systems.json "$ARTIFACT_ROOT/external-systems.json"

python3 scripts/validate_external_registry.py \
  --registry "$ARTIFACT_ROOT/generated/catalog/external-skills.json" \
  --policy catalog/external-skill-policy.json \
  --schemas schemas \
  --core-catalog catalog/skills.json \
  --provenance "$ARTIFACT_ROOT/generated/external-skills/vibe/provenance.json" \
  --vibe-root "$VIBE_ROOT" \
  --output-dir "$ARTIFACT_ROOT/validation"

python3 tests/observatory/test_external_skill_registry.py \
  --registry "$ARTIFACT_ROOT/generated/catalog/external-skills.json" \
  --policy catalog/external-skill-policy.json \
  --vibe-root "$VIBE_ROOT"

cmp catalog/external-skills.json "$ARTIFACT_ROOT/generated/catalog/external-skills.json"
cmp external-skills/vibe/provenance.json "$ARTIFACT_ROOT/generated/external-skills/vibe/provenance.json"
cmp external-skills/vibe/LICENSE "$ARTIFACT_ROOT/generated/external-skills/vibe/LICENSE"

mkdir -p "$ARTIFACT_ROOT/routes" "$ARTIFACT_ROOT/contracts"
registry="$ARTIFACT_ROOT/generated/catalog/external-skills.json"
policy="catalog/external-skill-policy.json"
core_route="$ARTIFACT_ROOT/contracts/core-route.json"
python3 scripts/skill_router.py compile --mode full --profile engineering \
  --stage implementation --output "$core_route"
python3 scripts/skill_router.py external --core-route "$core_route" \
  --registry "$registry" --policy "$policy" --query brainstorming \
  --select-id vibe:brainstorming --output "$ARTIFACT_ROOT/routes/local-alias.json"
for spec in \
  'adaptyv|vibe:adaptyv|manual-review.json' \
  'autonomous builder|vibe:autonomous-builder|quarantined.json' \
  'think harder|vibe:think-harder|approval-required.json'; do
  IFS='|' read -r query id output <<<"$spec"
  set +e
  python3 scripts/skill_router.py external --core-route "$core_route" \
    --registry "$registry" --policy "$policy" --query "$query" \
    --select-id "$id" --output "$ARTIFACT_ROOT/routes/$output"
  rc=$?
  set -e
  [[ "$rc" == "2" ]]
done
approval="$ARTIFACT_ROOT/contracts/approved.json"
jq '{
  schema_version: 1,
  approval_id: "phase11-pilot-approval",
  state: "approved",
  binding: .approval_binding
}' "$ARTIFACT_ROOT/routes/approval-required.json" > "$approval"
selected_body="${RUNNER_TEMP:-/tmp}/phase11-selected-vibe-skill.md"
rm -f "$selected_body"
python3 scripts/skill_router.py external --core-route "$core_route" \
  --registry "$registry" --policy "$policy" --query 'think harder' \
  --select-id vibe:think-harder --approval "$approval" --vibe-root "$VIBE_ROOT" \
  --body-output "$selected_body" --output "$ARTIFACT_ROOT/routes/selected.json"
rm -f "$selected_body"

python3 scripts/validate_external_registry_schemas.py \
  --registry "$registry" \
  --systems catalog/external-systems.json \
  --routes "$ARTIFACT_ROOT"/routes/*.json \
  --output "$ARTIFACT_ROOT/schema-validation.json"

python3 scripts/run_vibe_registry_pilot.py \
  --registry "$registry" \
  --policy "$policy" \
  --vibe-root "$VIBE_ROOT" \
  --output-dir "$ARTIFACT_ROOT/pilot"
python3 tests/observatory/test_wandr_evidence_adapter.py
python3 scripts/run_wandr_evidence_qualification.py --output-dir "$ARTIFACT_ROOT/wandr"
python3 tests/observatory/test_codebase_memory.py
python3 scripts/run_codebase_memory_qualification.py --output-dir "$ARTIFACT_ROOT/codebase-memory"
python3 tests/observatory/test_crawl4ai_rag.py
python3 scripts/run_crawl4ai_rag_qualification.py --output-dir "$ARTIFACT_ROOT/crawl4ai-rag"
bash tests/observatory/run-tests.sh

agnix_status=0
agnix --target codex --format json . > "$ARTIFACT_ROOT/agnix.json" || agnix_status=$?
python3 scripts/verify_agnix_codex_policy.py "$ARTIFACT_ROOT/agnix.json"
echo "AGNIX_EXIT_STATUS=$agnix_status"
python3 scripts/security_scan.py --json > "$ARTIFACT_ROOT/security-scan.json"

graphify update . --no-cluster
python3 scripts/verify_observatory_graph.py graphify-out/graph.json
python3 scripts/verify_external_registry_graph.py graphify-out/graph.json \
  --output "$ARTIFACT_ROOT/registry-graph.json"
python3 scripts/verify_external_adapter_graph.py graphify-out/graph.json \
  --output "$ARTIFACT_ROOT/adapter-graph.json"

python3 scripts/verify_governed_external_release.py \
  --artifact-root "$ARTIFACT_ROOT" \
  --systems catalog/external-systems.json \
  --output-dir "$ARTIFACT_ROOT"

(
  cd "$ARTIFACT_ROOT"
  find . -type f ! -name SHA256SUMS -printf '%P\n' | sort | while IFS= read -r file; do
    sha256sum "$file"
  done > SHA256SUMS
  sha256sum --check SHA256SUMS
)

echo "PHASE11_VIBE_REGISTRY_RELEASE_PASS"
