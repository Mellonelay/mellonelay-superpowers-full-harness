#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
cd "$ROOT"
export PYTHONPATH="$ROOT${PYTHONPATH:+:$PYTHONPATH}"

ARTIFACT_ROOT="${ARTIFACT_ROOT:-artifacts/governed-contracts}"
rm -rf "$ARTIFACT_ROOT"
mkdir -p "$ARTIFACT_ROOT"

python3 scripts/verify_phase10_evidence.py > "$ARTIFACT_ROOT/phase10-evidence.json"
python3 scripts/run_phase11_live_quorum.py   --manifest evals/quorum/phase11-live-scenarios.json   --output-dir "$ARTIFACT_ROOT/quorum"
python3 scripts/run_phase11_completion_transition.py   --output-dir "$ARTIFACT_ROOT/quorum"
python3 scripts/run_serf_policy_qualification.py   --output-dir "$ARTIFACT_ROOT/serf-policy"
python3 scripts/run_serf_approval_qualification.py   --output-dir "$ARTIFACT_ROOT/serf-approval"
python3 scripts/run_gauntlet_redaction_qualification.py   --output-dir "$ARTIFACT_ROOT/gauntlet-redaction"
python3 scripts/run_lobehub_permission_qualification.py   --output-dir "$ARTIFACT_ROOT/lobehub-permission"
python3 scripts/run_nanobot_authority_qualification.py   --output-dir "$ARTIFACT_ROOT/nanobot-authority"
python3 scripts/run_wandr_evidence_qualification.py   --output-dir "$ARTIFACT_ROOT/wandr"
python3 scripts/run_codebase_memory_qualification.py   --output-dir "$ARTIFACT_ROOT/codebase-memory"
python3 scripts/run_crawl4ai_rag_qualification.py   --output-dir "$ARTIFACT_ROOT/crawl4ai-rag"
python3 scripts/security_scan.py --json > "$ARTIFACT_ROOT/security-scan.json"

python3 - "$ARTIFACT_ROOT" <<'PY_CHECKS'
import json
import sys
from pathlib import Path

root = Path(sys.argv[1])
expected = {
    "quorum/plugin-eval.json": "observatory-live-quorum-evidence",
    "serf-policy/plugin-eval.json": "serf-sandbox-network-fail-closed",
    "serf-approval/plugin-eval.json": "serf-ask-defer-fail-closed",
    "gauntlet-redaction/plugin-eval.json": "gauntlet-prewrite-secret-redaction",
    "lobehub-permission/plugin-eval.json": "lobehub-connector-permission-fail-closed",
    "nanobot-authority/plugin-eval.json": "nanobot-single-execution-authority",
}
for relative, check_id in expected.items():
    path = root / relative
    payload = json.loads(path.read_text(encoding="utf-8"))
    checks = {item["id"]: item for item in payload.get("checks", [])}
    check = checks.get(check_id)
    if check is None or check.get("status") != "pass":
        raise SystemExit(f"required check failed: {check_id}: {check!r}")
print(json.dumps({"checks": sorted(expected.values()), "status": "pass"}, sort_keys=True))
PY_CHECKS

(
  cd "$ARTIFACT_ROOT"
  find . -type f ! -name SHA256SUMS -printf '%P\n' | sort | while IFS= read -r file; do
    sha256sum "$file"
  done > SHA256SUMS
  sha256sum --check SHA256SUMS
)

echo "GOVERNED_CONTRACTS_PASS"
