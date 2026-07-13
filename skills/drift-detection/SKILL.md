---
name: drift-detection
description: Detects mission, scope, and instruction drift at phase boundaries and before completion using an immutable mission-anchor digest.
---
# Drift Detection

## USE WHEN
- Work is full-mode, long-running, multi-phase, delegated, resumed, or approaching a completion claim.
- The current plan or output may have diverged from the original objective, constraints, exclusions, or requested depth.

## NOT FOR
- Replacing initial intent capture.
- General code quality review unrelated to mission fidelity.

## Required Checkpoints
For full-mode or long tasks, compare the current work against the immutable mission-anchor digest:
1. after discovery/ingestion,
2. at every phase transition,
3. after delegation or context compaction,
4. before synthesis,
5. before any completion claim.

## Outputs
- anchor digest and checkpoint ID
- observed objective/scope/constraint delta
- `no_drift`, `correctable_drift`, or `approval_required`
- bounded reversible correction or scope-change request

## Evidence Requirements
Show the original anchor, current state, exact divergence, and correction. Any proposed scope/content change must be recorded separately and cannot be smuggled in as a correction.

## Stop Conditions
Stop before completion if the digest changed without an approved anchor update, if requested depth was reduced, or if correction requires changing user intent.

## Minimal-Sufficient Invocation
Use at required checkpoints; invoke the full observatory only when drift intersects coverage, claims, or mutation gates.
