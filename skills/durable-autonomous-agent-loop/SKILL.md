---
name: durable-autonomous-agent-loop
description: Use when coordinating planner, worker, reviewer, and fixer stages across long-running engineering work with durable checkpoints, typed handoffs, bounded retries, composable termination, recovery, and human approval. Supports Git and explicitly governed non-Git workspaces.
---

# Durable Bounded Agent Loop

## Purpose

Coordinate long-running engineering without granting a second execution authority or unbounded autonomy.

**AUTHORITY:** Full Harness routes. Execution Fabric executes. Observatory records and verifies evidence. Quorum independently reviews material completion. Second Brain stores approved continuity. Human authority controls consequential actions, release, publication, credentials, and production.

## Required workflow

1. Compile an immutable mission anchor, stage graph, task contracts, and `termination-contract`.
2. Assign one authoritative owner per active task; record worker identity, attempt, checkpoint, and evidence references when the execution plane supports them.
3. Execute one bounded task through Execution Fabric.
4. Produce a typed handoff containing findings, evidence, edge cases, validation, open questions, and unchecked scope.
5. Use an independent reviewer. The executor cannot approve its own evidence.
6. Return concrete findings to a fixer only within the declared retry budget.
7. Checkpoint every state transition in an append-only, replayable history.
8. Stop or escalate when any termination condition becomes true.

## Workspace modes

- `git-isolated`: use a branch/worktree only when Git is healthy and explicitly selected.
- `non-git-isolated`: bind the mission to an absolute root, source manifest/digest, allowed paths, output paths, and Execution Fabric job identity. Git is not required.
- Never infer that missing Git is a defect or initialize/repair Git without current approval.

## Composable termination

Use `schemas/termination-contract.schema.json`. Enforce maximum iterations, tokens, wall time, cost, consecutive errors, no-progress cycles, external stop, authority violations, and semantic completion. Preserve the exact terminal reason.

Reason-specific loop breakers include:

- repeated equivalent errors;
- consecutive no-progress cycles;
- stagnation or unchanged evidence;
- token, time, cost, worker, or retry exhaustion;
- cancellation or human stop;
- mission drift or authority expansion.

## Evidence and completion gates

- Checkpoint and journal are consistent and replayable.
- Retry and resource counters cannot exceed the contract.
- Handoffs validate against `schemas/typed-handoff.schema.json`.
- Failed or blocked inner results cannot be reported as semantic completion.
- Cancellation invalidates further work under the cancelled operation.
- Reviewer independence, negative evidence, and unchecked scope are preserved.
- Release remains blocked until required evidence, Quorum review, and human approval exist.

## Failure handling

Preserve the mission, task contract, checkpoint, latest valid evidence, terminal reason, and exact unresolved action. Do not blindly restart, duplicate a still-running job, overwrite cancellation with a late result, or retry after budget exhaustion.

## Stop conditions

Stop on termination-contract activation, checkpoint corruption, mission drift, conflicting writers, unavailable Execution Fabric, unresolved task ownership, self-approval, unverified late completion, or a request to merge, deploy, publish, or expand authority without human approval.
