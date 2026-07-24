---
name: repository-knowledge-synthesis
description: Use when producing a revision-bound, source-linked explanation or documentation package for a repository, architecture, subsystem, or historical implementation snapshot. Coordinates Graphify, Codebase Memory, direct source reading, Observatory, Quorum, and Second Brain without replacing their authority.
---

# Repository Knowledge Synthesis

## Purpose

Create a durable repository knowledge package that separates current implementation facts, runtime evidence, historical evidence, inference, and human architectural intent.

**AUTHORITY:** Full Harness owns routing. Graphify and Codebase Memory provide advisory repository intelligence. Direct source, tests, logs, runtime, and canonical decisions remain authoritative. Execution Fabric owns consequential generation. Observatory verifies coverage and claims. Quorum reviews material conclusions. Second Brain stores governed continuity only.

## Required workflow

1. Pin the repository root and the strongest available source identity: commit, archive digest, release digest, or timestamped file manifest.
2. Classify each source as current canonical, current implementation, runtime evidence, historical implementation, forensic evidence, generated synthesis, external reference, or inference.
3. Build a complete structural inventory with Graphify and Codebase Memory, then verify consequential paths in direct source.
4. Create a coverage plan for entry points, modules, data stores, APIs, background jobs, configuration, security boundaries, tests, deployment, and documentation.
5. Decompose large systems hierarchically and synthesize cross-module behavior.
6. Trace component, data, event, authorization, and runtime-wiring relationships.
7. Generate source-linked architecture, component, workflow, and operational documentation.
8. Classify every material claim and record its evidence references.
9. Validate source links, coverage, diagrams, contradictions, and unsupported claims through Observatory.
10. Obtain Quorum review before publishing a completion-grade package.
11. Store only approved summaries and provenance in Second Brain.

## Source-lineage rules

- Historical code may prove that code or product intent existed at that time; it does not override current requirements.
- Generated reports and graph summaries are derivative evidence, not independent corroboration.
- File presence does not prove runtime registration, reachability, authentication, authorization, or production readiness.
- A declared module, route, hook, or service is not "active" until wiring and runtime evidence exist.
- Mock data, fallback data, random values, commented guards, and disabled modules must be called out explicitly.
- Contradictions between historical and current requirements remain visible rather than silently reconciled.

## Required package contents

- source identity and lineage timeline;
- repository inventory and coverage ledger;
- architecture and component map;
- data and control-flow diagrams;
- API, event, persistence, security, runtime, deployment, and operational views;
- current-versus-historical comparison;
- claim ledger with evidence class and confidence basis;
- contradictions, unknowns, limitations, and exact next verification action.

## Evidence and completion gates

- Every material claim has a direct source, runtime receipt, canonical decision, or explicit inference label.
- Source links resolve to the pinned revision or artifact digest.
- Structural inventory and semantic reading cover all declared critical surfaces.
- Runtime-wiring claims have executable or observed proof.
- Historical evidence cannot be promoted to current truth automatically.
- Documentation cannot overwrite ADRs, requirements, or canonical architecture without human approval.
- Publication is immutable and revision-bound.

## Stop conditions

Stop on an unpinned source, unresolved source identity, incomplete critical coverage, broken source links, contradictory current requirements, missing runtime-wiring evidence, or a request to treat generated documentation, Graphify, Codebase Memory, or Second Brain as completion authority.
