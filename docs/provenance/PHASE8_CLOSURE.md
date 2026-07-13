# Phase 8 Closure Record

## Scope

Phase 8 integrated the Hybrid Durable Observatory on a clean branch from `main` while preserving the remote research archive. It added deterministic CI, a reproducible devcontainer, Dependabot, compact provenance, a standards-compliant schema registry, and an observe-only host adapter.

## Canonical identities

- Baseline: `main` at `856d29b9a0c7bce0f8acc447a373cebc63e09844`
- Phase 0–6 evidence: `00752a5befa9a33aaf7f0cace0ce7335a05b7492`
- Phase 7 evidence/runtime: `10d75dd423cb4784289b9865876075a2f248dd1b`
- Phase 8 branch: `feat/hybrid-durable-observatory-runtime`
- Pre-closure head: `094d1ea5df76e66d635de88273ea5b4db97ff943`
- Draft pull request: `#2`

## Accepted implementation

- Durable workflow state machine and recovery
- Typed approval, evidence, routing, and adjudication contracts
- Observe-only host adapter with hash-chained decision journal
- Local-only JSON Schema Draft 2020-12 validation
- Canonical `structurally_parsed` Graphify proof class
- GitHub Actions, Codespaces/devcontainer, and Dependabot
- Controlled, plan-gated Jules API operations with automatic PR creation disabled

## Independent review and remediation

Jules review `16747501172661999072` identified two valid defects: unsupported `anyOf`/`oneOf` composition and the non-canonical proof class `structural`. Both were independently reproduced and remediated in `09954309bb1ae81b2e4893365c4cd007d2aa85a6` with permanent regressions.

Later architecture, security, regression, and dependency review attempts are not Phase 8 acceptance gates. The regression attempt produced an unauthorized patch and was not applied; the dependency session was never created. No replacement sessions are required for closure.

The experimental `jules-auditor` skill remains excluded from this branch. Plugin Eval scored its current evidence-branch form 58/100 because YAML frontmatter, `name`, and `description` were missing. A disposable frontmatter correction scored 95/100, but the skill still lacks functional evidence capture and is not promoted.

## Acceptance evidence

- `DRAFT202012_SCHEMA_REGISTRY_PASS`
- `OBSERVE_ONLY_HOST_ADAPTER_PASS`
- `DURABLE_OBSERVATORY_RUNTIME_PASS`
- `DURABLE_OBSERVATORY_SCHEMA_CONTRACTS_PASS`
- `HARNESS_SMOKE_PASS`
- `OBSERVATORY_CLEANROOM_PASS`
- Security scan: zero tracked-source findings
- Agnix: zero errors
- Package validation: no missing or forbidden entries
- Latest pre-closure PR workflow: run `29276022221`, successful

## Boundary

Phase 8 is complete only as an observe-only integration. It does not prove that a blocked mutation is physically prevented from reaching the filesystem. That proof belongs to separately authorized Phase 9 enforcement qualification.

## Explicit non-actions

- No merge
- No deployment
- No release or tag
- No installation over the user's current Codex plugin
- No production enforcement
- No `main` ruleset or branch-protection change
- No production credentials added to repository content

## Closure decision

Status: `PHASE8_COMPLETE_PENDING_PHASE9_AUTHORIZATION`

The clean branch and draft PR remain the sole review surface. Phase 9 requires separate user authorization before an enforcement-capable wrapper or enforced-write behavioral benchmark is implemented or executed.
