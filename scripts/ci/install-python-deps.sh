#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
python3 -m pip install --disable-pip-version-check --requirement "$ROOT/requirements-observatory.txt"
python3 - <<'PY'
from importlib.metadata import version
print("jsonschema", version("jsonschema"))
print("referencing", version("referencing"))
PY
