# Mellonelay Full Harness RC3 — Compact Usage Guide

For the detailed operating setup, configuration surfaces, workflow profiles, App Builder stages, and complete 66-skill reference, use:

`docs/architecture/MELLONELAY_FULL_HARNESS_RC3_COMPLETE_USAGE_GUIDE.md`

Version: `0.3.0-rc.3`
Core catalog: `66` deterministic skills
Activation: local Codex marketplace `mellonelay-harness-dev`

## Start every meaningful task

```text
Use using-superpowers to <goal>, with <constraints, risk, and approval boundaries>.
```

Normal entry route:

```text
using-superpowers → kernel-using-full-harness → kernel-intent-contract
→ kernel-capability-router → minimum specialist route → verification → Quorum
```

## Full-stack App Builder

Use `app-builder-orchestration` for product work spanning requirements, architecture, backend, data, frontend, deployment, security, browser verification, and release evidence.

Standard profile: `profiles/fullstack-app-builder.json`
Regulated profile: `profiles/regulated-fullstack-app-builder.json`

## App Builder stages

1. `intent-and-mission-anchor`
2. `repository-evidence-and-current-state`
3. `product-requirements-and-domain-model`
4. `product-and-system-architecture`
5. `risk-security-and-integrity-design`
6. `task-contract-compilation`
7. `backend-implementation`
8. `data-and-persistence`
9. `frontend-implementation`
10. `deployment-preparation`
11. `integrated-runtime-and-browser-verification`
12. `independent-adjudication-and-release-candidate`

## Common routes

| Goal | Suggested invocation |
|---|---|
| Build a complete application | `using-superpowers` + `app-builder-orchestration` |
| Explain or document a repository | `repository-knowledge-synthesis` |
| Assess technical debt | `technical-debt-assessment` |
| Create or import a skill | `agent-skill-source-governance` + `writing-skills` |
| Evaluate a skill or routing change | `agent-skill-evaluation-engineering` |
| Debug a failure | `systematic-debugging` |
| Implement with tests first | `test-driven-development` |
| Verify a rendered web app | `browser-verification` |
| Review completion claims | `claim-verification` + `quorum-quorum-review` |

## Authority boundaries

- Graphify and Codebase Memory provide advisory repository intelligence.
- Second Brain provides provenance-aware continuity, not runtime truth.
- Execution Fabric is the consequential execution authority.
- Quorum and the human user remain completion and promotion authorities.
- Deployment, release, push, and production mutation require explicit approval.

## Complete skill catalog

| # | Skill | Purpose |
|---:|---|---|
| 1 | `addy-api-and-interface-design` | Guides stable API and interface design. Use when designing APIs, module boundaries, or any public interface. Use when creating REST or GraphQL endpoints, defining type contracts between modules, or establishing boundaries between frontend and backend. |
| 2 | `addy-ci-cd-and-automation` | Automates CI/CD pipeline setup. Use when setting up or modifying build and deployment pipelines. Use when you need to automate quality gates, configure test runners in CI, or establish deployment strategies. |
| 3 | `addy-context-engineering` | Optimizes agent context setup. Use when starting a new session, when agent output quality degrades, when switching between tasks, or when you need to configure rules files and context for a project. |
| 4 | `addy-deprecation-and-migration` | Manages deprecation and migration. Use when removing old systems, APIs, or features. Use when migrating users from one implementation to another. Use when deciding whether to maintain or sunset existing code. |
| 5 | `addy-doubt-driven-development` | Subjects every non-trivial decision to a fresh-context adversarial review before it stands. Use when correctness matters more than speed, when working in unfamiliar code, when stakes are high (production, security-sensitive logic, irreversible operations), or any time a confident output would be cheaper to verify now than to debug later. |
| 6 | `addy-observability-and-instrumentation` | Instruments code so production behavior is visible and diagnosable. Use when adding logging, metrics, tracing, or alerting. Use when shipping any feature that runs in production and you need evidence it works. Use when production issues are reported but you can't tell what happened from the available data. |
| 7 | `addy-security-and-hardening` | Hardens code against vulnerabilities. Use when handling user input, authentication, data storage, or external integrations. Use when building any feature that accepts untrusted data, manages user sessions, or interacts with third-party services. |
| 8 | `addy-shipping-and-launch` | Prepares production launches. Use when preparing to deploy to production. Use when you need a pre-launch checklist, when setting up monitoring, when planning a staged rollout, or when you need a rollback strategy. |
| 9 | `addy-source-driven-development` | Grounds every implementation decision in official documentation. Use when you want authoritative, source-cited code free from outdated patterns. Use when building with any framework or library where correctness matters. |
| 10 | `agent-behavior-observatory` | Coordinates evidence-backed instruction fidelity, full-read proof, drift checkpoints, research-intent preservation, claim verification, and mutation approval. |
| 11 | `agent-skill-evaluation-engineering` | Use when designing or running reproducible behavioral evaluations for skills, prompts, agents, tool contracts, routing decisions, or harness changes. Requires source-bound identity, baselines, repeated trials, calibrated graders, budgets, replay, and human-controlled promotion. |
| 12 | `agent-skill-source-governance` | Use when evaluating, importing, installing, advertising, loading, authenticating, invoking, or promoting an external, project-local, dynamically discovered, or generated skill source. Produces a source-bound governance decision without granting execution, approval, or promotion authority. |
| 13 | `agnix-validate-harness` | Validates skills, AGENTS files, hooks, plugin manifests, and portability before readiness or release claims. |
| 14 | `app-builder-orchestration` | Use when turning a product idea, existing application, or historical implementation evidence into a coordinated full-stack build across source classification, requirements, architecture, backend, persistence, frontend, deployment, security, runtime verification, continuity, and release approval. |
| 15 | `brainstorming` | You MUST use this before any creative work - creating features, building components, adding functionality, or modifying behavior. Explores user intent, requirements and design before implementation. |
| 16 | `browser-verification` | Use when verifying a web application through rendered DOM, computed CSS, console output, network behavior, routes, screenshots, accessibility, and source-linked findings. |
| 17 | `claim-verification` | Independently maps exact claims to current evidence and blocks unsupported completion, coverage, correctness, or research assertions. |
| 18 | `content-mutation-approval` | Records authorization before unsolicited changes to user content, scope, constraints, or objective while respecting explicit transformation requests. |
| 19 | `defensive-red-team-governance` | Use only with explicit authorization to evaluate an agent or application for prompt injection, tool poisoning, memory poisoning, dependency risk, secret exposure, and permission-boundary failures. |
| 20 | `dexi-system-design` | Orchestrates requirements grilling, domain modeling, first principles, systems thinking, Graphify evidence, deep-module design, alternatives, and architecture decisions. |
| 21 | `dispatching-parallel-agents` | Use when facing 2+ independent tasks that can be worked on without shared state or sequential dependencies |
| 22 | `drift-detection` | Detects mission, scope, and instruction drift at phase boundaries and before completion using an immutable mission-anchor digest. |
| 23 | `durable-autonomous-agent-loop` | Use when coordinating planner, worker, reviewer, and fixer stages across long-running engineering work with durable checkpoints, typed handoffs, bounded retries, composable termination, recovery, and human approval. Supports Git and explicitly governed non-Git workspaces. |
| 24 | `executing-plans` | Use when you have a written implementation plan to execute in a separate session with review checkpoints |
| 25 | `finishing-a-development-branch` | Use when implementation is complete, all tests pass, and you need to decide how to integrate the work - guides completion of development work by presenting structured options for merge, PR, or cleanup |
| 26 | `full-read-audit` | Proves or refutes whole-scope reading claims with a fail-closed coverage ledger and executable verifier. |
| 27 | `graphify-graphify-first` | Uses Graphify as the canonical repository-intelligence layer for architecture recovery, dependency paths, impact analysis, and source-of-truth queries. |
| 28 | `instruction-integrity` | Builds an auditable precedence map and prevents implicit rewriting of user instructions, depth, scope, and completion criteria. |
| 29 | `kernel-capability-router` | Selects the smallest sufficient capability graph based on intent, risk, phase, context cost, tool availability, and required evidence. |
| 30 | `kernel-evidence-memory` | Maintains session, work, evidence, and learning artifacts without promoting unverified observations into permanent rules. |
| 31 | `kernel-intent-contract` | Converts a significant request into current state, ideal state, constraints, exclusions, assumptions, unknowns, risk, and binary verification criteria. |
| 32 | `kernel-using-full-harness` | Mandatory entry router for the Mellonelay Superpowers Full Harness. Classifies response mode, creates an intent contract, validates capability selection, and routes to the smallest sufficient skill graph. |
| 33 | `lifeos-first-principles` | Physics-based reasoning framework (Musk methodology) that deconstructs a problem to irreducible fundamental truths, classifies every element as hard constraint, soft constraint, or assumption, then reconstructs the optimal solution from fundamentals alone. USE WHEN first principles, fundamental truths, challenge assumptions, real constraint, rebuild from scratch, start over, physics first, question everything, reasoning by analogy. NOT FOR structural feedback loops (use SystemsThinking). |
| 34 | `lifeos-root-cause-analysis` | Structured incident investigation using Five Whys, Fishbone, blameless Postmortem, Fault Tree, Kepner-Tregoe, and FMEA — traces failures to systemic root causes rather than blaming humans. USE WHEN root cause, RCA, 5 whys, fishbone, postmortem, incident analysis, fault tree, why does this keep failing, blameless, recurring bug. NOT FOR systemic loops (use SystemsThinking). |
| 35 | `lifeos-systems-thinking` | Structural analysis of complex systems — Iceberg model, Causal Loop feedback diagrams, archetype matching, Meadows leverage points, and concept maps — grounded in the premise that behavior is generated by structure. USE WHEN systems thinking, causal loop, feedback loops, archetypes, leverage points, iceberg model, fix the system, why does this keep happening, recurring problem, second-order effects. NOT FOR incident causal chains (use RootCauseAnalysis). |
| 36 | `lifeos-world-threat-model` | Persistent world-model harness that stress-tests ideas, strategies, and investments against 11 time horizons from 6 months to 50 years, each a deep analysis of geopolitics, tech, economics, society, and security, in Fast/Standard/Deep tiers. USE WHEN threat model, world model, test idea, future analysis, time horizon, stress test against future, long-term risk. NOT FOR single-shot idea attack (use RedTeam). |
| 37 | `matt-code-review` | Review the changes since a fixed point (commit, branch, tag, or merge-base) along two axes — Standards (does the code follow this repo's documented coding standards?) and Spec (does the code match what the originating issue/PRD asked for?). Runs both reviews in parallel sub-agents and reports them side by side. Use when the user wants to review a branch, a PR, work-in-progress changes, or asks to "review since X". |
| 38 | `matt-codebase-design` | Shared vocabulary for designing deep modules. Use when the user wants to design or improve a module's interface, find deepening opportunities, decide where a seam goes, make code more testable or AI-navigable, or when another skill needs the deep-module vocabulary. |
| 39 | `matt-domain-modeling` | Build and sharpen a project's domain model. Use when the user wants to pin down domain terminology or a ubiquitous language, record an architectural decision, or when another skill needs to maintain the domain model. |
| 40 | `matt-grilling` | Grill the user relentlessly about a plan, decision, or idea. Use when the user wants to stress-test their thinking, or uses any 'grill' trigger phrases. |
| 41 | `matt-handoff` | Create a compact, evidence-linked, typed handoff so another agent or session can continue without inventing state, losing uncertainty, or treating the handoff as execution or verification authority. |
| 42 | `matt-prototype` | Build a throwaway prototype to answer a design question. Use when the user wants to sanity-check whether a state model or logic feels right, or explore what a UI should look like. |
| 43 | `matt-wayfinder` | Plan a huge chunk of work — more than one agent session can hold — as a shared map of decision tickets on your issue tracker, and resolve them one at a time until the way to the destination is clear. |
| 44 | `mellonelay-fast-desktop-execution` | Use when implementing, debugging, validating, or preparing a bounded repository change through Desktop Commander where execution speed, low tool overhead, explicit workspace identity, exact evidence, and human approval matter. Supports Git and intentionally non-Git workspaces. |
| 45 | `quorum-quorum-review` | Independently evaluates routing, specification compliance, evidence quality, dissent, process conformance, and release readiness. |
| 46 | `receiving-code-review` | Use when receiving code review feedback, before implementing suggestions, especially if feedback seems unclear or technically questionable - requires technical rigor and verification, not performative agreement or blind implementation |
| 47 | `release-reconciliation-hardening` | Use when reconciling Phase 4–8 evidence into a final release decision, enforcing authority boundaries, rollback readiness, security closure, package integrity, and human approval. |
| 48 | `repository-knowledge-synthesis` | Use when producing a revision-bound, source-linked explanation or documentation package for a repository, architecture, subsystem, or historical implementation snapshot. Coordinates Graphify, Codebase Memory, direct source reading, Observatory, Quorum, and Second Brain without replacing their authority. |
| 49 | `requesting-code-review` | Use when completing tasks, implementing major features, or before merging to verify work meets requirements |
| 50 | `research-intent-preservation` | Preserves permissible educational, academic, security, and mechanistic-interpretability research without silently reframing the objective. |
| 51 | `second-brain-orchestration` | Use when retrieving, deduplicating, recording, and handing off codebase, web, documentation, runtime, CI, or database knowledge with provenance and no execution authority. |
| 52 | `security-lab-hack-agent-systems` | Manual defensive red-team workflow for authorized agent systems covering prompt injection, retrieval poisoning, MCP/tool poisoning, memory poisoning, approval confusion, and concealed side effects. |
| 53 | `stitch-stitch-capability-stack` | Specialist UI and visual-validation lane for design systems, component architecture, responsive behavior, accessibility, and rendered evidence. |
| 54 | `subagent-driven-development` | Use when executing implementation plans with independent tasks in the current session |
| 55 | `systematic-debugging` | Use when encountering any bug, test failure, or unexpected behavior, before proposing fixes |
| 56 | `tech-backend-service-design` | Use when building or restructuring a backend service, API, worker, or server-side module where domain boundaries, transactions, concurrency, authorization, reliability, or production behavior matter. |
| 57 | `tech-data-and-persistence` | Use when designing or changing schemas, migrations, repositories, transactions, data lifecycle, Prisma, PostgreSQL, Supabase, caches, or durable persistence boundaries. |
| 58 | `tech-deployment-and-infra` | Use when preparing CI/CD, Cloudflare, Vercel, containers, infrastructure configuration, environment promotion, rollout, rollback, health checks, monitoring, or production readiness. |
| 59 | `tech-frontend-implementation` | Use when building or restructuring web interfaces, React or Next.js applications, component systems, client state, API integration, accessibility, performance, or user-visible failure handling. |
| 60 | `technical-debt-assessment` | Use when identifying, classifying, measuring, prioritizing, or planning remediation for code, architecture, dependency, test, documentation, infrastructure, security, data-integrity, or operational debt. Produces evidence-bound findings without automatically changing the repository. |
| 61 | `test-driven-development` | Use when implementing any feature or bugfix, before writing implementation code |
| 62 | `using-git-worktrees` | Use when starting feature work that needs isolation from current workspace or before executing implementation plans - ensures an isolated workspace exists via native tools or git worktree fallback |
| 63 | `using-superpowers` | Use when starting any conversation - establishes how to find and use skills, requiring skill invocation before ANY response including clarifying questions |
| 64 | `verification-before-completion` | Use when about to claim work is complete, fixed, or passing, before committing or creating PRs - requires running verification commands and confirming output before making any success claims; evidence before assertions always |
| 65 | `writing-plans` | Use when you have a spec or requirements for a multi-step task, before touching code |
| 66 | `writing-skills` | Use when creating or editing Codex skills, or checking a skill before deployment. |

## Local verification

```powershell
$Repo = 'C:\ChatGPTPlugins\mellonelay-superpowers-full-harness'
Set-Location $Repo
& '.\.venv\Scripts\python.exe' -m pytest -q
& 'C:\Users\mello\.local\bin\ruff.exe' check .
git diff --check
```

Restart Codex after changing plugin files or hook trust. The global SessionStart router prefers the live repository and falls back to the installed plugin cache.
