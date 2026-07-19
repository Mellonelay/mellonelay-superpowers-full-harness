#!/usr/bin/env bash
set -euo pipefail

usage() {
  echo "Usage: $0 REPO_PATH WORKTREE_PATH FEATURE_BRANCH [BASE_BRANCH]" >&2
}

[[ $# -ge 3 && $# -le 4 ]] || { usage; exit 2; }
REPO="$1"
WORKTREE="$2"
FEATURE_BRANCH="$3"
BASE_BRANCH="${4:-main}"

[[ "$REPO" = /* && "$WORKTREE" = /* ]] || {
  echo "ERROR: repository and worktree paths must be absolute" >&2
  exit 2
}
[[ -d "$REPO/.git" || -f "$REPO/.git" ]] || {
  echo "ERROR: not a Git checkout: $REPO" >&2
  exit 2
}
[[ ! -e "$WORKTREE" ]] || {
  echo "ERROR: worktree path already exists: $WORKTREE" >&2
  exit 3
}

git -C "$REPO" remote get-url origin >/dev/null
printf 'SOURCE_STATUS_BEGIN\n'
git -C "$REPO" status --short --branch
printf 'SOURCE_STATUS_END\n'

git -C "$REPO" fetch origin "$BASE_BRANCH" --prune

git -C "$REPO" show-ref --verify --quiet "refs/heads/$FEATURE_BRANCH" && {
  echo "ERROR: local branch already exists: $FEATURE_BRANCH" >&2
  exit 4
}
git -C "$REPO" show-ref --verify --quiet "refs/remotes/origin/$FEATURE_BRANCH" && {
  echo "ERROR: remote branch already exists: $FEATURE_BRANCH" >&2
  exit 4
}
git -C "$REPO" rev-parse --verify "origin/$BASE_BRANCH^{commit}" >/dev/null || {
  echo "ERROR: origin/$BASE_BRANCH does not resolve" >&2
  exit 5
}

mkdir -p "$(dirname "$WORKTREE")"
git -C "$REPO" worktree add -b "$FEATURE_BRANCH" "$WORKTREE" "origin/$BASE_BRANCH"

printf 'HOST=%s\n' "$(hostname)"
printf 'REPOSITORY=%s\n' "$REPO"
printf 'WORKTREE=%s\n' "$WORKTREE"
printf 'BRANCH=%s\n' "$(git -C "$WORKTREE" branch --show-current)"
printf 'BASE=%s\n' "origin/$BASE_BRANCH"
printf 'HEAD=%s\n' "$(git -C "$WORKTREE" rev-parse HEAD)"
printf 'STATUS_BEGIN\n'
git -C "$WORKTREE" status --short --branch
printf 'STATUS_END\n'
