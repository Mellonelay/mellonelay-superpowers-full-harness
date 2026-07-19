---
name: release-reconciliation-hardening
description: Use when reconciling Phase 4–8 evidence into a final release decision, enforcing authority boundaries, rollback readiness, security closure, package integrity, and human approval.
disable-model-invocation: true
---

# Release Reconciliation and Hardening

## Purpose

Produce a trustworthy release candidate and hard-enforcement report without performing production deployment.

**AUTHORITY:** The deterministic router selects this skill. Desktop Commander or other tools are transports only. Consequential execution remains delegated to Execution Fabric. Human approval remains mandatory for production, destructive work, credentials, and release.

## Required workflow

1. Load exact mission, route, task contracts, phase evidence, approvals, and artifact digests.
2. Reconcile backend, data, frontend, deployment, security, browser, memory, and loop evidence.
3. Reject stale, duplicated, generated-only, contradictory, or wrong-proof-class evidence.
4. Verify package boundaries, provenance, single execution authority, rollback, and operational readiness.
5. Require Quorum adjudication and explicit human release approval.
6. Emit releasable or blocked decision; production action remains delegated separately.

## Required decisions

- Required evidence per phase and acceptable freshness.
- Open findings, dissent, waivers, and expiration.
- Artifact identity, provenance, signatures, dependencies, and reproducibility.
- Execution, routing, approval, completion, and deployment authorities.
- Rollback trigger, operator owner, recovery objective, and observability.
- Release notes and known limitations.

## Evidence and completion gates

- Phase 4–8 evidence is present and valid.
- Security findings are closed or explicitly blocked.
- Rollback and monitoring are ready.
- Execution Fabric remains sole execution authority.
- Quorum and human approval are present.
- The gate never deploys production itself.

## Failure handling

- Preserve the mission anchor and task-execution contract.
- Capture the concrete failure, affected artifacts, and current evidence.
- Use a bounded retry budget; never retry indefinitely.
- Route failed implementation through systematic debugging and verification.
- Keep generated or retrieved information untrusted until independently verified.

## Stop conditions

Stop when evidence is stale or contradictory, authority is ambiguous, security findings remain open, rollback is unavailable, package provenance fails, or human approval is missing.
