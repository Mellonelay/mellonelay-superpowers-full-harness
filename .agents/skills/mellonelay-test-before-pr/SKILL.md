---
name: mellonelay-test-before-pr
description: Enumerate and run the Mellonelay harness's actual validation commands before opening any PR. Use before creating or updating a pull request in this repository, since package.json has no scripts block and the real entrypoints are Python and shell scripts.
---
# Mellonelay Test Before PR

`package.json` has **no** `scripts` block. Do not rely on `npm run`; run the real entrypoints directly and report exit codes.

## One-time setup
Observatory/routing scripts require `jsonschema==4.26.0` (Draft202012Validator):
```bash
pip install -r requirements-observatory.txt
```

## Validation surface (run and record exit codes)
```bash
python3 scripts/skill_router.py validate-graph        # expect DETERMINISTIC_SKILL_ROUTING_PASS / valid:true
bash tests/routing/run-tests.sh                       # router + external-router unit tests
python3 scripts/validate_harness.py                   # skills/schemas integrity
bash tests/observatory/run-tests.sh                   # DURABLE_OBSERVATORY_RUNTIME_PASS
python3 scripts/validate_observatory_package.py <archive>   # takes an archive argument
python3 scripts/verify_read_coverage.py <ledger>           # takes a read-coverage ledger argument
```
See `README.md` → "Quick validation" for the full marker list.

## External / environment prerequisites (report, do not fake)
- `agnix . --format json` — Agnix is EXTERNAL and not in `package.json`; if absent, report as an unmet prerequisite.
- `graphify update . --no-cluster` — Graphify is EXTERNAL and not in `package.json`.
- `pre-commit` is **not runnable as-is**: `.pre-commit-config.yaml` invokes `uv --project evals ...`, but `evals/` has no `pyproject.toml`/uv project in the tree.

## Before the PR
Complete every section of `.github/PULL_REQUEST_TEMPLATE.md`. Report the exact commands run and their exit codes; mark any command you could not run (missing external tool) as an unmet prerequisite rather than claiming a pass.
