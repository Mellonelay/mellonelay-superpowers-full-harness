# Context Engineering Workflow

Profile: `profiles/project-context-engineering.json`
Default mode: incremental documentation
Progress template: `docs/templates/progress/context-engineering-progress.md`

## Route

```text
using-superpowers
→ kernel-using-full-harness
→ kernel-intent-contract
→ addy-context-engineering
→ repository-knowledge-synthesis
→ matt-domain-modeling / matt-codebase-design as required
→ kernel-evidence-memory
→ claim-verification
```

## Phase 1 — Discovery and planning
- Establish project root, documentation root, audience, objective, existing documentation, and overwrite boundaries.
- Map architecture, components, decisions, workflows, terminology, constraints, and current focus from source evidence.
- Create `docs/context/context-engineering-progress.md` from the template.
- Propose the minimum useful structure before adding extensive documentation.
## Phase 2 — Core documentation
Create only the approved minimum set:
- `docs/context/project-overview.md` as the AI navigation entry point;
- architecture/system design and ADRs;
- key component context;
- development, testing, and deployment workflows.

Every document must identify current source evidence, relevant paths, constraints, unresolved claims, and maintenance ownership. Do not copy secrets or treat historical documents as current truth.

## Phase 3 — Integration and maintenance
- Add context-update checkpoints to the development workflow.
- Record how new components, architectural decisions, and operational changes update documentation.
- Keep files focused and navigable; avoid excessive fragmentation or duplicated truth.
- Update the progress record with completed artifacts and the exact next action.

## Approval boundaries
- Request approval before deleting documentation, reorganizing directories, replacing substantial existing content, or changing templates used by other teams.
- Default to additive, reversible changes.
- Documentation and memory do not prove current runtime behavior.

## Continue in another chat

```text
Continue context engineering. Read docs/context/context-engineering-progress.md,
verify the recorded workspace identity, then continue the exact next phase.
```
