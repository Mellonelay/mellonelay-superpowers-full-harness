#!/usr/bin/env bash
set -euo pipefail

sudo apt-get update
sudo apt-get install -y --no-install-recommends shellcheck jq zip unzip
sudo rm -rf /var/lib/apt/lists/*

bash scripts/ci/install-python-deps.sh
bash scripts/ci/install-tools.sh
export PATH="$HOME/.local/bin:$PATH"

{
  echo ''
  echo '# Hybrid Durable Observatory tools'
  printf '%s\n' "export PATH=\"\$HOME/.local/bin:\$PATH\""
} >> "$HOME/.bashrc"

bash scripts/ci/validate-cleanroom.sh
