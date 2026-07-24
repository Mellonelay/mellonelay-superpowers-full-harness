# Codebase Analysis and Documentation Workflow

Profile: `profiles/codebase-analysis-documentation.json`
Default mode: read-only
Progress template: `docs/templates/progress/codebase-analysis-progress.md`

## Route

```text
using-superpowers
→ kernel-using-full-harness
→ kernel-intent-contract
→ repository-knowledge-synthesis
→ Graphify or Codebase Memory
→ direct source verification
→ technical-debt-assessment when needed
→ claim-verification
→ Quorum for material conclusions
```

## Phase 1 — Discovery and architecture
- Establish project root, workspace or revision identity, objective, exclusions, and sensitive-file boundary.
- Map languages, frameworks, entry points, components, integrations, persistence, deployment, tests, and documentation.
- Prefer bounded repository-intelligence queries before broad reads.
- Create `analysis/codebase-analysis-progress.md` from the template.
## Phase 2 — Component analysis
- Trace component responsibilities, dependencies, APIs, data flow, security boundaries, runtime wiring, and failure modes.
- Separate configured, discovered, authenticated, invoked, completed, and verified states.
- Record source links and confidence for every material finding.
- Do not infer runtime activation from file presence or module definitions alone.

## Phase 3 — Documentation and recommendations
- Produce the requested overview, architecture analysis, component deep dives, technical issues, and recommendations.
- Label source-derived facts, inference, contradictions, and unresolved claims.
- Verify whole-scope claims with a coverage ledger when the user requires complete coverage.
- Update the progress file with generated documents and the exact next action.

## Safety
- Request approval before reading likely credential-bearing files.
- Do not mutate source, configuration, documentation, branches, deployments, or databases during analysis.
- Do not store secrets in reports or progress files.
- Analysis artifacts are not runtime truth and do not grant remediation authority.

## Continue in another chat

```text
Continue codebase analysis. Read analysis/codebase-analysis-progress.md,
verify the recorded workspace identity, then continue the exact next phase.
```
