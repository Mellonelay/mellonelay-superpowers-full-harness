---
name: kernel-capability-router
description: Selects the smallest sufficient capability graph based on intent, risk, phase, context cost, tool availability, and required evidence.
---
# Capability Router

## Inputs

- request and current phase
- mode: `minimal`, `iteration`, or `full`
- active profile
- `catalog/skills.json`
- `catalog/skill-graph.json`
- `catalog/ownership.json`
- available tools and required proof classes
- explicit approvals for manual-only capabilities

## Routing Algorithm

1. Inspect all installed catalog descriptions and produce a provisional candidate set.
2. Validate every candidate ID against the catalog and graph.
3. Add the mandatory entry chain: `using-superpowers` → `kernel-using-full-harness` → `kernel-capability-router`.
4. Add `kernel-intent-contract` for `iteration` and `full`.
5. Recursively expand each candidate's `requires` edges.
6. At completion stage, recursively expand `completion_gates`.
7. Enforce profile membership and reject unapproved `manual_only` nodes.
8. Topologically order the selected graph using dependency edges and the graph's phase order.
9. Reject cycles, unknown references, stale catalog coverage, and routes that include unrelated skills without a recorded reason.
10. Record selected and excluded capabilities. For `full`, persist and mechanically validate the route before consequential action.

Use `scripts/skill_router.py suggest` only as deterministic lexical assistance; semantic candidate selection still evaluates the complete catalog. Use `compile` to expand and order the route. Use `validate-route` to prove the artifact matches the current graph.

Exact syntax: `python3 scripts/skill_router.py suggest --request "$REQUEST" --profile engineering`, followed by `python3 scripts/skill_router.py compile --request "$REQUEST" --use-suggestions --mode <mode> --profile <profile> --stage <stage>`. The request is never the command name.

## Canonical Owners

Graphify = repository intelligence; Superpowers = engineering execution; Agnix = static harness compliance; Quorum = behavior assurance; Stitch = visual UI; policy hooks/runtime = execution permission.

Use the Agent Behavior Observatory when routing needs mission recovery, read-coverage proof, drift detection, research-intent preservation, claim verification, or content-mutation approval. Keep it as an orchestrator, not a replacement for Graphify, Agnix, Quorum, Superpowers, or policy enforcement.

## Fail-Closed Conditions

Block full-mode execution when:

- the graph does not cover exactly the installed catalog;
- a dependency or completion gate is unknown;
- the route contains a cycle;
- the selected profile does not authorize a node;
- a manual-only node lacks explicit approval;
- the route artifact no longer matches the current graph digest;
- mandatory entry, intent, verification, or adjudication nodes are missing.
