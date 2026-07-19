---
name: mellonelay-repository-investigation
description: Graphify-first investigation procedure for the Mellonelay Superpowers full harness. Use when exploring, mapping, or answering questions about this repository before making changes, and to establish an evidence trail before claiming coverage.
---
# Mellonelay Repository Investigation

Graphify owns repository intelligence in this harness. Prefer it for structure, then read the actual files for meaning.

## Procedure
1. **Graphify first (if available).** `graphify update . --no-cluster` and inspect `graphify-out/` for the structural map. Graphify is an EXTERNAL tool and is not declared in `package.json`; if it is not installed, record it as an unmet prerequisite and fall back to targeted file reads / `grep`.
2. **Anchor on the catalog, not the tree.** The 52 skills are enumerated in `catalog/skills.json`; their dependency edges live in `catalog/skill-graph.json`; release policy in `catalog/phase11-release-gate.json`; external specialists in `catalog/external-skills.json` + `catalog/external-skill-policy.json`.
3. **Read for meaning.** Structure or enumeration alone is not semantic or visual proof. To claim you have read a whole scope, produce a ledger that `python3 scripts/verify_read_coverage.py <ledger>` accepts.
4. **Trace behavior via the router.** Use `python3 scripts/skill_router.py` (see `tests/routing/` for usage) to see which dependency-closed chain a task compiles to, rather than guessing from directory names.

## Proof discipline
State the proof class of every claim (graph structure vs. static compliance vs. tests vs. behavioral eval). Do not convert a Graphify map or an Agnix pass into a runtime/behavioral claim.
