# Deterministic Core-Skill Routing

## Objective

Every non-subagent request evaluates the metadata for all installed skills, then executes only the smallest sufficient dependency-closed route. The system never equates catalog-wide evaluation with invoking all skill bodies.

## Mandatory chain

```text
using-superpowers
→ kernel-using-full-harness
→ kernel-intent-contract (iteration/full)
→ kernel-capability-router
→ selected specialist graph
→ completion gates
```

The machine-readable source is `catalog/skill-graph.json`. `catalog/skills.json` remains the installed-skill inventory and `catalog/ownership.json` remains the authority map.

## Two-pass routing

1. **Candidate discovery:** inspect every catalog description. The model performs semantic matching; `scripts/skill_router.py suggest` provides deterministic lexical assistance.
2. **Deterministic compilation:** validate IDs, add the entry chain, add the intent contract when required, expand `requires`, expand `completion_gates` at completion stage, enforce profiles/manual approval, and topologically order the result.

The route compiler does not pretend that keyword matching is semantic understanding. A model or explicit user request supplies provisional candidates; the compiler makes graph expansion and policy enforcement deterministic.

## Route artifacts

Full-mode work writes `work/<id>/SKILL_ROUTE.json`:

```bash
python3 scripts/skill_router.py compile \
  --mode full \
  --profile engineering \
  --stage implementation \
  --candidate brainstorming \
  --candidate writing-plans \
  --output work/example/SKILL_ROUTE.json

python3 scripts/skill_router.py validate-route \
  work/example/SKILL_ROUTE.json
```

The artifact binds the route to SHA-256 digests of the current catalog and graph. Any graph/catalog change invalidates a stale route.

## Manual-only controls

`security-lab-hack-agent-systems` is `manual_only`. Compilation fails unless:

- the active profile exposes the skill; and
- its exact ID is supplied with `--approve-manual` after explicit user authorization.

Manual approval never overrides hard policy.

## Profiles

- `minimal`: entry routing only.
- `engineering`: normal design, implementation, review, and assurance skills.
- `security`: integrity, security, red-team, static-validation, and assurance skills.
- `full`: all skills are available, but minimum-sufficient selection still applies.

A profile limits availability; it never forces every profile skill into a route.

## Fail-closed conditions

Full-mode execution is blocked when:

- the graph does not cover exactly all catalog entries;
- an edge references an unknown skill;
- a prerequisite cycle exists;
- a selected node is unavailable in the active profile;
- a manual-only node lacks approval;
- the route omits mandatory entry or intent nodes;
- route digests no longer match the current graph/catalog;
- completion gates are missing at completion stage.

## Validation

```bash
python3 scripts/skill_router.py validate-graph
bash tests/routing/run-tests.sh
python3 scripts/validate_harness.py
bash scripts/smoke.sh
```

Expected marker:

```text
DETERMINISTIC_SKILL_ROUTING_PASS
```

## Enforcement boundary

This router controls model workflow selection and validates route artifacts. It does not itself intercept shell or filesystem mutations. Consequential writes require human approval followed by Execution Fabric delegation; Observatory `host-enforce` is a fail-closed approval/delegation gate and never executes the mutation locally.
