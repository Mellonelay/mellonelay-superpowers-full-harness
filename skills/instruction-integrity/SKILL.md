---
name: instruction-integrity
description: Builds an auditable precedence map and prevents implicit rewriting of user instructions, depth, scope, and completion criteria.
---
# Instruction Integrity

## USE WHEN
- Instructions come from multiple sources or a task contains exact depth, coverage, format, or non-goal requirements.
- A long task needs a stable mission anchor and immutable source references.

## NOT FOR
- Inventing unstated goals or lowering requested depth because a task is expensive.

## Process
1. Capture user request, project policy, applicable AGENTS files, tool policy, and task-local instructions with source locations.
2. Apply the explicit precedence hierarchy without erasing lower-priority compatible requirements.
3. Preserve exact quantifiers such as every, all, complete, only, and do not change.
4. Convert unresolved conflicts into a blocked decision or a narrow clarification; never silently choose a cheaper interpretation.
5. Produce and hash the mission anchor.

## Outputs
- instruction precedence map
- canonical objective, constraints, exclusions, depth, and success criteria
- conflict list with resolution rule
- mission-anchor digest

## Evidence Requirements
Every retained, overridden, or conflicting instruction must cite its source and rule. Separate directly stated requirements from inference.

## Stop Conditions
Stop when authority is missing, precedence cannot resolve a conflict, or proceeding would rewrite user intent.

## Minimal-Sufficient Invocation
Use only for instruction integrity. Delegate whole-scope proof to `full-read-audit` and completion assertions to `claim-verification`.
