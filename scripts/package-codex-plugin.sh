#!/usr/bin/env bash
#
# Package the Superpowers Codex plugin as a rootless archive for portal upload.
#
# The Codex portal artifact is standalone. Source-controlled
# skills/*/agents/openai.yaml metadata is canonical. A prior official package
# may optionally seed metadata only for historical skills that lack a checked-in
# metadata file; it must never block promotion of a newly added skill.

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
REPO_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"

REF="HEAD"
OUTPUT=""
FORMAT=""
METADATA_SOURCE=""
ALLOW_DIRTY=0
KEEP_STAGE=0
SOURCE_MODE="ref"

usage() {
  cat <<'EOF'
Usage:
  scripts/package-codex-plugin.sh [options]

Options:
  --output PATH            Write archive to PATH.
                           Default: ../_tmp/sup-codex-packaging/superpowers-VERSION.zip
  --format FORMAT          Archive format: zip or tar.gz. Default: zip.
                           If --output ends in .zip, .tar.gz, or .tgz, that
                           extension is used when --format is omitted.
  --metadata-source PATH   Optional prior official package directory, .zip, or
                           .tar.gz. Used only as a fallback when a packaged skill
                           lacks checked-in agents/openai.yaml metadata.
                           Default: auto-detect a prior package under ../_tmp when present.
  --ref REF                Git ref to package. Default: HEAD.
  --worktree               Package the current working tree instead of a Git ref.
  --allow-dirty            Permit a dirty working tree. With --ref, the archive
                           still uses the ref; combine with --worktree to package
                           the reviewed current files.
  --keep-stage             Print and keep the temporary staging directory.
  -h, --help               Show this help.

The archive is rootless and includes the Codex manifest, operating policy,
catalogs, profiles, skills, runtime and integration policies, schemas, provenance,
external license metadata, evaluation cases, lifecycle hooks, MCP configuration,
root Python runtime/validation scripts, and current Codex operator documentation.
Tests, work products, other host manifests, generated graphs, external skill
bodies, and secrets are intentionally not shipped.
EOF
}

die() {
  echo "ERROR: $*" >&2
  exit 1
}

while [[ $# -gt 0 ]]; do
  case "$1" in
    --output)
      [[ $# -ge 2 ]] || die "--output requires a path"
      OUTPUT="$2"
      shift 2
      ;;
    --format)
      [[ $# -ge 2 ]] || die "--format requires a value"
      case "$2" in
        zip)
          FORMAT="zip"
          ;;
        tar.gz|tgz)
          FORMAT="tar.gz"
          ;;
        *)
          die "--format must be zip or tar.gz"
          ;;
      esac
      shift 2
      ;;
    --metadata-source)
      [[ $# -ge 2 ]] || die "--metadata-source requires a path"
      METADATA_SOURCE="$2"
      shift 2
      ;;
    --ref)
      [[ $# -ge 2 ]] || die "--ref requires a value"
      REF="$2"
      shift 2
      ;;
    --allow-dirty)
      ALLOW_DIRTY=1
      shift
      ;;
    --worktree)
      SOURCE_MODE="worktree"
      shift
      ;;
    --keep-stage)
      KEEP_STAGE=1
      shift
      ;;
    -h|--help)
      usage
      exit 0
      ;;
    *)
      echo "Unknown arg: $1" >&2
      usage >&2
      exit 2
      ;;
  esac
done

infer_format_from_output() {
  local output_path="$1"

  case "$output_path" in
    *.tar.gz|*.tgz)
      printf '%s\n' "tar.gz"
      ;;
    *.zip)
      printf '%s\n' "zip"
      ;;
    *)
      return 1
      ;;
  esac
}

if [[ -z "$FORMAT" ]]; then
  FORMAT="$(infer_format_from_output "$OUTPUT" || true)"
  if [[ -z "$FORMAT" ]]; then
    FORMAT="zip"
  fi
else
  output_format="$(infer_format_from_output "$OUTPUT" || true)"
  if [[ -n "$output_format" && "$output_format" != "$FORMAT" ]]; then
    die "--output extension does not match --format $FORMAT: $OUTPUT"
  fi
fi

command -v git >/dev/null || die "git not found in PATH"
command -v jq >/dev/null || die "jq not found in PATH"
command -v tar >/dev/null || die "tar not found in PATH"
command -v gzip >/dev/null || die "gzip not found in PATH"
command -v shasum >/dev/null || die "shasum not found in PATH"
command -v python3 >/dev/null || die "python3 not found in PATH"
if [[ "$FORMAT" == "zip" ]]; then
  command -v unzip >/dev/null || die "unzip not found in PATH"
fi

git -C "$REPO_ROOT" rev-parse --is-inside-work-tree >/dev/null 2>&1 ||
  die "repo root is not a git checkout: $REPO_ROOT"
if [[ "$SOURCE_MODE" == "ref" ]]; then
  git -C "$REPO_ROOT" rev-parse --verify "$REF^{commit}" >/dev/null ||
    die "git ref does not resolve to a commit: $REF"
fi

if [[ "$ALLOW_DIRTY" -ne 1 ]]; then
  dirty_status="$(git -C "$REPO_ROOT" status --porcelain --untracked-files=all)"
  if [[ -n "$dirty_status" ]]; then
    echo "Working tree has uncommitted changes:" >&2
    printf '%s\n' "$dirty_status" | sed 's/^/  /' >&2
    die "commit or stash changes first, or pass --allow-dirty to package $REF anyway"
  fi
fi

if [[ -z "$METADATA_SOURCE" ]]; then
  if [[ -d "$REPO_ROOT/../_tmp/sup-codex-packaging/superpowers" ]]; then
    METADATA_SOURCE="$REPO_ROOT/../_tmp/sup-codex-packaging/superpowers"
  elif [[ -f "$REPO_ROOT/../_tmp/sup-codex-packaging/superpowers.zip" ]]; then
    METADATA_SOURCE="$REPO_ROOT/../_tmp/sup-codex-packaging/superpowers.zip"
  elif [[ -f "$REPO_ROOT/../_tmp/sup-codex-packaging/superpowers.tar.gz" ]]; then
    METADATA_SOURCE="$REPO_ROOT/../_tmp/sup-codex-packaging/superpowers.tar.gz"
  fi
fi

WORK_DIR="$(mktemp -d "${TMPDIR:-/tmp}/superpowers-codex-package.XXXXXX")"
STAGE="$WORK_DIR/payload"
METADATA_WORK="$WORK_DIR/metadata"
ARCHIVE_LIST="$WORK_DIR/archive-list"

cleanup() {
  if [[ "$KEEP_STAGE" -eq 1 ]]; then
    echo "Keeping staging directory: $WORK_DIR" >&2
  else
    rm -rf "$WORK_DIR"
  fi
}
trap cleanup EXIT

mkdir -p "$STAGE" "$METADATA_WORK"

metadata_root_from_dir() {
  local candidate="$1"
  local nested

  if [[ -d "$candidate/skills" ]]; then
    printf '%s\n' "$candidate"
    return 0
  fi

  nested="$(find "$candidate" -mindepth 2 -maxdepth 2 -type d -name skills -print -quit)"
  if [[ -n "$nested" ]]; then
    dirname "$nested"
    return 0
  fi

  return 1
}

prepare_metadata_root() {
  local source="$1"
  local root

  if [[ -d "$source" ]]; then
    root="$(cd "$source" && pwd)"
  elif [[ -f "$source" ]]; then
    case "$source" in
      *.tar.gz|*.tgz)
        tar -xzf "$source" -C "$METADATA_WORK"
        root="$METADATA_WORK"
        ;;
      *.zip)
        command -v unzip >/dev/null || die "unzip not found in PATH"
        unzip -q "$source" -d "$METADATA_WORK"
        root="$METADATA_WORK"
        ;;
      *)
        die "metadata source must be a directory, .zip, or .tar.gz: $source"
        ;;
    esac
  else
    die "metadata source does not exist: $source"
  fi

  metadata_root_from_dir "$root" ||
    die "metadata source does not contain a skills/ directory: $source"
}

METADATA_ROOT=""
if [[ -n "$METADATA_SOURCE" ]]; then
  METADATA_ROOT="$(prepare_metadata_root "$METADATA_SOURCE")"
fi

PACKAGE_PATHS=(
  .agent-prompts
  .codex-plugin
  .mcp.json
  AGENTS.md
  CODE_OF_CONDUCT.md
  LICENSE
  README.md
  RELEASE-NOTES.md
  THIRD_PARTY_NOTICES.md
  requirements-observatory.txt
  ruff.toml
  scripts/agent
  scripts/observatory_runtime.py
  scripts/package-codex-plugin.sh
  scripts/skill_router.py
  scripts/select_external_specialist.py
  scripts/validate_harness.py
  scripts/validate_observatory_package.py
  docs/CODEX_INSTALLATION_GUIDE.md
  docs/OPENAI_SKILL_PLUGIN_CONTRACT.md
  docs/ROADMAP.md
  docs/architecture
  docs/workflows
  docs/templates
  docs/provenance
  assets
  catalog
  evals
  hooks
  profiles
  skills
  runtime
  schemas
  integrations
  external-skills/vibe
  provenance
)

while IFS= read -r script_path; do
  PACKAGE_PATHS+=("$script_path")
done < <(
  if [[ "$SOURCE_MODE" == "worktree" ]]; then
    find "$REPO_ROOT/scripts" -mindepth 1 -maxdepth 1 -type f |
      sed "s#^$REPO_ROOT/##"
  else
    git -C "$REPO_ROOT" ls-tree -r --name-only "$REF" -- scripts
  fi |
    grep -E '^scripts/[^/]+\.py$|^scripts/(smoke|lint-shell)\.sh$' |
    grep -vE '^scripts/(observatory_runtime|skill_router|select_external_specialist|validate_harness|validate_observatory_package)\.py$' |
    LC_ALL=C sort
)

if [[ "$SOURCE_MODE" == "worktree" ]]; then
  existing_paths=()
  for package_path in "${PACKAGE_PATHS[@]}"; do
    if [[ -e "$REPO_ROOT/$package_path" ]]; then
      existing_paths+=("$package_path")
    fi
  done
  (cd "$REPO_ROOT" && tar -cf - -- "${existing_paths[@]}") |
    tar -xf - -C "$STAGE"
else
  ref_paths=()
  for package_path in "${PACKAGE_PATHS[@]}"; do
    if git -C "$REPO_ROOT" cat-file -e "$REF:$package_path" 2>/dev/null; then
      ref_paths+=("$package_path")
    fi
  done
  git -C "$REPO_ROOT" archive --format=tar "$REF" -- "${ref_paths[@]}" |
    tar -xf - -C "$STAGE"
fi

# The Playwright/Axe executor is a VM-installed qualification runtime, not a
# portable skills-plugin payload. Keep the Python contracts and evidence
# normalizers, but exclude its npm project and browser dependencies.
rm -rf "$STAGE/runtime/browser_executor"
find "$STAGE" -type d -name __pycache__ -prune -exec rm -rf {} +
find "$STAGE" -type f \( -name '*.pyc' -o -name '*.pyo' \) -delete

VERSION="$(jq -r '.version // empty' "$STAGE/.codex-plugin/plugin.json")"
[[ -n "$VERSION" ]] || die "could not read version from .codex-plugin/plugin.json"

if [[ -z "$OUTPUT" ]]; then
  case "$FORMAT" in
    zip)
      OUTPUT="$REPO_ROOT/../_tmp/sup-codex-packaging/superpowers-$VERSION.zip"
      ;;
    tar.gz)
      OUTPUT="$REPO_ROOT/../_tmp/sup-codex-packaging/superpowers-$VERSION.tar.gz"
      ;;
  esac
fi
mkdir -p "$(dirname "$OUTPUT")"
OUTPUT="$(cd "$(dirname "$OUTPUT")" && pwd)/$(basename "$OUTPUT")"

missing_metadata=0
while IFS= read -r skill_dir; do
  skill_name="${skill_dir##*/}"
  staged_metadata="$skill_dir/agents/openai.yaml"
  seeded_metadata=""
  if [[ -n "$METADATA_ROOT" ]]; then
    seeded_metadata="$METADATA_ROOT/skills/$skill_name/agents/openai.yaml"
  fi

  # Checked-in metadata is canonical and allows a new skill to be packaged
  # before any prior official package could contain that skill.
  if [[ -f "$staged_metadata" ]]; then
    continue
  fi

  # Historical package fallback for older refs that did not check metadata in.
  if [[ -n "$seeded_metadata" && -f "$seeded_metadata" ]]; then
    mkdir -p "$skill_dir/agents"
    cp "$seeded_metadata" "$staged_metadata"
    continue
  fi

  echo "Missing OpenAI agent metadata for skill: $skill_name" >&2
  missing_metadata=1
done < <(find "$STAGE/skills" -mindepth 1 -maxdepth 1 -type d -print | sort)

if [[ "$missing_metadata" -ne 0 ]]; then
  die "metadata unavailable from both source control and prior package"
fi

# Normalize package permissions deterministically across source filesystems.
find "$STAGE" -type d -exec chmod 755 {} +
find "$STAGE" -type f -perm /111 -exec chmod 755 {} +
find "$STAGE" -type f ! -perm /111 -exec chmod 644 {} +

skill_count="$(find "$STAGE/skills" -mindepth 1 -maxdepth 1 -type d | wc -l | tr -d ' ')"
metadata_count="$(find "$STAGE/skills" -path '*/agents/openai.yaml' -type f | wc -l | tr -d ' ')"
[[ "$skill_count" == "$metadata_count" ]] ||
  die "metadata count mismatch: $metadata_count metadata files for $skill_count skills"

(
  cd "$STAGE"
  {
    find . -mindepth 1 -type d | sed 's#^\./##' | LC_ALL=C sort
    find . -mindepth 1 -type f | sed 's#^\./##' | LC_ALL=C sort
  } >"$ARCHIVE_LIST"
)

case "$FORMAT" in
  zip)
    archive_tmp="$WORK_DIR/package.zip"
    rm -f "$archive_tmp" "$OUTPUT"
    python3 - "$STAGE" "$ARCHIVE_LIST" "$archive_tmp" <<'PY'
from __future__ import annotations

import stat
import sys
import zipfile
from pathlib import Path

stage = Path(sys.argv[1])
archive_list = Path(sys.argv[2])
output = Path(sys.argv[3])

with zipfile.ZipFile(
    output,
    mode="w",
    compression=zipfile.ZIP_DEFLATED,
    compresslevel=9,
    strict_timestamps=True,
) as archive:
    for relative in archive_list.read_text(encoding="utf-8").splitlines():
        if not relative:
            continue
        source = stage / relative
        is_directory = source.is_dir()
        member_name = relative.rstrip("/") + ("/" if is_directory else "")
        info = zipfile.ZipInfo(member_name, date_time=(1980, 1, 1, 0, 0, 0))
        info.create_system = 3
        mode = 0o755 if is_directory or source.stat().st_mode & 0o111 else 0o644
        file_type = stat.S_IFDIR if is_directory else stat.S_IFREG
        info.external_attr = (file_type | mode) << 16
        if is_directory:
            info.external_attr |= 0x10
            info.compress_type = zipfile.ZIP_STORED
            archive.writestr(info, b"")
        else:
            info.compress_type = zipfile.ZIP_DEFLATED
            archive.writestr(
                info,
                source.read_bytes(),
                compress_type=zipfile.ZIP_DEFLATED,
                compresslevel=9,
            )
PY
    mv "$archive_tmp" "$OUTPUT"
    ;;
  tar.gz)
    # Match the prior official archive's deterministic tar entry metadata.
    TZ=UTC find "$STAGE" -exec touch -t 197001010000 {} +
    (
      cd "$STAGE"
      rm -f "$OUTPUT"
      COPYFILE_DISABLE=1 tar -cf - --no-recursion --format=ustar --owner=0 --group=0 --numeric-owner -T "$ARCHIVE_LIST" |
        gzip -9n >"$OUTPUT"
    )
    ;;
esac

if command -v xattr >/dev/null 2>&1; then
  xattr -c "$OUTPUT" 2>/dev/null || true
fi

case "$FORMAT" in
  zip)
    archive_paths="$(unzip -Z1 "$OUTPUT" | sed 's#/$##')"
    ;;
  tar.gz)
    archive_paths="$(tar -tzf "$OUTPUT")"
    ;;
esac

unexpected_paths="$(
  printf '%s\n' "$archive_paths" |
    grep -E '(^superpowers/|^\.agents/|^vendor/|package\.json$|^\.git|^\.github/|^\.pytest_cache|^\.ruff_cache|^tests/|^lib/|^\.claude|^\.cursor|^\.kimi|^\.opencode|^\.pi|^graphify-out/|^reports/|^work/|^CLAUDE\.md$|^GEMINI\.md$|^CHANGELOG\.md$|^external-skills/vibe/(bundled|skills)/)' || true
)"
if [[ -n "$unexpected_paths" ]]; then
  printf '%s\n' "$unexpected_paths" | sed 's/^/  /' >&2
  die "archive contains source-only paths"
fi

entry_count="$(printf '%s\n' "$archive_paths" | wc -l | tr -d ' ')"
checksum="$(shasum -a 256 "$OUTPUT" | awk '{print $1}')"

echo "Archive: $OUTPUT"
echo "Format:  $FORMAT"
echo "Version: $VERSION"
echo "Entries: $entry_count"
echo "Skills:  $skill_count"
echo "SHA-256: $checksum"
