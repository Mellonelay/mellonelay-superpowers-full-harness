#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
export PATH="$HOME/.local/bin:$PATH"
cd "$ROOT"

python3 - <<'PY'
from importlib.metadata import version
assert version("jsonschema") == "4.26.0"
assert version("referencing") == "0.37.0"
print("OBSERVATORY_PYTHON_DEPENDENCIES_PASS")
PY

python3 scripts/validate_harness.py
bash tests/observatory/run-tests.sh
bash scripts/smoke.sh
bash scripts/lint-shell.sh \
  .devcontainer/post-create.sh \
  scripts/ci/install-python-deps.sh \
  scripts/ci/install-tools.sh \
  scripts/ci/validate-cleanroom.sh \
  scripts/package-codex-plugin.sh
python3 scripts/security_scan.py

graphify update . --no-cluster
python3 scripts/verify_observatory_graph.py graphify-out/graph.json
agnix --target codex --format json . | tee /tmp/observatory-agnix.json
printf 'AGNIX_CLEANROOM_PASS\n'

ARCHIVE=/tmp/mellonelay-observatory-cleanroom.zip
scripts/package-codex-plugin.sh --allow-dirty --ref HEAD \
  --metadata-source . --output "$ARCHIVE"
python3 scripts/validate_observatory_package.py "$ARCHIVE"
git diff --check
printf 'OBSERVATORY_CLEANROOM_PASS\n'
