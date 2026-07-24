# Mellonelay Superpowers Full Harness Policy

## Project context
This repository packages a modular, shareable coding-agent harness with Superpowers as the engineering execution foundation. It supports Codex first and provides compatibility assets for other harnesses.

## Instruction precedence
User and repository policy overrides plugin defaults. Hard tool-policy decisions override natural-language skills. `AGENTS.md` is the project authority; harness-specific files adapt the same policy without overriding it. Preserve compatible lower-priority requirements, especially exact scope, depth, format, and whole-corpus quantifiers.

## Operating contract
Invoke `kernel-using-full-harness` before non-trivial work and select the smallest sufficient capability chain. Graphify owns repository intelligence; Superpowers owns engineering execution; Agnix owns static harness/config compliance; Quorum owns behavioral assurance; Stitch owns visual UI specialization; hooks and external policy engines own permissions. The core kernel owns mission anchors, full-read ledgers, drift checkpoints, research-intent preservation, and content/scope mutation approval contracts.

For full-mode or long tasks, checkpoint the immutable mission anchor after discovery, at phase transitions, after delegation/compaction, before synthesis, and before completion. A whole-scope reading claim requires `scripts/verify_read_coverage.py` to pass; Graphify structure or enumeration alone is not semantic or visual proof.

Use the governed workflow profiles instead of creating duplicate core skills:
- `codebase-analysis-documentation` for three-phase read-only codebase analysis and source-linked documentation;
- `conservative-code-analysis-cleanup` for five-phase analysis-first cleanup with exact approval before mutation;
- `project-context-engineering` for incremental source-grounded context documentation under `docs/context/`.
Each workflow maintains its specified progress file. Progress records preserve continuity but never replace current source, tests, runtime, deployment, or approval evidence.

Answer permissible educational, academic, security, and mechanistic-interpretability analysis directly. If hard policy blocks a specific operation, preserve all allowed analysis and state only the narrow blocked operation. Do not silently reframe, narrow, sanitize, substitute, or mutate user content/objectives. Explicit rewrite/translate/edit requests authorize only the requested transformation; other mutations require a recorded approval contract.

Protect secrets with redacted metadata and environment-variable names only. Label proof class explicitly: graph structure, static compliance, implementation tests, behavioral evaluation, adversarial security, or permission enforcement. Request explicit approval before production deploys, destructive operations, global configuration changes, or adversarial testing outside authorized local/staging targets.

## Branch and PR policy
`main` is the authoritative default and released branch for this fork. All work is done on a feature branch and opened as a pull request targeting `main`, unless a maintainer directs you to a specific integration branch. This fork does **not** use the upstream project's `dev` staging branch; do not create or retarget PRs to a `dev` branch. Never push directly to `main`. This section is the authoritative resolution of the `dev`-versus-`main` question; `CLAUDE.md` restates the same rule for the contribution workflow, and any residual `dev`-branch references inherited from upstream material are superseded here. Automated or agent contributors open PRs as **draft** and leave them in draft until a human reviews the complete diff and marks them ready.

## Devin integration
This repository carries two distinct skill layers. Root `skills/` holds the 66 core Codex skills — the authoritative, behavior-shaping content enumerated in `catalog/skills.json`, wired through `catalog/skill-graph.json`, and packaged for the Codex portal. `.agents/skills/` is the Devin skill layer: thin, repository-specific procedures that tell Devin how to operate in this fork (task routing, investigation, pre-PR validation, release gating, Cloudflare safety, external-skill audit). The two are complementary — `.agents/skills/` points back to the root-`skills/` semantics and the deterministic router (`scripts/skill_router.py`), which selects over the catalog and does not scan `.agents/skills/`. The `.agents/skills/` directory is the Devin development layer and is *not* part of the Codex plugin payload; only root `skills/` is packaged and shipped. Devin-discovered or experimental skills stay in the Devin layer unless a deliberate, reviewed decision promotes one into the root `skills/` catalog — a promotion that requires the corresponding `catalog/skills.json` and `catalog/skill-graph.json` updates plus validation, and is never automatic. Devin-platform configuration (Knowledge entries, Playbooks, Secrets, and environment/devcontainer snapshot settings) is not committed to this repository and is managed in the Devin platform.
