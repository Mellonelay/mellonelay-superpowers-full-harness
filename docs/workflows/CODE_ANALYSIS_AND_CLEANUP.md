# Code Analysis and Cleanup Workflow

Profile: `profiles/conservative-code-analysis-cleanup.json`
Default mode: analysis first; no cleanup without exact approval
Progress template: `docs/templates/progress/code-analysis-progress.md`

## Route

```text
using-superpowers
→ kernel-using-full-harness
→ kernel-intent-contract
→ repository-knowledge-synthesis
→ technical-debt-assessment
→ systematic-debugging for ambiguous behavior
→ writing-plans
→ approval checkpoint
→ TDD and incremental cleanup
→ verification-before-completion
→ claim-verification
```

## Phase 1 — Discovery
- Establish project identity, technology stack, framework conventions, scope, exclusions, and available tests.
- Identify generated, vendored, migration, fixture, configuration, and framework-discovered files that must not be treated as ordinary dead code.
- Create `analysis/code-analysis-progress.md` from the template.
## Phases 2–3 — Scanning and impact analysis
- Run language-native linters, compiler checks, test coverage, dependency analysis, and repository searches.
- Identify unused imports, variables, functions, classes, files, unreachable blocks, stale configuration, and orphaned dependencies.
- Cross-check dynamic imports, reflection, decorators, route registration, framework conventions, string references, scheduled jobs, and plugin discovery.
- Record evidence, impact, confidence, dependencies, rollback needs, and verification method for each finding.

## Phase 4 — Review and approval
- Present exact files, symbols, proposed edits, risks, and expected savings.
- Separate safe, conditional, uncertain, rejected, and deferred findings.
- Obtain explicit approval for the exact cleanup batch. Approval for analysis is not approval for mutation.

## Phase 5 — Incremental cleanup
- Back up or use the approved rollback mechanism.
- Apply the smallest coherent batch.
- Run focused tests first, then the relevant serial release gates.
- Stop and report on any regression; do not cascade speculative fixes.
- Update the progress file after every batch.

## Continue in another chat

```text
Continue code analysis. Read analysis/code-analysis-progress.md,
verify the workspace identity and approval state, then perform only the exact next action.
```
