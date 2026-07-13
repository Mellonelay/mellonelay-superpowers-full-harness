# Phase 7 Implementation Plan

## Authorized deliverables

1. Append-only, hash-chained deterministic workflow state machine.
2. Fail-closed mutation approval gate with exact operation and target matching.
3. Typed evidence contracts that prohibit proof-class substitution.
4. Scoped Graphify routing with explicit budgets and structural-proof limits.
5. Durable recovery from a verified mission anchor, checkpoint, and transition journal.
6. Independent invariant-to-evidence adjudication.
7. CLI, schemas, regression tests, architecture documentation, and future package wiring.

## Authority boundary

The implementation is additive and optional. It does not replace Superpowers, Graphify, Agnix, Quorum, existing skills, or external policy. It is not activated as a host-level hook and is not deployed. Merge, deployment, release, tagging, architecture replacement, and production activation remain separately gated.

## Verification strategy

- Unit tests for each component.
- End-to-end state/approval/verification/adjudication sequence.
- Schema validation against generated runtime records.
- Existing observatory, smoke, shell, package, and harness gates.
- Graphify update and scoped graph query after code changes.
