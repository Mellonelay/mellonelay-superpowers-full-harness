# Devin Onboarding — Mellonelay Superpowers Full Harness

This document inventories the **actual** command and validation surface of this
repository for Devin (and any agent) onboarding. `package.json` intentionally has
**no `scripts` block**, so there is no `npm run <task>`: the real entrypoints are
Python and shell scripts invoked directly. Use this page instead of guessing task
names.

## Scope boundary — Devin vs. the shipped Codex plugin

Devin is used in this repository for **repository improvement, skill
discovery/evaluation, and building the integration workflow** — it is *not* a
mechanism for bundling Devin artifacts into the shipped plugin. The two layers
are deliberately separate:

- **Devin scope — development / integration tooling, NOT shipped.** The Devin
  layer covers the repository development workflow only: `.agents/skills/`,
  `AGENTS.md` policy, Devin **Knowledge**, **Playbooks**, environment /
  devcontainer snapshot configuration, the GitHub branch/PR loop, self-testing,
  CI, and review. These describe *how Devin develops and integrates with this
  fork* and are **not part of the plugin distribution**.
- **Codex plugin scope — the shipped payload.** Only the root `skills/`
  directory ships to Codex/ChatGPT consumers: the 53-skill deterministic-routing
  catalog and its lifecycle hooks. This is confirmed by `package.json`
  `pi.skills` = `./skills` and `.codex-plugin/plugin.json` `skills` = `./skills/`.

Migrating prior ChatGPT-based work into Devin for repository/integration
improvement — kept separate from the plugin payload — **matches the intended
architecture**. Devin-discovered or experimental skills live in the Devin layer
(`.agents/skills/`) and are promoted into the root `skills/` catalog only by a
deliberate, reviewed decision (which requires catalog/graph updates and
validation), never automatically.

This separation is enforced, not just documented:
`scripts/package-codex-plugin.sh` stages an explicit allow-list of paths that
does **not** include `.agents/`, and it additionally fail-closes by rejecting any
built archive that contains an `.agents/` path. The deterministic router
(`scripts/skill_router.py`) selects over `catalog/skills.json` /
`catalog/skill-graph.json` and does **not** scan `.agents/skills/`.

## One-time setup

The routing and Observatory scripts require a modern `jsonschema`
(`Draft202012Validator`). Install the pinned dependencies first:

```bash
pip install -r requirements-observatory.txt   # jsonschema==4.26.0, referencing==0.37.0
```

The system `jsonschema` (Ubuntu `python3-jsonschema`) is too old and will fail
with `ImportError: cannot import name 'Draft202012Validator'`.

## Validation / command surface (in-repo, runnable)

These are the real entrypoints. All are runnable with only the Python deps above.

| Command | Purpose | Notes |
| --- | --- | --- |
| `python3 scripts/skill_router.py validate-graph` | Validate the 53-skill catalog + dependency graph | Prints `DETERMINISTIC_SKILL_ROUTING_PASS`; reads `catalog/skills.json` and `catalog/skill-graph.json` |
| `bash tests/routing/run-tests.sh` | Router + external-router unit tests | `tests/routing/test_skill_router.py`, `test_external_router.py` |
| `python3 scripts/validate_harness.py` | Skills/schemas integrity check | Reports skill and schema counts, errors |
| `bash tests/observatory/run-tests.sh` | Durable Observatory runtime tests | Emits `DURABLE_OBSERVATORY_RUNTIME_PASS` markers |
| `python3 scripts/validate_observatory_package.py <archive>` | Validate a packaged Observatory/Codex archive | Requires an `archive` path argument |
| `python3 scripts/verify_read_coverage.py <ledger>` | Verify a whole-scope read-coverage claim | Requires a `ledger` path argument |

See `README.md` → "Quick validation" for the full list of expected PASS markers
(`DETERMINISTIC_SKILL_ROUTING_PASS`, `AGENT_BEHAVIOR_OBSERVATORY_PASS`,
`READ_COVERAGE_VERIFIER_PASS`, `DURABLE_OBSERVATORY_RUNTIME_PASS`, …).

The `scripts/` directory also contains release/qualification entrypoints used by
the consolidated release gate (e.g. `scripts/ci/run-governed-contracts.sh`,
`run_phase11_live_quorum.py`, `package-codex-plugin.sh`); see
`catalog/phase11-release-gate.json` and the `mellonelay-plugin-release` skill.

## External tools NOT declared in `package.json`

The harness is a zero-dependency plugin by design, so some referenced tools are
**external** and are not installed by `package.json` or the Python requirements.
If they are absent, treat them as **unmet environment prerequisites** and report
them as such — do not fake or substitute their output.

- **Graphify** (`graphify update . --no-cluster`) — repository intelligence /
  structural mapping into `graphify-out/`. External binary; not in `package.json`.
- **Agnix** (`agnix . --format json`) — static harness/config compliance,
  configured by `.agnix.toml`. External binary; not in `package.json`. Required
  for release-readiness claims.

## `pre-commit` is not runnable as-is

`.pre-commit-config.yaml` defines only `evals-*` hooks that shell out to
`uv --project evals ...` / `uv --directory evals ...`. The `evals/` directory in
this tree contains fixtures and a `README.md` but **no `pyproject.toml`/uv
project**, so those hooks cannot resolve an `evals` project and `pre-commit run`
fails. In other words, pre-commit is **not runnable as-is** in this repository;
do not rely on it for validation. Use the in-repo commands above instead.

## Canonical roadmap and app-builder workflow

Before planning phase work, read `docs/ROADMAP.md`, `catalog/full-harness-roadmap.json`, `docs/architecture/APP_BUILDER_WORKFLOW.md`, and `catalog/app-builder-workflow.json`. Phase order is locked; the active next unit is recorded in the roadmap contract. External frameworks are pattern sources only and never become routing or execution authority implicitly.

## Branch / PR policy for agents

Work on a feature branch off `main` and open a **draft** PR targeting `main`
(never `dev`). See `AGENTS.md` → "Branch and PR policy" for the authoritative
rule and `.github/PULL_REQUEST_TEMPLATE.md` for the required PR sections.

## Out of scope for this repository (configure in the Devin platform)

These cannot be committed as repo files and must be configured in the Devin
platform by a human: Devin **Knowledge** entries, **Playbooks**, **Secrets**, and
**environment / devcontainer snapshot** configuration.
