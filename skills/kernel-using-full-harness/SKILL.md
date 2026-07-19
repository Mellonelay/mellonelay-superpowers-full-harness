---
name: kernel-using-full-harness
description: Mandatory entry router for the Mellonelay Superpowers Full Harness. Classifies response mode, creates an intent contract, validates capability selection, and routes to the smallest sufficient skill graph.
---
# Using the Full Harness

1. Classify the request as `minimal`, `iteration`, or `full`.
2. For `iteration` and `full`, create an Intent Contract and binary Ideal State Criteria (ISC) with `kernel-intent-contract`.
3. Check user/project instructions, available tools, the complete `catalog/skills.json`, `catalog/ownership.json`, the active profile, and `catalog/skill-graph.json`.
4. Perform two-pass selection: semantic candidate discovery across all 53 descriptions, then deterministic prerequisite/profile/manual-only/order expansion with `scripts/skill_router.py`.
5. Use Graphify before broad codebase scans when a graph is available.
6. Route reasoning/design to Dexi skills; implementation to canonical Superpowers; UI work to Stitch; static harness/config checks to Agnix; behavior proof to Quorum.
7. Route observability, read coverage, drift, research intent, and mutation-gate work to the Agent Behavior Observatory stack before claiming completion.
8. Use the Agent Security Lab only by explicit user invocation or approval.
9. Activate the minimum sufficient route. Evaluating all metadata does not authorize loading or invoking all skills.
10. In `full` mode, write `work/<id>/SKILL_ROUTE.json`; require a zero-exit `scripts/skill_router.py validate-route` result before the first consequential action and after any route-changing event.
11. Completion requires evidence attached to every mandatory ISC. Every whole-scope claim requires a coverage ledger and zero-exit `scripts/verify_read_coverage.py`. Run drift checkpoints at phase transitions and before completion.
12. Stop closed when the graph is stale, cyclic, incomplete, profile-invalid, requests an unapproved manual-only skill, or omits a mandatory dependency/gate.

Authority: project/user policy > hard tool policy > core kernel > specialist packs > execution workflows.
