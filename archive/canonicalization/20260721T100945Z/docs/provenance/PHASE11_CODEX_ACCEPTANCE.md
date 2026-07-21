# Phase 11 Codex Acceptance Report

Date: 2026-07-17  
Audited functional baseline: c7fa85b33449634b3798fe141bda4936653d8943  
Documentation update: this report is released with the current Phase 11 candidate branch.  
Purpose: record the historical Graphify, hooks, and automatic-routing acceptance decision at the 51-skill Phase 11 baseline.

> Historical baseline: this report records the 51-skill Phase 11 candidate. The current governed skill count is defined by `catalog/phase11-release-gate.json` and may be higher.

## Accepted release claim

The Mellonelay Superpowers Full Harness is a skills-only Codex/ChatGPT plugin candidate that provides **model-guided deterministic routing with governed external selection** after `using-superpowers` is invoked.

At that baseline, it included a schema-valid 51-skill capability graph, intent contract, mission anchor, route artifact, Graphify-informed repository-intelligence guidance, Agnix/Observatory/Quorum evidence layers, and governed external Vibe selection.

## Classification

```text
GRAPHIFY_INCLUDED=YES
GRAPHIFY_IN_PACKAGE=YES_AS_GUIDANCE_SKILL_AND_METADATA
GRAPHIFY_INFORMS_ROUTER=YES_DECLARATIVELY
GRAPHIFY_IS_ROUTING_AUTHORITY=NO

HOOKS_BUNDLED=NO
HOOKS_FIELD_VALID=YES
HOOKS_MODEL=NONE_FOR_CODEX_PACKAGE
HOOKS_ENFORCEMENT_SCOPE=NO_CODEX_EVENT_ENFORCEMENT

USING_SUPERPOWERS_BOOTSTRAPS_ROUTER=YES_AT_SKILL_CONTRACT_LEVEL
AUTOMATIC_SKILL_SELECTION=YES_AFTER_ROUTING_WORKFLOW_STARTS
MINIMUM_DEPENDENCY_CLOSED_ROUTE=YES
ROUTE_ARTIFACT_SCHEMA_VALID=YES
VIBE_EXTERNAL_BODIES_AUTO_LOAD=NO
ORIGINAL_AUTONOMOUS_SKILL_OS_SURVIVED=PARTIALLY
```

## Evidence summary

- `.codex-plugin/plugin.json` contains the skills declaration and omits `hooks`.
- The audited baseline package contained 51 skills, catalogs, profiles, router, schemas, policies, and governed external registry; it excludes `hooks/` and `graphify-out/`.
- `using-superpowers`, `kernel-using-full-harness`, and `kernel-capability-router` define the model-guided entry chain.
- `scripts/skill_router.py` compiles and validates minimum dependency-closed route artifacts.
- Graphify is repository-intelligence guidance and structural evidence, not route authority or a mechanical `skill_router.py` query.
- External Vibe records require version-bound approval and do not default-load source bodies.

## Limits accepted for this candidate

The candidate does **not** bundle Codex lifecycle hooks, force Codex session startup through `using-superpowers`, hard-enforce every Codex task by runtime hooks, mechanically query Graphify from `skill_router.py`, bundle a Graphify engine or graph snapshot, or install/auto-load external Vibe bodies.

The finding does not block installation under the accepted claim. It blocks only a claim of fully automatic, hard-enforced Codex runtime behavior.

## Operator usage

For meaningful work, start: **“Use using-superpowers to [goal], with [constraints and risk].”** The harness creates an intent contract and mission anchor, compiles the minimum dependency-closed route, then applies evidence, verification, and Quorum gates.

Run Graphify before broad repository-intelligence work when available. Treat it as structural evidence, not semantic proof or routing authority. Use a named specialist only as a deliberate override or when a manual-only skill requires explicit authorization.

## Post-release milestone

**Codex hard-enforcement / bootstrap integration** will investigate:

- supported Codex lifecycle hooks;
- plugin-bundled hooks trust/review flow;
- startup bootstrap options;
- explicit route-artifact enforcement before execution;
- an optional Graphify query adapter;
- a degraded-mode contract when Graphify is unavailable; and
- context-budget optimization for the authoritative core skills.

## Remaining gates

Package qualification and installation readiness are subject to the documented exact-head checks. Release/activation remains pending same-head GitHub checks, the exact-head Jules audit, and explicit approval for the consequential action.

## Limits accepted for this candidate

The candidate does **not** bundle Codex lifecycle hooks, force Codex session startup through `using-superpowers`, hard-enforce every Codex task by runtime hooks, mechanically query Graphify from `skill_router.py`, bundle a Graphify engine or graph snapshot, or install/auto-load external Vibe bodies.

The finding does not block installation under the accepted claim. It blocks only a claim of fully automatic, hard-enforced Codex runtime behavior.

## Operator usage

For meaningful work, start: **“Use using-superpowers to [goal], with [constraints and risk].”** The harness creates an intent contract and mission anchor, compiles the minimum dependency-closed route, then applies evidence, verification, and Quorum gates.

Run Graphify before broad repository-intelligence work when available. Treat it as structural evidence, not semantic proof or routing authority. Use a named specialist only as a deliberate override or when a manual-only skill requires explicit authorization.

## Post-release milestone

**Codex hard-enforcement / bootstrap integration** will investigate:

- supported Codex lifecycle hooks;
- plugin-bundled hooks trust/review flow;
- startup bootstrap options;
- explicit route-artifact enforcement before execution;
- an optional Graphify query adapter;
- a degraded-mode contract when Graphify is unavailable; and
- context-budget optimization for the authoritative core skills.

## Remaining gates

Package qualification and installation readiness are subject to the documented exact-head checks. Release/activation remains pending same-head GitHub checks, the exact-head Jules audit, and explicit approval for the consequential action.
