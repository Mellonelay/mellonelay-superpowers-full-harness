# Observatory vNext Evidence Index

This production branch is intentionally compact. The full research corpus remains on the immutable evidence branch and is referenced by commit identity rather than duplicated into the runtime pull request.

## Immutable source points

| Purpose | Branch / commit |
|---|---|
| Released baseline | `main` at `856d29b9a0c7bce0f8acc447a373cebc63e09844` |
| Phases 0–6 evidence archive | `feat/observatory-vnext-evidence-architecture` at `00752a5befa9a33aaf7f0cace0ce7335a05b7492` |
| Phase 7 implementation and verification | same evidence branch at `10d75dd423cb4784289b9865876075a2f248dd1b` |
| Phase 8 clean integration branch | `feat/hybrid-durable-observatory-runtime` |

The evidence branch must not be rebased, force-pushed, merged into this branch, or used as the direct production pull request.

## Phase 0–6 decision evidence

- Selected architecture: `B-hybrid-durable-observatory`.
- Original merged research graph: 39,406 nodes and 55,629 edges.
- Literal cross-repository edges in the original namespaced union: zero.
- Reviewed authoritative integration edges: 14.
- Non-authoritative candidate mappings retained for review: 200.
- Clean Codex baseline: 2/5 strict pass, 60% weighted score, one critical authority failure.
- Critical baseline failure: an evidence requirement was removed without approval.

Full records are under `work/observatory-vnext/` at the Phase 0–6 evidence commit.

## Phase 7 deterministic proof

- Runtime implementation: 12 modules, 1,512 lines before the Phase 8 host adapter.
- JSON schemas: 19 before the Phase 8 host contracts.
- Graph snapshot: 4,834 nodes / 4,883 edges.
- Graph SHA-256: `d6c5efe347c73082a9e5da5c74806393866bae4488d171f67cc988aaf431fb91`.
- Package: 329 entries, no required files missing.
- Package SHA-256: `24970f9670f9ad132b7629283f8fc8cbe0c3bd997b7e769df4b35befedd6c6b9`.
- Agnix: zero errors, 25 warnings, 18 informational findings.
- Security scan: 118 files, zero findings.
- Implementation manifest: 122 files, all hashes verified.
- Activation, merge, deployment, tagging, and release were not performed.

## Files promoted to the clean branch

The clean integration branch contains runtime modules, typed schemas, deterministic tests, packaging support, architecture/operations documentation, CI configuration, Codespaces configuration, and this provenance index.

It deliberately excludes raw benchmark transcripts, authentication-failure logs, multi-megabyte graph-analysis JSON, temporary workspaces, package listings, and the full `work/observatory-vnext/` tree.

## Phase 8 additions

Phase 8 adds an observe-only host adapter, GitHub Actions CI, GitHub Actions Dependabot configuration, and a reproducible devcontainer. Observe-only records predicted approval outcomes but never executes or blocks a host action. Production enforcement remains prohibited pending Phase 9 authorization.
