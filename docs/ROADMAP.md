# Mellonelay Full Harness Roadmap

This is the canonical implementation roadmap for the ultimate harness mission. It is mirrored in `catalog/full-harness-roadmap.json` and enforced by `tests/observatory/test_full_harness_roadmap.py`.

## Mission

Build a backend-strong autonomous software-engineering harness that can understand an idea, clarify it, research authoritative sources, design the product and architecture, implement frontend/backend/data/infrastructure, debug failures, verify behavior, perform authorized defensive red-team review, preserve memory, and stop at mandatory human approval boundaries.

The harness coordinates capability; it does not grant every subsystem authority. The deterministic router selects skills, Graphify supplies repository structure, Execution Fabric is the sole executor, Agnix validates harness configuration, Observatory and Quorum assess evidence, and a human remains final authority for merge, release, production mutation, credentials, and authorized adversarial testing.

## Locked phase order

| Phase | Scope | Status |
|---|---|---|
| 1 | Governance foundation and audit hardening | Complete |
| 2 | Read-only codebase-memory provider | Complete |
| 3 | Read-only web/RAG provider | Complete |
| 4 | Fullstack app-builder capabilities | Complete |
| 5 | Defensive red-team and governance hardening | Complete |
| 6 | Browser verification | Complete |
| 7 | Dedicated second-brain MCP composition and separate-repository handoff | Complete |
| 8 | Durable autonomous agent loop | Complete |
| 9 | Release reconciliation and hard-enforcement | Complete |

No agent may rename, reorder, replace, or start a later phase without explicit human approval.

## Phase 4 — Fullstack app builder

Phase 4 is implemented as a schema-validated, artifact-gated software-company lane without importing CrewAI or MetaGPT as runtimes.

1. `tech-backend-service-design` — complete.
2. `tech-data-and-persistence` — complete.
3. `tech-frontend-implementation` — complete.
4. `tech-deployment-and-infra` — complete.
5. `app-builder-orchestration` — complete.

The implementation includes `catalog/app-builder-sop.json`, `schemas/app-builder-sop.schema.json`, `schemas/task-execution-contract.schema.json`, `scripts/compile_app_builder_sop.py`, `scripts/validate_task_execution_contract.py`, the deterministic fullstack profile, dedicated Observatory tests, and tracked behavioral evaluation suites.

## Adopted upstream patterns

The project adopts patterns, not competing runtimes:

- MetaGPT: required artifacts gate downstream SOP stages.
- CrewAI: declarative flow/task contracts, structured outputs, bounded retries, and human feedback points.
- Frontman: live browser evidence linked back to source files in Phase 6.
- nanobot: persistent memory, MCP, and model-routing patterns in Phase 7.
- Looper: planner/reviewer/fixer/worker state-machine patterns and isolated worktrees in Phase 8.

CrewAI and MetaGPT are not dependencies and do not receive routing, execution, completion, or deployment authority.

## Immediate next action

Phases 7–9 are complete. Run the remaining integrated live campaigns in order: the Phase 4 end-to-end application benchmark, the authorized Phase 5 defensive red-team and remediation retest, and the Phase 6 benchmark-application browser campaign. Merge, tag, user-wide activation, and release remain human approval actions after those campaigns pass.

## Proposed Phase 10–11 extension

The next canonical operating phases are documented in
[Phase 10–11 Roadmap](PHASE10_PHASE11_ROADMAP.md).

This extension deliberately distinguishes the current 62-skill Full Harness
roadmap from the older frozen-plan artifacts under `evidence/phase10/` and the
historical Phase 11 remediation issues. It does not change
`catalog/full-harness-roadmap.json` or activate Phase 10 execution by itself.
Those machine-readable state changes require a reviewed implementation PR and
passing roadmap tests.

At this planning boundary:

- Phase 10 closes integrated live qualification gaps, Second Brain runtime
  proof, Execution Fabric attestation, and same-head evidence;
- Phase 11 governs release-candidate promotion, installation verification,
  authority invariants, continuity updates, and explicit human release gates.

<!-- MELLONELAY-CURRENT-STATE -->

## Canonical current state

- Core runtime skills: **62** from `catalog/skills.json` and `skills/`.
- Governed external Vibe records: **257** records; these are provenance/governance records, not installed runtime skill bodies.
- Graphify role: advisory repository intelligence only; it is not routing, execution, approval, or completion authority.
- Second Brain MCP role: memory/context/provenance only; it has no shell, deploy, routing, self-approval, or completion authority.
- Execution Fabric remains the sole consequential execution authority.
- Human/quorum gates remain mandatory for merge, release, deployment, destructive operations, credential use, and governance changes.
