---
name: kernel-using-full-harness
description: Mandatory entry router for the Mellonelay Superpowers Full Harness. Classifies response mode, creates an intent contract, validates capability selection, and routes to the smallest sufficient skill graph.
---
# Using the Full Harness

1. Classify the request as `minimal`, `iteration`, or `full`.
2. For non-minimal work, create an Intent Contract and binary Ideal State Criteria (ISC).
3. Check project instructions and available capabilities. Use a two-pass selection: provisional hints, then validated routing after context inspection.
4. Use Graphify before broad codebase scans when a graph is available.
5. Route reasoning/design to Dexi skills; implementation to canonical Superpowers; UI work to Stitch; static harness/config checks to Agnix; behavior proof to Quorum.
6. Route observability, read-coverage, drift, research-intent, and mutation-gate work to the Agent Behavior Observatory stack before claiming completion.
7. Use the Agent Security Lab only by explicit user invocation or approval.
8. Activate the minimum sufficient stack. Do not load every skill.
9. Completion requires evidence attached to every mandatory ISC and every full-read claim requires a coverage ledger and a zero-exit `scripts/verify_read_coverage.py` result. Run drift checkpoints at phase transitions and before completion for full-mode or long tasks.

Authority: project/user policy > hard tool policy > core kernel > specialist packs > execution workflows.
