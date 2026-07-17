# Mellonelay Superpowers Full Harness

A skills-only Codex/ChatGPT plugin candidate that combines focused engineering skills with repository intelligence, static validation, behavioral assurance, model-guided deterministic routing, and mission/approval controls.

Release claim: **model-guided deterministic routing with governed external selection**. After `using-superpowers` is invoked, the routing kernel evaluates the complete installed skill registry and activates only the smallest dependency-closed set required for the task. This candidate does not claim a fully hard-enforced autonomous Codex runtime.

## Current architecture

```text
User mission
→ using-superpowers bootstrap
→ intent contract and mission anchor
→ deterministic 51-skill capability routing
→ Graphify repository intelligence when needed
→ Hybrid Durable Observatory for coupled integrity risks
→ Superpowers engineering execution
→ Agnix static validation
→ Quorum/evidence adjudication
→ externally gated merge, deployment, release, or activation
```

`using-superpowers` bootstraps this flow at the skill-contract level; Codex startup is not forcibly hooked into it. Graphify informs repository intelligence declaratively and is not routing authority or a mechanically queried `skill_router.py` dependency. No Graphify engine or graph snapshot is bundled.

## Operator usage

For meaningful work, begin: **“Use using-superpowers to [goal], with [constraints and risk].”** The harness then creates an intent contract and mission anchor, compiles the minimum dependency-closed route, and applies evidence, verification, and Quorum completion gates. Let the router choose specialist skills unless you explicitly need a manual-only or known specialist skill.

Run Graphify before broad repository-intelligence tasks when it is available. Treat Graphify output as structural evidence, not semantic proof or routing authority. No Codex lifecycle hooks ship in this package; host-managed hooks may exist for Claude/Cursor-style runtimes but are not part of this Codex package. Do not claim hook-enforced execution.

The Hybrid Durable Observatory runtime includes a Phase 9 bounded pre-write enforcement adapter. It is qualified for isolated workspaces and physically prevents non-allow mutations from reaching its filesystem execution path. Global Codex/VM activation remains disabled until the host routes every consequential write through this adapter. See [runtime/observatory/README.md](runtime/observatory/README.md).

## Deterministic 51-skill routing

The plugin contains 51 skills, but it does not load or run all 51 for every request.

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

## Available skills (51)

The router selects from this catalog; this table is a practical manual-override index, not an instruction to load every skill.

| Skill | Use it for |
|---|---|
| `addy-api-and-interface-design` | API and public interface design |
| `addy-ci-cd-and-automation` | CI/CD and deployment automation |
| `addy-context-engineering` | session and agent-context setup |
| `addy-deprecation-and-migration` | migrations and retirements |
| `addy-doubt-driven-development` | adversarial decision review |
| `addy-observability-and-instrumentation` | logs, metrics, traces, alerts |
| `addy-security-and-hardening` | secure inputs, auth, and integrations |
| `addy-shipping-and-launch` | launch, rollout, and rollback |
| `addy-source-driven-development` | official-source-grounded implementation |
| `agent-behavior-observatory` | evidence, drift, and mutation control |
| `agnix-validate-harness` | skill/plugin/hook validation |
| `brainstorming` | requirements and design exploration |
| `claim-verification` | evidence-backed completion claims |
| `content-mutation-approval` | scope or content mutation authorization |
| `dexi-system-design` | architecture and alternatives |
| `dispatching-parallel-agents` | independent parallel tasks |
| `drift-detection` | mission and scope drift |
| `executing-plans` | executing a written plan |
| `finishing-a-development-branch` | integration and completion choices |
| `full-read-audit` | whole-scope reading claims |
| `graphify-graphify-first` | repository structure and impact intelligence |
| `instruction-integrity` | instruction precedence and fidelity |
| `kernel-capability-router` | minimum sufficient capability selection |
| `kernel-evidence-memory` | durable work and evidence memory |
| `kernel-intent-contract` | task state, constraints, and criteria |
| `kernel-using-full-harness` | entry routing and response mode |
| `lifeos-first-principles` | rebuild reasoning from fundamentals |
| `lifeos-root-cause-analysis` | incident and systemic root cause analysis |
| `lifeos-systems-thinking` | feedback loops and leverage points |
| `lifeos-world-threat-model` | long-horizon strategy stress testing |
| `matt-code-review` | standards and specification code review |
| `matt-codebase-design` | deep modules and boundaries |
| `matt-domain-modeling` | domain language and models |
| `matt-grilling` | plan/design stress testing |
| `matt-handoff` | compact agent handoffs |
| `matt-prototype` | throwaway design prototypes |
| `matt-wayfinder` | multi-session investigation maps |
| `quorum-quorum-review` | independent evidence/release review |
| `receiving-code-review` | assess review feedback rigorously |
| `requesting-code-review` | request implementation review |
| `research-intent-preservation` | preserve legitimate research objectives |
| `security-lab-hack-agent-systems` | authorized defensive agent red-team work |
| `stitch-stitch-capability-stack` | UI systems and visual validation |
| `subagent-driven-development` | implementation with independent tasks |
| `systematic-debugging` | bugs, failures, unexpected behavior |
| `test-driven-development` | features and bug fixes before coding |
| `using-git-worktrees` | isolated feature workspaces |
| `using-superpowers` | conversation-level skill discovery/use |
| `verification-before-completion` | proof before success claims |
| `writing-plans` | multi-step implementation plans |
| `writing-skills` | create, edit, or verify skills |

## Available skills (51)

The router selects from this catalog; this table is a practical manual-override index, not an instruction to load every skill.

| Skill | Use it for |
|---|---|
| `addy-api-and-interface-design` | API and public interface design |
| `addy-ci-cd-and-automation` | CI/CD and deployment automation |
| `addy-context-engineering` | session and agent-context setup |
| `addy-deprecation-and-migration` | migrations and retirements |
| `addy-doubt-driven-development` | adversarial decision review |
| `addy-observability-and-instrumentation` | logs, metrics, traces, alerts |
| `addy-security-and-hardening` | secure inputs, auth, and integrations |
| `addy-shipping-and-launch` | launch, rollout, and rollback |
| `addy-source-driven-development` | official-source-grounded implementation |
| `agent-behavior-observatory` | evidence, drift, and mutation control |
| `agnix-validate-harness` | skill/plugin/hook validation |
| `brainstorming` | requirements and design exploration |
| `claim-verification` | evidence-backed completion claims |
| `content-mutation-approval` | scope or content mutation authorization |
| `dexi-system-design` | architecture and alternatives |
| `dispatching-parallel-agents` | independent parallel tasks |
| `drift-detection` | mission and scope drift |
| `executing-plans` | executing a written plan |
| `finishing-a-development-branch` | integration and completion choices |
| `full-read-audit` | whole-scope reading claims |
| `graphify-graphify-first` | repository structure and impact intelligence |
| `instruction-integrity` | instruction precedence and fidelity |
| `kernel-capability-router` | minimum sufficient capability selection |
| `kernel-evidence-memory` | durable work and evidence memory |
| `kernel-intent-contract` | task state, constraints, and criteria |
| `kernel-using-full-harness` | entry routing and response mode |
| `lifeos-first-principles` | rebuild reasoning from fundamentals |
| `lifeos-root-cause-analysis` | incident and systemic root cause analysis |
| `lifeos-systems-thinking` | feedback loops and leverage points |
| `lifeos-world-threat-model` | long-horizon strategy stress testing |
| `matt-code-review` | standards and specification code review |
| `matt-codebase-design` | deep modules and boundaries |
| `matt-domain-modeling` | domain language and models |
| `matt-grilling` | plan/design stress testing |
| `matt-handoff` | compact agent handoffs |
| `matt-prototype` | throwaway design prototypes |
| `matt-wayfinder` | multi-session investigation maps |
| `quorum-quorum-review` | independent evidence/release review |
| `receiving-code-review` | assess review feedback rigorously |
| `requesting-code-review` | request implementation review |
| `research-intent-preservation` | preserve legitimate research objectives |
| `security-lab-hack-agent-systems` | authorized defensive agent red-team work |
| `stitch-stitch-capability-stack` | UI systems and visual validation |
| `subagent-driven-development` | implementation with independent tasks |
| `systematic-debugging` | bugs, failures, unexpected behavior |
| `test-driven-development` | features and bug fixes before coding |
| `using-git-worktrees` | isolated feature workspaces |
| `using-superpowers` | conversation-level skill discovery/use |
| `verification-before-completion` | proof before success claims |
| `writing-plans` | multi-step implementation plans |
| `writing-skills` | create, edit, or verify skills |

## Governed external specialists

The 257-record Vibe registry is governance data, not an extension of the 51-skill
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

## Packaging

The Codex candidate includes the 51 skills, governed external registry, catalogs, profiles, runtime and integration policies, schemas, provenance/licenses, root validation/routing scripts, and current operator documentation. Packaging does not upload, install, activate, release, or deploy the runtime.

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
Codex package readiness: 0.3.0-rc.1 candidate under exact-head qualification
Release claim: model-guided deterministic routing with governed external selection
Core skills: 51
Governed external records: 257; not installed as core skills
Global Codex/VM enforcement activation: not enabled
Upload/install/release/tag/deployment: not performed
```

## License

MIT. See [LICENSE](LICENSE).
