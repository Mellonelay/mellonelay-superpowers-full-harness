---
name: app-builder-orchestration
description: Use when turning a product idea, existing application, or historical implementation evidence into a coordinated full-stack build across source classification, requirements, architecture, backend, persistence, frontend, deployment, security, runtime verification, continuity, and release approval.
---

# Hardened Artifact-Gated App Builder

## Purpose

Coordinate complete application delivery through typed artifacts, bounded execution contracts, independent verification, and explicit authority. This is the top-level full-stack orchestrator; it is not a code generator and does not replace specialist skills.

**AUTHORITY:** Full Harness owns routing. Graphify and Codebase Memory are advisory. Second Brain owns governed continuity only. Consequential execution belongs to Execution Fabric. Observatory and Quorum own evidence and independent adjudication. Human approval is mandatory for architecture acceptance, implementation-plan acceptance, production, release, credentials, destructive work, and privileged policy changes.

## Operating modes

- `design-only`: requirements, domain, architecture, security, data, API, deployment, and verification design; no implementation.
- `mvp-build`: smallest deployable end-to-end application satisfying explicit acceptance criteria.
- `production-hardening`: harden an existing application without adding unrelated product scope.
- `regulated-high-assurance`: adds privileged-admin separation, immutable audit evidence, transaction and ledger invariants, external-data provenance, runtime-wiring proof, negative authorization tests, rollback, and independent review.

Git is optional. When Git is intentionally unavailable, use an explicit non-Git workspace identity, file scope, artifact digests, and Execution Fabric isolation. Do not silently force Git, branches, or worktrees.

## Required workflow

1. **Intent and authority** — persist mission, constraints, non-goals, acceptance criteria, authority profile, and source-classification policy.
2. **Repository evidence** — invoke `repository-knowledge-synthesis`; classify current, historical, forensic, generated, and runtime evidence. File presence does not prove runtime wiring.
3. **Product and domain** — define user journeys, domain language, rules, configurable versus fixed behavior, failure states, and exclusions.
4. **Architecture** — design system, APIs, data, frontend boundaries, deployment, security, observability, recovery, and alternatives; stop for human approval.
5. **Risk and integrity design** — define authentication, authorization, privileged-admin boundaries, audit events, idempotency, transaction atomicity, concurrency, ledger/data invariants, trusted external data, and no-fabricated-production-fallback rules.
6. **Implementation plan** — compile backend, data, frontend, deployment, and verification task contracts plus a termination contract; stop for human approval.
7. **Implementation** — execute bounded contracts through specialist skills and Execution Fabric with test-first evidence.
8. **Integrated verification** — prove runtime registration, routes, migrations, authorization, transactions, build, browser flows, console/network state, accessibility, security, observability, and rollback.
9. **Independent review** — require claim verification and Quorum; preserve dissent and unchecked surfaces in a typed handoff.
10. **Continuity and release** — store approved summaries in Second Brain; no production or publication without current human approval.

The machine-readable contract is `catalog/app-builder-sop.json`; its schema is `schemas/app-builder-sop.schema.json`.

## Required completion evidence

- revision- or artifact-bound repository knowledge and source lineage;
- approved requirements, domain model, architecture, threat model, and implementation plan;
- schema-valid task and termination contracts;
- backend, persistence, frontend, migration, transaction, concurrency, authorization, accessibility, and integration tests;
- runtime-module wiring and route reachability evidence;
- production build, health checks, logs/metrics/traces, browser DOM/console/network evidence, and rollback proof;
- privileged-action audit evidence where applicable;
- claim-verification result, Quorum verdict, typed handoff, and human release approval.

## Historical-evidence rules

Historical implementation snapshots may prove prior code and product intent. They cannot override current requirements, current source, runtime truth, or human decisions. Preserve contradictions such as outdated durations, hardcoded rules, disabled guards, mock prices, unregistered modules, in-memory controls, and incomplete transaction boundaries as explicit evidence and debt—not as current design.

## Failure handling

Preserve the mission, current task contract, evidence, and exact failed stage. Route defects through systematic debugging. Apply reason-specific loop breakers for repeated errors, no progress, token/time/cost exhaustion, authority violations, or human stop. Never retry indefinitely and never convert an outer command success into semantic completion when an inner result failed or was blocked.

## Stop conditions

Stop on missing prerequisite artifacts, source-authority ambiguity, unverified runtime wiring, unrestricted tools, unbounded retries, fabricated production data, insecure privileged controls, transaction or ledger uncertainty, self-approval, direct production authority, unsupported completion claims, or a request to treat Graphify, Codebase Memory, Second Brain, generated documentation, or an historical snapshot as runtime truth.
