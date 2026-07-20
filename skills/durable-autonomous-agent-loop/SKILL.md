---
name: durable-autonomous-agent-loop
description: Use when coordinating planner, reviewer, fixer, and worker stages across long-running engineering work with checkpoints, bounded retries, isolated worktrees, recovery, and human approval.
---

# Durable Autonomous Agent Loop

## Purpose

Implement the Looper-style durable engineering state machine without granting a second executor or allowing agents to merge or deploy autonomously.

**AUTHORITY:** The deterministic router selects this skill. Desktop Commander or other tools are transports only. Consequential execution remains delegated to Execution Fabric. Human approval remains mandatory for production, destructive work, credentials, and release.

## Required workflow

1. Planner compiles artifact-gated tasks and dependencies.
2. Worker performs one bounded task in an isolated worktree through Execution Fabric.
3. Reviewer checks specification, tests, evidence, security, and drift.
4. Fixer receives concrete findings and may retry within the budget.
5. Every transition is checkpointed with evidence and an append-only history.
6. Exhausted retries, ambiguity, or consequential release transitions escalate to a human.

## Required decisions

- Stage graph, checkpoint location, idempotency key, and resume semantics.
- Retry budget, backoff, cancellation, and escalation.
- Worktree isolation and concurrent-task conflict policy.
- Reviewer independence and fixer input contract.
- Recovery from process, VM, CI, or context interruption.
- Human approval before release and Execution Fabric as sole executor.

## Evidence and completion gates

- Checkpoints are durable and replayable.
- Retry count cannot exceed the declared budget.
- Failed work returns structured evidence to fixer or human.
- Reviewer cannot approve its own execution evidence.
- Release remains blocked until required evidence and human approval exist.

## Failure handling

- Preserve the mission anchor and task-execution contract.
- Capture the concrete failure, affected artifacts, and current evidence.
- Use a bounded retry budget; never retry indefinitely.
- Route failed implementation through systematic debugging and verification.
- Keep generated or retrieved information untrusted until independently verified.

## Stop conditions

Stop on retry exhaustion, checkpoint corruption, mission drift, conflicting worktrees, unavailable Execution Fabric, self-approval, or a request to merge/deploy without human authority.
