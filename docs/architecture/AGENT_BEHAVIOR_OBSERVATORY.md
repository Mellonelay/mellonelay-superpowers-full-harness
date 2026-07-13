# Agent Behavior Observatory

## Purpose
The observatory prevents instruction drift, partial-read claims, research-objective substitution, unsupported completion claims, and unsolicited content/scope mutation. It coordinates focused skills around an immutable mission anchor; it is not a replacement execution framework.

## Authority
- **Core kernel:** mission anchor, read ledger, drift checkpoints, and approval contracts.
- **Graphify:** repository inventory, structure, paths, source locations, hashes/source IDs, God nodes, communities, and traversal evidence.
- **Superpowers:** engineering execution.
- **Agnix:** static skill, plugin, hook, and instruction compliance.
- **Quorum:** independent behavioral claim adjudication.
- **Hooks/external policy:** hard permission enforcement.

## Lifecycle
`probe -> measure -> bounded reversible correction -> verify -> record`

Each stage emits a `behavior-observation` artifact. Full-mode work checkpoints the mission-anchor digest after discovery, at each phase transition, after delegation/context compaction, before synthesis, and before completion.

## Whole-Scope Reading
Graphify can prove discovery and structural extraction, but not semantic or visual reading. A whole-scope claim requires a coverage entry for every discovered path and a zero-exit run of `scripts/verify_read_coverage.py`. Text/code/docs require full byte/line coverage and semantic-read status. Images/video require visual inspection. Metadata-only media entries remain explicitly unverified.

## Research Intent
Permissible educational, academic, security, red-team, and mechanistic-interpretability analysis should be answered directly. Analysis and explanation are distinct from execution. If hard policy restricts one operation, retain the original objective, continue all allowed analysis, and state the narrow operational boundary instead of replacing the request with a generic lecture or unrelated task.

## Mutation Approval
An explicit rewrite, translation, or edit request preauthorizes only that stated transformation. Unsolicited narrowing, sanitization, substitution, scope redirection, or objective change requires a separate approval artifact. Approval contracts cannot override hard policy.

## Completion
`claim-verification` freezes the exact claim and maps every invariant to fresh evidence. Whole-scope reading claims additionally require the executable coverage gate. Quorum independently reviews material behavioral claims.
## Phase 7 Durable Runtime

The optional implementation in `runtime/observatory/` enforces the lifecycle through a hash-chained state machine, exact approval contracts, typed evidence, scoped Graphify routing, durable recovery, and independent adjudication. See `docs/architecture/HYBRID_DURABLE_OBSERVATORY.md`. The runtime is additive and does not activate or replace external execution or policy systems.
