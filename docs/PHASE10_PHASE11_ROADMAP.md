# Phase 10–11 Roadmap

## Purpose

This document extends the canonical full-harness roadmap beyond Phase 9 without
silently reusing or overwriting the older research/audit phase numbering already
present under `evidence/phase10/` and `catalog/phase11-release-gate.json`.

The older Phase 10/11 artifacts remain valid historical evidence for the frozen
research plan and remediation program. The phases below are the proposed next
canonical operating phases for the current 62-skill Full Harness roadmap.

## Verified baseline at roadmap creation

- Default branch: `main`.
- Main head at creation: `8ed710298291de241289e8805906f72b6557a075`.
- PR #69 is merged; merge commit: `ca6ed74fe0fd05caf0acaa07979fba41e074eda4`.
- RC2 identity: tag `v0.3.0-rc.2` at commit
  `5b87ad764db3534dc6eea0b2859127a486de039d`.
- Core catalog: 62 skills.
- Windows Codex installation and MCP registration are configured.
- A successful authenticated Windows Second Brain tool invocation is still
  required as runtime proof.
- The machine-readable roadmap still marks Phase 4 as partial, Phase 5 as
  partial, and Phase 6 as incomplete because their integrated live campaigns
  remain outstanding.

## Phase-numbering boundary

Two phase systems exist in the repository:

1. **Historical frozen-plan phases** — represented by `evidence/phase10/`, the
   older 51-skill research baseline, and the Phase 11 remediation issues.
2. **Canonical Full Harness roadmap phases** — represented by
   `docs/ROADMAP.md` and `catalog/full-harness-roadmap.json`, currently ending
   at Phase 9 with a 62-skill core.

Do not use historical Phase 10/11 completion claims as proof that the canonical
roadmap extension below has executed. Evidence must name its phase namespace.
New evidence for this roadmap should use `evidence/roadmap-phase10/` and
`evidence/roadmap-phase11/` to avoid collisions.

## Phase 10 — Integrated live qualification and evidence closure

### Objective

Close the live-evidence gaps that remain after the Phase 4–9 implementation
work, while preserving Execution Fabric as the sole consequential execution
authority and human approval at consequential boundaries.

### Required workstreams

1. **Phase 4 end-to-end application benchmark**
   - compile a real idea-to-application route;
   - produce backend, data, frontend, and deployment artifacts;
   - validate task contracts and artifact gates;
   - capture implementation tests and runtime evidence.

2. **Phase 5 authorized defensive campaign**
   - define an explicitly authorized local or staging target;
   - run the defensive red-team route;
   - record findings, remediation, and a clean retest;
   - do not run adversarial work against unapproved external targets.

3. **Phase 6 browser verification campaign**
   - install or verify the browser test runtime;
   - run the benchmark application through the supported browser workflow;
   - connect browser evidence to source files and expected behavior;
   - record screenshots, traces, and terminal test results.

4. **Second Brain authenticated runtime proof**
   - invoke an actually exposed read-only tool from Windows Codex;
   - record the tool name, accepted invocation, `isError`, timestamp, and a
     non-secret result summary;
   - never record the bearer token or a credential-derived value.

5. **Execution Fabric attestation**
   - reverify current worker and executor repositories;
   - identify the actual executor mode and authority boundary;
   - record one bounded job lifecycle through a terminal state;
   - separate configured routes from invoked and verified execution.

6. **Same-head qualification bundle**
   - deterministic router and catalog checks;
   - Observatory tests and package validation;
   - Graphify structural verification;
   - Agnix static compliance;
   - Quorum or independent evidence adjudication;
   - secret scanning and package checksum evidence.

### Required deliverables

- `evidence/roadmap-phase10/PHASE_STATUS.json`
- `evidence/roadmap-phase10/EVIDENCE_INDEX.md`
- Phase 4 benchmark report and artifacts
- Phase 5 campaign, remediation, and retest report
- Phase 6 browser campaign report
- Second Brain runtime invocation report with redacted metadata only
- Execution Fabric lifecycle attestation
- same-head validation report and checksums

### Exit criteria

Phase 10 is complete only when:

- the Phase 4, 5, and 6 live campaigns pass;
- all evidence is bound to exact commits, versions, and commands;
- no unresolved critical or high-severity authority bypass remains;
- the repository and package validations pass on the same candidate commit;
- Quorum or an independent reviewer accepts the evidence mapping;
- a human reviews the complete Phase 10 evidence bundle.

### Non-goals

Phase 10 does not authorize:

- merge to `main`;
- tag movement or retagging;
- GitHub Release publication;
- user-wide activation;
- production deployment;
- automatic external-skill promotion.

## Phase 11 — Release promotion, activation, and continuity lock

### Objective

Promote one Phase 10-qualified commit into an auditable release candidate,
verify installation and integration surfaces, update continuity sources, and
stop at explicit human release and production boundaries.

### Dependencies

- Phase 10 exit criteria are satisfied.
- The exact candidate commit is immutable during the gate.
- Required CI and evidence checks are terminal and successful on that commit.

### Required workstreams

1. **Release-candidate reconciliation**
   - reconcile manifest version, tag target, release notes, package checksum,
     and candidate commit;
   - reject stale or moved tags;
   - preserve rollback instructions.

2. **Installation and upgrade verification**
   - verify clean install and upgrade in Codex CLI and Codex Desktop;
   - confirm 62 skill discovery, hooks, and MCP declaration;
   - verify uninstall and reinstall behavior;
   - record exact platform and application versions.

3. **MCP and authority verification**
   - repeat the authenticated Second Brain read-only check;
   - verify Second Brain has no execution or completion authority;
   - verify Execution Fabric remains the only consequential executor;
   - verify external specialists do not gain execution or completion authority.

4. **Aggregate release gate**
   - run one machine-readable gate over Phase 10 evidence, package integrity,
     authority invariants, installation tests, and rollback readiness;
   - fail closed on missing, stale, or mismatched evidence.

5. **Continuity lock**
   - update `docs/ROADMAP.md`, `catalog/full-harness-roadmap.json`, release
     notes, evidence indexes, and operator documentation;
   - update the external canonical continuity source after repository evidence
     is final;
   - create an end-of-phase handoff with exact next action and superseded
     assumptions.

6. **Human release decision**
   - present the complete diff and evidence bundle;
   - require explicit human approval for merge, tag, GitHub Release,
     user-wide activation, or production deployment;
   - keep agent-created pull requests in draft until human review is complete.

### Required deliverables

- `evidence/roadmap-phase11/RELEASE_GATE.json`
- `evidence/roadmap-phase11/RELEASE_EVIDENCE_INDEX.md`
- immutable package checksum and candidate commit record
- clean-install, upgrade, uninstall, and reinstall reports
- authority-boundary verification report
- rollback procedure
- final continuity handoff

### Exit criteria

Phase 11 is complete only when:

- one exact commit passes the aggregate release gate;
- package, tag, version, and release-note identities match;
- installation and MCP runtime checks pass;
- authority invariants pass;
- rollback is documented and tested where safe;
- the human owner reviews the complete diff and evidence;
- the human explicitly approves each requested release or activation action.

### Non-goals

Phase 11 completion does not automatically imply production deployment. Merge,
tag, GitHub Release, user-wide activation, credentials, destructive operations,
and production mutation remain separate explicit human decisions.

## Current stage and next action

The program is at the **Phase 10 planning boundary**:

- Phase 1–9 implementation work exists;
- the live Phase 4–6 campaigns remain the primary evidence gap;
- Windows Second Brain registration is configured but authenticated invocation
  evidence is pending;
- Execution Fabric runtime state requires fresh attestation;
- PR #69 is merged and the canonical continuity source must be refreshed from
  this repository state.

The next action is to approve and compile a bounded Phase 10 execution plan for
the three live campaigns, Second Brain runtime proof, and Execution Fabric
attestation. Do not begin release promotion until the Phase 10 exit criteria are
met.
