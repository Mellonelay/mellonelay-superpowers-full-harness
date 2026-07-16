#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
cd "$ROOT"
export PYTHONPATH="$ROOT${PYTHONPATH:+:$PYTHONPATH}"

VIBE_COMMIT="${VIBE_COMMIT:-34429a82c37a2105d9a3802052d88850a3eb2790}"
VIBE_ROOT="${VIBE_ROOT:-${RUNNER_TEMP:-/tmp}/Vibe-Skills}"
ARTIFACT_ROOT="${ARTIFACT_ROOT:-artifacts/phase11/governed-external-registry}"

if [[ -e "$VIBE_ROOT" ]]; then
  echo "Vibe checkout path already exists: $VIBE_ROOT" >&2
  exit 1
fi

git init --quiet "$VIBE_ROOT"
git -C "$VIBE_ROOT" remote add origin https://github.com/foryourhealth111-pixel/Vibe-Skills.git
git -C "$VIBE_ROOT" fetch --quiet --depth 1 origin "$VIBE_COMMIT"
git -C "$VIBE_ROOT" checkout --quiet --detach FETCH_HEAD
[[ "$(git -C "$VIBE_ROOT" rev-parse HEAD)" == "$VIBE_COMMIT" ]]
[[ -z "$(git -C "$VIBE_ROOT" status --porcelain)" ]]
skill_count="$(find "$VIBE_ROOT/bundled/skills" \
  -mindepth 2 -maxdepth 2 -type f -name SKILL.md -printf '.' | wc -c | tr -d ' ')"
echo "VIBE_BUNDLED_SKILL_RECORDS=$skill_count"
[[ "$skill_count" == "257" ]]

mkdir -p "$ARTIFACT_ROOT"
python3 scripts/generate_vibe_registry.py \
  --archive evidence/phase10/final-harness-synthesis.tar.gz \
  --sha256sums evidence/phase10/SHA256SUMS \
  --vibe-root "$VIBE_ROOT" \
  --core-catalog catalog/skills.json \
  --output-dir "$ARTIFACT_ROOT/generated" \
  | tee "$ARTIFACT_ROOT/generation.json"

if [[ -f catalog/external-skills.json ]]; then
  diff -u catalog/external-skills.json "$ARTIFACT_ROOT/generated/catalog/external-skills.json"
  diff -u catalog/external-skill-policy.json "$ARTIFACT_ROOT/generated/catalog/external-skill-policy.json"
  diff -u external-skills/vibe/provenance.json "$ARTIFACT_ROOT/generated/external-skills/vibe/provenance.json"
fi

mkdir -p "$ARTIFACT_ROOT/routes"
registry="$ARTIFACT_ROOT/generated/catalog/external-skills.json"
python3 scripts/select_external_specialist.py --registry "$registry" --skill-id brainstorming --output "$ARTIFACT_ROOT/routes/local-alias.json"
python3 scripts/select_external_specialist.py --registry "$registry" --skill-id adaptyv --output "$ARTIFACT_ROOT/routes/manual-review.json"
python3 scripts/select_external_specialist.py --registry "$registry" --skill-id autonomous-builder --output "$ARTIFACT_ROOT/routes/quarantined.json"
python3 scripts/select_external_specialist.py --registry "$registry" --skill-id think-harder --output "$ARTIFACT_ROOT/routes/approval-required.json"
python3 scripts/select_external_specialist.py --registry "$registry" --skill-id think-harder --approved --vibe-root "$VIBE_ROOT" --output "$ARTIFACT_ROOT/routes/binding-ready.json"

python3 scripts/validate_external_registry_schemas.py \
  --registry "$registry" \
  --systems catalog/external-systems.json \
  --routes \
  "$ARTIFACT_ROOT/routes/local-alias.json" \
  "$ARTIFACT_ROOT/routes/manual-review.json" \
  "$ARTIFACT_ROOT/routes/quarantined.json" \
  "$ARTIFACT_ROOT/routes/approval-required.json" \
  "$ARTIFACT_ROOT/routes/binding-ready.json" \
  --output "$ARTIFACT_ROOT/schema-validation.json"

python3 scripts/validate_external_registry.py \
  --registry "$registry" \
  --policy "$ARTIFACT_ROOT/generated/catalog/external-skill-policy.json" \
  --systems catalog/external-systems.json \
  --core-catalog catalog/skills.json \
  --repo-root . \
  --vibe-root "$VIBE_ROOT" \
  --output "$ARTIFACT_ROOT/validation.json"

python3 scripts/run_vibe_registry_pilot.py \
  --registry "$registry" \
  --vibe-root "$VIBE_ROOT" \
  --output-dir "$ARTIFACT_ROOT/pilot"

python3 tests/observatory/test_wandr_evidence_adapter.py
python3 scripts/run_wandr_evidence_qualification.py --output-dir "$ARTIFACT_ROOT/wandr"
bash tests/observatory/run-tests.sh

export PATH="$HOME/.local/bin:$PATH"
graphify update . --no-cluster
python3 scripts/verify_observatory_graph.py graphify-out/graph.json
python3 scripts/verify_external_registry_graph.py \
  graphify-out/graph.json \
  --output "$ARTIFACT_ROOT/authority-graph.json"

python3 scripts/verify_governed_external_release.py \
  --artifact-root "$ARTIFACT_ROOT" \
  --output-dir "$ARTIFACT_ROOT"

agnix --target codex --format json . | tee "$ARTIFACT_ROOT/agnix.json"
python3 scripts/security_scan.py --json > "$ARTIFACT_ROOT/security-scan.json"

(
  cd "$ARTIFACT_ROOT"
  find . -type f ! -name SHA256SUMS -printf '%P\n' | sort | while IFS= read -r file; do
    sha256sum "$file"
  done > SHA256SUMS
  sha256sum --check SHA256SUMS
)

if [[ -n "${GITHUB_STEP_SUMMARY:-}" ]]; then
  python3 - "$ARTIFACT_ROOT/release-summary.json" >> "$GITHUB_STEP_SUMMARY" <<'PY'
import json
import sys
from pathlib import Path
summary = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
print("## Governed external registry")
print()
print(f"- Core authoritative skills: `{summary['core_skills']}`")
print(f"- Vibe registry records: `{summary['external_vibe_records']}`")
print(f"- External systems: `{summary['external_systems']}`")
print(f"- Pilot specialists: `{', '.join(summary['pilot_specialists'])}`")
print(f"- Execution authority: `{summary['single_execution_authority']}`")
print(f"- Permanent promotion authorized: `{summary['permanent_core_promotion_authorized']}`")
PY
fi

echo "GOVERNED_EXTERNAL_REGISTRY_PASS"
