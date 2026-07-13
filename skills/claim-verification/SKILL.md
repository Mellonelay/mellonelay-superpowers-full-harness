---
name: claim-verification
description: Independently maps exact claims to current evidence and blocks unsupported completion, coverage, correctness, or research assertions.
---
# Claim Verification

## USE WHEN
- A completion, correctness, whole-scope reading, research, or compliance claim is about to be stated.
- Quorum needs a deterministic claim-to-evidence trace.

## NOT FOR
- Replacing implementation tests, Agnix, Graphify, policy enforcement, or the full-read verifier.

## Process
1. Freeze the exact proposed claim text.
2. Enumerate mandatory invariants and proof class.
3. Link each invariant to current source, command output, ledger, reviewer, and timestamp.
4. Reject stale, partial, mismatched, or differently scoped evidence.
5. Return `verified`, `refuted`, or `blocked`; Quorum may adjudicate contested evidence.

## Full-Read Claims
Require a zero-exit result from `scripts/verify_read_coverage.py`. Graph structure or file enumeration alone cannot support a semantic whole-scope claim.

## Stop Conditions
Block the claim when any invariant is unproven, evidence is stale, or a hidden scope/content mutation is required.

## Evidence Requirements
The exact claim must map one-to-one to evidence. Confidence and agent self-report are not substitutes for proof.

## Minimal-Sufficient Invocation
Invoke only at claim time; use the observatory when drift, mission recovery, or approval is also involved.
