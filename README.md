# Mellonelay Superpowers Full Harness

An installable, modular coding-agent harness that combines focused engineering skills with repository intelligence, static validation, behavioral assurance, and deterministic mission/approval controls.

Superpowers remains the engineering execution foundation. The capability router should activate only the smallest sufficient set of skills and tools for each task.

## Current architecture

```text
User mission
→ intent contract and mission anchor
→ minimum-sufficient capability routing
→ Graphify repository intelligence when needed
→ Hybrid Durable Observatory for coupled integrity risks
→ Superpowers engineering execution
→ Agnix static validation
→ Quorum/evidence adjudication
→ externally gated merge, deployment, or release
```

The Hybrid Durable Observatory runtime now includes a Phase 9 bounded pre-write enforcement adapter. It is qualified for isolated workspaces and physically prevents non-allow mutations from reaching its filesystem execution path. Global Codex/VM activation remains disabled until the host routes every consequential write through this adapter. See [runtime/observatory/README.md](runtime/observatory/README.md).

## Proof classes

| System | Proof it supplies |
|---|---|
| Graphify | Repository structure, paths, communities, and impact. |
| Agnix | Skill, plugin, hook, and instruction validity. |
| Tests | Scoped implementation/runtime behavior. |
| Quorum/adjudication | Independent invariant-to-evidence review. |
| Agent Security Lab | Adversarial resistance findings. |
| Hooks or external policy | Execution permission enforcement. |

Evidence from one class never silently substitutes for another. Graph structure is not runtime proof; enumeration is not semantic reading; model self-report is not independent adjudication.

## Hybrid Durable Observatory

Phases 7–9 add:

- append-only, hash-chained workflow transitions;
- fail-closed content/scope mutation approvals;
- exact typed evidence classes;
- bounded Graphify routing;
- durable mission/checkpoint recovery;
- independent semantic adjudication;
- a standard-library Python CLI and API;
- 24 validated JSON schemas;
- regression, schema-contract, package, Graphify, Agnix, and security evidence.

Start here:

- [Runtime README and examples](runtime/observatory/README.md)
- [Architecture](docs/architecture/HYBRID_DURABLE_OBSERVATORY.md)
- [Operations and GitHub Student Pack guide](docs/architecture/HYBRID_DURABLE_OBSERVATORY_OPERATIONS.md)
- [Authority model](docs/architecture/AUTHORITY.md)
- [Evidence and verification provenance](docs/provenance/OBSERVATORY_VNEXT_EVIDENCE_INDEX.md)
- [Phase 9 installation and activation guide](docs/PHASE9_INSTALLATION_GUIDE.md)
- [Phase 9 qualification evidence](docs/provenance/PHASE9_QUALIFICATION.md)

## Quick validation

```bash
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

Expected Observatory markers:

```text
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

Use the smallest profile that satisfies the task.

## Repository layout

```text
skills/                  focused agent skills
runtime/observatory/     deterministic runtime and observe-only host adapter
schemas/                 typed contracts
scripts/                 validation, packaging, and runtime CLI
hooks/                   platform hook adapters
catalog/                 skill and authority ownership
profiles/                capability profiles
tests/observatory/       behavioral and deterministic regression tests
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
- Merge, deployment, release, tagging, and activation require separate approval.

## Packaging

The Codex package includes skills, runtime, schemas, and the runtime CLI wrapper. Packaging does not activate or deploy the runtime.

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
Phase 8: clean integration branch, CI, Codespaces, Dependabot, provenance, and observe-only host adapter complete
Phase 9: isolated bounded pre-write enforcement and five-scenario qualification complete
Global Codex/VM enforcement activation: not enabled
Merge/deployment/release: not performed
```

## License

MIT. See [LICENSE](LICENSE).
