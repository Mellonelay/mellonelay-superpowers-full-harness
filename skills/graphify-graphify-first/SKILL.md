---
name: graphify-graphify-first
description: Uses Graphify as the canonical repository-intelligence layer for architecture recovery, dependency paths, impact analysis, and source-of-truth queries.
---
# Graphify First

Before broad repository scans, check `graphify-out/graph.json` or `.graphify/graph.json`. Prefer `graphify query`, `graphify explain`, and `graphify path`; use broad reports only when scoped queries are insufficient. After code changes, run `graphify update .`. A graph is structural evidence, not runtime proof.

Graphify can guide observatory routing by showing where a request touches read coverage, instructions, telemetry, or mutation gates. It cannot by itself prove that a file was semantically or visually read or that a behavioral claim is verified. Whole-scope claims require `scripts/verify_read_coverage.py` and Quorum review.
