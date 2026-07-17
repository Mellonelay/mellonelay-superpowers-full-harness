# Codex Package Readiness Design

Status: approved by the frozen Phase 11 handover
Base: `1fbeb44f4e53eb386a66016fc7a9d681c7e64e5c`
Target: `phase11/codex-package-readiness`

## Objective

Produce a release-candidate-ready Codex plugin archive without merging, releasing,
tagging, installing, deploying, sharing, or activating it. Preserve the 51-skill
core and keep the 257-record Vibe catalog as governed external data.

## Chosen architecture

`skill_router.py external` is the canonical external entry point. It requires a
validated persisted core route, then delegates scoring, status policy, source
verification, and body loading to `select_external_specialist.py`. This keeps
external lifecycle phases separate from deterministic core dependency expansion.

Alternatives rejected:

1. Folding external logic into `compile_route` would couple core graph compilation
   to discovery, approval, and source loading.
2. Leaving the selector standalone would not enforce core-first ordering or validate
   the preceding core route.

External discovery never changes the compiled 51-skill route. A selected record is
an execution-fabric candidate, not a core skill or completion authority. Manual
review and quarantine fail closed; local aliases return the core authority without
loading an external body.

## Approval lifecycle

An approval contract has a lifecycle state and immutable binding. Only `approved`
contracts authorize source verification and body loading. `requested`, `revoked`,
and `expired` contracts are denied.

The binding covers the validated core-route digest, registry and policy digests,
policy ID, exact query, selected record, source repository and commit, and body
hash. Any drift makes the approval stale and requires a new local approval.

## Package contract

The rootless archive contains the Codex manifest and icons, AGENTS policy, 51
skills and OpenAI metadata, catalogs, profiles, runtime, integration policies,
schemas, provenance and external licenses, root Python routing/validation scripts,
and current Codex operator documentation. Explicit-only skills declare
`policy.allow_implicit_invocation: false` in `agents/openai.yaml`.

It excludes tests, evals, work products, GitHub workflows, other host manifests,
and all lifecycle hooks. The manifest omits the unused `hooks` field and
`.codex-plugin/` contains only `plugin.json`. The repo marketplace resolves the
plugin through a local `./` source. All manifest surfaces use `0.3.0-rc.1`; this
creates no tag or release.

## Qualification

Test-first proof covers core/external routing, stale approval, manifest validity,
package payload, ZIP and tar.gz parity, deterministic double builds, disposable
extraction, Observatory tests, Graphify structure, Agnix static compliance,
Plugin Eval-compatible metrics, security scan, and Phase 11 release gates.

The authenticated VM Codex CLI may be used only against a disposable candidate
environment. It must not modify the user's installed local plugin or global Codex
configuration. Jules runs only after the final commit and must name the exact head
SHA; a missing or mismatched report blocks readiness.

## Authority and errors

Invalid inputs return deterministic denial codes. Missing or invalid approval
never loads a body. Source verification remains pinned, clean, hash checked,
non-symlinked, and path-contained. Routing, approval, execution, verification,
and completion authorities remain distinct.
