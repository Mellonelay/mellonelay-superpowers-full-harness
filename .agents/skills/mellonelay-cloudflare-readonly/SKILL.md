---
name: mellonelay-cloudflare-readonly
description: Safety procedure for any Cloudflare interaction from the Mellonelay harness. Use whenever a task touches Cloudflare (Workers, Pages, DNS, bindings, secrets, KV/R2/D1). Begin strictly read-only; no deploy, delete, secret rotation, or binding change without explicit authorization.
triggers: ["user"]
---
# Mellonelay Cloudflare — Read-Only First

Default posture is fail-closed and read-only. Cloudflare is production infrastructure; assume every mutation is high-impact until proven otherwise.

## Always allowed (read-only)
- Listing/inspecting Workers, Pages projects, DNS records, routes, KV/R2/D1 resources, and current configuration/bindings.
- Reading redacted metadata and environment-variable **names**. Never print secret values.

## Requires explicit, recorded authorization before proceeding
- Any deploy or publish (`wrangler deploy`/`publish`, Pages deploy).
- Any delete or destructive operation (removing Workers, projects, records, namespaces, data).
- Secret creation/rotation/removal, or changing account/API tokens.
- Adding, removing, or repointing bindings, routes, DNS, or environment configuration.

## Procedure
1. State what you intend to read and why; perform only read-only inspection.
2. If the task needs a mutation, STOP. Present the exact command, its blast radius, and the target environment, then request explicit approval (a recorded approval contract per `AGENTS.md`).
3. After approval, run only the approved operation on the approved target. Do not widen scope.
4. Report results with proof class = permission enforcement / deploy outcome; keep secrets redacted.
