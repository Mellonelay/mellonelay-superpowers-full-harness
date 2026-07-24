---
name: matt-handoff
description: Create a compact, evidence-linked, typed handoff so another agent or session can continue without inventing state, losing uncertainty, or treating the handoff as execution or verification authority.
metadata:
  argument-hint: "What will the next session be used for?"
---

# Typed Handoff

Create a handoff conforming to `schemas/typed-handoff.schema.json`.

Include:

- mission and source identity;
- from-stage and intended next stage;
- completed findings;
- evidence references;
- edge cases considered;
- validation performed;
- open questions;
- explicitly unchecked surfaces;
- current status: `ready`, `blocked`, `partial`, or `failed`;
- suggested skills for the next route.

Do not duplicate specs, plans, ADRs, code, diffs, test logs, or repository packages. Link them by path, digest, or URL.

Redact secrets and sensitive data. Separate current facts, historical evidence, inference, and proposed next actions. A handoff is continuity evidence only; it cannot approve, execute, verify, or declare completion.

Save to the user-approved handoff location. Use the operating-system temporary directory only when no project or continuity destination has been authorized.
