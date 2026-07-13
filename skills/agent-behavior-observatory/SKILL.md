---
name: agent-behavior-observatory
description: Coordinates evidence-backed instruction fidelity, full-read proof, drift checkpoints, research-intent preservation, claim verification, and mutation approval.
---
# Agent Behavior Observatory

## USE WHEN
- Two or more integrity risks interact: whole-scope reading, long-context drift, research reframing, unsupported claims, or unsolicited content/scope mutation.
- A shared mission anchor and staged evidence loop are needed.

## NOT FOR
- Small tasks handled by one focused skill.
- Replacing Graphify repository intelligence, Superpowers execution, Agnix static compliance, Quorum adjudication, or hooks/external policy.

## Authority
The core kernel owns the observatory, mission anchor, coverage ledger, and approval contracts. Graphify supplies structural repository evidence. Quorum independently reviews behavioral claims. Hard policy remains non-overridable.

## Lifecycle
1. **Probe:** capture mission anchor, inventory, current phase, and proposed claim.
2. **Measure:** calculate coverage, drift, evidence gaps, and mutation deltas.
3. **Bounded correction:** re-read, restore scope, or request approval without silently changing intent.
4. **Verify:** run the appropriate executable gate and fresh proof commands.
5. **Record:** emit stage result, telemetry, unresolved gaps, and regression candidate.

## Required Artifacts
- mission anchor with immutable digest
- read coverage ledger when whole-scope language appears
- behavior observation and stage results
- scope-change/content-mutation contract when needed
- claim-to-evidence trace and Quorum verdict for material completion claims

## Stop Conditions
Stop closed on incomplete coverage, digest mismatch, unsupported claim, unapproved unsolicited mutation, or unresolved authority conflict. Preserve all allowed research when a narrow operation cannot proceed.

## Minimal-Sufficient Invocation
Prefer the focused skill when one concern is isolated. Load this orchestrator only for coupled integrity risks or multi-phase accountability.
