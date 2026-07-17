# Codex Package Readiness Implementation Plan

> **For agentic workers:** Use `executing-plans` task-by-task.

**Goal:** Produce a validated Codex release-candidate branch with governed external routing and deterministic packaging.

**Architecture:** Keep core graph compilation unchanged. Add a canonical external
router command that validates the core route before delegating to a version-bound
selector. Package an explicit runtime allowlist and qualify without installation.

**Constraints:** Exact base `1fbeb44f4e53eb386a66016fc7a9d681c7e64e5c`;
51 core skills; 257 governed external records; no merge, release, tag, install,
deploy, share, activation, global configuration change, or unapproved red team.

### Task 1: Intent, design, isolation, and baseline

- [x] Create and hash the mission anchor, INTENT, ISC, and skill route.
- [x] Validate the 51-node skill graph and query Graphify.
- [x] Create the exact-base isolated branch worktree.
- [x] Capture environment and known package baseline failures.
- [x] Create an isolated Python environment and rerun Observatory baseline.

### Task 2: Version-bound external routing

Files: `schemas/external-skill-approval.schema.json`,
`schemas/external-skill-route.schema.json`,
`scripts/select_external_specialist.py`, `scripts/skill_router.py`,
routing and external-registry tests.

- [x] Write and record failing integration/approval tests.
- [x] Bind approval to core route, registry, policy, query, source, and body.
- [x] Add lifecycle-state and stale-binding denials.
- [x] Add canonical `skill_router.py external` with core-route validation.
- [x] Update the Vibe pilot and CI qualification callers.
- [x] Run focused routing tests GREEN.

### Task 3: Manifest and version surfaces

Files: plugin/marketplace manifests, explicit-invocation skill metadata,
`.version-bump.json`, native Codex manifest test.

- [x] Record the failing release-candidate manifest test.
- [x] Read and reconcile the complete official plugin/skill guides and three Notion pages.
- [x] Keep only `plugin.json` under `.codex-plugin/` and omit unused hooks.
- [x] Use a local `./` repo marketplace source.
- [x] Move manual-only Codex policy to `agents/openai.yaml`.
- [x] Synchronize declared versions at `0.3.0-rc.1`.
- [x] Run official plugin-creator and native manifest validation GREEN.

### Task 4: Runtime package payload and docs

Files: package script/test, package validator, README,
`docs/CODEX_INSTALLATION_GUIDE.md`, superseded Phase 9 guide.

- [x] Record payload omissions with failing package tests.
- [x] Define an explicit runtime allowlist and source exclusions.
- [x] Add deterministic repeat-build and disposable-extraction assertions.
- [x] Repair current operator and governed-routing documentation.
- [ ] Commit the candidate so ref-based packaging sees the exact payload.
- [ ] Run ZIP/tar package and disposable qualification GREEN.

### Task 5: Full qualification

- [ ] Run harness, Observatory, routing, manifest, package, and smoke suites.
- [ ] Run shell lint, security scan, release gate, registry, and schema checks.
- [ ] Run Graphify update and structural verifiers; exclude tool-version noise.
- [ ] Run Agnix generic/Codex and classify warnings.
- [ ] Run Plugin Eval-compatible metrics.
- [ ] Build twice from the same clean commit and compare SHA-256.
- [ ] Run disposable authenticated Codex CLI behavior checks without installation.
- [ ] Compile and validate the completion-stage skill route.

### Task 6: Reversible branch publication and exact-head audits

- [ ] Verify diff, ancestry, mission drift, and every mandatory ISC.
- [ ] Push only `phase11/codex-package-readiness`.
- [ ] Confirm GitHub branch head and same-head Actions.
- [ ] Trigger controlled Jules for the exact final head and verify its report.
- [ ] Record claim/evidence adjudication and stop before PR/merge/release/install.
