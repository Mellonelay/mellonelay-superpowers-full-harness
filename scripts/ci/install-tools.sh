#!/usr/bin/env bash
set -euo pipefail

GRAPHIFY_VERSION="${GRAPHIFY_VERSION:-0.9.13}"
AGNIX_VERSION="${AGNIX_VERSION:-0.37.5}"
INSTALL_AGNIX="${INSTALL_AGNIX:-1}"
TOOLS_DIR="${TOOLS_DIR:-$HOME/.cache/observatory-tools}"
BIN_DIR="${BIN_DIR:-$HOME/.local/bin}"

case "$INSTALL_AGNIX" in
  0|1) ;;
  *)
    echo "INSTALL_AGNIX must be 0 or 1" >&2
    exit 2
    ;;
esac

mkdir -p "$TOOLS_DIR" "$BIN_DIR"
python3 -m venv "$TOOLS_DIR/graphify"
"$TOOLS_DIR/graphify/bin/python" -m pip install --disable-pip-version-check \
  "graphifyy==$GRAPHIFY_VERSION"
ln -sfn "$TOOLS_DIR/graphify/bin/graphify" "$BIN_DIR/graphify"

if [[ "$INSTALL_AGNIX" == "1" ]]; then
  npm install --silent --no-audit --no-fund --prefix "$TOOLS_DIR/agnix" \
    "agnix@$AGNIX_VERSION"
  ln -sfn "$TOOLS_DIR/agnix/node_modules/.bin/agnix" "$BIN_DIR/agnix"
fi

export PATH="$BIN_DIR:$PATH"
graphify --version
if [[ "$INSTALL_AGNIX" == "1" ]]; then
  agnix --version
fi
