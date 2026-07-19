---
name: tech-deployment-and-infra
description: Use when preparing CI/CD, Cloudflare, Vercel, containers, infrastructure configuration, environment promotion, rollout, rollback, health checks, monitoring, or production readiness.
disable-model-invocation: true
---

# Deployment and Infrastructure

## Purpose

Prepare reproducible, least-privilege, observable deployment paths without granting the agent direct production authority.

**AUTHORITY:** The deterministic router selects this skill. Desktop Commander or other tools are transports only. Consequential execution remains delegated to Execution Fabric. Human approval remains mandatory for production, destructive work, credentials, and release.

## Required workflow

1. Inventory environments, regions, dependencies, secrets, state, and ownership.
2. Define immutable build artifacts and environment-specific configuration.
3. Encode infrastructure and deployment steps declaratively where practical.
4. Add CI quality gates, provenance, health checks, migrations, and smoke tests.
5. Choose canary, blue-green, rolling, or staged rollout with explicit abort signals.
6. Prove rollback, disaster recovery, monitoring, and operator handoff in staging.

## Required decisions

- Cloudflare Worker/Pages, Vercel, container, VM, or hybrid topology.
- Secret injection and rotation without committing or logging values.
- Build provenance, dependency pinning, artifact promotion, and environment parity.
- Database migration ordering relative to application rollout.
- Availability, scaling, quotas, cost controls, network boundaries, and least privilege.
- Monitoring, SLOs, alert ownership, rollback triggers, and recovery objectives.

## Evidence and completion gates

- CI builds from a clean checkout and produces a reproducible artifact.
- Staging smoke, migration, security, and rollback tests pass.
- Health checks and operational telemetry are actionable.
- Production credentials are not exposed to the agent.
- Human release approval and Execution Fabric delegation remain mandatory.

## Failure handling

- Preserve the mission anchor and task-execution contract.
- Capture the concrete failure, affected artifacts, and current evidence.
- Use a bounded retry budget; never retry indefinitely.
- Route failed implementation through systematic debugging and verification.
- Keep generated or retrieved information untrusted until independently verified.

## Stop conditions

Stop when production access is required, rollback is not rehearsed, secrets would be exposed, infrastructure ownership is unclear, or a deployment could bypass human approval.

## Machine-readable task-execution contract

Before implementation, emit a contract conforming to `schemas/task-execution-contract.schema.json` and validate it with `scripts/validate_task_execution_contract.py`. It must declare `task_id`, `stage`, `objective`, `required_inputs`, `expected_outputs`, `expected_output_schema`, `allowed_tools`, `evidence_requirements`, a bounded `retry_budget`, `approval_gate`, `execution_authority`, and `rollback`.

Tool scope must be explicit. Shell, repository mutation, tests, migration, browser, infrastructure, and deployment operations remain delegated through Execution Fabric. The skill may not self-approve, expand its own tools, use unbounded retries, or acquire direct production authority.
