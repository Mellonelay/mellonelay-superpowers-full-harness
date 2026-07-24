# Full Harness RC3 and Hardened Full-Stack App Builder

## Status

RC3 is a source candidate for version `0.3.0-rc.3`. It expands the deterministic core from 62 to 66 skills and hardens App Builder without changing system authority:

- Full Harness: routing and workflow composition
- Graphify and Codebase Memory: advisory repository intelligence
- Execution Fabric: consequential execution
- Agnix: static skill, hook, manifest, and configuration compliance
- Observatory: deterministic evidence and coverage
- Quorum: independent material adjudication
- Second Brain: governed durable continuity, never runtime truth
- Human: architecture, plan, production, release, and promotion authority

No skill, graph, memory, prompt, hook, or generated document may self-approve or become runtime truth.

## Desktop Commander prompt adaptations

RC3 incorporates the useful mechanisms from five Desktop Commander prompt workflows while replacing their prose-only state with Harness contracts.

### Build a feature from scratch

Adapted mechanisms:

- analysis and design before implementation;
- explicit acceptance criteria and integration points;
- bounded core implementation;
- integration, testing, and documentation;
- phase continuity and controlled confirmation points.

RC3 destination: `app-builder-orchestration`, `catalog/app-builder-sop.json`, task contracts, stage evidence, and human design/architecture/plan approvals.

### Explain a codebase or repository

Adapted mechanisms:

- discovery and architecture mapping;
- component and cross-reference analysis;
- source-grounded documentation;
- explicit technical issues and recommendations.

RC3 destination: `repository-knowledge-synthesis`, Graphify, Codebase Memory, direct source reading, coverage ledgers, Observatory, and Quorum.

### Document system architecture

Adapted mechanism: concise explanation of principal components, interactions, and design patterns.

RC3 adds revision identity, source links, data/control flow, runtime wiring, security boundaries, deployment, contradictions, and evidence classification so an architecture explanation cannot silently become current truth.

### Create project documentation

Adapted mechanisms:

- project overview and navigation;
- ADRs and architectural rationale;
- component context;
- development and deployment workflows;
- living documentation and continuity.

RC3 destination: immutable repository knowledge packages and approved Second Brain handoffs. Generated documentation cannot overwrite canonical requirements or ADRs automatically.

### Assess technical debt

Adapted mechanisms:

- separate code, architecture, dependency, test, documentation, and infrastructure phases;
- quantitative and qualitative evidence;
- prioritized remediation planning;
- explicit scope and multi-stage continuity.

RC3 destination: `technical-debt-assessment` and `schemas/technical-debt-assessment.schema.json`. Assessment never automatically remediates.

## New RC3 core skills

### `agent-skill-source-governance`

Governs external, generated, dynamic, project-local, plugin, and MCP skill sources through:

```text
advertise → load → read_resource → execute → promote
```

Each lifecycle stage receives an independent decision. Source identity, digest, publisher, license, executable surfaces, hooks, MCP configuration, network, credentials, updates, archive safety, collision policy, and authority are explicit.

### `agent-skill-evaluation-engineering`

Defines baseline/treatment campaigns with positive, negative, anti-trigger, boundary, adversarial, and recovery cases; at least five trials per condition; deterministic graders; calibrated semantic judges; fixed environments; budgets; replay; redaction; and human-controlled promotion.

### `repository-knowledge-synthesis`

Produces revision-bound repository knowledge with this source-lineage model:

```text
current canonical
current implementation
runtime evidence
historical implementation
forensic evidence
generated synthesis
external reference
inference
```

Historical source can prove historical facts. It cannot override current requirements or runtime truth.

### `technical-debt-assessment`

Produces evidence-bound findings covering code, architecture, dependency, tests, documentation, infrastructure, security, data integrity, observability, and runtime wiring. Every finding includes evidence, failure mode, severity, likelihood, blast radius, confidence, remediation, verification, rollback, residual risk, and disposition.

## App Builder operating modes

### Design-only

Produces requirements, domain model, architecture, APIs, data model, security model, deployment design, verification plan, and alternatives. No implementation.

### MVP build

Builds the smallest deployable end-to-end application satisfying explicit acceptance criteria. Nice-to-have work remains excluded.

### Production hardening

Audits and hardens an existing application without adding unrelated product features.

### Regulated high assurance

Adds mandatory controls for high-consequence systems:

- identity and access boundaries;
- privileged administrator separation;
- immutable audit receipts;
- transaction atomicity and concurrency;
- ledger and data invariants;
- idempotency;
- runtime module registration and route reachability;
- trusted external-data provenance;
- no fabricated production fallback values;
- backend-configured product rules;
- data retention and privacy;
- incident observability;
- rollback and compensating actions.

The generic profile is `profiles/regulated-fullstack-app-builder.json`.

## Twelve-stage App Builder SOP

1. Intent and mission anchor
2. Repository evidence and current state
3. Product requirements and domain model
4. Product and system architecture
5. Risk, security, and integrity design
6. Task and termination contract compilation
7. Backend implementation
8. Data and persistence
9. Frontend implementation
10. Deployment preparation
11. Integrated runtime and browser verification
12. Independent adjudication and release candidate

Every stage declares required artifacts, produced artifacts, evidence digests, retry ceiling, checkpoint behavior, approval transition, and specialist skill.

## Human approval boundaries

RC3 separates:

- design approval;
- architecture approval;
- implementation-plan approval;
- production approval;
- release approval.

One approval cannot be reused silently for another operation, target, or phase.

## Git and non-Git workspaces

Git is optional for active development.

### Git-isolated mode

Use branches or worktrees when Git is healthy and intentionally selected.

### Non-Git-isolated mode

Bind work to:

- absolute workspace root;
- source manifest or digest;
- allowed and forbidden paths;
- artifact output paths;
- Execution Fabric job identity;
- before/after file-state evidence;
- typed handoff and validation receipts.

Do not initialize or repair Git implicitly. Final GitHub publication is a separate operation.

## Repository intelligence

### Codebase Memory

Use for exact symbols, callers, callees, routes, snippets, structural paths, and impact questions. Mutating tools remain denied in read-only operation.

### Graphify

Use for broad architecture, communities, documentation relationships, diagrams, and multimodal context.

### Direct source and runtime

Graphs identify likely structure. Current source, tests, logs, browser evidence, service responses, database evidence, and runtime wiring prove behavior.

## Historical implementation evidence

A historical snapshot must preserve:

- source identity and time/revision;
- direct code facts;
- implemented versus merely drafted surfaces;
- module registration and route reachability state;
- current requirement conflicts;
- disabled guards and insecure authority boundaries;
- mock, random, or fallback data;
- atomicity and persistence limitations;
- production-readiness limitations.

Example classification:

```text
historical implementation evidence = supporting
current requirements = authoritative intent
current source = authoritative implementation
current runtime evidence = authoritative behavior
```

## Second Brain MCP

The bundled MCP declaration uses `MELLONELAY_SECOND_BRAIN_TOKEN` and a remote HTTP endpoint. Second Brain may retrieve or retain approved source-linked summaries, decisions, failure patterns, and handoffs. It cannot route, execute, approve, verify, deploy, or declare completion.

Authentication must be proved in a fresh client process. A configured environment variable is not proof that the active process inherited it or that an MCP call completed.

## Config and hooks

Global configuration establishes shared client defaults and MCP declarations. Project configuration establishes project root, trust, sandbox, approval, runtime, and project-specific tool behavior. Project configuration must not duplicate global entries without a deliberate override.

Hooks provide defense in depth and context. They are not the execution authority. RC3 hooks:

- inject authority context at session and prompt boundaries;
- deny recognized direct consequential tool calls outside Execution Fabric;
- preserve authority and evidence context across compaction;
- keep subagents non-authoritative;
- require evidence review after tool calls.

Configuration, hook declaration, hook invocation, hook completion, and intended effect are separate states and must be verified separately.

## Typed handoffs and termination

`schemas/typed-handoff.schema.json` preserves findings, evidence, edge cases, validation, open questions, unchecked scope, and status.

`schemas/termination-contract.schema.json` bounds iterations, tokens, wall time, cost, repeated errors, no-progress cycles, external stop, and authority violations. Exact terminal reasons must be retained.

## Full phase demonstration

A complete demonstration must show:

```text
configured
→ discovered
→ trusted
→ authenticated
→ callable
→ executed
→ completed
→ verified
```

For the complete App Builder:

- Phase 1: intent and approvals
- Phase 2: repository knowledge and lineage
- Phase 3: product, domain, architecture, and risk design
- Phase 4: artifact-gated implementation
- Phase 5: authorized defensive red-team review
- Phase 6: runtime and browser verification
- Phase 7: governed Second Brain continuity
- Phase 8: durable bounded loop and recovery
- Phase 9: release reconciliation and human decision

Static validation proves configuration and contract shape only. End-to-end readiness requires actual invocation, tool calls, tests, runtime evidence, browser evidence, Quorum review, and human acceptance.
