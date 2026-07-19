---
name: mellonelay-plugin-release
description: Agnix / Quorum / phase-11 release-gate procedure for packaging the Mellonelay Superpowers full harness as a Codex plugin. Use when preparing a release, bumping the plugin version, or asserting release readiness.
triggers: ["user"]
---
# Mellonelay Plugin Release

Release readiness is a multi-system gate. Do not claim readiness from any single check.

## Order of operations
1. **Validate the harness** (see `mellonelay-test-before-pr`): `skill_router.py validate-graph`, `tests/routing/run-tests.sh`, `validate_harness.py`, `tests/observatory/run-tests.sh`. All must pass first.
2. **Static compliance — Agnix.** `agnix . --format json` (config in `.agnix.toml`). Errors block readiness; classify warnings against policy. Agnix is an EXTERNAL tool not declared in `package.json` — if unavailable, stop and report it as an unmet prerequisite; do not substitute another check.
3. **Behavioral assurance — Quorum.** Run the applicable qualification scripts (e.g. `scripts/run_phase11_live_quorum.py`) per `catalog/phase11-release-gate.json`. Quorum owns behavioral assurance; a static pass is not a behavioral pass.
4. **Phase 11 release gate.** `bash scripts/ci/run-governed-contracts.sh` plus the Serf attestation and Vibe registry workflows; together they form the consolidated multi-system compliance/integrity gate.
5. **Package.** `bash scripts/package-codex-plugin.sh` produces the rootless Codex archive; validate it with `python3 scripts/validate_observatory_package.py <archive>`.

## Rules
- Version lives in `package.json` and `.agents/plugins/marketplace.json`; keep them consistent (`.version-bump.json` / `scripts/bump-version.sh`).
- Request explicit approval before any production deploy or destructive/global-config operation.
- Report each stage's proof class separately (static compliance vs. behavioral evaluation vs. packaging integrity).
