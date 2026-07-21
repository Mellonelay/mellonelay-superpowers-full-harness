#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
REPO_ROOT="$(cd "$SCRIPT_DIR/../.." && pwd)"
MARKETPLACE="$REPO_ROOT/.agents/plugins/marketplace.json"

python3 - "$MARKETPLACE" "$REPO_ROOT" <<'PY'
import json
import sys
from pathlib import Path

marketplace_path = Path(sys.argv[1])
repo_root = Path(sys.argv[2])

if not marketplace_path.exists():
    raise AssertionError(".agents/plugins/marketplace.json must exist")

marketplace = json.loads(marketplace_path.read_text(encoding="utf-8"))

def assert_equal(actual, expected, label):
    if actual != expected:
        raise AssertionError(f"{label}: expected {expected!r}, got {actual!r}")

assert_equal(marketplace.get("name"), "mellonelay-harness-dev", "marketplace name")
assert_equal(
    marketplace.get("interface", {}).get("displayName"),
    "Mellonelay Harness Dev",
    "marketplace display name",
)

plugins = marketplace.get("plugins")
if not isinstance(plugins, list):
    raise AssertionError("plugins must be a list")

matching_plugins = [plugin for plugin in plugins if plugin.get("name") == "mellonelay-superpowers-full-harness"]
assert_equal(len(matching_plugins), 1, "full harness plugin entry count")

plugin = matching_plugins[0]
assert_equal(plugin.get("source"), {"source": "local", "path": "./"}, "plugin source")
assert_equal(
    plugin.get("policy"),
    {"installation": "AVAILABLE", "authentication": "ON_INSTALL"},
    "plugin policy",
)
assert_equal(plugin.get("category"), "Developer Tools", "plugin category")
assert_equal(plugin.get("version"), "0.3.0-rc.2", "release-candidate version")

plugin_manifest = repo_root / ".codex-plugin" / "plugin.json"
if not plugin_manifest.exists():
    raise AssertionError(".codex-plugin/plugin.json must exist")

manifest = json.loads(plugin_manifest.read_text(encoding="utf-8"))
assert_equal(manifest.get("name"), plugin.get("name"), "plugin manifest name")
assert_equal(manifest.get("version"), plugin.get("version"), "plugin marketplace version")

# This plugin ships no Codex lifecycle hooks. The official structure reserves
# .codex-plugin/ for plugin.json, so an empty hook override is not packaged.
assert_equal("hooks" in manifest, False, "Codex manifest omits unused hooks")
manifest_entries = sorted(path.name for path in plugin_manifest.parent.iterdir())
assert_equal(manifest_entries, ["plugin.json"], ".codex-plugin contains only plugin.json")

print("Codex marketplace manifest looks good")
PY
