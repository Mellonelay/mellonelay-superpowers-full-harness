---
name: full-read-audit
description: Proves or refutes whole-scope reading claims with a fail-closed coverage ledger and executable verifier.
---
# Full Read Audit

## USE WHEN
- The user explicitly asks to read every file, every page, every line, or the complete corpus.
- An agent wants to claim a repository, document set, or attachment collection was fully read.
- A partial scan must be distinguished from structural parsing, semantic reading, or visual inspection.

## NOT FOR
- Quick triage, sampling, ordinary summarization, or narrow file inspection.
- Treating Graphify extraction, grep output, filenames, metadata, or hashes as proof of semantic reading.

## Authority And Inputs
Graphify may supply the discovery inventory, graph nodes, source locations, hashes, and structural coverage. The core kernel owns the ledger. `scripts/verify_read_coverage.py` is the mechanical gate. Quorum independently adjudicates the final behavioral claim.

Inputs:
- immutable mission anchor and content-bound content-bound scope-manifest hash
- discovered, read, unread, and failed path sets
- exactly one coverage-evidence entry per discovered path
- media type and distinct read modalities for each entry

## Full-Read Gate
A `verified` claim requires all of the following:
1. Discovered and read path sets match exactly, with no duplicates.
2. `unread_files` and `failures` are empty.
3. Every discovered path has exactly one evidence entry and no extra evidence path exists.
4. Every entry has a path and either a SHA-256 digest or source ID.
5. Text, code, and documents have full byte and line coverage and `semantically_read=true`.
6. Images and visual artifacts have `visually_inspected=true`; metadata-only coverage is insufficient.
7. The declared content-bound content-bound scope-manifest hash matches the deterministic hash recomputed by the verifier.
8. The verifier exits zero and emits `claim_state=verified`.

## Outputs
- schema-valid read coverage ledger
- machine-readable verifier result
- missing, duplicate, extra, incomplete, or modality-mismatch evidence list
- blocked or verified whole-scope verdict

## Stop Conditions
Stop closed when any invariant fails. State the exact unread or unproven subset. Never upgrade structural extraction into a semantic-read claim.

## Minimal-Sufficient Invocation
Use this skill only for whole-scope read claims. Use Graphify first for large-corpus inventory and navigation, then perform the required semantic or visual reading and validate the ledger.
