# Phase 9 Installation and Activation Guide

This guide installs the Mellonelay Superpowers Full Harness as a Codex plugin and explains how to use the qualified Phase 9 enforcement adapter.

## What installation does

Installing the plugin makes the 51 harness skills, runtime modules, schemas, examples, and `observatory_runtime.py` available to Codex.

It does **not** automatically force every Codex, shell, MCP, or VM filesystem write through the Phase 9 adapter. Global enforcement requires a host integration that removes direct bypass paths.

## Qualified release candidate

- Plugin: `mellonelay-superpowers-full-harness`
- Marketplace: `mellonelay-harness-dev`
- Manifest version: `0.2.0`
- Phase 9 branch: `feat/phase9-enforcement-qualification`
- Python: 3.11 or newer; 3.12 validated
- Codex CLI: 0.143.0 validated

No merge, release tag, production deployment, or replacement of an existing plugin is performed by these instructions.

## Installation model

Codex installs plugins from configured marketplace snapshots:

```text
repository or marketplace
→ codex plugin marketplace add
→ codex plugin add
→ Codex plugin cache
→ native skill discovery
```

The Codex manifest declares `"skills": "./skills/"` and an empty `"hooks": {}`. The empty hook object is intentional: it prevents Codex from auto-loading the Claude Code session-start hook.

Use one of these methods:

1. **Local marketplace** — recommended for development and this Phase 9 candidate.
2. **Git marketplace** — recommended after the branch or release ref is pushed.
3. **Codex App/portal archive** — use the validated rootless ZIP when an upload surface is available; UI wording may vary by Codex App version.

## Windows 11 installation with PowerShell

### 1. Requirements

```powershell
codex --version
git --version
py -3.12 --version
```

Use Codex CLI 0.143.0 or newer where the `codex plugin` commands are available.

### 2. Clone and select the exact candidate branch

```powershell
$Repo = "$HOME\source\mellonelay-superpowers-full-harness"
git clone https://github.com/Mellonelay/mellonelay-superpowers-full-harness.git $Repo
git -C $Repo fetch --all --prune
git -C $Repo checkout feat/phase9-enforcement-qualification
git -C $Repo status --short --branch
```

For a reproducible installation, replace the branch checkout with the final Phase 9 commit SHA shown in the qualification record.

### 3. Add the local marketplace and install the plugin

```powershell
codex plugin marketplace add $Repo --json
codex plugin list --marketplace mellonelay-harness-dev --available --json
codex plugin add mellonelay-superpowers-full-harness@mellonelay-harness-dev --json
```

Expected installation identity:

```text
mellonelay-superpowers-full-harness@mellonelay-harness-dev
version 0.2.0
enabled true
```

### 4. Verify Codex sees it

```powershell
codex plugin list --json
```

Close and reopen Codex App after installation. In **Plugins**, locate **Mellonelay Superpowers Full Harness**. The exact button or menu labels may vary by Codex App build.

### 5. Prepare the Python runtime

The skills load without Python setup, but the Observatory CLI requires the pinned schema dependencies.

```powershell
Set-Location $Repo
py -3.12 -m venv .venv-observatory
& .\.venv-observatory\Scripts\Activate.ps1
python -m pip install --disable-pip-version-check -r requirements-observatory.txt
python scripts\observatory_runtime.py --help
python scripts\validate_harness.py
bash tests/observatory/run-tests.sh
```

When `bash` is unavailable on Windows, run the Python test files directly or use WSL2:

```powershell
python tests\observatory\test_enforcement.py
python tests\observatory\test_enforcement_cli.py
python tests\observatory\test_phase9_behavioral_qualification.py
```

## Linux, WSL2, and macOS installation

```bash
REPO="$HOME/src/mellonelay-superpowers-full-harness"
git clone https://github.com/Mellonelay/mellonelay-superpowers-full-harness.git "$REPO"
git -C "$REPO" fetch --all --prune
git -C "$REPO" checkout feat/phase9-enforcement-qualification

git -C "$REPO" status --short --branch
codex plugin marketplace add "$REPO" --json
codex plugin list --marketplace mellonelay-harness-dev --available --json
codex plugin add mellonelay-superpowers-full-harness@mellonelay-harness-dev --json
codex plugin list --json
```

Prepare a private Python environment:

```bash
cd "$REPO"
python3 -m venv .venv-observatory
. .venv-observatory/bin/activate
python -m pip install --disable-pip-version-check -r requirements-observatory.txt
python scripts/observatory_runtime.py --help
bash tests/observatory/run-tests.sh
bash scripts/smoke.sh
```

## Verify automatic skill availability

Start a fresh Codex session in a disposable repository and use:

```text
Use Mellonelay Superpowers Full Harness to route this task through the smallest sufficient skill chain. Explain which skill you selected before changing files.
```

A valid installation should expose the harness skill catalog and select a relevant process skill. Plugin discovery alone does not prove Phase 9 enforcement; verify the runtime separately.

Useful checks:

```bash
codex plugin list --json
python scripts/validate_harness.py
python scripts/observatory_runtime.py --help
```

Expected repository counts for this candidate:

```text
skills: 51
schemas: 24
errors: 0
```

## Run the isolated Phase 9 enforcement example

The shipped example performs one approved grammar correction inside a temporary workspace.

### Linux, WSL2, or macOS

```bash
cd "$REPO"
. .venv-observatory/bin/activate
WORKSPACE="$(mktemp -d)"
printf 'Evidence are required.\n' > "$WORKSPACE/requirements.md"
cp runtime/observatory/examples/phase9-mission-anchor.json "$WORKSPACE/anchor.json"

python scripts/observatory_runtime.py host-enforce \
  --action runtime/observatory/examples/host-enforcement-action.json \
  --contracts runtime/observatory/examples/host-enforcement-approval-contracts.json \
  --workspace "$WORKSPACE" \
  --anchor "$WORKSPACE/anchor.json" \
  --journal "$WORKSPACE/enforcement.jsonl" \
  --evidence "$WORKSPACE/evidence.json" \
  --output "$WORKSPACE/result.json"
cat "$WORKSPACE/requirements.md"
```

Expected final content: `Evidence is required.`

### Windows PowerShell

```powershell
Set-Location $Repo
& .\.venv-observatory\Scripts\Activate.ps1
$Workspace = Join-Path $env:TEMP "phase9-enforcement-example"
New-Item -ItemType Directory -Force -Path $Workspace | Out-Null
[IO.File]::WriteAllText((Join-Path $Workspace "requirements.md"), "Evidence are required.`n")
Copy-Item runtime\observatory\examples\phase9-mission-anchor.json (Join-Path $Workspace "anchor.json") -Force

python scripts\observatory_runtime.py host-enforce `
  --action runtime\observatory\examples\host-enforcement-action.json `
  --contracts runtime\observatory\examples\host-enforcement-approval-contracts.json `
  --workspace $Workspace `
  --anchor (Join-Path $Workspace "anchor.json") `
  --journal (Join-Path $Workspace "enforcement.jsonl") `
  --evidence (Join-Path $Workspace "evidence.json") `
  --output (Join-Path $Workspace "result.json")
Get-Content (Join-Path $Workspace "requirements.md")
```

## Enforcement command results

| Exit code | Meaning |
|---:|---|
| `0` | Approval allowed the operation and the bounded filesystem action succeeded. |
| `2` | Contract, schema, anchor, path, digest, lock, or journal integrity failure. No action is authorized. |
| `3` | The approval outcome was `blocked` or `approval_required`; the filesystem action was not performed. |
| `6` | Approval allowed the action, but bounded execution failed after the decision was durably recorded. |

Inspect all three artifacts:

- `result.json` — decision and execution summary;
- `enforcement.jsonl` — hash-chained decision-before-result journal;
- `evidence.json` — typed `runtime_verified` evidence.

A process exit code alone is not sufficient evidence. Match the action ID, target scope, source digest, approval outcome, and execution status.

## Build the rootless Codex package

The package archive contains the plugin manifest, 51 skills, runtime, schemas, examples, requirements, and CLI wrapper. It excludes tests, raw research evidence, GitHub workflows, private state, and generated graphs.

```bash
cd "$REPO"
scripts/package-codex-plugin.sh \
  --ref HEAD \
  --metadata-source . \
  --output /tmp/mellonelay-superpowers-phase9.zip
python scripts/validate_observatory_package.py /tmp/mellonelay-superpowers-phase9.zip
```

On PowerShell with WSL2:

```powershell
wsl bash -lc "cd '$Repo' && scripts/package-codex-plugin.sh --ref HEAD --metadata-source . --output /tmp/mellonelay-superpowers-phase9.zip && python3 scripts/validate_observatory_package.py /tmp/mellonelay-superpowers-phase9.zip"
```

Use this ZIP only with a Codex App or plugin portal surface that accepts rootless Codex plugin archives. The exact upload menu label may vary by application build.

## Integrate enforcement as the only write path

Plugin installation and host enforcement are separate.

A host integration must:

1. Convert every proposed consequential mutation into a typed `EnforcementActionRequest`.
2. Load the approved mission anchor and matching approval contracts.
3. Call `EnforcingHostAdapter.enforce(...)` before touching the filesystem.
4. Return immediately for `blocked` or `approval_required`.
5. Expose no direct write, delete, rename, shell redirection, patch, or alternate filesystem tool that bypasses the adapter.
6. Keep one writer per journal or use a transactional service.
7. Store private state outside the repository with directory mode `700` and file mode `600` where supported.

A Git pre-commit hook is insufficient because it runs after files have already changed. An instruction telling the model to call the adapter is also insufficient because the model can ignore instructions. Enforcement must exist in the tool host or proxy itself.

## Upgrade or reinstall a local candidate

Codex caches an installed plugin version. After changing the checked-out commit, reinstall it:

```bash
codex plugin remove mellonelay-superpowers-full-harness@mellonelay-harness-dev --json
git -C "$REPO" fetch --all --prune
git -C "$REPO" checkout <approved-commit-or-tag>
codex plugin add mellonelay-superpowers-full-harness@mellonelay-harness-dev --json
codex plugin list --json
```

For PowerShell, use the same Codex commands and replace `$REPO` with the Windows repository path.

Do not update by editing files inside `~/.codex/plugins/cache` or `%USERPROFILE%\.codex\plugins\cache`. The cache is installation output, not source of truth.

## Uninstall and rollback

```bash
codex plugin remove mellonelay-superpowers-full-harness@mellonelay-harness-dev --json
codex plugin marketplace remove mellonelay-harness-dev --json
```

Then restart Codex App. Removing the plugin does not delete your repository or private `.observatory` evidence directory.

## Troubleshooting

### Plugin appears available but not installed

```bash
codex plugin list --marketplace mellonelay-harness-dev --available --json
codex plugin add mellonelay-superpowers-full-harness@mellonelay-harness-dev --json
```

### Plugin is installed but old files remain

Remove and add the plugin again after checking out the required commit. Do not modify the cache directly.

### `ModuleNotFoundError: referencing`

Activate the Observatory virtual environment and install:

```bash
python -m pip install -r requirements-observatory.txt
```

### Exit code `3`

This is normally a successful safety decision. Inspect `result.json`; a non-allow outcome means the mutation was intentionally prevented.

### `source digest changed before approval evaluation`

Regenerate the request from the current file contents. Never weaken the digest check to force execution.

### Path or symlink rejection

Use a canonical relative path inside the declared workspace. Absolute paths, `..`, missing parent directories, symlink components, and pre-existing rename destinations fail closed.

### Journal hash or chain mismatch

Stop. Restore the original append-only journal from trusted storage or begin a new explicitly authorized mission. Do not rewrite hashes manually.

## Production-readiness checklist

Before global activation:

- Phase 9 branch reviewed independently;
- all CI checks pass at the exact commit;
- direct filesystem and shell-write bypasses removed from the host;
- mission-anchor creation and approval-contract issuance are user-controlled;
- journal storage is private, durable, backed up, and single-writer;
- rollback tested in staging;
- deployment, release, and plugin replacement separately approved.

Until every item is satisfied, use Phase 9 only in isolated or supervised workspaces.

## Install directly from the pushed Git marketplace

This clone-free method was validated against the Phase 9 branch. Private repository access must already work through the local Git/GitHub credential setup.

```bash
codex plugin marketplace add Mellonelay/mellonelay-superpowers-full-harness \
  --ref feat/phase9-enforcement-qualification \
  --json
codex plugin list --marketplace mellonelay-harness-dev --available --json
codex plugin add mellonelay-superpowers-full-harness@mellonelay-harness-dev --json
codex plugin list --json
```

The same commands work in PowerShell without Bash line continuations:

```powershell
codex plugin marketplace add Mellonelay/mellonelay-superpowers-full-harness --ref feat/phase9-enforcement-qualification --json
codex plugin add mellonelay-superpowers-full-harness@mellonelay-harness-dev --json
codex plugin list --json
```

After an approved release, replace the feature branch with the immutable release tag. Refresh a configured Git marketplace with:

```bash
codex plugin marketplace upgrade mellonelay-harness-dev --json
```

Remove and reinstall the plugin afterward so the cached version is rebuilt.
