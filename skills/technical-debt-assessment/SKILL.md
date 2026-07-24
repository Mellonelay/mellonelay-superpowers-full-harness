---
name: technical-debt-assessment
description: Use when identifying, classifying, measuring, prioritizing, or planning remediation for code, architecture, dependency, test, documentation, infrastructure, security, data-integrity, or operational debt. Produces evidence-bound findings without automatically changing the repository.
---

# Technical Debt Assessment

## Purpose

Create a defensible technical-debt inventory and remediation sequence grounded in current source, repository intelligence, tests, runtime evidence, and documented constraints.

**AUTHORITY:** This skill assesses and plans. It does not automatically remediate, approve, deploy, or declare debt resolved. Graphify and Codebase Memory provide advisory structure. Direct source and runtime evidence are authoritative. Execution Fabric owns any approved remediation. Observatory and Quorum verify material conclusions.

## Required workflow

1. Pin scope, source identity, current objective, exclusions, and evidence freshness.
2. Build a repository and subsystem inventory before sampling code.
3. Assess code quality, architecture, dependencies, tests, documentation, infrastructure, security, data integrity, observability, and runtime wiring as separate debt classes.
4. Quantify only metrics that can be reproduced; record the command, tool, version, scope, and limitations.
5. Trace each finding to exact files, symbols, configuration, tests, logs, or runtime receipts.
6. Distinguish active defects, latent risk, obsolete code, intentional trade-offs, historical artifacts, and unverified suspicions.
7. Score severity, likelihood, blast radius, maintenance burden, and evidence confidence separately.
8. Identify dependencies and prerequisites between remediation items.
9. Produce quick containment, bounded remediation, verification, rollback, and unresolved-risk fields.
10. Create a remediation roadmap without silently converting recommendations into implementation work.

## Debt categories

- code complexity, duplication, dead paths, and maintainability;
- architecture coupling, boundary leakage, and scalability constraints;
- dependency age, provenance, vulnerability, and maintenance status;
- missing, brittle, misleading, or unexecuted tests;
- documentation gaps, stale instructions, and source-of-truth conflicts;
- deployment, configuration, environment, recovery, and observability debt;
- authentication, authorization, secret, admin, audit, and data-integrity debt;
- incomplete runtime registration, disabled guards, mock/fallback data, and unverified integrations.

## Required finding fields

Use `schemas/technical-debt-assessment.schema.json`. Every item must include:

- identity, category, title, description, and affected scope;
- evidence references and evidence class;
- current consequence and plausible failure mode;
- severity, likelihood, blast radius, and confidence;
- remediation proposal, prerequisites, verification, rollback, and residual risk;
- disposition: `remediate`, `contain`, `accept`, `defer`, `investigate`, or `reject_as_not_debt`.

## Evidence and completion gates

- Findings are reproducible and source-linked.
- Metrics are not mixed with qualitative judgments.
- Historical or generated evidence is labeled and cannot override current runtime truth.
- Security and financial-integrity findings receive independent review.
- Prioritization explains why one item precedes another.
- No automatic refactor, dependency update, deletion, migration, or deployment occurs.

## Stop conditions

Stop on incomplete scope identity, hidden sensitive data, unreproducible metrics, insufficient evidence, a request to estimate business value without supplied inputs, or a request to apply remediation without a separately approved implementation plan and execution contract.
