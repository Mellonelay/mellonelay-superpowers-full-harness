# Fullstack App-Builder Workflow

The machine-readable contract is `catalog/app-builder-workflow.json`. This document explains how the final workflow is assembled without importing CrewAI or MetaGPT as runtimes.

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
- expected structured outputs;
- explicitly allowed tools;
- evidence requirements;
- finite retry budget;
- approval gate;
- Execution Fabric as execution authority;
- rollback procedure.

The contract must fail closed when tools are unrestricted, retries are unbounded, output is undefined, self-approval is requested, or production authority is assigned directly to an agent.

## Current Phase 4 execution

Only the Phase 4 implementation lane is active:

```text
branch from current main
→ persist intent, mission anchor, and deterministic route
→ write failing tests
→ implement one bounded skill or integration unit
→ Graphify structural impact analysis
→ Agnix static validation
→ routing, Observatory, package, and security validation
→ draft PR
→ complete technical review
→ human merge decision
```

The next unit is `tech-data-and-persistence`. Red-team, browser, second-brain, and durable-loop runtime work remain scheduled in their locked later phases.

## Completion rule

Green CI is necessary but not sufficient. Completion requires expected artifacts, implementation evidence, independent review, explicit remaining-risk disclosure, and human approval at the repository or production boundary.
