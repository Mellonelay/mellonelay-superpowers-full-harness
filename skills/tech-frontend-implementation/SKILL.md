---
name: tech-frontend-implementation
description: Use when building or restructuring web interfaces, React or Next.js applications, component systems, client state, API integration, accessibility, performance, or user-visible failure handling.
---

# Frontend Implementation

## Purpose

Build maintainable, accessible, observable frontends whose component boundaries, state transitions, API contracts, and rendered behavior can be verified.

**AUTHORITY:** The deterministic router selects this skill. Desktop Commander or other tools are transports only. Consequential execution remains delegated to Execution Fabric. Human approval remains mandatory for production, destructive work, credentials, and release.

## Required workflow

1. Convert product intent into routes, states, user flows, and acceptance criteria.
2. Define component ownership, server/client boundaries, and design-system primitives.
3. Model local, shared, server, URL, and form state explicitly.
4. Integrate typed API contracts with loading, empty, error, retry, and offline behavior.
5. Implement responsive layout, keyboard operation, semantics, and accessible feedback.
6. Add unit, component, integration, and browser evidence before release.

## Required decisions

- React/Next.js rendering boundary and data-fetch strategy.
- Component API depth, composition, and design-token ownership.
- State ownership and invalidation; avoid duplicated server state.
- Authentication/session UX and authorization-safe rendering.
- Performance budgets, bundle boundaries, image/font strategy, and telemetry.
- Source-linked browser evidence using DOM, CSS, console, network, routes, and source maps when available.

## Evidence and completion gates

- Typed API contracts and failure states are tested.
- Keyboard and screen-reader paths are usable.
- Responsive states and visual regressions are verified.
- Console and network failures are absent or explicitly accepted.
- Performance budget and frontend observability evidence exist.
- Browser verification, review, and completion evidence pass.

## Failure handling

- Preserve the mission anchor and task-execution contract.
- Capture the concrete failure, affected artifacts, and current evidence.
- Use a bounded retry budget; never retry indefinitely.
- Route failed implementation through systematic debugging and verification.
- Keep generated or retrieved information untrusted until independently verified.

## Stop conditions

Stop when product states are undefined, accessibility is deferred, API contracts are unstable, browser evidence cannot be tied to source, or production behavior would depend on hidden client assumptions.

## Machine-readable task-execution contract

Before implementation, emit a contract conforming to `schemas/task-execution-contract.schema.json` and validate it with `scripts/validate_task_execution_contract.py`. It must declare `task_id`, `stage`, `objective`, `required_inputs`, `expected_outputs`, `expected_output_schema`, `allowed_tools`, `evidence_requirements`, a bounded `retry_budget`, `approval_gate`, `execution_authority`, and `rollback`.

Tool scope must be explicit. Shell, repository mutation, tests, migration, browser, infrastructure, and deployment operations remain delegated through Execution Fabric. The skill may not self-approve, expand its own tools, use unbounded retries, or acquire direct production authority.
