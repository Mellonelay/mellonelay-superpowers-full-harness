# Fullstack App-Builder Workflow

The end-to-end machine-readable workflow is `catalog/app-builder-workflow.json`; the Phase 4-only artifact gate is `catalog/app-builder-sop.json`. This document explains how the final workflow is assembled without importing CrewAI or MetaGPT as runtimes.

## Control model

```text
mission
→ intent and mission anchor
→ authoritative-source plan
→ product and system architecture
→ typed task contracts
→ backend
→ data and persistence
→ frontend
→ deployment preparation
→ integrated verification
→ defensive red team (Phase 5)
→ browser verification (Phase 6)
→ second-brain recording (Phase 7)
→ durable autonomous loop (Phase 8)
→ mandatory human approval
→ Execution Fabric release
```

A later stage cannot begin until its required artifacts exist and validate. This is the useful MetaGPT SOP pattern. Every executable unit also has a bounded, structured task contract. This is the useful CrewAI task/flow pattern.

## Task-execution contract

Every implementation task must declare:

- task and stage identifiers;
- objective and required input artifacts;
- expected structured outputs and an explicit output schema;
- explicitly allowed tools;
- evidence requirements;
- finite retry budget;
- approval gate;
- Execution Fabric as execution authority;
- rollback procedure.

The contract must fail closed when tools are unrestricted, retries are unbounded, output is undefined, self-approval is requested, or production authority is assigned directly to an agent.

## Implemented execution model

The Phase 4 compiler consumes the deterministic route, verifies required artifacts and evidence digests, enforces stage retry ceilings and checkpoints, requires human approval before any production transition, and never grants production execution. `scripts/validate_task_execution_contract.py` rejects unrestricted tools, missing output schemas, absent upstream artifacts, self-approval, direct production tools, undefined migration rollback, and webhook work without idempotency evidence.

Phases 5–9 extend the same authority model through authorized defensive red-team review, source-linked browser verification, read-only second-brain composition, a hash-chained durable loop, and a release-hardening decision gate. Execution Fabric remains the sole consequential executor; Quorum and humans remain completion authorities.

## Test and evaluation coverage

Dedicated Observatory tests cover missing research, architecture-before-requirements, failed-test repair routing, retry exhaustion, production blocking, duplicate-webhook idempotency, migration rollback, frontend build failure, unauthorized tool expansion, and human-gated deployment. Nine tracked skill suites plus two cross-cutting app-builder suites provide behavioral evaluation inputs.

## Completion rule

Green CI is necessary but not sufficient. Completion requires expected artifacts, implementation evidence, independent review, explicit remaining-risk disclosure, and human approval at the repository or production boundary.
