---
name: mellonelay-task-routing
description: Default router for the Mellonelay Superpowers full harness. Use at the start of any non-trivial task in this repository to pick the right specialist skill and to understand how the Devin skill layer relates to the repo's own deterministic skill router. Use when unsure which procedure applies.
---
# Mellonelay Task Routing

Start here for non-trivial work in this repository, then hand off to a specialist.

## Two skill layers
- `.agents/skills/` (this directory): Devin-discoverable skills — thin, repository-specific procedures for how Devin should operate in *this* fork.
- Root `skills/`: the harness's 52 Codex skills, packaged for the Codex portal. They are the authoritative behavior-shaping content and are enumerated in `catalog/skills.json` and wired in `catalog/skill-graph.json`. The deterministic router (`scripts/skill_router.py`) selects a dependency-closed chain over that graph — it does **not** scan `.agents/skills/`. Do not restructure or reword root skills without eval evidence (see `CLAUDE.md`).

## Roadmap lock
- For phase planning or fullstack app-builder work, read `docs/ROADMAP.md` and `docs/architecture/APP_BUILDER_WORKFLOW.md`, then validate the matching contracts in `catalog/`.
- Do not reorder phases or substitute orchestration-framework adoption for the active Phase 4 skill sequence.

## Route by intent
- Investigating / understanding the repo → `mellonelay-repository-investigation`.
- About to open a PR, or need to know what "green" means → `mellonelay-test-before-pr`.
- Releasing / packaging the plugin (Agnix, Quorum, phase 11 gate) → `mellonelay-plugin-release`.
- Any Cloudflare interaction → `mellonelay-cloudflare-readonly` (read-only first).
- Reviewing or selecting external Vibe-registry specialists → `mellonelay-external-skill-audit`.

## Ground rules
- `AGENTS.md` is the authoritative project policy; `CLAUDE.md` adapts it to contribution workflow. Where they appear to differ, `AGENTS.md` wins.
- Work on a feature branch off `main` and open a PR targeting `main` (never `dev`). See `AGENTS.md` "Branch and PR policy".
- Label proof class explicitly (graph structure, static compliance, implementation tests, behavioral evaluation, security, permission enforcement). Graph/enumeration is not semantic proof.
