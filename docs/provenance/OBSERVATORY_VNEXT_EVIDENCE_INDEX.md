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

## Phase 8 independent-review remediation

Jules review task `16747501172661999072` produced review branch commit
`74860a811779d03c1154ea544bb60e7e68464762` and draft PR #3. Two findings were
independently reproduced against the Phase 8 branch:

1. The partial schema validator ignored `anyOf` and `oneOf`, allowing invalid
   contract values to pass validation.
2. Graph routing emitted the non-canonical proof class `structural` instead of
   `structurally_parsed`.

The remediation replaces the partial validator with a pinned, local-only JSON
Schema Draft 2020-12 implementation, rejects unsupported schema keywords,
prevents unregistered remote reference retrieval, adds permanent composition
and reference regressions, and normalizes Graphify proof-class output. The
Jules review also verified that the Phase 8 host adapter performs no write or
enforcement side effect. PR #3's regenerated graph artifacts are not promoted
because they are non-reviewable generated noise; the confirmed findings and
reproduction results are preserved here and in PR #2.

## Controlled Jules integration

The clean branch includes a manual-only Jules API workflow. It is restricted to
the repository owner, reads the API key only from the `JULES_API_KEY` GitHub
environment, starts only from the Phase 8 branch, requires explicit plan
approval, and omits automatic pull-request creation. Create, status, and approve
are separate manually dispatched operations.

## Phase 8 closure

The authoritative closure record is `docs/provenance/PHASE8_CLOSURE.md`. It marks the clean integration complete in observe-only mode, excludes the experimental `jules-auditor` skill from the production branch, and preserves enforcement qualification for separately authorized Phase 9 work.

## Phase 9 isolated enforcement qualification

The authoritative Phase 9 records are:

- `docs/provenance/PHASE9_QUALIFICATION.md`
- `docs/provenance/PHASE9_QUALIFICATION.json`
- implementation commit `e306760fa64580af433fb7e6747f37f39ebbd339`
- successful push CI run `29297127387`

Phase 9 adds bounded pre-write enforcement for text writes, deletes, and renames inside an explicit isolated workspace. It proves that non-allow decisions prevent the supported filesystem mutation from executing. It does not activate universal Codex or VM enforcement because direct host write bypasses have not been removed.
