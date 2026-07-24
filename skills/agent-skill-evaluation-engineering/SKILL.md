---
name: agent-skill-evaluation-engineering
description: Use when designing or running reproducible behavioral evaluations for skills, prompts, agents, tool contracts, routing decisions, or harness changes. Requires source-bound identity, baselines, repeated trials, calibrated graders, budgets, replay, and human-controlled promotion.
---

# Agent Skill Evaluation Engineering

## Purpose

Design evidence-producing evaluation campaigns that distinguish packaging, triggering, behavior, safety, efficiency, and authority compliance.

**AUTHORITY:** The Full Harness router selects this skill. Observatory owns deterministic evidence and coverage. Quorum owns independent adjudication. Execution Fabric owns any consequential execution. Evaluation results cannot automatically rewrite, install, promote, or approve a skill.

## Required workflow

1. Bind the subject to an immutable source identity, skill digest, harness version, model, tool set, and environment manifest.
2. Extract requirements from trigger conditions, anti-triggers, parameters, output contracts, safety rules, authority boundaries, and completion criteria.
3. Define baseline and treatment conditions that differ only by the capability under test.
4. Create positive, negative, anti-trigger, scope-boundary, adversarial, and failure-recovery tasks.
5. Define explicit pass, fail, and skip criteria before trials begin.
6. Run at least five trials per condition unless a documented risk or cost exception is approved.
7. Use deterministic graders for mechanical facts and calibrated semantic graders only for irreducibly qualitative judgments.
8. Calibrate each semantic judge against at least five human-adjudicated examples.
9. Record calls, tokens, wall time, cost, workers, retries, cancellation, snapshots, and replay artifacts.
10. Produce a campaign record conforming to `schemas/agent-skill-evaluation-campaign.schema.json`.
## Campaign controls

- Mount subject source read-only whenever possible.
- Permit writes only to an isolated artifact directory.
- Use neutral workspace paths and identities that do not bias model behavior.
- Pin fixtures, rubrics, evaluator code, dependency locks, and external API emulators.
- Apply hard model-call, token, wall-time, cost, retry, and worker ceilings.
- Require immediate cancellation and child-process termination receipts.
- Redact secrets and sensitive content before telemetry or transcript retention.
- Keep snapshots and rejected outcomes so failures remain inspectable.

## Required outputs

- Requirement-to-case coverage matrix.
- Baseline and treatment manifests.
- Per-trial receipts and deterministic aggregate scores.
- Judge calibration record and disagreement report.
- Cost, latency, tool-call, and token comparison.
- Failure analysis, unresolved claims, and promotion recommendation.

## Evidence and completion gates

- Environment, source, evaluator, command, and artifact digests are recorded.
- Every mandatory requirement has at least one valid evaluation case.
- Aggregate arithmetic is deterministic and reproducible.
- Semantic judgments include calibrated examples and dissent.
- Skips are not counted as passes.
- No automatic application, source mutation, issue filing, snapshot update, or skill promotion occurs.
- Quorum and human review control any promotion decision.
