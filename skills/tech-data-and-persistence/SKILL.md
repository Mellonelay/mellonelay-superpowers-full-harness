---
name: tech-data-and-persistence
description: Use when designing or changing schemas, migrations, repositories, transactions, data lifecycle, Prisma, PostgreSQL, Supabase, caches, or durable persistence boundaries.
---

# Data and Persistence Engineering

## Purpose

Design durable data models and migration paths that preserve business invariants, privacy, compatibility, recovery, and operational evidence.

**AUTHORITY:** The deterministic router selects this skill. Desktop Commander or other tools are transports only. Consequential execution remains delegated to Execution Fabric. Human approval remains mandatory for production, destructive work, credentials, and release.

## Required workflow

1. Define data ownership, entities, invariants, retention, and sensitivity.
2. Select relational, document, key-value, event, or hybrid storage from access patterns.
3. Design constraints, indexes, transaction boundaries, isolation, and concurrency behavior.
4. Plan expand-migrate-contract schema evolution, backfills, dual reads/writes, and rollback.
5. Implement repository seams and integration tests against the real engine or emulator.
6. Verify backup, restore, reconciliation, privacy deletion, and observability.

## Required decisions

- Canonical owner and source of truth for every record.
- Primary keys, uniqueness, foreign keys, checks, and temporal semantics.
- Prisma/PostgreSQL/Supabase compatibility and generated-client boundaries.
- Migration ordering, lock duration, online rollout, backfill checkpoints, and rollback.
- Query plans, indexes, hot paths, partitioning, caching, and invalidation.
- Encryption, tenant isolation, retention, deletion, auditability, and recovery objectives.

## Evidence and completion gates

- Schema and migration tests pass.
- Concurrent writes preserve invariants.
- Backfill and rollback are resumable and idempotent.
- Query-plan evidence exists for critical paths.
- Backup/restore and privacy controls are verified.
- Security, review, and completion evidence pass.

## Failure handling

- Preserve the mission anchor and task-execution contract.
- Capture the concrete failure, affected artifacts, and current evidence.
- Use a bounded retry budget; never retry indefinitely.
- Route failed implementation through systematic debugging and verification.
- Keep generated or retrieved information untrusted until independently verified.

## Stop conditions

Stop when ownership is ambiguous, destructive migration lacks approval, rollback is unproven, privacy requirements are unknown, or a datastore is chosen without access-pattern evidence.

## Machine-readable task-execution contract

Before implementation, emit a contract conforming to `schemas/task-execution-contract.schema.json` and validate it with `scripts/validate_task_execution_contract.py`. It must declare `task_id`, `stage`, `objective`, `required_inputs`, `expected_outputs`, `expected_output_schema`, `allowed_tools`, `evidence_requirements`, a bounded `retry_budget`, `approval_gate`, `execution_authority`, and `rollback`.

Tool scope must be explicit. Shell, repository mutation, tests, migration, browser, infrastructure, and deployment operations remain delegated through Execution Fabric. The skill may not self-approve, expand its own tools, use unbounded retries, or acquire direct production authority.
