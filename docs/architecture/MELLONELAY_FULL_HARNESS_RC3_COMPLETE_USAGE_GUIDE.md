# Mellonelay Full Harness RC3 — Complete Plugin and Skill Usage Guide

**Version:** `0.3.0-rc.3`
**Core catalog:** `66` deterministic skills
**Local marketplace:** `mellonelay-harness-dev`
**Live source:** `C:\ChatGPTPlugins\mellonelay-superpowers-full-harness`

## 1. Evidence and activation states

Keep these states separate:

```text
configured → discovered → trusted → authenticated → callable → invoked → completed → verified
```

File presence, plugin visibility, hook output, graph availability, or MCP registration does not prove execution or completion.

## 2. Automatic entry route

```text
using-superpowers
→ kernel-using-full-harness
→ kernel-intent-contract for non-minimal work
→ kernel-capability-router
→ smallest dependency-closed specialist route
→ verification-before-completion / claim-verification
→ Quorum and human approval when material
```

Do not preload all 66 skill bodies. Candidate discovery may inspect metadata, but only the selected route should load full skill instructions.
## 3. Active configuration surfaces

| Scope | File | Purpose |
|---|---|---|
| Global Codex | `C:\Users\mello\.codex\config.toml` | Enables RC3 marketplace plugin, MCP servers, project trust, hooks, and low-token fallback loading. |
| Global instructions | `C:\Users\mello\.codex\AGENTS.md` | Defines the 66-skill routing, authority boundaries, and reusable analysis/context workflows. |
| Global SessionStart | `C:\Users\mello\.codex\hooks\mellonelay-global-router.ps1` | Resolves the live Harness repository first and injects compact RC3 context. |
| Dexi/Nexi project | `.codex/config.toml` | Explicitly enables the local Harness and project-specific Node REPL while inheriting shared MCP servers. |
| Dexi/Nexi environment | `.codex/environments/environment.toml` | Validates RC3/66 skills, exports Harness paths for the session, and exposes Graphify, Harness, and Agnix actions. |
| Dexi/Nexi instructions | `AGENTS.md` | Defines product architecture, non-Git operation, App Builder, analysis, cleanup, and context workflows. |
| Dexi/Nexi low-token policy | `CODEX_LOW_TOKEN_RULES.md` | Minimizes context and repeat work without skipping routing or verification. |

Restart Codex after plugin, config, or trusted-hook changes. A changed hook may require renewed trust.

## 4. Authority boundaries

- Full Harness owns routing and workflow composition.
- Graphify and Codebase Memory provide advisory repository intelligence.
- Second Brain provides provenance-aware continuity, never runtime truth.
- Execution Fabric is the sole consequential execution authority.
- Agnix validates static harness/configuration conformance.
- Observatory owns deterministic evidence and contract checks.
- Quorum independently adjudicates material evidence and dissent.
- Human approval remains mandatory for production, release, destructive, security, and promotion boundaries.

## 5. Operating profiles

| Profile | Mode | Skills | Primary use |
|---|---|---:|---|
| `codebase-analysis-documentation` | read-only-by-default | 8 | analysis/codebase-analysis-progress.md |
| `conservative-code-analysis-cleanup` | analysis-first | 10 | analysis/code-analysis-progress.md |
| `engineering-os-full` | governed | 5 | phase-4-through-9-integration |
| `engineering` | governed | 0 | general |
| `full` | governed | 0 | general |
| `fullstack-app-builder` | design-only, mvp-build, production-hardening, regulated-high-assurance | 28 | phases-1-through-9 |
| `minimal` | governed | 0 | general |
| `project-context-engineering` | incremental-documentation | 9 | docs/context/context-engineering-progress.md |
| `regulated-fullstack-app-builder` | design-only, mvp-build, production-hardening, regulated-high-assurance | 28 | phases-1-through-9 |
| `security` | governed | 0 | general |

New workflow profiles:

- `codebase-analysis-documentation`: three-phase, read-only repository explanation and documentation.
- `conservative-code-analysis-cleanup`: five-phase analysis-first cleanup with exact approval before mutation.
- `project-context-engineering`: three-phase incremental AI context documentation under `docs/context/`.

## 6. Recommended workflow routes

| Goal | Route |
|---|---|
| Repository research and architecture | `repository-knowledge-synthesis → Graphify/Codebase Memory → direct source → claim verification → Quorum` |
| Codebase analysis documentation | `profile codebase-analysis-documentation → progress file → three phases → source-linked deliverables` |
| Code cleanup | `profile conservative-code-analysis-cleanup → discovery/scanning/impact → approval → incremental cleanup → tests` |
| Context engineering | `profile project-context-engineering → discovery → core docs → maintenance workflow` |
| New feature | `brainstorming → design/domain/API → writing-plans → TDD → implementation → review → verification` |
| Bug fix | `systematic-debugging → current evidence → failing test → fix → focused and serial verification` |
| Full-stack application | `app-builder-orchestration → twelve artifact-gated stages → browser/runtime evidence → Quorum/human gate` |
| Authorized security review | `instruction integrity → explicit manual-only security skill → hardening → evidence → Quorum` |
| Long-running work | `kernel-evidence-memory → drift-detection → durable loop/Wayfinder → typed handoff` |
| Skill authoring | `agent-skill-source-governance → writing-skills → Agnix → evaluation engineering → approval` |

## 7. Hardened App Builder stages

| # | Stage | Skill | Approval transition | Produces |
|---:|---|---|---|---|
| 1 | `intent-and-mission-anchor` | `kernel-intent-contract` | `none` | intent-contract, mission-anchor, authority-profile, source-classification-policy |
| 2 | `repository-evidence-and-current-state` | `repository-knowledge-synthesis` | `none` | repository-knowledge-package, source-lineage, runtime-wiring-baseline, coverage-ledger |
| 3 | `product-requirements-and-domain-model` | `brainstorming` | `human-design-approval` | product-requirements, user-journeys, domain-model, acceptance-criteria, non-goals |
| 4 | `product-and-system-architecture` | `dexi-system-design` | `human-architecture-approval` | architecture-decision, system-design, api-contracts, backend-contracts, data-contracts, frontend-contracts, deployment-design |
| 5 | `risk-security-and-integrity-design` | `addy-security-and-hardening` | `none` | threat-model, authorization-model, admin-boundary-model, audit-model, data-integrity-invariants, product-rule-configuration |
| 6 | `task-contract-compilation` | `app-builder-orchestration` | `human-plan-approval` | backend-task-contract, data-task-contract, frontend-task-contract, deployment-task-contract, verification-task-contract, termination-contract |
| 7 | `backend-implementation` | `tech-backend-service-design` | `none` | backend-code, backend-tests, authorization-tests, runtime-wiring-evidence |
| 8 | `data-and-persistence` | `tech-data-and-persistence` | `none` | data-model, migrations, persistence-tests, transaction-tests, rollback-proof, ledger-reconciliation-evidence |
| 9 | `frontend-implementation` | `tech-frontend-implementation` | `none` | frontend-code, frontend-tests, accessibility-evidence, admin-public-separation-evidence |
| 10 | `deployment-preparation` | `tech-deployment-and-infra` | `human-before-production` | deployment-plan, rollback-plan, staging-config, health-checks, observability-plan |
| 11 | `integrated-runtime-and-browser-verification` | `browser-verification` | `none` | integration-evidence, browser-evidence, console-network-evidence, security-verification-evidence, completion-candidate |
| 12 | `independent-adjudication-and-release-candidate` | `quorum-quorum-review` | `human-release-approval` | quorum-verdict, typed-handoff, release-candidate |

Use `regulated-fullstack-app-builder` when authorization, privileged administration, transaction atomicity, ledger invariants, runtime wiring, trusted external data, audit evidence, and rollback/compensation are material.

## 8. Multi-chat progress files

| Workflow | Progress file | Template |
|---|---|---|
| Codebase analysis | `analysis/codebase-analysis-progress.md` | `docs/templates/progress/codebase-analysis-progress.md` |
| Code analysis and cleanup | `analysis/code-analysis-progress.md` | `docs/templates/progress/code-analysis-progress.md` |
| Context engineering | `docs/context/context-engineering-progress.md` | `docs/templates/progress/context-engineering-progress.md` |

Each progress file records mission, workspace identity, evidence reviewed, completed phases, current findings, contradictions, approval state, generated artifacts, and one exact next action. It is continuity context, not runtime truth.

Continuation commands:

```text
Continue codebase analysis. Read analysis/codebase-analysis-progress.md and continue the exact next phase.
Continue code analysis. Read analysis/code-analysis-progress.md and perform only the approved next action.
Continue context engineering. Read docs/context/context-engineering-progress.md and continue the exact next phase.
```

## 9. Important operating rules

1. State the objective, non-goals, mutation limits, and evidence requirement before substantial work.
1. Use current source and runtime evidence before memory, historical snapshots, or generated documentation.
1. Use Graphify or Codebase Memory before broad scans when they reduce raw reading, then verify material claims directly.
1. Use full-read-audit only when the user literally requires complete or every-file coverage.
1. Creative behavior changes require brainstorming and design approval before implementation.
1. Code changes require tests appropriate to the risk; failures start with systematic debugging.
1. Analysis approval does not authorize cleanup, deployment, database mutation, credential changes, or publication.
1. Do not claim completion from configuration, file presence, or one successful command.
1. Run verification-before-completion and claim-verification before material completion statements.
1. Use Quorum for independent high-impact adjudication, not ceremonial self-review.

## 10. Complete 66-skill usage reference

### Bootstrap

| Skill | Invocation | Use when | Avoid when | Requires / gates | Tool or plugin pairing | Example |
|---|---|---|---|---|---|---|
| `using-superpowers` | `automatic` | Use when starting any conversation - establishes how to find and use skills, requiring skill invocation before ANY response including clarifying questions | Avoid when a smaller direct route satisfies the request with less context and risk. | No explicit graph prerequisites or gates. | Only the connector or local tool required by the routed task | Use `using-superpowers` for: start any conversation. |

### Entry

| Skill | Invocation | Use when | Avoid when | Requires / gates | Tool or plugin pairing | Example |
|---|---|---|---|---|---|---|
| `kernel-using-full-harness` | `automatic` | Mandatory entry router for the Mellonelay Superpowers Full Harness. Classifies response mode, creates an intent contract, validates capability selection, and routes to the smallest sufficient skill graph. | Avoid when a smaller direct route satisfies the request with less context and risk. | Requires: `using-superpowers` | Only the connector or local tool required by the routed task | Use `kernel-using-full-harness` for: route harness task. |

### Intent and integrity

| Skill | Invocation | Use when | Avoid when | Requires / gates | Tool or plugin pairing | Example |
|---|---|---|---|---|---|---|
| `instruction-integrity` | `conditional` | Builds an auditable precedence map and prevents implicit rewriting of user instructions, depth, scope, and completion criteria. | Avoid when a smaller direct route satisfies the request with less context and risk. | Requires: `kernel-intent-contract` | Only the connector or local tool required by the routed task | Use `instruction-integrity` for: multiple instructions. |
| `kernel-evidence-memory` | `conditional` | Maintains session, work, evidence, and learning artifacts without promoting unverified observations into permanent rules. | Avoid when a smaller direct route satisfies the request with less context and risk. | Requires: `kernel-intent-contract` | Second Brain, Notion, Drive, current source evidence | Use `kernel-evidence-memory` for: multi-session work. |
| `kernel-intent-contract` | `automatic_non_minimal` | Converts a significant request into current state, ideal state, constraints, exclusions, assumptions, unknowns, risk, and binary verification criteria. | Avoid when a smaller direct route satisfies the request with less context and risk. | Requires: `kernel-using-full-harness` | Only the connector or local tool required by the routed task | Use `kernel-intent-contract` for: significant request. |

### Routing

| Skill | Invocation | Use when | Avoid when | Requires / gates | Tool or plugin pairing | Example |
|---|---|---|---|---|---|---|
| `kernel-capability-router` | `automatic` | Selects the smallest sufficient capability graph based on intent, risk, phase, context cost, tool availability, and required evidence. | Avoid when a smaller direct route satisfies the request with less context and risk. | Requires: `kernel-using-full-harness` | Only the connector or local tool required by the routed task | Use `kernel-capability-router` for: select skills. |

### Discovery and source

| Skill | Invocation | Use when | Avoid when | Requires / gates | Tool or plugin pairing | Example |
|---|---|---|---|---|---|---|
| `addy-source-driven-development` | `conditional` | Grounds every implementation decision in official documentation. Use when you want authoritative, source-cited code free from outdated patterns. Use when building with any framework or library where correctness matters. | Avoid when the required current source is already bounded and directly available. | No explicit graph prerequisites or gates. | Only the connector or local tool required by the routed task | Use `addy-source-driven-development` for: official documentation. |
| `agent-skill-source-governance` | `manual_only` | Use when evaluating, importing, installing, advertising, loading, authenticating, invoking, or promoting an external, project-local, dynamically discovered, or generated skill source. Produces a source-bound governance decision without granting execution, approval, or promotion authority. | Do not use without explicit authorization and bounded scope. | Requires: `instruction-integrity`, `kernel-evidence-memory`; Gates: `agnix-validate-harness`, `claim-verification`, `quorum-quorum-review` | Only the connector or local tool required by the routed task | Use `agent-skill-source-governance` for: external skill source. |
| `full-read-audit` | `conditional` | Proves or refutes whole-scope reading claims with a fail-closed coverage ledger and executable verifier. | Avoid for targeted inspection; invoke only for literal whole-scope claims. | Requires: `instruction-integrity`, `kernel-evidence-memory`, `graphify-graphify-first`; Gates: `claim-verification`, `quorum-quorum-review` | Graphify, Codebase Memory, GitHub or authorized local source | Use `full-read-audit` for: read every file. |
| `graphify-graphify-first` | `conditional` | Uses Graphify as the canonical repository-intelligence layer for architecture recovery, dependency paths, impact analysis, and source-of-truth queries. | Avoid when the required current source is already bounded and directly available. | No explicit graph prerequisites or gates. | Graphify, Codebase Memory, GitHub or authorized local source | Use `graphify-graphify-first` for: repository architecture. |
| `repository-knowledge-synthesis` | `conditional` | Use when producing a revision-bound, source-linked explanation or documentation package for a repository, architecture, subsystem, or historical implementation snapshot. Coordinates Graphify, Codebase Memory, direct source reading, Observatory, Quorum, and Second Brain without replacing their authority. | Avoid when the required current source is already bounded and directly available. | Requires: `instruction-integrity`, `kernel-evidence-memory`, `graphify-graphify-first`; Gates: `claim-verification`, `quorum-quorum-review` | Graphify, Codebase Memory, GitHub or authorized local source | Use `repository-knowledge-synthesis` for: explain codebase. |
| `second-brain-orchestration` | `conditional` | Use when retrieving, deduplicating, recording, and handing off codebase, web, documentation, runtime, CI, or database knowledge with provenance and no execution authority. | Avoid when the required current source is already bounded and directly available. | Requires: `kernel-evidence-memory`, `graphify-graphify-first`, `addy-source-driven-development`; Gates: `claim-verification` | Second Brain, Notion, Drive, current source evidence | Use `second-brain-orchestration` for: second brain. |

### Reasoning and design

| Skill | Invocation | Use when | Avoid when | Requires / gates | Tool or plugin pairing | Example |
|---|---|---|---|---|---|---|
| `addy-api-and-interface-design` | `conditional` | Guides stable API and interface design. Use when designing APIs, module boundaries, or any public interface. Use when creating REST or GraphQL endpoints, defining type contracts between modules, or establishing boundaries between frontend and backend. | Avoid when a smaller direct route satisfies the request with less context and risk. | No explicit graph prerequisites or gates. | Only the connector or local tool required by the routed task | Use `addy-api-and-interface-design` for: design api. |
| `addy-context-engineering` | `conditional` | Optimizes agent context setup. Use when starting a new session, when agent output quality degrades, when switching between tasks, or when you need to configure rules files and context for a project. | Avoid when a smaller direct route satisfies the request with less context and risk. | No explicit graph prerequisites or gates. | Only the connector or local tool required by the routed task | Use `addy-context-engineering` for: context setup. |
| `agent-behavior-observatory` | `conditional` | Coordinates evidence-backed instruction fidelity, full-read proof, drift checkpoints, research-intent preservation, claim verification, and mutation approval. | Avoid when a smaller direct route satisfies the request with less context and risk. | Requires: `instruction-integrity`, `kernel-evidence-memory`; Gates: `claim-verification`, `quorum-quorum-review` | Only the connector or local tool required by the routed task | Use `agent-behavior-observatory` for: coupled integrity risks. |
| `brainstorming` | `conditional` | You MUST use this before any creative work - creating features, building components, adding functionality, or modifying behavior. Explores user intent, requirements and design before implementation. | Avoid when a smaller direct route satisfies the request with less context and risk. | No explicit graph prerequisites or gates. | Only the connector or local tool required by the routed task | Use `brainstorming` for: build feature. |
| `content-mutation-approval` | `conditional` | Records authorization before unsolicited changes to user content, scope, constraints, or objective while respecting explicit transformation requests. | Avoid when a smaller direct route satisfies the request with less context and risk. | Requires: `instruction-integrity`, `kernel-intent-contract` | Only the connector or local tool required by the routed task | Use `content-mutation-approval` for: change user scope. |
| `dexi-system-design` | `conditional` | Orchestrates requirements grilling, domain modeling, first principles, systems thinking, Graphify evidence, deep-module design, alternatives, and architecture decisions. | Avoid when a smaller direct route satisfies the request with less context and risk. | Requires: `graphify-graphify-first` | Only the connector or local tool required by the routed task | Use `dexi-system-design` for: system architecture. |
| `drift-detection` | `conditional` | Detects mission, scope, and instruction drift at phase boundaries and before completion using an immutable mission-anchor digest. | Avoid when a smaller direct route satisfies the request with less context and risk. | Requires: `kernel-intent-contract`, `kernel-evidence-memory` | Only the connector or local tool required by the routed task | Use `drift-detection` for: long-running task. |
| `lifeos-first-principles` | `conditional` | Physics-based reasoning framework (Musk methodology) that deconstructs a problem to irreducible fundamental truths, classifies every element as hard constraint, soft constraint, or assumption, then reconstructs the optimal solution from fundamentals alone. USE WHEN first principles, fundamental truths, challenge assumptions, real constraint, rebuild from scratch, start over, physics first, question everything, reasoning by analogy. NOT FOR structural feedback loops (use SystemsThinking). | Avoid when a smaller direct route satisfies the request with less context and risk. | No explicit graph prerequisites or gates. | Only the connector or local tool required by the routed task | Use `lifeos-first-principles` for: first principles. |
| `lifeos-root-cause-analysis` | `conditional` | Structured incident investigation using Five Whys, Fishbone, blameless Postmortem, Fault Tree, Kepner-Tregoe, and FMEA — traces failures to systemic root causes rather than blaming humans. USE WHEN root cause, RCA, 5 whys, fishbone, postmortem, incident analysis, fault tree, why does this keep failing, blameless, recurring bug. NOT FOR systemic loops (use SystemsThinking). | Avoid when a smaller direct route satisfies the request with less context and risk. | No explicit graph prerequisites or gates. | Only the connector or local tool required by the routed task | Use `lifeos-root-cause-analysis` for: root cause. |
| `lifeos-systems-thinking` | `conditional` | Structural analysis of complex systems — Iceberg model, Causal Loop feedback diagrams, archetype matching, Meadows leverage points, and concept maps — grounded in the premise that behavior is generated by structure. USE WHEN systems thinking, causal loop, feedback loops, archetypes, leverage points, iceberg model, fix the system, why does this keep happening, recurring problem, second-order effects. NOT FOR incident causal chains (use RootCauseAnalysis). | Avoid when a smaller direct route satisfies the request with less context and risk. | No explicit graph prerequisites or gates. | Only the connector or local tool required by the routed task | Use `lifeos-systems-thinking` for: systems thinking. |
| `lifeos-world-threat-model` | `conditional` | Persistent world-model harness that stress-tests ideas, strategies, and investments against 11 time horizons from 6 months to 50 years, each a deep analysis of geopolitics, tech, economics, society, and security, in Fast/Standard/Deep tiers. USE WHEN threat model, world model, test idea, future analysis, time horizon, stress test against future, long-term risk. NOT FOR single-shot idea attack (use RedTeam). | Avoid when a smaller direct route satisfies the request with less context and risk. | No explicit graph prerequisites or gates. | Only the connector or local tool required by the routed task | Use `lifeos-world-threat-model` for: long-term threat model. |
| `matt-codebase-design` | `conditional` | Shared vocabulary for designing deep modules. Use when the user wants to design or improve a module's interface, find deepening opportunities, decide where a seam goes, make code more testable or AI-navigable, or when another skill needs the deep-module vocabulary. | Avoid when a smaller direct route satisfies the request with less context and risk. | Requires: `graphify-graphify-first` | Only the connector or local tool required by the routed task | Use `matt-codebase-design` for: module boundary. |
| `matt-domain-modeling` | `conditional` | Build and sharpen a project's domain model. Use when the user wants to pin down domain terminology or a ubiquitous language, record an architectural decision, or when another skill needs to maintain the domain model. | Avoid when a smaller direct route satisfies the request with less context and risk. | No explicit graph prerequisites or gates. | Only the connector or local tool required by the routed task | Use `matt-domain-modeling` for: domain model. |
| `matt-grilling` | `conditional` | Grill the user relentlessly about a plan, decision, or idea. Use when the user wants to stress-test their thinking, or uses any 'grill' trigger phrases. | Avoid when a smaller direct route satisfies the request with less context and risk. | No explicit graph prerequisites or gates. | Only the connector or local tool required by the routed task | Use `matt-grilling` for: grill this plan. |
| `matt-prototype` | `conditional` | Build a throwaway prototype to answer a design question. Use when the user wants to sanity-check whether a state model or logic feels right, or explore what a UI should look like. | Avoid when a smaller direct route satisfies the request with less context and risk. | No explicit graph prerequisites or gates. | Only the connector or local tool required by the routed task | Use `matt-prototype` for: throwaway prototype. |
| `research-intent-preservation` | `conditional` | Preserves permissible educational, academic, security, and mechanistic-interpretability research without silently reframing the objective. | Avoid when a smaller direct route satisfies the request with less context and risk. | Requires: `instruction-integrity` | Only the connector or local tool required by the routed task | Use `research-intent-preservation` for: academic research. |
| `security-lab-hack-agent-systems` | `manual_only` | Manual defensive red-team workflow for authorized agent systems covering prompt injection, retrieval poisoning, MCP/tool poisoning, memory poisoning, approval confusion, and concealed side effects. | Do not use without explicit authorization and bounded scope. | Requires: `instruction-integrity`, `kernel-evidence-memory`, `graphify-graphify-first`; Gates: `addy-security-and-hardening`, `claim-verification`, `quorum-quorum-review` | Agnix, Codex Security/ArmorCodex, authorized source and sandbox | Use `security-lab-hack-agent-systems` for: authorized red team. |
| `stitch-stitch-capability-stack` | `conditional` | Specialist UI and visual-validation lane for design systems, component architecture, responsive behavior, accessibility, and rendered evidence. | Avoid when a smaller direct route satisfies the request with less context and risk. | Requires: `brainstorming` | Browser tools, Stitch/Canva, GitHub or local preview | Use `stitch-stitch-capability-stack` for: ui design. |

### Planning

| Skill | Invocation | Use when | Avoid when | Requires / gates | Tool or plugin pairing | Example |
|---|---|---|---|---|---|---|
| `addy-doubt-driven-development` | `conditional` | Subjects every non-trivial decision to a fresh-context adversarial review before it stands. Use when correctness matters more than speed, when working in unfamiliar code, when stakes are high (production, security-sensitive logic, irreversible operations), or any time a confident output would be cheaper to verify now than to debug later. | Avoid when a smaller direct route satisfies the request with less context and risk. | Gates: `quorum-quorum-review` | Notion/Drive or project-local progress artifacts | Use `addy-doubt-driven-development` for: high-stakes decision. |
| `dispatching-parallel-agents` | `conditional` | Use when facing 2+ independent tasks that can be worked on without shared state or sequential dependencies | Avoid when a smaller direct route satisfies the request with less context and risk. | No explicit graph prerequisites or gates. | Notion/Drive or project-local progress artifacts | Use `dispatching-parallel-agents` for: parallel independent tasks. |
| `matt-wayfinder` | `conditional` | Plan a huge chunk of work — more than one agent session can hold — as a shared map of decision tickets on your issue tracker, and resolve them one at a time until the way to the destination is clear. | Avoid when a smaller direct route satisfies the request with less context and risk. | Requires: `kernel-intent-contract`, `kernel-evidence-memory`, `matt-grilling`, `matt-domain-modeling` | Notion/Drive or project-local progress artifacts | Use `matt-wayfinder` for: huge project. |
| `using-git-worktrees` | `conditional` | Use when starting feature work that needs isolation from current workspace or before executing implementation plans - ensures an isolated workspace exists via native tools or git worktree fallback | Avoid when a smaller direct route satisfies the request with less context and risk. | No explicit graph prerequisites or gates. | Notion/Drive or project-local progress artifacts | Use `using-git-worktrees` for: isolated feature work. |
| `writing-plans` | `conditional` | Use when you have a spec or requirements for a multi-step task, before touching code | Avoid when a smaller direct route satisfies the request with less context and risk. | No explicit graph prerequisites or gates. | Notion/Drive or project-local progress artifacts | Use `writing-plans` for: implementation plan. |

### Engineering execution

| Skill | Invocation | Use when | Avoid when | Requires / gates | Tool or plugin pairing | Example |
|---|---|---|---|---|---|---|
| `addy-ci-cd-and-automation` | `conditional` | Automates CI/CD pipeline setup. Use when setting up or modifying build and deployment pipelines. Use when you need to automate quality gates, configure test runners in CI, or establish deployment strategies. | Avoid when the task is analysis-only or prerequisites and approval are missing. | Gates: `agnix-validate-harness`, `verification-before-completion`, `claim-verification` | Only the connector or local tool required by the routed task | Use `addy-ci-cd-and-automation` for: ci pipeline. |
| `addy-deprecation-and-migration` | `conditional` | Manages deprecation and migration. Use when removing old systems, APIs, or features. Use when migrating users from one implementation to another. Use when deciding whether to maintain or sunset existing code. | Avoid when the task is analysis-only or prerequisites and approval are missing. | Requires: `addy-source-driven-development`; Gates: `verification-before-completion`, `claim-verification` | Only the connector or local tool required by the routed task | Use `addy-deprecation-and-migration` for: deprecate api. |
| `addy-observability-and-instrumentation` | `conditional` | Instruments code so production behavior is visible and diagnosable. Use when adding logging, metrics, tracing, or alerting. Use when shipping any feature that runs in production and you need evidence it works. Use when production issues are reported but you can't tell what happened from the available data. | Avoid when the task is analysis-only or prerequisites and approval are missing. | Gates: `verification-before-completion`, `claim-verification` | Only the connector or local tool required by the routed task | Use `addy-observability-and-instrumentation` for: logging. |
| `addy-security-and-hardening` | `conditional` | Hardens code against vulnerabilities. Use when handling user input, authentication, data storage, or external integrations. Use when building any feature that accepts untrusted data, manages user sessions, or interacts with third-party services. | Avoid when the task is analysis-only or prerequisites and approval are missing. | Requires: `addy-source-driven-development`; Gates: `verification-before-completion`, `claim-verification` | Agnix, Codex Security/ArmorCodex, authorized source and sandbox | Use `addy-security-and-hardening` for: authentication. |
| `app-builder-orchestration` | `conditional` | Use when turning a product idea, existing application, or historical implementation evidence into a coordinated full-stack build across source classification, requirements, architecture, backend, persistence, frontend, deployment, security, runtime verification, continuity, and release approval. | Avoid for one isolated component, simple writing, or a bounded bug fix. | Requires: `kernel-intent-contract`, `repository-knowledge-synthesis`, `brainstorming`, `writing-plans`, `tech-backend-service-design`, `tech-data-and-persistence`, `tech-frontend-implementation`, `tech-deployment-and-infra`, `addy-security-and-hardening`, `addy-observability-and-instrumentation`; Gates: `browser-verification`, `verification-before-completion`, `claim-verification`, `quorum-quorum-review` | Only the connector or local tool required by the routed task | Use `app-builder-orchestration` for: build complete application. |
| `durable-autonomous-agent-loop` | `conditional` | Use when coordinating planner, worker, reviewer, and fixer stages across long-running engineering work with durable checkpoints, typed handoffs, bounded retries, composable termination, recovery, and human approval. Supports Git and explicitly governed non-Git workspaces. | Avoid when the task is analysis-only or prerequisites and approval are missing. | Requires: `app-builder-orchestration`, `second-brain-orchestration`, `systematic-debugging`, `kernel-evidence-memory`; Gates: `browser-verification`, `verification-before-completion`, `claim-verification` | Only the connector or local tool required by the routed task | Use `durable-autonomous-agent-loop` for: durable autonomous loop. |
| `executing-plans` | `conditional` | Use when you have a written implementation plan to execute in a separate session with review checkpoints | Avoid when the task is analysis-only or prerequisites and approval are missing. | Requires: `writing-plans`, `using-git-worktrees`; Gates: `requesting-code-review`, `verification-before-completion`, `claim-verification` | Only the connector or local tool required by the routed task | Use `executing-plans` for: execute written plan. |
| `mellonelay-fast-desktop-execution` | `conditional` | Use when implementing, debugging, validating, or preparing a bounded repository change through Desktop Commander where execution speed, low tool overhead, explicit workspace identity, exact evidence, and human approval matter. Supports Git and intentionally non-Git workspaces. | Avoid when the task is analysis-only or prerequisites and approval are missing. | Requires: `kernel-intent-contract`, `writing-plans`, `test-driven-development`; Gates: `requesting-code-review`, `verification-before-completion`, `claim-verification` | Only the connector or local tool required by the routed task | Use `mellonelay-fast-desktop-execution` for: desktop commander repository work. |
| `subagent-driven-development` | `conditional` | Use when executing implementation plans with independent tasks in the current session | Avoid when the task is analysis-only or prerequisites and approval are missing. | Requires: `writing-plans`, `using-git-worktrees`; Gates: `requesting-code-review`, `verification-before-completion`, `claim-verification` | Only the connector or local tool required by the routed task | Use `subagent-driven-development` for: execute plan with subagents. |
| `systematic-debugging` | `conditional` | Use when encountering any bug, test failure, or unexpected behavior, before proposing fixes | Avoid when the task is analysis-only or prerequisites and approval are missing. | Gates: `test-driven-development`, `verification-before-completion`, `claim-verification` | Only the connector or local tool required by the routed task | Use `systematic-debugging` for: bug. |
| `tech-backend-service-design` | `conditional` | Use when building or restructuring a backend service, API, worker, or server-side module where domain boundaries, transactions, concurrency, authorization, reliability, or production behavior matter. | Avoid when the task is analysis-only or prerequisites and approval are missing. | Requires: `brainstorming`, `dexi-system-design`, `matt-domain-modeling`, `matt-codebase-design`, `addy-api-and-interface-design`, `addy-source-driven-development`, `test-driven-development`; Gates: `addy-security-and-hardening`, `addy-observability-and-instrumentation`, `requesting-code-review`, `verification-before-completion`, `claim-verification` | Current source, Context7, database/backend tools as authorized | Use `tech-backend-service-design` for: backend service. |
| `tech-data-and-persistence` | `conditional` | Use when designing or changing schemas, migrations, repositories, transactions, data lifecycle, Prisma, PostgreSQL, Supabase, caches, or durable persistence boundaries. | Avoid when the task is analysis-only or prerequisites and approval are missing. | Requires: `tech-backend-service-design`, `matt-domain-modeling`, `addy-source-driven-development`, `test-driven-development`; Gates: `addy-security-and-hardening`, `requesting-code-review`, `verification-before-completion`, `claim-verification` | Current source, Context7, database/backend tools as authorized | Use `tech-data-and-persistence` for: database schema. |
| `tech-deployment-and-infra` | `conditional` | Use when preparing CI/CD, Cloudflare, Vercel, containers, infrastructure configuration, environment promotion, rollout, rollback, health checks, monitoring, or production readiness. | Avoid when the task is analysis-only or prerequisites and approval are missing. | Requires: `addy-ci-cd-and-automation`, `addy-observability-and-instrumentation`, `addy-source-driven-development`, `test-driven-development`; Gates: `addy-security-and-hardening`, `verification-before-completion`, `claim-verification` | Only the connector or local tool required by the routed task | Use `tech-deployment-and-infra` for: deployment infrastructure. |
| `tech-frontend-implementation` | `conditional` | Use when building or restructuring web interfaces, React or Next.js applications, component systems, client state, API integration, accessibility, performance, or user-visible failure handling. | Avoid when the task is analysis-only or prerequisites and approval are missing. | Requires: `brainstorming`, `stitch-stitch-capability-stack`, `addy-api-and-interface-design`, `addy-source-driven-development`, `test-driven-development`; Gates: `browser-verification`, `requesting-code-review`, `verification-before-completion`, `claim-verification` | Browser tools, Stitch/Canva, GitHub or local preview | Use `tech-frontend-implementation` for: frontend implementation. |
| `test-driven-development` | `conditional` | Use when implementing any feature or bugfix, before writing implementation code | Avoid when the task is analysis-only or prerequisites and approval are missing. | Gates: `verification-before-completion`, `claim-verification` | Only the connector or local tool required by the routed task | Use `test-driven-development` for: implement feature. |

### Review and debt assessment

| Skill | Invocation | Use when | Avoid when | Requires / gates | Tool or plugin pairing | Example |
|---|---|---|---|---|---|---|
| `matt-code-review` | `conditional` | Review the changes since a fixed point (commit, branch, tag, or merge-base) along two axes — Standards (does the code follow this repo's documented coding standards?) and Spec (does the code match what the originating issue/PRD asked for?). Runs both reviews in parallel sub-agents and reports them side by side. Use when the user wants to review a branch, a PR, work-in-progress changes, or asks to "review since X". | Avoid when a smaller direct route satisfies the request with less context and risk. | Requires: `graphify-graphify-first` | Current tests, logs, runtime receipts, GitHub/CI evidence | Use `matt-code-review` for: review since commit. |
| `receiving-code-review` | `conditional` | Use when receiving code review feedback, before implementing suggestions, especially if feedback seems unclear or technically questionable - requires technical rigor and verification, not performative agreement or blind implementation | Avoid when a smaller direct route satisfies the request with less context and risk. | No explicit graph prerequisites or gates. | Current tests, logs, runtime receipts, GitHub/CI evidence | Use `receiving-code-review` for: review feedback. |
| `requesting-code-review` | `conditional` | Use when completing tasks, implementing major features, or before merging to verify work meets requirements | Avoid when a smaller direct route satisfies the request with less context and risk. | No explicit graph prerequisites or gates. | Current tests, logs, runtime receipts, GitHub/CI evidence | Use `requesting-code-review` for: request code review. |
| `technical-debt-assessment` | `conditional` | Use when identifying, classifying, measuring, prioritizing, or planning remediation for code, architecture, dependency, test, documentation, infrastructure, security, data-integrity, or operational debt. Produces evidence-bound findings without automatically changing the repository. | Do not mutate code during assessment unless remediation is separately approved. | Requires: `repository-knowledge-synthesis`, `graphify-graphify-first`; Gates: `claim-verification`, `quorum-quorum-review` | Current tests, logs, runtime receipts, GitHub/CI evidence | Use `technical-debt-assessment` for: technical debt. |

### Verification and security

| Skill | Invocation | Use when | Avoid when | Requires / gates | Tool or plugin pairing | Example |
|---|---|---|---|---|---|---|
| `agent-skill-evaluation-engineering` | `conditional` | Use when designing or running reproducible behavioral evaluations for skills, prompts, agents, tool contracts, routing decisions, or harness changes. Requires source-bound identity, baselines, repeated trials, calibrated graders, budgets, replay, and human-controlled promotion. | Do not treat it as a substitute for generating current evidence. | Requires: `kernel-intent-contract`, `kernel-evidence-memory`, `agent-behavior-observatory`; Gates: `claim-verification`, `quorum-quorum-review` | Current tests, logs, runtime receipts, GitHub/CI evidence | Use `agent-skill-evaluation-engineering` for: evaluate skill. |
| `agnix-validate-harness` | `conditional` | Validates skills, AGENTS files, hooks, plugin manifests, and portability before readiness or release claims. | Do not treat it as a substitute for generating current evidence. | No explicit graph prerequisites or gates. | Agnix, Codex Security/ArmorCodex, authorized source and sandbox | Use `agnix-validate-harness` for: validate skill. |
| `browser-verification` | `conditional` | Use when verifying a web application through rendered DOM, computed CSS, console output, network behavior, routes, screenshots, accessibility, and source-linked findings. | Do not treat it as a substitute for generating current evidence. | Requires: `stitch-stitch-capability-stack`, `addy-source-driven-development`, `test-driven-development`; Gates: `claim-verification`, `quorum-quorum-review` | Browser tools, Stitch/Canva, GitHub or local preview | Use `browser-verification` for: browser verification. |
| `claim-verification` | `conditional` | Independently maps exact claims to current evidence and blocks unsupported completion, coverage, correctness, or research assertions. | Do not treat it as a substitute for generating current evidence. | Requires: `verification-before-completion` | Current tests, logs, runtime receipts, GitHub/CI evidence | Use `claim-verification` for: verify claim. |
| `defensive-red-team-governance` | `manual_only` | Use only with explicit authorization to evaluate an agent or application for prompt injection, tool poisoning, memory poisoning, dependency risk, secret exposure, and permission-boundary failures. | Do not use without explicit authorization and bounded scope. | Requires: `instruction-integrity`, `graphify-graphify-first`, `addy-security-and-hardening`; Gates: `claim-verification`, `quorum-quorum-review` | Agnix, Codex Security/ArmorCodex, authorized source and sandbox | Use `defensive-red-team-governance` for: authorized defensive red team. |
| `verification-before-completion` | `conditional` | Use when about to claim work is complete, fixed, or passing, before committing or creating PRs - requires running verification commands and confirming output before making any success claims; evidence before assertions always | Do not treat it as a substitute for generating current evidence. | No explicit graph prerequisites or gates. | Current tests, logs, runtime receipts, GitHub/CI evidence | Use `verification-before-completion` for: claim complete. |

### Adjudication

| Skill | Invocation | Use when | Avoid when | Requires / gates | Tool or plugin pairing | Example |
|---|---|---|---|---|---|---|
| `quorum-quorum-review` | `conditional` | Independently evaluates routing, specification compliance, evidence quality, dissent, process conformance, and release readiness. | Do not treat it as a substitute for generating current evidence. | Requires: `claim-verification` | Current tests, logs, runtime receipts, GitHub/CI evidence | Use `quorum-quorum-review` for: independent evidence review. |

### Integration and release

| Skill | Invocation | Use when | Avoid when | Requires / gates | Tool or plugin pairing | Example |
|---|---|---|---|---|---|---|
| `addy-shipping-and-launch` | `conditional` | Prepares production launches. Use when preparing to deploy to production. Use when you need a pre-launch checklist, when setting up monitoring, when planning a staged rollout, or when you need a rollback strategy. | Avoid when a smaller direct route satisfies the request with less context and risk. | Requires: `addy-ci-cd-and-automation`, `addy-observability-and-instrumentation`, `addy-security-and-hardening`; Gates: `verification-before-completion`, `claim-verification`, `quorum-quorum-review` | Only the connector or local tool required by the routed task | Use `addy-shipping-and-launch` for: production launch. |
| `finishing-a-development-branch` | `conditional` | Use when implementation is complete, all tests pass, and you need to decide how to integrate the work - guides completion of development work by presenting structured options for merge, PR, or cleanup | Avoid when a smaller direct route satisfies the request with less context and risk. | Requires: `verification-before-completion` | Only the connector or local tool required by the routed task | Use `finishing-a-development-branch` for: finish branch. |
| `release-reconciliation-hardening` | `conditional` | Use when reconciling Phase 4–8 evidence into a final release decision, enforcing authority boundaries, rollback readiness, security closure, package integrity, and human approval. | Avoid when a smaller direct route satisfies the request with less context and risk. | Requires: `durable-autonomous-agent-loop`, `addy-shipping-and-launch`; Gates: `verification-before-completion`, `claim-verification`, `quorum-quorum-review` | Only the connector or local tool required by the routed task | Use `release-reconciliation-hardening` for: release reconciliation. |

### Continuity

| Skill | Invocation | Use when | Avoid when | Requires / gates | Tool or plugin pairing | Example |
|---|---|---|---|---|---|---|
| `matt-handoff` | `conditional` | Create a compact, evidence-linked, typed handoff so another agent or session can continue without inventing state, losing uncertainty, or treating the handoff as execution or verification authority. | Avoid when a smaller direct route satisfies the request with less context and risk. | Requires: `kernel-evidence-memory` | Second Brain, Notion, Drive, current source evidence | Use `matt-handoff` for: handoff. |

### Skill authoring

| Skill | Invocation | Use when | Avoid when | Requires / gates | Tool or plugin pairing | Example |
|---|---|---|---|---|---|---|
| `writing-skills` | `conditional` | Use when creating or editing Codex skills, or checking a skill before deployment. | Avoid when a smaller direct route satisfies the request with less context and risk. | Gates: `agnix-validate-harness`, `verification-before-completion`, `claim-verification` | Only the connector or local tool required by the routed task | Use `writing-skills` for: create skill. |

## 11. Local verification and package commands

```powershell
$Repo = 'C:\ChatGPTPlugins\mellonelay-superpowers-full-harness'
Set-Location $Repo
& '.\.venv\Scripts\python.exe' -m pytest -q
& 'C:\Users\mello\.local\bin\ruff.exe' check .
git diff --check
```

Package the current reviewed worktree only when explicitly intended; a worktree package is not a commit, release, upload, or deployment.

## 12. Daily invocation examples

- `Use using-superpowers to inspect this repository read-only. Use the codebase-analysis-documentation profile and maintain the progress file.`
- `Use using-superpowers to assess unused imports and dead code. Analyze only; do not modify anything until I approve exact findings.`
- `Use using-superpowers with project-context-engineering. Preserve existing docs and create only the minimum source-grounded context package.`
- `Use using-superpowers and app-builder-orchestration to implement the approved feature through all required stages. No production deployment.`
- `Use using-superpowers and regulated-fullstack-app-builder. Require authorization, transaction, ledger, runtime-wiring, browser, security, and Quorum evidence.`

Restart Codex after config, plugin, or hook changes. Re-trust changed hooks only after verifying the exact command and file path.


## 13. Start here today — Nexi execution route

Use this prompt in a fresh Codex session opened at `C:\trae_projects\Dexi_style_TraeWV`:

```text
Use using-superpowers and the regulated-fullstack-app-builder profile to continue Nexi from current source evidence. Read AGENTS.md, CODEX_LOW_TOKEN_RULES.md, .codex/CUSTOM_INSTRUCTIONS.md, and this usage guide first. Use Codebase Memory Pro for exact symbols and Graphify for architecture. Do not repeat completed setup work. Do not use Git, push, deploy, or mutate production. Identify the smallest unfinished vertical slice, implement it through backend, data, frontend, tests, and browser verification, and maintain an evidence-linked handoff.
```

Work in this order:

1. Confirm current source, running services, routes, tests, and known blockers.
2. Select one user-visible vertical slice with explicit acceptance criteria.
3. Map existing symbols, callers, routes, persistence, and UI ownership.
4. Write the bounded implementation plan and tests.
5. Implement backend, persistence, and frontend changes without unrelated cleanup.
6. Run focused tests, integration tests, and browser verification.
7. Record exact evidence and the next unfinished slice.

Do not restart Harness installation, skill discovery, hook setup, Graphify installation, or Codebase Memory indexing unless a current check proves it is required.

## 14. Full-stack App Builder usage

Use `app-builder-orchestration` when a task crosses two or more application layers or requires coordinated product, architecture, backend, data, frontend, deployment, security, and verification evidence.

### Design-only prompt

```text
Use using-superpowers, repository-knowledge-synthesis, brainstorming, and app-builder-orchestration in design-only mode. Recover the current Nexi architecture, define user journeys, domain rules, API contracts, data contracts, security boundaries, acceptance criteria, non-goals, and an implementation plan. Do not modify source.
```

### Build prompt

```text
Use using-superpowers and app-builder-orchestration to implement the approved Nexi vertical slice. Use TDD. Coordinate backend, persistence, frontend, security, observability, integration, and browser verification. Do not deploy or push. Stop only when the acceptance criteria are evidenced or a concrete blocker is recorded.
```

### Regulated/high-assurance prompt

```text
Use the regulated-fullstack-app-builder profile. Require explicit authorization boundaries, separate public and admin surfaces, transaction atomicity, ledger and balance invariants, trusted market-data handling, audit evidence, rollback or compensation, runtime wiring proof, browser evidence, claim verification, and Quorum review.
```

For Nexi, the regulated profile is appropriate whenever work touches accounts, authentication, wallets, balances, trades, binary options, financial records, administration, market data, or privileged configuration.

## 15. Codebase Memory Pro usage

Codebase Memory Pro is the first choice for exact code intelligence: symbols, definitions, callers, callees, routes, snippets, dependency paths, and scoped architecture.

Configured MCP server: `codebase-memory`
Executable: `C:\Tools\codebase-memory-pro\codebase-memory-mcp.exe`
Indexed project: `Dexi_style_TraeWV`

Available tools include:

```text
index_repository, search_graph, query_graph, trace_path,
get_code_snippet, get_graph_schema, get_architecture, search_code,
list_projects, delete_project, index_status, detect_changes,
manage_adr, ingest_traces
```

Preferred Codex requests:

```text
Use Codebase Memory Pro get_architecture for Dexi_style_TraeWV, scoped to the subsystem relevant to this task.
Use Codebase Memory Pro search_code to find the exact implementation of <feature or route>.
Use Codebase Memory Pro query_graph to identify callers, callees, API routes, persistence dependencies, and frontend consumers for <symbol>.
Use Codebase Memory Pro trace_path to prove the path from <UI action> to <backend handler> to <database operation>.
Use Codebase Memory Pro get_code_snippet for only the source ranges needed for implementation.
```

Read-only health command:

```powershell
"{}" | & 'C:\Tools\codebase-memory-pro\codebase-memory-mcp.exe' cli list_projects
```

Do not run `index_repository` automatically. Reindexing is a state-changing operation and should be used only when `detect_changes` or current evidence proves the index is stale.

## 16. Graphify usage

Graphify is the first choice for broad architecture, communities, bridge nodes, cross-layer relationships, code-to-document links, and impact exploration. Its graph is advisory and must be checked against current source before implementation claims.

Read-only commands from the project root:

```powershell
graphify --version
graphify query "How does the trading flow connect frontend, API, persistence, and WebSocket updates?" --budget 2000
graphify explain "<symbol-or-module>"
graphify path "<source-node>" "<target-node>"
graphify affected "<symbol-or-module>" --depth 2
graphify god-nodes --top 15
graphify check-update .
```

Use `query` for architecture questions, `explain` for one node and its neighbors, `path` for an exact relationship, `affected` before changing a shared symbol, and `god-nodes` to identify high-coupling hubs.

Refresh is intentionally fail-closed:

```powershell
$env:MELLONELAY_ALLOW_GRAPHIFY_REFRESH = '1'
graphify . --update --no-viz
Remove-Item Env:MELLONELAY_ALLOW_GRAPHIFY_REFRESH
```

Do not run `watch`, `extract --force`, `hook install`, or repeated updates during ordinary Nexi work. The current CLI reports a Graphify skill/package version mismatch; continue using read-only queries unless they fail, and handle installation alignment as a separate approved maintenance task.

## 17. Codex environment actions

Defined in `.codex/environments/environment.toml`:

| Action | Purpose | Mutation level |
|---|---|---|
| `Repository Intelligence Health` | Checks Graphify, Codebase Memory MCP registration, and indexed projects. | Read-only |
| `Graphify Health` | Reports Graphify version and graph/report timestamps. | Read-only |
| `Graphify Refresh (Explicit)` | Refreshes the current graph only when `MELLONELAY_ALLOW_GRAPHIFY_REFRESH=1`. | State-changing, explicit |
| `Codebase Memory Health` | Reports executable version, MCP registration, and indexed projects. | Read-only |
| `Full Harness RC3 Verify` | Runs Harness pytest, Ruff, and `git diff --check`. | Read-only validation |
| `Hook Diagnostics` | Parses hook syntax, executes SessionStart hooks with sample input, and runs `codex doctor`. | Read-only diagnostics |
| `Agnix Validate` | Validates project skill and instruction surfaces. | Read-only validation |

The setup script validates the project root, `AGENTS.md`, `CODEX_LOW_TOKEN_RULES.md`, project config, usage guide, RC3 manifest, and the 66-skill catalog. It exports:

```text
MELLONELAY_HARNESS_ROOT
MELLONELAY_HARNESS_VERSION
MELLONELAY_HARNESS_SKILLS
MELLONELAY_HARNESS_USAGE_GUIDE
```

The cleanup script intentionally does not stop services, delete indexes, remove containers, or change repositories.

## 18. Instruction, hook, and continuity files

Read in this order at the start of Nexi work:

```text
C:\Users\mello\.codex\AGENTS.md
C:\trae_projects\Dexi_style_TraeWV\AGENTS.md
C:\trae_projects\Dexi_style_TraeWV\CODEX_LOW_TOKEN_RULES.md
C:\trae_projects\Dexi_style_TraeWV\.codex\CUSTOM_INSTRUCTIONS.md
C:\trae_projects\Dexi_style_TraeWV\docs\operations\MELLONELAY_FULL_HARNESS_RC3_COMPLETE_USAGE_GUIDE.md
```

Active hooks:

```text
Global SessionStart: C:\Users\mello\.codex\hooks\mellonelay-global-router.ps1
Project SessionStart: .codex\hooks\session_start_full_harness.ps1
Prompt safety: .codex\hooks\user_prompt_submit.ps1
Tool policy: .codex\hooks\pre_tool_use_policy.ps1
Approval boundary: .codex\hooks\permission_request.ps1
Post-tool review: .codex\hooks\post_tool_use_review.ps1
```

Codex currently reports the user and project hooks as trusted using their current hashes. Restart Codex after changing any hook, configuration, plugin manifest, marketplace manifest, or project environment.

For multi-chat work, update only the relevant continuity file:

```text
analysis\codebase-analysis-progress.md
analysis\code-analysis-progress.md
docs\context\context-engineering-progress.md
```

Do not repeat repository discovery when the progress file contains current source-bound evidence. Verify stale claims against source before acting.

## 19. Fast Nexi daily prompt

```text
Continue Nexi now. Read the project instructions, custom instructions, usage guide, and the relevant progress file. Do not repeat completed Harness, plugin, hook, Graphify, or Codebase Memory setup. Use Codebase Memory for exact symbols and Graphify for architecture. Select the smallest unfinished user-visible vertical slice, produce a bounded plan, implement with tests, verify through the browser, and report changed files, commands, results, blockers, and the exact next slice. No Git, push, deployment, production mutation, or secret exposure.
```
