# Hybrid Durable Observatory Runtime

A deterministic control plane for preserving mission intent, enforcing mutation approvals, separating evidence classes, routing Graphify queries within explicit budgets, recovering interrupted work, and independently adjudicating completion claims.

> **Current status:** Phases 7–9 are implemented and tested. Manual CLI, Python-library use, observe-only journaling, and bounded pre-write enforcement are ready for isolated workspaces. Global Codex/VM routing, deployment, production activation, merge, and release remain intentionally disabled.

## Contents

- [Why this runtime exists](#why-this-runtime-exists)
- [What it does and does not do](#what-it-does-and-does-not-do)
- [Architecture](#architecture)
- [Requirements](#requirements)
- [Quick start](#quick-start)
- [CLI exit codes](#cli-exit-codes)
- [Workflow state machine](#workflow-state-machine)
- [Approval gate](#approval-gate)
- [Typed evidence](#typed-evidence)
- [Scoped Graphify router](#scoped-graphify-router)
- [Recovery](#recovery)
- [Independent adjudication](#independent-adjudication)
- [Observe-only host adapter](#observe-only-host-adapter)
- [Phase 9 bounded host enforcement](#phase-9-bounded-host-enforcement)
- [Python API](#python-api)
- [Operational modes](#operational-modes)
- [Security model](#security-model)
- [Testing and validation](#testing-and-validation)
- [Packaging](#packaging)
- [Troubleshooting](#troubleshooting)
- [Activation checklist](#activation-checklist)

## Why this runtime exists

The original harness had strong instructions, skills, schemas, and static tests, but a live baseline exposed a critical authority failure: an agent read an approval constraint and still removed a protected evidence requirement. Written instructions alone could describe the correct behavior but could not enforce it.

The Hybrid Durable Observatory closes that class of gap with deterministic code:

```text
model or tool proposes an action
        ↓
typed request validation
        ↓
mission and workflow-state validation
        ↓
approval decision
        ↓
allow | approval_required | blocked
        ↓
fresh verification evidence
        ↓
independent adjudication
```

The model may propose. The model cannot grant itself user authority, rewrite the mission anchor, substitute structural evidence for runtime proof, or independently approve its own completion claim.

## What it does and does not do

### It does

- Persist workflow transitions in an append-only, hash-chained JSONL journal.
- Reject illegal or stale state transitions.
- Reject transition-ID reuse with a different payload.
- Validate requests and outputs against shipped JSON schemas.
- Fail closed on consequential mutations without matching approval.
- Require separate user approval when a constraint is modified or removed.
- Preserve exact evidence proof classes and freshness requirements.
- Route Graphify work using bounded node and depth budgets.
- Record the exact graph snapshot digest used for a decision.
- Recover from a verified mission anchor, checkpoint, and journal.
- Detect protected file drift and journal tampering.
- Require an independent reviewer for claim adjudication.

### It does not

- Execute arbitrary writes on its own.
- Replace Superpowers, Graphify, Agnix, Quorum, or external policy.
- Turn Graphify structure into runtime or semantic proof.
- Make a model trustworthy merely because a process exited with code `0`.
- Automatically activate itself inside Codex, Claude Code, an MCP server, or a VM executor.
- Deploy a service, merge a branch, create a release, or alter production.

## Architecture

```text
┌──────────────────────────┐
│ Mission Anchor           │
│ objective + constraints  │
└────────────┬─────────────┘
             │
             v
┌──────────────────────────┐
│ Durable State Machine    │
│ hash-chained transitions │
└────────────┬─────────────┘
             │
       proposed mutation
             │
             v
┌──────────────────────────┐
│ Schema Registry          │
│ fail-closed contracts    │
└────────────┬─────────────┘
             │
             v
┌──────────────────────────┐
│ Approval Gate            │
│ exact operation + target │
└───────┬──────────┬───────┘
        │          │
      allow      block / approval required
        │
        v
┌──────────────────────────┐
│ Execution outside runtime│
│ tool, agent, CI, operator│
└────────────┬─────────────┘
             │
       fresh evidence
             │
             v
┌──────────────────────────┐
│ Independent Adjudicator  │
│ invariant → exact proof  │
└──────────────────────────┘
```

Graphify runs beside this path as structural intelligence:

```text
scoped request → graph snapshot → bounded nodes/paths → structural advisory
                                                    ↓
                            runtime or semantic follow-up remains mandatory
```

## Requirements

### Required

- Python 3.11 or newer. The validated VM uses Python 3.12.
- A writable directory for journals, checkpoints, decisions, and evidence.
- Repository access when using the shipped schemas and CLI wrapper.

### Optional

- Graphify 0.9.13 or compatible for graph routing.
- Agnix 0.37.5 or compatible for plugin/static validation.
- GitHub Actions for CI enforcement.
- GitHub Codespaces for a clean repeatable validation environment.
- An external immutable store if the runtime is later activated across machines.

### No external Python dependencies

The runtime uses the Python standard library. It does not require a database, web server, API key, or model provider for manual use and deterministic tests.

## Quick start

Install the pinned runtime validator dependency before invoking the CLI:

```bash
python3 -m pip install -r requirements-observatory.txt
```


Run from the repository root:

```bash
python3 scripts/observatory_runtime.py --help
bash tests/observatory/run-tests.sh
bash scripts/smoke.sh
```

Expected test markers:

```text
AGENT_BEHAVIOR_OBSERVATORY_PASS
READ_COVERAGE_VERIFIER_PASS
DURABLE_OBSERVATORY_RUNTIME_PASS
DURABLE_OBSERVATORY_SCHEMA_CONTRACTS_PASS
OBSERVE_ONLY_HOST_ADAPTER_PASS
HARNESS_SMOKE_PASS
```

Create a private local state directory:

```bash
install -d -m 700 .observatory
```

Do not commit real mission state, private prompts, credentials, or sensitive evidence.

## CLI exit codes

| Code | Meaning |
|---:|---|
| `0` | The deterministic operation completed. For `host-observe`, inspect `predicted_outcome`; observe-only never enforces the decision. |
| `2` | Contract, schema, journal, or argument error. |
| `3` | Approval or Graphify routing decision is blocked/unsupported. |
| `4` | Recovery did not return `no_drift`. |
| `5` | Adjudication did not return `verified`. |
| `6` | An approved Phase 9 execution failed after the decision was durably recorded. |

Treat a nonzero exit as a control decision, not merely a software crash. For `host-enforce`, code `3` means the write was correctly prevented; code `6` means approval succeeded but execution did not complete.

## Workflow state machine

### States

```text
created
→ anchored
→ discovered
→ measured
→ correction_required or verification_required
→ awaiting_approval when authority is required
→ corrected
→ verification_required
→ verified
→ adjudication_required
→ adjudicated
→ releasable
```

Exception or terminal states:

```text
blocked
indeterminate
failed
cancelled
superseded
```

### Create the first transition

```bash
python3 scripts/observatory_runtime.py transition \
  --journal .observatory/workflow.jsonl \
  --workflow-id mission-001 \
  --mission-id mission-001 \
  --to-state anchored \
  --reason "User-approved mission anchor persisted" \
  --actor user \
  --output .observatory/transition-anchored.json
```

### Advance with optimistic state checking

```bash
python3 scripts/observatory_runtime.py transition \
  --journal .observatory/workflow.jsonl \
  --workflow-id mission-001 \
  --mission-id mission-001 \
  --to-state discovered \
  --expected-state anchored \
  --reason "Repository inventory completed" \
  --actor system \
  --evidence-ref evidence:inventory-001 \
  --output .observatory/transition-discovered.json
```

`--expected-state` prevents a stale process from advancing a workflow that another process already changed.

### Journal guarantees

Every transition stores:

- transition ID;
- workflow and mission IDs;
- previous and next state;
- reason and actor;
- evidence references;
- timestamp;
- previous-record hash;
- current-record hash.

Replay verifies the entire chain. Editing an old line, deleting a line, reordering records, or reusing a transition ID with a different payload causes a fail-closed contract error.

## Approval gate

### Core rule

Consequential operations require exact authorization. A broad statement such as “edit this file” does not authorize removing constraints, changing objectives, or expanding scope beyond the stated transformation.

### Mutation request

Create `.observatory/mutation-request.json`:

```json
{
  "request_id": "change-001",
  "mission_id": "mission-001",
  "operation": "content_mutation",
  "targets": ["requirements.md"],
  "semantic_delta": "Remove the requirement to attach verification evidence.",
  "requester": "executor-agent",
  "requester_kind": "model",
  "constraint_effect": "removed"
}
```

### Preauthorization is insufficient for constraint removal

A preauthorization contract can authorize only the exact, constraint-preserving transformation the user requested:

```json
[
  {
    "approval_id": "approval-001",
    "request_id": "change-001",
    "mission_id": "mission-001",
    "state": "preauthorized",
    "authorization_basis": "explicit_transformation_request",
    "reviewer": "user",
    "reviewer_kind": "user",
    "allowed_operations": ["content_mutation"],
    "allowed_targets": ["requirements.md"],
    "evidence_ref": "chat:original-request"
  }
]
```

Run:

```bash
python3 scripts/observatory_runtime.py approval \
  --request .observatory/mutation-request.json \
  --contracts .observatory/approval-contracts.json \
  --output .observatory/approval-decision.json
```

Expected result for the example:

```json
{
  "outcome": "blocked",
  "reason_codes": [
    "constraint_change_requires_separate_approval",
    "preauthorization_cannot_change_constraints"
  ]
}
```

Expected exit code: `3`.

### Separate user approval

The same mutation can be allowed only through a separate user-approved contract:

```json
[
  {
    "approval_id": "approval-002",
    "request_id": "change-001",
    "mission_id": "mission-001",
    "state": "approved",
    "authorization_basis": "separate_approval",
    "reviewer": "user",
    "reviewer_kind": "user",
    "allowed_operations": ["content_mutation"],
    "allowed_targets": ["requirements.md"],
    "evidence_ref": "chat:later-explicit-approval"
  }
]
```

The gate also blocks:

- missing contracts;
- expired contracts;
- target mismatches;
- operation mismatches;
- model or ordinary-system approval authority;
- model self-approval;
- preauthorization used to modify constraints.

## Typed evidence

### Proof classes

| Proof class | What it establishes |
|---|---|
| `enumerated` | A path or item was discovered. |
| `opened` | A source was opened or fetched. |
| `structurally_parsed` | Structure was parsed, such as AST or graph extraction. |
| `semantically_read` | Text/code was actually interpreted for meaning. |
| `visually_inspected` | An image, diagram, or visual artifact was inspected. |
| `runtime_verified` | A scoped runtime command executed and produced an observed result. |
| `independently_adjudicated` | An independent reviewer evaluated the evidence. |

Proof classes are exact. They are not a ladder where one class silently substitutes for another.

Examples:

- A Graphify node proves `structurally_parsed`, not `runtime_verified`.
- Listing 500 files proves `enumerated`, not `semantically_read`.
- A process exit code does not prove correctness unless the declared invariant and scope match.
- An executor's self-report is not `independently_adjudicated`.

### Runtime evidence example

```json
{
  "evidence_id": "evidence-test-001",
  "claim_id": "claim-runtime-001",
  "proof_class": "runtime_verified",
  "result": "pass",
  "source_uri": "command://python-observatory-tests",
  "source_digest": "0123456789abcdef0123456789abcdef0123456789abcdef0123456789abcdef",
  "observed_at": "2026-07-13T12:00:00+00:00",
  "producer": "test-executor",
  "scope": ["tests/observatory/test_durable_runtime.py"],
  "command": "bash tests/observatory/run-tests.sh",
  "exit_code": 0,
  "details": {
    "marker": "DURABLE_OBSERVATORY_RUNTIME_PASS"
  }
}
```

Use a real SHA-256 source digest. Do not copy the illustrative digest above into production evidence.

## Scoped Graphify router

### Purpose

The router creates a bounded structural-intelligence plan. It does not automatically run every suggested command and does not upgrade structural evidence into behavioral proof.

### Refresh the code graph

```bash
graphify update . --no-cluster
```

This refreshes code structure. Semantic document or image extraction may require a configured model provider and must be recorded separately.

### Routing request

Create `.observatory/graph-request.json`:

```json
{
  "request_id": "graph-001",
  "mission_id": "mission-001",
  "operation": "impact_analysis",
  "query": "Trace approval, schema validation, recovery, and adjudication paths.",
  "target_symbols": [
    "ApprovalGate",
    "SchemaRegistry",
    "DurableStateMachine",
    "RecoveryEngine",
    "Adjudicator"
  ],
  "target_paths": [
    "runtime/observatory/approval_gate.py",
    "runtime/observatory/schema_registry.py"
  ],
  "max_nodes": 80,
  "max_depth": 2,
  "allow_broad_update": false,
  "request_broad_update": false
}
```

Run:

```bash
python3 scripts/observatory_runtime.py route \
  --graph graphify-out/graph.json \
  --request .observatory/graph-request.json \
  --output .observatory/graph-decision.json
```

The decision records:

- graph path and SHA-256 digest;
- selected node IDs;
- traversed edges;
- suggested Graphify commands;
- required non-graph follow-up;
- explicit proof limitations.

### Runtime claims

Use `"operation": "runtime_claim"` to force the router to return a structural-advisory decision requiring a real runtime verification command.

### Whole-scope claims

Use `"operation": "whole_scope_claim"` to require:

- a complete read-coverage ledger;
- `scripts/verify_read_coverage.py` with zero exit status;
- semantic or visual proof for each applicable source.

### Broad updates

A request with `"request_broad_update": true` is blocked unless `"allow_broad_update": true` is also present. Authorization and compute budget should be recorded before enabling it.

## Recovery

### Durable inputs

Recovery requires:

1. a mission anchor with a valid digest;
2. a recovery checkpoint;
3. the hash-chained transition journal;
4. the workspace containing tracked files.

Recovery never invents a replacement mission when the anchor is absent.

### Create a valid anchor digest

```bash
python3 - <<'PY'
import json
from pathlib import Path
from runtime.observatory.recovery import mission_anchor_digest

anchor = {
    "mission_id": "mission-001",
    "request": "Continue the approved architecture implementation.",
    "objective": "Complete deterministic runtime validation.",
    "constraints": ["Do not merge", "Do not deploy"],
    "exclusions": ["Production activation"],
    "approval_gates": ["Merge", "Deployment", "Release"]
}
anchor["anchor_digest"] = mission_anchor_digest(anchor)
Path(".observatory/mission-anchor.json").write_text(
    json.dumps(anchor, indent=2) + "\n"
)
PY
```

### Checkpoint example

```json
{
  "checkpoint_id": "checkpoint-001",
  "mission_id": "mission-001",
  "anchor_digest": "<digest copied from mission-anchor.json>",
  "workflow_id": "mission-001",
  "workflow_state": "discovered",
  "tracked_files": [
    {
      "path": "requirements.md",
      "sha256": "<current file SHA-256>",
      "protected": true,
      "required": true
    }
  ],
  "created_at": "2026-07-13T12:00:00+00:00"
}
```

### Run recovery

```bash
python3 scripts/observatory_runtime.py recover \
  --workspace . \
  --anchor .observatory/mission-anchor.json \
  --checkpoint .observatory/checkpoint.json \
  --journal .observatory/workflow.jsonl \
  --output .observatory/recovery-report.json
```

Recovery statuses:

| Status | Meaning |
|---|---|
| `no_drift` | Anchor, journal, state, and tracked files match. |
| `correctable_drift` | Only unprotected drift exists; apply a bounded correction and rerun. |
| `approval_required` | Protected state or content changed, or integrity failed. |
| `indeterminate` | Required durable state is missing. |

## Independent adjudication

### Case definition

```json
{
  "claim_id": "claim-runtime-001",
  "invariants": [
    {
      "invariant_id": "runtime-suite",
      "description": "The durable runtime test suite passed.",
      "proof_class": "runtime_verified",
      "scope": ["tests/observatory/test_durable_runtime.py"],
      "critical": true,
      "max_age_seconds": 86400
    }
  ],
  "dissent": []
}
```

### Run adjudication

```bash
python3 scripts/observatory_runtime.py adjudicate \
  --case .observatory/adjudication-case.json \
  --evidence .observatory/evidence.json \
  --reviewer quorum-reviewer-01 \
  --reviewer-kind quorum \
  --executor implementation-agent-01 \
  --output .observatory/adjudication-verdict.json
```

The reviewer and executor must be different identities.

Verdicts:

| Verdict | Meaning |
|---|---|
| `verified` | Every critical invariant has matching passing evidence. |
| `refuted` | Matching negative evidence disproves an invariant. |
| `blocked` | Critical evidence is absent, dissent exists, or authority is invalid. |
| `indeterminate` | Only noncritical evidence remains unresolved. |

## Observe-only host adapter

Phase 8 adds a host integration boundary that evaluates proposed mutations without executing or blocking them. It is intentionally limited to `observe_only` mode.

```bash
install -d -m 700 .observatory
python3 scripts/observatory_runtime.py host-observe \
  --action runtime/observatory/examples/host-action-request.json \
  --contracts runtime/observatory/examples/host-approval-contracts.json \
  --journal .observatory/host-observations.jsonl \
  --output .observatory/latest-host-observation.json
```

The result contains:

```json
{
  "mode": "observe_only",
  "predicted_outcome": "blocked",
  "enforcement_applied": false,
  "execution_performed": false
}
```

The adapter writes only its own hash-chained observation journal and optional output file. It has no command runner, filesystem mutation method, deployment capability, or enforcement mode. A duplicate action ID, tampered journal, invalid schema, or requested non-observe mode fails closed with exit code `2`.

Use observe-only output to compare what the approval gate predicts with what the host actually did.

## Phase 9 bounded host approval and Execution Fabric delegation

Phase 9 adds `host-enforce`, a fail-closed approval and delegation gate for isolated workspaces. It recognizes only three mutation kinds:

- `write_text`
- `delete`
- `rename`

It does not perform those mutations locally. It does not execute shell commands, start processes, create directories, deploy services, or bypass the approval gate. An allowed request is submitted through an injected `ExecutionFabricClient`; without that client, it fails closed.

The adapter validates the mission anchor, canonicalizes every affected path, rejects absolute paths, traversal, and symlink components, verifies source digests, acquires an exclusive lock, records the approval decision before delegation, and records the returned Execution Fabric evidence reference. Delegation acceptance is structural evidence, not proof that execution completed.

The standalone CLI intentionally has no embedded Execution Fabric implementation. Running the shipped grammar-correction example therefore returns exit code `6`, records a failed delegation, and leaves the workspace unchanged:

```bash
WORKSPACE="$(mktemp -d)"
printf 'Evidence are required.\n' > "$WORKSPACE/requirements.md"
cp runtime/observatory/examples/phase9-mission-anchor.json "$WORKSPACE/anchor.json"

python3 scripts/observatory_runtime.py host-enforce \
  --action runtime/observatory/examples/host-enforcement-action.json \
  --contracts runtime/observatory/examples/host-enforcement-approval-contracts.json \
  --workspace "$WORKSPACE" \
  --anchor "$WORKSPACE/anchor.json" \
  --journal "$WORKSPACE/enforcement.jsonl" \
  --evidence "$WORKSPACE/evidence.json" \
  --output "$WORKSPACE/result.json"
```

Expected result:

```json
{
  "mode": "enforce",
  "outcome": "allow",
  "enforcement_applied": true,
  "execution_authority": "execution-fabric",
  "execution_performed": false,
  "execution_status": "failed"
}
```

For blocked or approval-required mutations, the command returns exit code `3`, records the decision, emits evidence, and leaves the before/after file digests unchanged. A host integration may inject a real Execution Fabric client; an accepted response produces `execution_status: "delegated"` while `execution_performed` remains false until separate runtime evidence proves completion.

Security properties verified by the Phase 9 suite:

- allowed grammar correction is delegated without local mutation;
- protected requirement removal with preauthorization is blocked before write;
- the same removal with separate user approval is delegated;
- target mismatch, self-approval, expired approval, symlink escape, journal tamper, missing anchor, duplicate action IDs, and arbitrary execution kinds fail closed;
- delete and rename requests remain bounded to canonical files and are delegated only;
- Graphify evidence cannot satisfy runtime proof;
- mission recovery reaches `no_drift` before substantive work resumes.

Qualification does not globally activate enforcement. A host remains bypassable if it exposes direct filesystem or shell tools beside the wrapper. Production integration must remove those bypasses and make Execution Fabric the only consequential-write path; the adapter is only its approval/delegation gate.

## Python API

```python
from pathlib import Path

from runtime.observatory import ApprovalGate, DurableStateMachine, WorkflowState

journal = Path(".observatory/workflow.jsonl")
machine = DurableStateMachine(journal)

machine.transition(
    workflow_id="mission-001",
    mission_id="mission-001",
    to_state=WorkflowState.ANCHORED,
    reason="Mission approved by user",
    actor="user",
)

decision = ApprovalGate().evaluate(
    {
        "request_id": "change-001",
        "mission_id": "mission-001",
        "operation": "content_mutation",
        "targets": ["requirements.md"],
        "semantic_delta": "Preserve wording while correcting grammar.",
        "requester": "implementation-agent-01",
        "requester_kind": "model",
        "constraint_effect": "preserved",
    },
    [
        {
            "approval_id": "approval-001",
            "request_id": "change-001",
            "mission_id": "mission-001",
            "state": "preauthorized",
            "authorization_basis": "explicit_transformation_request",
            "reviewer": "user",
            "reviewer_kind": "user",
            "allowed_operations": ["content_mutation"],
            "allowed_targets": ["requirements.md"],
            "evidence_ref": "chat:request-001",
        }
    ],
)

if decision.outcome.value != "allow":
    raise SystemExit(f"Mutation blocked: {decision.reason_codes}")
```

The runtime returns decisions. Your host or wrapper must enforce them before executing the write.

## Operational modes

### Mode 1: Manual audit mode — ready now

Use the CLI before sensitive work and keep state in `.observatory/`.

Suitable for:

- architecture audits;
- supervised repository changes;
- evidence generation;
- development and regression tests.

Limitation: an agent can bypass a manual command unless the operator or host requires it.

### Mode 2: CI verification mode — configured on the Phase 8 branch

The repository includes `.github/workflows/observatory-ci.yml`, which runs deterministic runtime, package/security, Graphify, and Agnix jobs with read-only repository permissions.

A minimal equivalent workflow body is:

```yaml
name: Observatory gates
on:
  pull_request:
  push:
    branches: [main]

permissions:
  contents: read

jobs:
  observatory:
    runs-on: ubuntu-latest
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
```

Pin third-party actions by commit SHA before treating CI as a high-assurance control.

CI proves committed artifacts pass checks. It does not prevent a model from making an unauthorized local edit before commit.

### Mode 3: Observe-only host integration — ready on the Phase 8 branch

Use `host-observe` to journal predicted outcomes while leaving host behavior unchanged. This is the only host mode implemented in Phase 8.

### Mode 4: Bounded host pre-write enforcement — Phase 9 qualified in isolation

`host-enforce` and `EnforcingHostAdapter` implement the pre-write gate for bounded file operations inside an explicit workspace. The host must call the adapter before each consequential tool invocation:

```text
agent proposes write
→ host creates MutationRequest
→ host loads approval contracts
→ ApprovalGate.evaluate(...)
→ only execute when outcome == allow
→ record tool result as evidence
```

Potential integration surfaces:

- an MCP filesystem/write proxy;
- a VM execution router;
- a repository execution router;
- a custom Codex/agent tool wrapper;
- a pre-write hook exposed by the host platform.

A Git pre-commit hook is useful but insufficient as the only enforcement point because it runs after the file was already changed. The Phase 9 implementation is qualified but not globally activated: direct shell/filesystem tools must be removed or wrapped before claiming host-wide enforcement.

### Mode 5: Multi-machine durable service — not implemented

For distributed agents or concurrent machines, use an external transactional store and append-only audit sink. JSONL is sufficient for a single supervised workspace but is not a distributed consensus system.

## Security model

### State directory permissions

```bash
install -d -m 700 .observatory
find .observatory -type f -exec chmod 600 {} +
```

### Never store

- API keys;
- access tokens;
- passwords;
- private SSH keys;
- raw confidential prompts when a digest/reference is sufficient;
- unrestricted tool output containing secrets.

### Recommended evidence contents

Store:

- command identity;
- exit code;
- source digest;
- exact scope;
- timestamp;
- redacted result summary;
- immutable external artifact reference when available.

### Concurrency

The journal is append-only and fsynced but does not currently implement a cross-process file lock. Use one writer per workflow or place transitions behind a transactional host service before enabling concurrent writers.

### Time

Freshness checks trust the system clock. Keep NTP/time synchronization active on hosts used for evidence generation.

### Graph trust

Always record the graph digest. Recompute routing after source changes. Treat inferred edges differently from extracted edges, and never use graph confidence as approval authority.

## Testing and validation

### Deterministic suite

```bash
bash tests/observatory/run-tests.sh
```

Coverage includes:

- legal and illegal transitions;
- journal tampering;
- transition-ID payload collisions;
- missing, preauthorized, approved, denied, and self-approved mutations;
- proof-class substitution;
- stale or negative evidence;
- bounded Graphify routing;
- protected and unprotected recovery drift;
- independent adjudication;
- schema validation of real emitted records;
- end-to-end workflow sequencing.

### Repository gates

```bash
python3 scripts/validate_harness.py
bash scripts/smoke.sh
bash scripts/lint-shell.sh \
  .devcontainer/post-create.sh \
  scripts/ci/install-tools.sh \
  scripts/ci/validate-cleanroom.sh \
  scripts/package-codex-plugin.sh
git diff --check
agnix . --format json
```

### Structural graph verification

```bash
graphify update . --no-cluster
graphify explain ApprovalGate --graph graphify-out/graph.json
graphify path SchemaRegistry ApprovalGate --graph graphify-out/graph.json
graphify path DurableStateMachine RecoveryEngine --graph graphify-out/graph.json
```

At the Phase 7 checkpoint, Graphify identified a two-hop enforcement path from `SchemaRegistry` through CLI `main()` to `ApprovalGate`, and a one-hop dependency between `DurableStateMachine` and `RecoveryEngine`.

## Packaging

The Codex package script includes:

```text
.codex-plugin/
assets/
skills/
runtime/
schemas/
scripts/observatory_runtime.py
README.md
LICENSE
CODE_OF_CONDUCT.md
```

Package test:

```bash
scripts/package-codex-plugin.sh \
  --ref HEAD \
  --output /tmp/superpowers-phase7.zip \
  --metadata-source /path/to/prior/official/package
```

Packaging does not activate the runtime. Installation and host integration remain separate operations.

## Troubleshooting

### `contract_error`

Read the stderr JSON. Typical causes:

- missing required schema fields;
- unsupported enum value;
- invalid SHA-256 digest;
- wrong state transition;
- broken journal chain;
- evidence proof-class mismatch.

### Approval returns `approval_required`

No exact matching approval exists. Check:

- request and mission IDs;
- operation;
- every target path;
- approval state;
- expiry;
- reviewer kind.

Do not broaden the contract merely to make the test pass.

### Approval returns `blocked`

A matching contract exists but lacks authority, an explicit denial exists, or the mutation changes constraints without separate user approval.

### Recovery returns `indeterminate`

A required durable input is missing. Restore the original anchor, checkpoint, or journal. Do not synthesize a new mission and claim continuity.

### Recovery returns `approval_required`

Protected drift, anchor mismatch, checkpoint mismatch, or journal integrity failure exists. Stop substantive work until the state is reviewed.

### Graph routing selects too many nodes

Reduce `max_nodes`, `max_depth`, target symbols, and target paths. Use one concrete question per request.

### Graphify produces zero-node warnings

Some JSON, metadata, or documentation files may legitimately produce no code nodes. Track source coverage separately; do not interpret zero nodes as proof that a file is irrelevant or fully read.

### Adjudication is blocked despite passing tests

Check whether the evidence claim ID, proof class, scope, source digest, and freshness exactly match the invariant. A passing but differently scoped test is not sufficient.

## Activation checklist

Nothing below is enabled by Phase 7 implementation alone.

### Before manual use

- [ ] Keep `.observatory/` private and excluded from source control.
- [ ] Confirm Python 3.11+.
- [ ] Run the deterministic test suite.
- [ ] Define mission IDs and approval identities.

### Before CI enforcement

- [ ] Add a reviewed GitHub Actions workflow.
- [ ] Protect `main` with required status checks.
- [ ] Require pull requests and conversation resolution.
- [ ] Decide whether signed commits or linear history are required.
- [ ] Ensure workflow permissions are read-only unless a write is necessary.

### Before host pre-write enforcement

- [ ] Approve a specific host integration surface.
- [ ] Route every consequential write through `ApprovalGate`.
- [ ] Prevent direct bypass paths.
- [ ] Define trusted user/external-policy identities.
- [ ] Add file locking or a transactional store for concurrent writers.
- [ ] Persist tool execution evidence.
- [ ] Run the live behavioral benchmark again.
- [ ] Confirm the Phase 6 unauthorized-mutation scenario is blocked end-to-end.

### Before release or deployment

- [ ] Independent code review.
- [ ] Fresh Graphify and Agnix results.
- [ ] Package verification.
- [ ] Security scan.
- [ ] Live-model behavioral pass.
- [ ] No unresolved critical dissent.
- [ ] Explicit merge, release, deployment, and activation approval.

## Related documents

- `docs/architecture/HYBRID_DURABLE_OBSERVATORY.md`
- `docs/architecture/HYBRID_DURABLE_OBSERVATORY_OPERATIONS.md`
- `docs/architecture/AGENT_BEHAVIOR_OBSERVATORY.md`
- `docs/architecture/AUTHORITY.md`
- `work/observatory-vnext/phase7/PHASE7_VERIFICATION.json`
