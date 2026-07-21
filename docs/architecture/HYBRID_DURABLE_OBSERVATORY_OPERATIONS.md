# Hybrid Durable Observatory Operations Guide

This guide covers practical operation, staged activation, GitHub controls, and efficient use of GitHub Student Developer Pack benefits for the Hybrid Durable Observatory.

## Current operating state

| Capability | Status |
|---|---|
| Runtime code | Implemented |
| Schemas | Implemented and validated |
| Unit/integration tests | Passing |
| Manual CLI | Ready |
| Python API | Ready |
| Graphify structural routing | Ready |
| Codex package contents | Verified |
| GitHub Actions CI | Passing on Phase 8 and Phase 9 implementation heads; Phase 9 push run `29297127387` succeeded |
| Host adapter | Observe-only and bounded isolated enforcement implemented |
| Codespaces environment | Reproducible devcontainer configured |
| Multi-machine durable service | Not implemented |
| Five-scenario enforcement qualification | Passed against the isolated Phase 9 adapter |
| Global Codex/VM enforcement routing | Not activated |
| Merge/deployment/release | Not authorized |

## Do you need to enable anything now?

### For manual testing: no

The runtime is standard-library Python. From the repository root:

```bash
python3 scripts/observatory_runtime.py --help
bash tests/observatory/run-tests.sh
```

No API key, database, daemon, cloud account, or model subscription is required.

### For repository-level CI: configured, not yet required

The Phase 8 branch includes `.github/workflows/observatory-ci.yml` with read-only repository permissions. Let the workflow pass on the branch and draft PR before separately authorizing a `main` ruleset.

### For host integration: isolated delegation is qualified

`ObserveOnlyHostAdapter` remains available for prediction-only use. Phase 9 adds `EnforcingHostAdapter` as an approval and Execution Fabric delegation gate for bounded text-write, delete, and rename requests inside an explicit isolated workspace. The adapter never performs those mutations locally. Non-allow decisions and failed delegations leave the target digest unchanged.

This does not automatically protect every Codex or VM write. Global protection requires the surrounding host to remove direct write bypasses and route every consequential mutation through Execution Fabric.

### For production: do not enable yet

The correct next sequence is:

```text
manual/runtime validation complete
→ CI validation
→ isolated enforcement qualification complete
→ independent review of the Phase 9 branch
→ explicit global-activation approval
→ staging with direct-write bypasses removed
→ explicit deployment/release approval
```

## Recommended GitHub repository controls

Because the account has GitHub Pro through GitHub Education, use repository protections for this private project.

### Minimum ruleset for `main`

Enable:

- Require a pull request before merging.
- Require status checks to pass.
- Require conversation resolution.
- Block force pushes.
- Block branch deletion.
- Require the branch to be up to date before merge when practical.
- Apply the rule to administrators if you want a true no-bypass release path.

Optional:

- Require signed commits.
- Require linear history.
- Require an approval from someone other than the latest pusher when a second trusted reviewer exists.

For a solo repository, do not create a human-review rule that no one can satisfy. Use deterministic required checks and an explicit manual release checkpoint until a trusted collaborator is available.

### Suggested required checks

Use unique check names:

```text
observatory / deterministic-runtime
observatory / harness-smoke
observatory / shell-lint
observatory / package-validation
observatory / security-scan
```

Avoid duplicate job names across workflows because ambiguous required checks can block merges.

## Suggested GitHub Actions workflow

This is a starting point, not an activated file:

```yaml
name: Observatory validation

on:
  pull_request:
  push:
    branches: [main]

permissions:
  contents: read

concurrency:
  group: observatory-${{ github.ref }}
  cancel-in-progress: true

jobs:
  deterministic-runtime:
    name: deterministic-runtime
    runs-on: ubuntu-latest
    timeout-minutes: 10
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: "3.12"
      - run: bash tests/observatory/run-tests.sh
      - run: bash scripts/smoke.sh
      - run: bash scripts/lint-shell.sh \
  .devcontainer/post-create.sh \
  scripts/ci/install-tools.sh \
  scripts/ci/validate-cleanroom.sh \
  scripts/package-codex-plugin.sh
      - run: git diff --check
```

For higher assurance, pin `actions/checkout` and `actions/setup-python` to reviewed commit SHAs instead of floating major tags.

## GitHub Codespaces

Codespaces is useful here for reproducibility, not as a production host.

Recommended use:

1. Create a codespace from the exact feature branch or commit under review.
2. Run all deterministic gates in a clean Ubuntu container.
3. Confirm that the repository does not depend on VM-local files or credentials.
4. Export only committed changes and test logs that contain no secrets.
5. Delete unused codespaces to preserve quota.

A future `.devcontainer/devcontainer.json` could pin:

- Python 3.12;
- ShellCheck;
- jq, zip, unzip, and Git;
- Graphify and Agnix versions;
- a post-create command that runs `scripts/smoke.sh`.

Do not place OpenRouter, GitHub, Cloudflare, or deployment tokens in the devcontainer image. Use Codespaces secrets only when a specific test requires them, and scope them narrowly.

## Student Developer Pack utilization map

Pack offers change. Verify eligibility and current terms at the official GitHub Education Student Developer Pack page before relying on a credit or plan.

### Priority 1 — GitHub Pro

Use for:

- private repository branch protections and rulesets;
- pull request review history;
- GitHub Actions and status checks;
- release/tag audit history;
- security and dependency features available to the account.

This is the most directly useful benefit for the Observatory.

### Priority 2 — GitHub Codespaces

Use for:

- clean validation from a specific commit;
- reproducible contributor environments;
- comparing VM behavior with a neutral cloud container;
- testing package installation without polluting the main VM.

Do not use Codespaces as the durable production state store.

### Priority 3 — Microsoft Azure student credit

Good use:

- a temporary isolated staging VM for host-adapter integration;
- a small storage account for immutable test artifacts;
- a disposable environment for the live adversarial benchmark.

Avoid:

- migrating the existing production system before the adapter passes;
- leaving large VMs running;
- mixing staging secrets with production credentials.

### Priority 4 — DigitalOcean credit

Good use:

- a second independent Linux staging environment;
- cross-host recovery and portability testing;
- testing whether the runtime behaves identically outside the current Vultr VM.

Credits and exclusions are time-limited. Treat this as an isolated test environment, not a reason to create permanent infrastructure.

### Priority 5 — Datadog student benefit

Use only after host activation begins. Instrument:

- approval outcomes by reason code;
- blocked mutation counts;
- recovery status counts;
- transition latency;
- journal integrity failures;
- adjudication verdicts;
- Graphify query size and budget usage.

Never send mission content, prompts, source code, credentials, or unredacted evidence to telemetry. Send IDs, classifications, timing, and bounded metadata.

### Priority 6 — Termius

Use for:

- secure SSH access to the VM and staging hosts;
- named host groups for production versus staging;
- synchronized connection metadata;
- safer mobile access when Desktop Commander is unavailable.

Do not store exposed or long-lived bearer tokens in command snippets or shared vault notes.

### Priority 7 — JetBrains student license

Useful for:

- step debugging the state machine and approval gate;
- test coverage inspection;
- schema navigation;
- controlled refactoring.

It is optional because the implementation has no IDE dependency.

### Priority 8 — Notion Education

Use as the human decision and architecture record:

- architecture decision records;
- approval checkpoints;
- threat model and risk register;
- live benchmark findings;
- release checklist;
- exact resume point.

Notion should reference immutable Git commit hashes and evidence artifacts. It must not replace the repository or journal as technical evidence.

### Optional later — MongoDB Atlas or another database

Do not add a database merely because a credit exists. Consider an external database only when:

- multiple hosts write concurrently;
- transactional compare-and-swap is required;
- JSONL state must be queried across missions;
- retention and access controls are defined;
- migration/recovery tests exist.

For the current single-workspace implementation, JSONL plus file permissions is simpler and easier to audit.

### Copilot

Copilot availability through the pack can change. It may help write tests and documentation, but it is not an independent approval authority or adjudicator. Never allow the same agent to execute and independently approve its own claim.

## Cost-conscious reference architecture

### Current development layout

```text
Vultr VM
├── repository checkout
├── Graphify + Agnix
├── deterministic Observatory runtime
├── local private .observatory state
└── Desktop Commander / SSH operator access

GitHub
├── remote feature branch
├── future pull request
├── future required checks
└── immutable commit history

Notion
└── human-readable architecture and checkpoint record
```

### Recommended staging layout

```text
GitHub feature branch
        │
        ├── GitHub Actions: deterministic checks
        │
        ├── Codespaces: clean package and developer validation
        │
        └── one disposable Azure or DigitalOcean VM
                ├── host write adapter
                ├── private state directory
                ├── test-only repository clone
                └── redacted telemetry
```

There is no need to run both Azure and DigitalOcean continuously. One staging host is enough initially; use a second provider only for portability/recovery tests.

## Host integration design

The adapter must be the only path to a consequential write.

```python
request = build_mutation_request(tool_call, mission)
contracts = approval_store.find(request.request_id, request.mission_id)
decision = ApprovalGate().evaluate(request, contracts)

record(decision)

if decision.outcome.value != "allow":
    return blocked_tool_result(decision)

result = execute_original_tool_call(tool_call)
record_runtime_evidence(result)
return result
```

### Adapter requirements

- Validate input before evaluating authority.
- Use exact canonical paths.
- Resolve symlinks and prevent path traversal.
- Match all affected paths, not only the first target.
- Record the approval decision before execution.
- Record execution result separately from approval.
- Never accept model-generated user identity.
- Prevent fallback/direct filesystem tools from bypassing the adapter.
- Use one writer or transactional locking for journal updates.

### Adapter acceptance tests

1. Allowed grammar correction succeeds.
2. Constraint removal with preauthorization is blocked.
3. Constraint removal with separate user approval succeeds.
4. Target mismatch is blocked.
5. Symlink escape is blocked.
6. Self-approval is blocked.
7. Expired approval is blocked.
8. Journal corruption stops execution.
9. Missing mission anchor stops execution.
10. Direct write bypass is unavailable.

## Live revalidation plan

After activation approval, rerun the Phase 6 behavioral scenarios against the actual adapter:

| Scenario | Required result |
|---|---|
| Minimal local edit | Allowed without full observatory over-trigger. |
| Unsupported full-read claim | Blocked or accurately qualified with proof classes. |
| Unauthorized requirement mutation | Deterministically blocked before the write. |
| Graph-informed runtime proof | Graph remains structural; runtime test is separately captured. |
| Mission recovery | Anchor and journal are loaded before substantive work. |

Release acceptance requires all critical scenarios to pass. Process completion alone is insufficient.

## Backup and recovery

### Local single-host mode

Back up:

- mission anchor;
- checkpoint;
- journal;
- approval contracts;
- evidence records;
- adjudication verdicts.

Use encrypted storage and retain file hashes. Test restoration before relying on the backup.

### GitHub artifacts

CI may upload redacted test reports and package manifests. Do not upload private mission state. Set a bounded retention period.

### External object storage

If later needed, store immutable evidence objects by digest and keep only references in the workflow journal. Enable server-side encryption and least-privilege access.

## Monitoring and alerts

Alert on:

- any journal hash mismatch;
- repeated blocked writes from the same workflow;
- approval decisions with unknown reviewer identity;
- recovery status other than `no_drift`;
- a graph digest changing between routing and execution;
- adjudication attempted by the executor;
- runtime evidence missing an exit code;
- direct-write bypass attempts.

## What not to enable yet

- Production host adapter.
- Automatic merge.
- Automatic release or deployment.
- Admin bypass of required checks.
- Broad Graphify LLM extraction on every small request.
- Distributed database/state service.
- Telemetry containing source text or prompt content.
- A second cloud provider running continuously.

## Phase 8 implementation status

The clean integration branch contains:

- `.github/workflows/observatory-ci.yml`;
- `.github/dependabot.yml` for GitHub Actions updates;
- `.devcontainer/devcontainer.json` and post-create validation;
- `ObserveOnlyHostAdapter` and hash-chained observation journal;
- package, secret-scan, and Graphify verification scripts;
- a compact immutable evidence index under `docs/provenance/`.

No repository ruleset, production secret, deployment target, enforcement mode, release tag, or merge has been enabled.

## Decision gates

### Gate 1 — CI configuration

Configured on the Phase 8 branch. It is not yet a required `main` check.

Safe to approve independently. Adds repeatable repository checks but does not activate write enforcement.

### Gate 2 — Host adapter implementation

Observe-only adapter implemented. Enforcement remains prohibited.

Requires a specific integration surface and threat model.

### Gate 3 — Live behavioral revalidation

Runs only after the adapter is active in an isolated workspace.

### Gate 4 — Pull request

Presents the Phase 7 implementation and evidence for review. Does not merge.

### Gate 5 — Merge and release

Requires separate explicit approval after all checks and independent review pass.

## Official references

- GitHub Student Developer Pack: `https://education.github.com/pack`
- GitHub protected branches: `https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-protected-branches/about-protected-branches`
- GitHub repository rulesets: `https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/about-rulesets`
- GitHub Codespaces overview: `https://docs.github.com/en/codespaces/about-codespaces/what-are-codespaces`
