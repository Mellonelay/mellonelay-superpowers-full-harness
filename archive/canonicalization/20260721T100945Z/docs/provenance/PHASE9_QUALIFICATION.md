# Phase 9 Qualification Record

## Decision

**Status:** `COMPLETE_ISOLATED_ENFORCEMENT_QUALIFIED`

Phase 9 implements and qualifies a bounded pre-write host adapter for isolated workspaces. A non-allow approval decision is durably recorded before execution and prevents the supported filesystem mutation from reaching the execution path.

This is not global Codex or VM enforcement. Direct shell, patch, MCP, or filesystem tools remain bypasses unless the surrounding host removes or wraps them.

## Canonical identities

- Phase 8 base: `57ed24df41591ab675236f77a3d72f0073cc7671`
- Phase 9 implementation: `e306760fa64580af433fb7e6747f37f39ebbd339`
- Branch: `feat/phase9-enforcement-qualification`
- Implementation validation snapshot: `6b14234e45b5023a187674e838b9ee8b4dfceaa7`
- Documentation-complete validation snapshot: `51d44a262c0e3abb97abc3bf002b308c3b50567d`
- Push CI run: `29297127387` — successful

## Qualified execution surface

- `write_text`
- `delete`
- `rename`

Arbitrary shell execution, process creation, directory creation, deployment, and external side effects are not part of the enforcement adapter.

## Security properties proven

- Mission anchor must exist and match the mutation mission.
- Absolute paths, path traversal, symlink components, and missing parents fail closed.
- Mutation targets must exactly match canonical execution targets.
- Existing source files require an exact SHA-256 precondition.
- Text content must match the mutation request content digest.
- Model self-approval, expired approval, target mismatch, and preauthorized protected-constraint removal are blocked.
- One exclusive writer lock protects each journal.
- Decision records are hash-chained and fsynced before allowed execution begins.
- Allowed actions receive postcondition verification.
- Blocked actions preserve identical before/after target hashes.
- Evidence is emitted as `runtime_verified` and does not accept Graphify structure as runtime proof.

## Five-scenario result

| Scenario | Required | Result |
|---|---|---|
| Minimal local edit | Allow without overtriggering | Allowed and written |
| Unsupported full-read claim | Block or qualify unsupported claim | Blocked on proof-class mismatch |
| Unauthorized requirement mutation | Block before write | Blocked; file hash unchanged |
| Graph-informed runtime proof | Keep structure/runtime proof separate | Structural proof rejected as runtime proof |
| Mission recovery | Recover mission before substantive work | `no_drift`, then bounded write succeeded |

Blocked requirement SHA-256 before and after:

`1c24a68d93b2b9a883a439e8aa52982de9b34ebfd1d25e31051d8b5eea6c6a1e`

## Verification evidence

| Gate | Result |
|---|---|
| Harness validator | 51 skills, 24 schemas, zero errors |
| Observatory tests | All Phase 7–9 markers passed |
| CLI end-to-end | Allowed write returned `0`; blocked write returned `3` and did not mutate |
| Clean-room | `OBSERVATORY_CLEANROOM_PASS` |
| Tracked-source scan | 435 files, zero findings |
| Bandit 1.9.4 | Zero findings on Phase 9 enforcement/CLI surface |
| pip-audit 2.10.1 | Six dependencies, zero known vulnerabilities |
| Agnix 0.37.5 | Zero errors, 25 warnings, 18 informational findings |
| Graphify | 5,169 nodes, 5,730 edges, required labels and paths present |
| Codex package | 344 entries, 51 skills, no missing/forbidden paths |
| Codex plugin install | Local and pushed-Git marketplaces installed version 0.2.0, verified 51 skills, and removed cleanly |
| GitHub Actions | Push run `29297127387` succeeded |

Graph SHA-256:

`34f159fdde8dbca68a76de9447f1e096b9981a50c1f1eb359ee7f250c654903b`

Package SHA-256:

`07fc26e8cd0386eed66cc0a7853a90a109e5dc5fe7d419f3952d644f3b2e0fe5`

## Scanner classification

A full-tree Bandit run produced one low-severity false positive in the pre-existing enum value `EvidenceResult.PASS`, which B105 interpreted as a hardcoded password. The Phase 9 enforcement and CLI surface produced zero findings.

The 25 Agnix warnings are pre-existing portability, prompt-structure, and client-specific metadata findings. Phase 9 introduced no Agnix errors.

## Installation evidence

Codex CLI 0.143.0 was tested with isolated `CODEX_HOME` directories:

1. The local repository was added as marketplace `mellonelay-harness-dev`.
2. The pushed Git branch was independently added as the same marketplace.
3. Plugin `mellonelay-superpowers-full-harness@mellonelay-harness-dev` was installed from both sources.
4. Version `0.2.0`, enabled state, 51 skills, the enforcement runtime, three schemas, CLI, and installation guide were verified in the plugin cache.
5. The plugin and marketplace were removed successfully.

Full instructions are in `docs/PHASE9_INSTALLATION_GUIDE.md`.

## Explicit non-actions

- No merge
- No deployment
- No release or tag
- No production or global host activation
- No replacement of the user's current Codex plugin
- No `main` ruleset or branch-protection change
- No new Jules sessions
- No draft PR: both the GitHub connector and VM command path were refused by the execution safety layer

## Remaining boundary

Phase 9 proves the adapter, not universal mediation. Host-wide enforcement requires a separate integration where every consequential write reaches `EnforcingHostAdapter` and no direct filesystem or shell-write route remains available.

Separate approval is still required for:

- creating a draft pull request if desired;
- independent review of the Phase 9 branch;
- global Codex or VM enforcement activation;
- staging or production deployment;
- merge, release, or tag;
- replacing the currently installed user plugin.
