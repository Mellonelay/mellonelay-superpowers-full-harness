# Codex Package Guide

Version: `0.3.0-rc.1`
Status: release-candidate qualification complete
Activation: disposable isolated marketplace install/uninstall passed; user-wide activation not performed

Release claim: **model-guided deterministic routing with governed external selection**. After `using-superpowers` is invoked, the candidate provides a schema-valid 62-skill capability graph, intent contract, mission anchor, route artifact, Graphify-informed repository-intelligence guidance, Agnix/Observatory/Quorum evidence layers, and governed external Vibe selection. It does not claim a fully hard-enforced autonomous Codex runtime.

This guide covers building and validating the Mellonelay Superpowers Full Harness
Codex archive. Upload, installation, workspace availability, and activation remain
separate approval-gated actions.

## Package contract

The archive contains:

- the Codex manifest, icons, and AGENTS policy;
- exactly 62 core skills plus their OpenAI agent metadata;
- deterministic routing catalogs and profiles;
- the governed 257-record external registry and policy;
- Observatory runtime, integration policies, schemas, and provenance;
- root Python routing, validation, qualification, and security scripts;
- current architecture, provenance, and operator documentation.

It excludes tests, evals, work products, GitHub workflows, other host manifests,
and all lifecycle hooks. The package does not declare `hooks`; `.codex-plugin/`
contains only `plugin.json`, as required by the official plugin structure.

## Prerequisites

Use a clean checkout at the exact commit to qualify. Required local tools are
Git, Python 3.12+, jq, zip/unzip, tar/gzip, and shasum. Graphify and Agnix are
required for their separate structural and static-compliance proof classes.

OpenAI metadata for every packaged skill is seeded from a prior official package
directory or archive. The metadata source is an input; it is not modified.

## Build

From the repository root:

```bash
scripts/package-codex-plugin.sh \
  --ref HEAD \
  --metadata-source /path/to/prior/official/package \
  --output /tmp/mellonelay-superpowers-0.3.0-rc.1.zip
```

For the deterministic tarball form:

```bash
scripts/package-codex-plugin.sh \
  --ref HEAD \
  --metadata-source /path/to/prior/official/package \
  --format tar.gz \
  --output /tmp/mellonelay-superpowers-0.3.0-rc.1.tar.gz
```

The packager refuses a dirty worktree by default and always archives the resolved
commit, not uncommitted filesystem content.

## Validate without installation

```bash
python3 scripts/validate_observatory_package.py \
  /tmp/mellonelay-superpowers-0.3.0-rc.1.zip
bash tests/codex/test-marketplace-manifest.sh
bash tests/codex/test-package-codex-plugin.sh
agnix --target codex --format json .
```

For a disposable extraction:

```bash
tmpdir="$(mktemp -d)"
unzip -q /tmp/mellonelay-superpowers-0.3.0-rc.1.zip -d "$tmpdir"
(
  cd "$tmpdir"
  python3 scripts/validate_harness.py
  python3 scripts/skill_router.py validate-graph
)
```

These commands do not install or activate the plugin.

## Governed external routing

Core routing is always compiled and validated first:

```bash
python3 scripts/skill_router.py compile \
  --mode full \
  --profile engineering \
  --stage implementation \
  --output /tmp/core-route.json
```

External discovery then uses the canonical router:

```bash
python3 scripts/skill_router.py external \
  --core-route /tmp/core-route.json \
  --registry catalog/external-skills.json \
  --policy catalog/external-skill-policy.json \
  --query "specialist capability" \
  --output /tmp/external-route.json
```

Eligible selection without approval returns a denied route containing the exact
required approval binding. A local approval authority may create a contract with
state `approved` and that exact binding. Any change to the core route, registry,
policy, query, selected ID, source commit, or body hash invalidates the approval.
Requested, revoked, expired, stale, manual-review, and quarantined paths fail closed.

Body loading additionally requires a clean external source checkout at the pinned
commit. Selection does not grant execution or completion authority; those remain
with the execution fabric, claim verification, and Quorum.

## Upload or activation gate

Do not upload, install, make available, enable, or activate this candidate solely
because the archive builds. First require:

1. all local qualification evidence on the exact commit;
2. same-head GitHub Actions success;
3. an exact-head Jules audit verdict;
4. explicit user approval for the specific upload/install/activation action.

No upload, installation, activation, tag, release, or deployment is performed by
the package-readiness workflow.

## Operator usage and enforcement boundary

For meaningful work, prompt: **“Use using-superpowers to [goal], with [constraints and risk].”** The skill-contract flow creates the intent contract and mission anchor, compiles the minimum dependency-closed route, and applies evidence, verification, and Quorum gates. Invoke a named specialist only for a deliberate override or a manual-only skill.

Run Graphify before broad repository-intelligence tasks when it is available. It provides structural evidence and does not prove semantic reading, route authority, or runtime behavior. The archive ships Graphify guidance and metadata, not a Graphify engine or graph snapshot.

No Codex lifecycle hooks ship in this archive: the manifest omits `hooks`, `.codex-plugin/` contains only `plugin.json`, and host-managed Claude/Cursor hook adapters are excluded. Consequently, Codex session startup is not forcibly routed through `using-superpowers`, and the package does not claim hook-enforced execution. This does not block installation under the narrowed release claim; it blocks only a claim of fully automatic, hard-enforced Codex runtime behavior.

## Post-release milestone: Codex hard-enforcement / bootstrap integration

Investigate supported Codex lifecycle hooks, plugin-bundled hook trust/review flow, startup bootstrap options, explicit route-artifact enforcement before execution, an optional Graphify query adapter, a degraded-mode contract when Graphify is unavailable, and context-budget optimization for the 62 skills.
