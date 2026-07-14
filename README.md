# Mellonelay Superpowers Full Harness

An installable, modular coding-agent harness that combines focused engineering skills with repository intelligence, static validation, behavioral assurance, deterministic skill routing, and mission/approval controls.

Superpowers remains the engineering execution foundation. The routing kernel evaluates the complete installed skill registry and activates only the smallest dependency-closed set required for each task.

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

Lexical suggestions are advisory; candidate semantics still come from evaluating the full catalog. Dependency expansion, manual approval, profile enforcement, ordering, and stale-route detection are deterministic.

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
- [Phase 9 installation and activation guide](docs/PHASE9_INSTALLATION_GUIDE.md)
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

The Codex package includes skills, catalogs, routing/runtime scripts, runtime modules, schemas, and the installation guide. Packaging does not activate or deploy the runtime.

```bash
scripts/package-codex-plugin.sh \
  --ref HEAD \
  --output /tmp/mellonelay-superpowers.zip \
  --metadata-source /path/to/prior/official/package
```

## Development status

```text
Phases 0–6: evidence, graph mining, external validation, architecture decision, baseline evaluation complete
Phase 7: deterministic runtime implementation and verification complete
Phase 8: clean integration, CI, provenance, and observe-only host adapter complete
Phase 9: isolated bounded pre-write enforcement and five-scenario qualification complete
Deterministic 51-skill routing hardening: implemented on an isolated review branch
Global Codex/VM enforcement activation: not enabled
New release/tag: not performed
```

## License

MIT. See [LICENSE](LICENSE).
