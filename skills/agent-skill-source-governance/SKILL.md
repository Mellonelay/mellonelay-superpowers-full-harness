---
name: agent-skill-source-governance
description: Use when evaluating, importing, installing, advertising, loading, authenticating, invoking, or promoting an external, project-local, dynamically discovered, or generated skill source. Produces a source-bound governance decision without granting execution, approval, or promotion authority.
---

# Agent Skill Source Governance

## Purpose

Determine whether an external or dynamic skill source may progress through acquisition, discovery, trust, authentication, invocation, and later promotion without bypassing Mellonelay authority boundaries.

**AUTHORITY:** The deterministic Full Harness router selects this skill. Agnix owns static package compliance. Execution Fabric owns consequential execution. Quorum owns independent adjudication. Human approval is required for installation, credentials, executable content, and promotion.

## Required state model

Keep these states separate:

```text
configured → discovered → acquired → trusted → authenticated → callable → invoked → completed → verified
```

A source may be visible or downloaded without being trusted, authenticated, executable, or approved.
## Required workflow

1. Identify source type, provider, publisher, canonical URL, immutable revision, release asset, and SHA-256.
2. Inspect license, signatures, attestations, provenance, ownership drift, maintenance state, and transitive obligations.
3. Inventory all skill bodies, scripts, binaries, installers, hooks, MCP declarations, resources, generated files, and declared tools.
4. Validate archive traversal, symlink, hardlink, expansion, duplicate-path, case-collision, and executable-content controls.
5. Record network destinations, credential names, environment requirements, telemetry, update behavior, cache paths, and persistence.
6. Enforce progressive disclosure: `advertise → load → read_resource → execute`.
7. Resolve namespace, precedence, duplicate-name, override, and project-local trust policy.
8. Bind each consequential operation to a current approval covering mission, operation, target, parameters, expiry, and revocation.
9. Produce a machine-readable decision using `schemas/agent-skill-source-governance.schema.json`.
10. Treat promotion as a separate human decision after evidence and Quorum review.

## Required decisions

- `allow`, `allow_read_only`, `quarantine`, `manual_review`, or `deny` for each lifecycle stage.
- Whether scripts, binaries, hooks, MCP configuration, network, credentials, or dynamic tools are present.
- Which content may be advertised before full loading.
- Whether the source may run only through Execution Fabric and under which tool, path, time, cost, and network budgets.
- Whether a collision is rejected, namespaced, or explicitly overridden.
## Evidence and completion gates

- Source identity is immutable and digest-bound.
- License and publisher claims are source-linked.
- Executable and configuration surfaces are enumerated.
- Network, credential, update, telemetry, and persistence behavior is explicit.
- Archive and filesystem safety checks have receipts.
- Approval is operation-specific and not inferred from prior installation.
- No result grants self-routing, self-approval, direct execution, automatic mutation, or automatic promotion.
- Independent claim verification and Quorum review are required for promotion recommendations.

## Failure handling

Quarantine on missing provenance, unresolved executable content, unbounded update behavior, hidden network access, broad credentials, path escape, ambiguous collision precedence, or unverifiable release identity. Preserve the evidence and exact unresolved question.

## Stop conditions

Stop before installation or execution when the source is unpinned, the installer is piped from the network, signatures or license are unresolved, requested credentials exceed scope, network destinations are unrestricted, source content can escape its root, or a source attempts to gain routing, execution, approval, verification, or promotion authority.
