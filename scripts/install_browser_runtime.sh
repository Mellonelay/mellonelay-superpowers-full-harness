#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
RUNTIME="$ROOT/runtime/browser_executor"
export PLAYWRIGHT_BROWSERS_PATH="${PLAYWRIGHT_BROWSERS_PATH:-$HOME/pw-browsers}"
cd "$RUNTIME"
npm ci
npx playwright install --with-deps chromium
node -e "import('playwright').then(() => console.log('PLAYWRIGHT_PACKAGE_OK'))"
printf 'PLAYWRIGHT_BROWSERS_PATH=%s\n' "$PLAYWRIGHT_BROWSERS_PATH"
printf 'BROWSER_RUNTIME_INSTALL_PASS\n'
