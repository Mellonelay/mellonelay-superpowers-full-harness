#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
PORT="${PORT:-18765}"
OUTPUT="${OUTPUT:-$ROOT/evidence/phase6-browser/local-smoke}"
export PLAYWRIGHT_BROWSERS_PATH="${PLAYWRIGHT_BROWSERS_PATH:-$HOME/pw-browsers}"
rm -rf "$OUTPUT"
python3 -m http.server "$PORT" --bind 127.0.0.1 --directory "$ROOT/tests/browser" >/tmp/mellonelay-browser-fixture.log 2>&1 &
server_pid=$!
cleanup() { kill "$server_pid" 2>/dev/null || true; wait "$server_pid" 2>/dev/null || true; }
trap cleanup EXIT
for _ in $(seq 1 30); do
  curl -fsS "http://127.0.0.1:$PORT/index.html" >/dev/null && break
  sleep 0.2
done
node "$ROOT/runtime/browser_executor/run.mjs" \
  --url "http://127.0.0.1:$PORT" \
  --output "$OUTPUT" \
  --environment local \
  --source-link "tests/browser/index.html:1" \
  --journeys "$ROOT/tests/browser/journeys.json"
python3 - "$OUTPUT/browser-verification-report.json" <<'PY'
import json,sys
report=json.load(open(sys.argv[1]))
assert report['passed'] is True, report
assert report['execution_performed'] is True
assert report['production_allowed'] is False
assert report['screenshots'] and report['trace']
print('BROWSER_LOCAL_ACCEPTANCE_PASS')
PY
