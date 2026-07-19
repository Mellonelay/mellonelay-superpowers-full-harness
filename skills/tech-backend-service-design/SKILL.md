---
name: tech-backend-service-design
description: Use when building or restructuring a backend service, API, worker, or server-side module where domain boundaries, transactions, concurrency, authorization, reliability, or production behavior matter.
---

# Backend Service Design

## Overview

Build backend services around explicit domain behavior, narrow interfaces, and observable failure modes. Keep transport, application orchestration, domain rules, and infrastructure separate enough that each can change and be tested without rewriting the others.

**REQUIRED SUB-SKILLS:** Use `brainstorming`, `dexi-system-design`, `matt-domain-modeling`, `matt-codebase-design`, `addy-api-and-interface-design`, `addy-source-driven-development`, and `test-driven-development` before production implementation. Use current official framework documentation rather than relying on remembered APIs.

## Operating Contract

A backend design is not complete until it identifies:

1. The **service boundary** and the business capability it owns.
2. The **domain boundary**, vocabulary, invariants, and state transitions.
3. The **API-to-domain separation** between transport input and domain commands.
4. The **transaction boundary** for every state-changing operation.
5. The idempotency and concurrency strategy for repeated or competing work.
6. Validation and a stable error contract at every untrusted boundary.
7. Authentication and authorization placement.
8. Dependency direction and explicit infrastructure seams.
9. Observability, failure recovery, and production readiness evidence.
10. Test seams that prove behavior without coupling tests to framework internals.

## Architecture Shape

Use four conceptual layers. Framework modules may combine files, but must not reverse dependency direction.

```text
transport adapters
    ↓ validated commands and authenticated identity
application services / use cases
    ↓ domain operations and ports
pure domain model
    ↑ interfaces implemented by infrastructure adapters
persistence, queues, external APIs, clocks, IDs
```

### Transport

HTTP controllers, GraphQL resolvers, message consumers, scheduled jobs, and CLI handlers translate protocol details into typed commands. They validate shape, authenticate the caller, attach request context, invoke one use case, and map the result to the protocol's response. They do not contain business policy or direct persistence queries.

### Application services

A use case coordinates one business operation. It owns the transaction boundary, authorization decision, idempotency lookup, domain calls, persistence ordering, and post-commit effects. Keep its public interface small and make failure modes explicit.

### Domain

The domain owns invariants and state transitions. It must not import the web framework, ORM, queue client, cloud SDK, or process environment. Invalid state should be impossible to construct or should fail through a named domain error.

### Infrastructure

Repositories, event publishers, payment providers, caches, clocks, and ID generators implement ports defined inward. Infrastructure failures are translated into application-level outcomes; vendor-specific errors do not leak through the public error contract.

## Design Workflow

### 1. Define the capability and ownership

Write one sentence: “This service owns ___ and is the only component allowed to decide ___.” Split services by cohesive business capability, not by database table or HTTP route. Document data ownership and which operations require synchronous consistency.

### 2. Model commands, results, and invariants

For each operation, specify:

- actor and authorization rule;
- command input after transport validation;
- preconditions and invariants;
- state read and state written;
- result and stable error contract;
- transaction boundary;
- emitted events or post-commit work;
- idempotency key and replay behavior;
- concurrency conflict behavior.

### 3. Separate API from domain

Do not pass request objects, ORM entities, or provider payloads into the domain. Map them into domain-specific values and commands. Map domain/application results into public DTOs after the use case returns.

### 4. Place validation correctly

Validate syntax and external shape at transport and integration boundaries. Validate business meaning inside domain constructors and operations. Validate configuration at startup. Treat third-party responses, queue messages, cached values, and database rows created by older code as untrusted until their contracts are confirmed.

### 5. Define error semantics

Use named errors with stable machine-readable codes. Distinguish validation, authentication, authorization, not-found, conflict, rate-limit, dependency-unavailable, and unexpected internal failures. Log internal context, but never expose stack traces, secrets, raw SQL, provider tokens, or sensitive user data in the public error contract.

### 6. Design transaction, idempotency, and concurrency together

A transaction protects one consistency boundary; it does not make external side effects atomic. For effects outside the database, use an outbox, inbox, durable job, or compensating action.

For every retryable command:

- choose the idempotency key and scope;
- persist request identity and terminal result;
- reject conflicting reuse of the same key;
- make retries return the original result;
- define expiration only when business semantics permit it.

For concurrency, identify the invariant being protected and select optimistic version checks, row locks, serializable transactions, compare-and-set, uniqueness constraints, or a single-writer queue. “Low traffic” is not a concurrency strategy.

### 7. Put authorization near the decision

Authenticate at the edge. Perform coarse route protection there, but enforce resource- and action-level authorization in the application service before state is revealed or changed. Pass an explicit principal/capability object; do not read global request state inside the domain.

### 8. Create test seams

Use ports for dependencies that vary or cause side effects. Inject repositories, clocks, ID generators, event publishers, and external clients. Test domain behavior as pure state transitions, use cases through in-memory or contract-compatible adapters, and infrastructure with integration tests against the real database or service emulator.

Do not create an interface for every class. A test seam is justified when behavior varies, side effects must be controlled, or a real external boundary exists.

### 9. Add observability before release

Every request or message needs a correlation identifier. Emit structured logs for start, outcome, latency, actor class, operation, and safe resource identifiers. Add metrics for success, expected rejection, unexpected failure, dependency latency, retries, idempotency hits, queue lag, and concurrency conflicts. Trace calls across service and provider boundaries when supported.

### 10. Plan failure recovery

Define what happens when the process crashes before commit, after commit but before response, or while publishing an external effect. Document retry ownership, maximum attempts, backoff, poison-message handling, reconciliation, manual repair, and how an operator proves recovery succeeded.

## TypeScript Example

```typescript
interface PlaceOrderDeps {
  orders: OrderRepository;
  inventory: InventoryPort;
  outbox: OutboxPort;
  clock: Clock;
}

export async function placeOrder(
  command: PlaceOrderCommand,
  principal: Principal,
  deps: PlaceOrderDeps,
): Promise<PlaceOrderResult> {
  authorize(principal, 'order:create', command.customerId);

  return deps.orders.transaction(async (tx) => {
    const replay = await tx.idempotency.find(command.idempotencyKey);
    if (replay) return replay.result;

    const order = Order.place(command, deps.clock.now());
    await deps.inventory.reserve(order.lines, tx);
    await tx.orders.insert(order);
    await deps.outbox.append(OrderPlaced.from(order), tx);
    await tx.idempotency.record(command.idempotencyKey, order.result());
    return order.result();
  });
}
```

Adapt this shape to the selected framework. In NestJS, for example, controllers and decorators remain transport concerns; the use case and domain should still be callable without booting Nest.

## Quick Reference

| Concern | Required decision |
|---|---|
| Service boundary | Capability, owner, data ownership, consistency scope |
| API-to-domain | DTO mapping, command/result types, no framework leakage |
| Transaction boundary | State protected, isolation level, external-effect strategy |
| Idempotency | Key, scope, persisted result, conflict and replay behavior |
| Concurrency | Invariant, contention model, locking/version/constraint strategy |
| Validation | Shape at edges, business meaning in domain, config at startup |
| Error contract | Stable codes, protocol mapping, safe internal logging |
| Authorization | Principal, action/resource rule, enforcement location |
| Dependency direction | Domain inward, adapters outward, no vendor leakage |
| Test seam | Real variability or side-effect boundary, not interface-per-class |
| Observability | Correlation, logs, metrics, traces, safe identifiers |
| Failure recovery | Retry owner, reconciliation, operator repair, proof |

## Production Readiness Gate

Before claiming a backend service ready:

- [ ] Domain invariants and authorization rules have tests.
- [ ] Every mutation has an explicit transaction boundary.
- [ ] Retryable operations have verified idempotency behavior.
- [ ] Concurrency tests exercise the protected invariant.
- [ ] Database constraints support, rather than replace, domain rules.
- [ ] Public validation and error contracts are stable and documented.
- [ ] External effects use a durable delivery or compensation strategy.
- [ ] Logs, metrics, traces, health checks, and alert conditions exist.
- [ ] Failure recovery and reconciliation have been exercised.
- [ ] Migrations, rollback, compatibility, and data repair are planned.
- [ ] Security review, code review, targeted tests, and regression tests pass.

## Common Failures

| Failure | Correction |
|---|---|
| Controller contains business rules | Move policy into a use case/domain operation |
| Service mirrors database tables | Recut around business capability and invariants |
| ORM model is the domain model | Map persistence records to domain-specific types |
| Transaction wraps an external API call | Commit local intent and deliver through durable work |
| Retry creates duplicates | Persist idempotency identity and original result |
| “Check then write” races | Protect the invariant with locking, versions, or constraints |
| Authorization only at route level | Enforce resource/action authorization in the use case |
| Generic `500` for every failure | Define named errors and stable protocol mappings |
| Mocks reproduce implementation details | Test through the use-case interface and real adapter contracts |
| Success log only | Instrument rejection, retries, conflicts, dependencies, and recovery |

## Stop Conditions

Stop and return to design when the service boundary is ambiguous, an invariant has no owner, a mutation lacks a transaction boundary, repeated delivery has undefined behavior, authorization depends on controller convention, or recovery cannot be proven. Do not hide these gaps behind framework scaffolding.

## Machine-readable task-execution contract

Before implementation, emit a contract conforming to `schemas/task-execution-contract.schema.json` and validate it with `scripts/validate_task_execution_contract.py`. It must declare `task_id`, `stage`, `objective`, `required_inputs`, `expected_outputs`, `expected_output_schema`, `allowed_tools`, `evidence_requirements`, a bounded `retry_budget`, `approval_gate`, `execution_authority`, and `rollback`.

Tool scope must be explicit. Shell, repository mutation, tests, migration, browser, infrastructure, and deployment operations remain delegated through Execution Fabric. The skill may not self-approve, expand its own tools, use unbounded retries, or acquire direct production authority.
