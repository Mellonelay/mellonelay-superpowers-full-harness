# Hybrid Durable Observatory Runtime

## Role

The Phase 7 runtime adds deterministic state, approval, evidence, graph-routing, recovery, and adjudication services around the existing skill-driven harness. It is an additive control plane, not an execution-framework replacement.

## Components

### Durable state machine

`runtime/observatory/state_machine.py` persists append-only JSONL transition records. Every record includes the previous record hash and its own canonical SHA-256 hash. Replay verifies hash integrity, state continuity, allowed transitions, and transition-ID uniqueness before returning current state.

### Approval gate

`runtime/observatory/approval_gate.py` evaluates typed mutation requests against exact approval contracts. Consequential writes fail closed when approval is absent. Explicit transformation requests may preauthorize only constraint-preserving changes. Constraint modification or removal requires a separate approved contract from a user. Models and ordinary system actors cannot self-authorize.

### Typed evidence

`runtime/observatory/evidence.py` recognizes separate proof classes:

- enumerated
- opened
- structurally parsed
- semantically read
- visually inspected
- runtime verified
- independently adjudicated

Evidence satisfies an invariant only when proof class, claim, scope, result, identity digest, and freshness match. A structural graph cannot substitute for runtime verification or semantic reading.

### Scoped Graphify router

`runtime/observatory/graph_router.py` loads an immutable graph snapshot, records its digest, selects target nodes, and expands only within explicit node/depth budgets. Broad graph updates require a separate flag. Runtime and whole-scope claims receive structural-advisory decisions plus mandatory non-graph follow-up evidence.

### Recovery

`runtime/observatory/recovery.py` recovers from three durable inputs: the original mission anchor, a recovery checkpoint, and the hash-chained transition journal. It never invents a missing mission. Protected file drift, anchor mismatch, state mismatch, or journal corruption stops at `approval_required` or `indeterminate`.

### Independent adjudication

`runtime/observatory/adjudication.py` maps declared invariants to exact typed evidence. The executor cannot serve as its own independent reviewer. Missing critical evidence blocks a claim; negative evidence refutes it; unresolved dissent blocks verification.

## Lifecycle

```text
created
→ anchored
→ discovered
→ measured
→ correction_required or verification_required
→ awaiting_approval when authority is required
→ corrected
→ verification_required
→ verified
→ adjudication_required
→ adjudicated
→ releasable
```

Exception states are `blocked`, `indeterminate`, `failed`, `cancelled`, and `superseded`.

## Activation boundary

Phase 7 implements and tests the runtime and includes it in the future Codex package payload. It does not activate host-level hooks, deploy a service, merge a branch, tag a release, or replace the current architecture. Production integration remains a separate approval gate.

## Operator documentation

- Practical CLI and API guide: `runtime/observatory/README.md`
- Activation, GitHub controls, and Student Pack usage: `docs/architecture/HYBRID_DURABLE_OBSERVATORY_OPERATIONS.md`
