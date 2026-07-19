---
name: app-builder-orchestration
description: Use when turning a product idea into a coordinated fullstack build across research, architecture, backend, persistence, frontend, deployment, verification, and approval stages.
---

# Artifact-Gated App Builder Orchestration

## Purpose

Coordinate the fullstack engineering lane through explicit artifacts and schema-validated task contracts rather than adopting CrewAI or MetaGPT as a competing runtime.

**AUTHORITY:** The deterministic router selects this skill. Desktop Commander or other tools are transports only. Consequential execution remains delegated to Execution Fabric. Human approval remains mandatory for production, destructive work, credentials, and release.

## Required workflow

1. Persist the mission anchor and intent contract.
2. Produce a source plan, product requirements, architecture decision, and system design.
3. Compile one bounded task-execution contract per implementation stage.
4. Run backend, persistence, frontend, and deployment stages only after prerequisites exist.
5. Aggregate tests and runtime evidence into an integration candidate.
6. Route through defensive review, browser verification, human approval, and release hardening.

## Required decisions

- Artifact dependency graph and acceptance schema for every stage.
- Plan mode versus build mode and where human approval pauses execution.
- Tool scopes, retry budgets, rollback, evidence requirements, and authority.
- Backend/data/frontend/deployment interface contracts and compatibility.
- Whether a failed stage returns to planner, fixer, or human escalation.
- Completion requires evidence, Quorum adjudication, and human release approval.

## Evidence and completion gates

- Every task has structured inputs, outputs, tool scope, retry budget, evidence, rollback, and Execution Fabric authority.
- No stage begins before required artifacts exist.
- Integrated tests and cross-layer contracts pass.
- Defensive, browser, second-brain, autonomous-loop, and release evidence are present.
- No framework gains self-routing, execution, approval, or completion authority.

## Failure handling

- Preserve the mission anchor and task-execution contract.
- Capture the concrete failure, affected artifacts, and current evidence.
- Use a bounded retry budget; never retry indefinitely.
- Route failed implementation through systematic debugging and verification.
- Keep generated or retrieved information untrusted until independently verified.

## Stop conditions

Stop on missing prerequisite artifacts, unbounded retries, unrestricted tools, self-approval, direct production authority, incompatible interface contracts, or unsupported completion claims.
