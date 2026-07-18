# Devin Onboarding — Mellonelay Superpowers Full Harness

This document inventories the **actual** command and validation surface of this
repository for Devin (and any agent) onboarding. `package.json` intentionally has
**no `scripts` block**, so there is no `npm run <task>`: the real entrypoints are
Python and shell scripts invoked directly. Use this page instead of guessing task
names.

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
| `python3 scripts/skill_router.py validate-graph` | Validate the 51-skill catalog + dependency graph | Prints `DETERMINISTIC_SKILL_ROUTING_PASS`; reads `catalog/skills.json` and `catalog/skill-graph.json` |
| `bash tests/routing/run-tests.sh` | Router + external-router unit tests | `tests/routing/test_skill_router.py`, `test_external_router.py` |
| `python3 scripts/validate_harness.py` | Skills/schemas integrity check | Reports skill and schema counts, errors |
| `bash tests/observatory/run-tests.sh` | Durable Observatory runtime tests | Emits `DURABLE_OBSERVATORY_RUNTIME_PASS` markers |
| `python3 scripts/validate_observatory_package.py <archive>` | Validate a packaged Observatory/Codex archive | Requires an `archive` path argument |
| `python3 scripts/verify_read_coverage.py <ledger>` | Verify a whole-scope read-coverage claim | Requires a `ledger` path argument |

See `README.md` → "Quick validation" for the full list of expected PASS markers
(`DETERMINISTIC_SKILL_ROUTING_PASS`, `AGENT_BEHAVIOR_OBSERVATORY_PASS`,
`READ_COVERAGE_VERIFIER_PASS`, `DURABLE_OBSERVATORY_RUNTIME_PASS`, …).

The `scripts/` directory also contains release/qualification entrypoints used by
the phase-11 release gate (e.g. `verify_phase11_release_gate.py`,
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

## Branch / PR policy for agents

Work on a feature branch off `main` and open a **draft** PR targeting `main`
(never `dev`). See `AGENTS.md` → "Branch and PR policy" for the authoritative
rule and `.github/PULL_REQUEST_TEMPLATE.md` for the required PR sections.

## Out of scope for this repository (configure in the Devin platform)

These cannot be committed as repo files and must be configured in the Devin
platform by a human: Devin **Knowledge** entries, **Playbooks**, **Secrets**, and
**environment / devcontainer snapshot** configuration.
