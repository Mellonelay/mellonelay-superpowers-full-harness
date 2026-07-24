# Mellonelay Superpowers Full Harness

A Codex/ChatGPT plugin candidate that combines 66 routed skills, lifecycle hooks, Second Brain MCP context, repository intelligence, static validation, behavioral assurance, and mission/approval controls.

Release claim: **model-guided deterministic routing with governed external selection**. After `using-superpowers` is invoked, the routing kernel evaluates the complete installed skill registry and activates only the smallest dependency-closed set required for the task. This candidate does not claim a fully hard-enforced autonomous Codex runtime.

## Current architecture

```text
User mission
→ using-superpowers bootstrap
→ intent contract and mission anchor
→ deterministic 66-skill capability routing
→ Graphify repository intelligence when needed
→ Hybrid Durable Observatory for coupled integrity risks
→ Superpowers engineering execution
→ Agnix static validation
→ Quorum/evidence adjudication
→ externally gated merge, deployment, release, or activation
```

`using-superpowers` defines the skill-contract entry flow. Bundled Codex lifecycle hooks inject authority and verification context, but they do not mechanically execute the router and are not a security boundary. Graphify informs repository intelligence declaratively and is not routing authority or a mechanically queried `skill_router.py` dependency. No Graphify engine or graph snapshot is bundled.

## Operator usage

For meaningful work, begin: **“Use using-superpowers to [goal], with [constraints and risk].”** The harness then creates an intent contract and mission anchor, compiles the minimum dependency-closed route, and applies evidence, verification, and Quorum completion gates. Let the router choose specialist skills unless you explicitly need a manual-only or known specialist skill.

Run Graphify before broad repository-intelligence tasks when it is available. Treat Graphify output as structural evidence, not semantic proof or routing authority. The package ships ten Codex lifecycle hook events through `hooks/hooks.json`; they inject context and fail-closed signals but do not replace Execution Fabric, human approval, or runtime verification.

The Hybrid Durable Observatory runtime includes a Phase 9 bounded pre-write enforcement adapter. It is qualified for isolated workspaces and physically prevents non-allow mutations from reaching its filesystem execution path. Global Codex/VM activation remains disabled until the host routes every consequential write through this adapter. See [runtime/observatory/README.md](runtime/observatory/README.md).

## Deterministic 66-skill routing

The plugin contains 66 skills, but it does not load or run all 66 for every request.

```text
using-superpowers
→ kernel-using-full-harness
→ kernel-intent-contract for iteration/full work
→ kernel-capability-router
→ evaluate all catalog metadata
→ expand requires/completion-gate edges
→ enforce profile and manual-only controls
→ topologically order the minimum sufficient route
→ validate the route artifact before consequential full-mode work
```

Sources of truth:

- `catalog/skills.json`: installed skill inventory and descriptions;
- `catalog/skill-graph.json`: phases, triggers, prerequisites, completion gates, profiles, and manual-only controls;
- `catalog/ownership.json`: authority boundaries;
- `scripts/skill_router.py`: deterministic compiler and route validator;
- `schemas/skill-route.schema.json`: typed route artifact;
- [Deterministic routing architecture](docs/architecture/DETERMINISTIC_SKILL_ROUTING.md).

Example:

```bash
python3 scripts/skill_router.py validate-graph
python3 scripts/skill_router.py compile \
  --mode full \
  --profile engineering \
  --stage completion \
  --candidate systematic-debugging \
  --candidate addy-security-and-hardening \
  --output work/example/SKILL_ROUTE.json
python3 scripts/skill_router.py validate-route work/example/SKILL_ROUTE.json
```

Lexical suggestions only assist discovery. Candidate semantics still come from
the complete catalog, while dependency expansion, manual authorization, profile
enforcement, ordering, and stale-route detection remain deterministic.

## Available core skills (66)

The router selects from this catalog; full skill bodies load only after selection.

| Skill | Primary use |
|---|---|
| `addy-api-and-interface-design` | Guides stable API and interface design. Use when designing APIs, module boundaries, or any public interface. Use... |
| `addy-ci-cd-and-automation` | Automates CI/CD pipeline setup. Use when setting up or modifying build and deployment pipelines. Use when you need... |
| `addy-context-engineering` | Optimizes agent context setup. Use when starting a new session, when agent output quality degrades, when switching... |
| `addy-deprecation-and-migration` | Manages deprecation and migration. Use when removing old systems, APIs, or features. Use when migrating users from... |
| `addy-doubt-driven-development` | Subjects every non-trivial decision to a fresh-context adversarial review before it stands. Use when correctness... |
| `addy-observability-and-instrumentation` | Instruments code so production behavior is visible and diagnosable. Use when adding logging, metrics, tracing, or... |
| `addy-security-and-hardening` | Hardens code against vulnerabilities. Use when handling user input, authentication, data storage, or external... |
| `addy-shipping-and-launch` | Prepares production launches. Use when preparing to deploy to production. Use when you need a pre-launch checklist,... |
| `addy-source-driven-development` | Grounds every implementation decision in official documentation. Use when you want authoritative, source-cited code... |
| `agent-behavior-observatory` | Coordinates evidence-backed instruction fidelity, full-read proof, drift checkpoints, research-intent preservation,... |
| `agnix-validate-harness` | Validates skills, AGENTS files, hooks, plugin manifests, and portability before readiness or release claims. |
| `app-builder-orchestration` | Use when turning a product idea into a coordinated fullstack build across research, architecture, backend,... |
| `brainstorming` | You MUST use this before any creative work - creating features, building components, adding functionality, or... |
| `browser-verification` | Use when verifying a web application through rendered DOM, computed CSS, console output, network behavior, routes,... |
| `claim-verification` | Independently maps exact claims to current evidence and blocks unsupported completion, coverage, correctness, or... |
| `content-mutation-approval` | Records authorization before unsolicited changes to user content, scope, constraints, or objective while respecting... |
| `defensive-red-team-governance` | Use only with explicit authorization to evaluate an agent or application for prompt injection, tool poisoning,... |
| `dexi-system-design` | Orchestrates requirements grilling, domain modeling, first principles, systems thinking, Graphify evidence,... |
| `dispatching-parallel-agents` | Use when facing 2+ independent tasks that can be worked on without shared state or sequential dependencies |
| `drift-detection` | Detects mission, scope, and instruction drift at phase boundaries and before completion using an immutable... |
| `durable-autonomous-agent-loop` | Use when coordinating planner, reviewer, fixer, and worker stages across long-running engineering work with... |
| `executing-plans` | Use when you have a written implementation plan to execute in a separate session with review checkpoints |
| `finishing-a-development-branch` | Use when implementation is complete, all tests pass, and you need to decide how to integrate the work - guides... |
| `full-read-audit` | Proves or refutes whole-scope reading claims with a fail-closed coverage ledger and executable verifier. |
| `graphify-graphify-first` | Uses Graphify as the canonical repository-intelligence layer for architecture recovery, dependency paths, impact... |
| `instruction-integrity` | Builds an auditable precedence map and prevents implicit rewriting of user instructions, depth, scope, and... |
| `kernel-capability-router` | Selects the smallest sufficient capability graph based on intent, risk, phase, context cost, tool availability, and... |
| `kernel-evidence-memory` | Maintains session, work, evidence, and learning artifacts without promoting unverified observations into permanent... |
| `kernel-intent-contract` | Converts a significant request into current state, ideal state, constraints, exclusions, assumptions, unknowns,... |
| `kernel-using-full-harness` | Mandatory entry router for the Mellonelay Superpowers Full Harness. Classifies response mode, creates an intent... |
| `lifeos-first-principles` | Physics-based reasoning framework (Musk methodology) that deconstructs a problem to irreducible fundamental truths,... |
| `lifeos-root-cause-analysis` | Structured incident investigation using Five Whys, Fishbone, blameless Postmortem, Fault Tree, Kepner-Tregoe, and... |
| `lifeos-systems-thinking` | Structural analysis of complex systems — Iceberg model, Causal Loop feedback diagrams, archetype matching, Meadows... |
| `lifeos-world-threat-model` | Persistent world-model harness that stress-tests ideas, strategies, and investments against 11 time horizons from 6... |
| `matt-code-review` | Review the changes since a fixed point (commit, branch, tag, or merge-base) along two axes — Standards (does the... |
| `matt-codebase-design` | Shared vocabulary for designing deep modules. Use when the user wants to design or improve a module's interface,... |
| `matt-domain-modeling` | Build and sharpen a project's domain model. Use when the user wants to pin down domain terminology or a ubiquitous... |
| `matt-grilling` | Grill the user relentlessly about a plan, decision, or idea. Use when the user wants to stress-test their thinking,... |
| `matt-handoff` | Compact the current conversation into a handoff document for another agent to pick up. |
| `matt-prototype` | Build a throwaway prototype to answer a design question. Use when the user wants to sanity-check whether a state... |
| `matt-wayfinder` | Plan a huge chunk of work — more than one agent session can hold — as a shared map of decision tickets on your issue... |
| `mellonelay-fast-desktop-execution` | Use when implementing, debugging, validating, or preparing a repository change through Desktop Commander and GitHub... |
| `quorum-quorum-review` | Independently evaluates routing, specification compliance, evidence quality, dissent, process conformance, and... |
| `receiving-code-review` | Use when receiving code review feedback, before implementing suggestions, especially if feedback seems unclear or... |
| `release-reconciliation-hardening` | Use when reconciling Phase 4–8 evidence into a final release decision, enforcing authority boundaries, rollback... |
| `requesting-code-review` | Use when completing tasks, implementing major features, or before merging to verify work meets requirements |
| `research-intent-preservation` | Preserves permissible educational, academic, security, and mechanistic-interpretability research without silently... |
| `second-brain-orchestration` | Use when retrieving, deduplicating, recording, and handing off codebase, web, documentation, runtime, CI, or... |
| `security-lab-hack-agent-systems` | Manual defensive red-team workflow for authorized agent systems covering prompt injection, retrieval poisoning,... |
| `stitch-stitch-capability-stack` | Specialist UI and visual-validation lane for design systems, component architecture, responsive behavior,... |
| `subagent-driven-development` | Use when executing implementation plans with independent tasks in the current session |
| `systematic-debugging` | Use when encountering any bug, test failure, or unexpected behavior, before proposing fixes |
| `tech-backend-service-design` | Use when building or restructuring a backend service, API, worker, or server-side module where domain boundaries,... |
| `tech-data-and-persistence` | Use when designing or changing schemas, migrations, repositories, transactions, data lifecycle, Prisma, PostgreSQL,... |
| `tech-deployment-and-infra` | Use when preparing CI/CD, Cloudflare, Vercel, containers, infrastructure configuration, environment promotion,... |
| `tech-frontend-implementation` | Use when building or restructuring web interfaces, React or Next.js applications, component systems, client state,... |
| `test-driven-development` | Use when implementing any feature or bugfix, before writing implementation code |
| `using-git-worktrees` | Use when starting feature work that needs isolation from current workspace or before executing implementation plans... |
| `using-superpowers` | Use when starting any conversation - establishes how to find and use skills, requiring skill invocation before ANY... |
| `verification-before-completion` | Use when about to claim work is complete, fixed, or passing, before committing or creating PRs - requires running... |
| `writing-plans` | Use when you have a spec or requirements for a multi-step task, before touching code |
| `writing-skills` | Use when creating or editing Codex skills, or checking a skill before deployment. |

[RC3 hardened App Builder architecture](docs/architecture/FULLSTACK_APP_BUILDER_RC3.md)
## Governed external specialists

The 257-record Vibe registry is governance data, not an extension of the 66-skill
core. External discovery and selection run through the canonical router only
after a persisted core route validates:

```bash
python3 scripts/skill_router.py external \
  --core-route work/example/SKILL_ROUTE.json \
  --registry catalog/external-skills.json \
  --policy catalog/external-skill-policy.json \
  --query "specialist capability" \
  --output work/example/EXTERNAL_ROUTE.json
```

Eligible selection requires a local approval contract bound to the exact core
route, registry, policy, query, selected record, source commit, and body hash.
Stale, revoked, expired, manual-review, or quarantined paths fail closed. External
selection never grants execution or completion authority.

## Proof classes

| System | Proof it supplies |
|---|---|
| Skill router | Catalog coverage, dependency closure, profile/manual authorization, route ordering, and route freshness. |
| Graphify | Repository structure, paths, communities, and impact. |
| Agnix | Skill, plugin, hook, and instruction validity. |
| Tests | Scoped implementation/runtime behavior. |
| Quorum/adjudication | Independent invariant-to-evidence review. |
| Agent Security Lab | Adversarial resistance findings. |
| Hooks or external policy | Execution permission enforcement. |

Evidence from one class never silently substitutes for another. A valid route does not prove runtime behavior; graph structure is not runtime proof; enumeration is not semantic reading; model self-report is not independent adjudication.

## Hybrid Durable Observatory

Phases 7–9 add:

- append-only, hash-chained workflow transitions;
- fail-closed content/scope mutation approvals;
- exact typed evidence classes;
- bounded Graphify routing;
- durable mission/checkpoint recovery;
- independent semantic adjudication;
- a standard-library Python CLI and API;
- validated JSON schemas;
- regression, schema-contract, package, Graphify, Agnix, and security evidence.

Start here:

- [Canonical full-harness roadmap](docs/ROADMAP.md)
- [Fullstack app-builder workflow](docs/architecture/APP_BUILDER_WORKFLOW.md)
- [Runtime README and examples](runtime/observatory/README.md)
- [Architecture](docs/architecture/HYBRID_DURABLE_OBSERVATORY.md)
- [Operations and GitHub Student Pack guide](docs/architecture/HYBRID_DURABLE_OBSERVATORY_OPERATIONS.md)
- [Authority model](docs/architecture/AUTHORITY.md)
- [Deterministic routing](docs/architecture/DETERMINISTIC_SKILL_ROUTING.md)
- [Evidence and verification provenance](docs/provenance/OBSERVATORY_VNEXT_EVIDENCE_INDEX.md)
- [Current Codex package and approval-gate guide](docs/CODEX_INSTALLATION_GUIDE.md)
- [Phase 11 Codex acceptance report](docs/provenance/PHASE11_CODEX_ACCEPTANCE.md)
- [Phase 9 qualification evidence](docs/provenance/PHASE9_QUALIFICATION.md)

## Quick validation

```bash
python3 scripts/skill_router.py validate-graph
bash tests/routing/run-tests.sh
python3 scripts/validate_harness.py
bash tests/observatory/run-tests.sh
bash scripts/smoke.sh
bash scripts/lint-shell.sh \
  .devcontainer/post-create.sh \
  scripts/ci/install-tools.sh \
  scripts/ci/validate-cleanroom.sh \
  scripts/package-codex-plugin.sh
agnix . --format json
graphify update . --no-cluster
```

Expected markers:

```text
DETERMINISTIC_SKILL_ROUTING_PASS
AGENT_BEHAVIOR_OBSERVATORY_PASS
READ_COVERAGE_VERIFIER_PASS
DURABLE_OBSERVATORY_RUNTIME_PASS
DURABLE_OBSERVATORY_SCHEMA_CONTRACTS_PASS
OBSERVE_ONLY_HOST_ADAPTER_PASS
PHASE9_ENFORCEMENT_ADAPTER_PASS
PHASE9_ENFORCEMENT_CLI_PASS
PHASE9_BEHAVIORAL_QUALIFICATION_PASS
```

## Manual runtime use

```bash
python3 scripts/observatory_runtime.py --help
install -d -m 700 .observatory
```

The CLI supports:

```text
transition
approval
route
recover
adjudicate
host-observe
host-enforce
```

Manual use, observe-only integration, and isolated Phase 9 enforcement qualification are ready. `host-enforce` supports only bounded text writes, deletes, and renames inside an explicit workspace. Global host activation still requires routing every consequential write through the adapter and eliminating direct bypass paths.

## Profiles

The repository defines these profiles under `profiles/`:

- `minimal`
- `engineering`
- `security`
- `full`

A profile limits availability; it does not force every listed capability into a route. Use the smallest profile that satisfies the task.

## Repository layout

```text
skills/                  focused agent skills
catalog/                 inventory, routing graph, and authority ownership
runtime/observatory/     deterministic runtime and host adapters
schemas/                 typed contracts, including skill-route artifacts
scripts/                 routing, validation, packaging, and runtime CLIs
hooks/                   platform hook adapters
profiles/                capability profiles
tests/routing/           deterministic routing regressions
tests/observatory/       behavioral and deterministic runtime regressions
docs/architecture/       architecture and operations documentation
graphify-out/             generated structural graph artifacts
```

## Safety and authority boundaries

- A model cannot approve its own protected mutation.
- Explicit transformation authorization covers only the requested transformation.
- Constraint or objective changes require separate user approval.
- The runtime does not override hard policy.
- Graphify does not prove semantic reading or runtime behavior.
- The executor cannot independently adjudicate its own claim.
- A route compiler cannot independently prove implementation correctness.
- Manual-only skills require explicit approval.
- Merge, deployment, release, tagging, and global activation require separate approval.

## Second Brain MCP endpoints

The harness bundles the direct Worker endpoint under the server name `mellonelay-second-brain`. It reads `MELLONELAY_SECOND_BRAIN_TOKEN` from the environment inherited when Codex starts. `MCP_TOKEN` is not an alias unless the operator explicitly exports it into that namespaced variable before launch.

Cloudflare also has a separate OAuth MCP portal at `https://second-brain.mloneslot99.com/mcp`. The Access application of type `mcp_portal` is the client-facing portal; the linked application of type `mcp` secures the upstream server through that portal. They are complementary, not duplicate applications. Keep the direct bearer-token Worker and the OAuth portal as separately named Codex MCP configurations.

Use `codex mcp get mellonelay-second-brain` to inspect configuration. For runtime proof, list that server's tools or invoke a read-only tool such as `memory_health`. A global `list_mcp_resources` call is insufficient because an MCP server may expose tools while exposing no resources.

## Packaging

The Codex candidate includes the 66 skills, governed external registry, catalogs, profiles, runtime and integration policies, schemas, provenance/licenses, root validation/routing scripts, and current operator documentation. Packaging does not upload, install, activate, release, or deploy the runtime.

```bash
scripts/package-codex-plugin.sh \
  --ref HEAD \
  --output /tmp/mellonelay-superpowers.zip \
  --metadata-source /path/to/prior/official/package
```

## Development status

```text
Phases 0–9: evidence, architecture, durable runtime, integration, and bounded enforcement complete
Phase 10: VM evidence import and frozen-plan reconciliation complete
Phase 11: GitHub-native governance, external registry, and authority integrations complete at the integration base
Codex package candidate: 0.3.0-rc.3; activation requires same-head CI and explicit approval
Release claim: model-guided deterministic routing with governed external selection
Core skills: 66
Governed external records: 257; not installed as core skills
Global Codex/VM enforcement activation: not enabled
Upload/install/release/tag/deployment: not performed
```

## License

MIT. See [LICENSE](LICENSE).

<!-- MELLONELAY-CURRENT-STATE -->

## Canonical current state

- Core runtime skills: **66** from `catalog/skills.json` and `skills/`.
- Governed external Vibe records: **257** records; these are provenance/governance records, not installed runtime skill bodies.
- Graphify role: advisory repository intelligence only; it is not routing, execution, approval, or completion authority.
- Second Brain MCP role: memory/context/provenance only; it has no shell, deploy, routing, self-approval, or completion authority.
- Execution Fabric remains the sole consequential execution authority.
- Human/quorum gates remain mandatory for merge, release, deployment, destructive operations, credential use, and governance changes.

