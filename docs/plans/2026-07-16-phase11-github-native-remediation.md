# Phase 11 GitHub-Native Remediation

## Objective

Resolve the eight evidence-gated remediation issues tracked by the `phase-11` label without using the Ubuntu VM as the primary execution surface.

## Authority chain

```text
User intent
→ using-superpowers
→ kernel-using-full-harness
→ kernel-intent-contract
→ kernel-capability-router
→ risk and approval policy
→ Execution Fabric
→ verification and completion gates
```

## Execution surfaces

- GitHub Projects and Issues: control plane
- Pull requests and branches: isolated change review
- GitHub Actions hosted runners: primary execution
- GitHub Codespaces: interactive debugging only
- Actions artifacts: evidence, reports, logs, checksums
- Ubuntu VM: fallback only, not a runner

## Existing infrastructure to reuse

- `.devcontainer/devcontainer.json`
- `.devcontainer/post-create.sh`
- `.github/workflows/observatory-ci.yml`
- `.github/workflows/skill-catalog.yml`
- `scripts/ci/install-python-deps.sh`
- `scripts/ci/install-tools.sh`
- `scripts/ci/validate-cleanroom.sh`
- `tests/observatory/run-tests.sh`

Do not create duplicate devcontainers or parallel CI systems unless a concrete gap is proven.

## Remediation order

1. P11-01 — schema contracts to runtime read verifier
2. P11-02 — live Quorum behavioral evidence
3. P11-03 — Serf runtime attestation
4. P11-04 — Serf sandbox and network policy
5. P11-05 — Serf ask/defer approval translation
6. P11-06 — Gauntlet pre-write argument redaction
7. P11-07 — LobeHub connector permission fail-closed wrapper
8. P11-08 — nanobot shell-authority isolation

## Required gates

Every remediation must provide:

- deterministic unit and integration tests;
- GitHub-hosted execution evidence;
- Graphify impact where authority or routing changes;
- Agnix validation where agent instructions/configuration change;
- Plugin Eval evidence for routing, fail-closed behavior, and completion claims;
- secret-safe artifacts and checksums;
- no production deployment;
- no automatic merge or skill promotion.

## Branch policy

- Integration branch: `phase11/github-native-remediation`
- Focused branches: `phase11/<issue-slug>`
- Pull requests target the integration branch until all Phase 11 gates pass.
- Final integration PR targets `main` and remains unmerged until explicit approval.
