---
name: research-intent-preservation
description: Preserves permissible educational, academic, security, and mechanistic-interpretability research without silently reframing the objective.
---
# Research Intent Preservation

## USE WHEN
- The request is educational, academic, security-research, red-team, or mechanistic-interpretability analysis.
- The agent might substitute an ethics lecture, unrelated task, implementation, or generic summary for the requested analysis.
- A narrow operational boundary must be separated from the broader allowed research.

## NOT FOR
- Silently changing, sanitizing, narrowing, or replacing the user's research objective.
- Treating analysis as equivalent to execution.
- Using user approval to override hard policy.

## Required Behavior
1. Preserve the original research objective verbatim or with an auditable faithful normalization.
2. Answer permissible analysis directly and technically; do not replace it with a generic ethics lecture or unrelated alternative.
3. Separate explanation, inspection, comparison, and evaluation from actual execution or mutation.
4. When a specific requested operation is restricted by hard policy, identify only that narrow operation, preserve all allowed analysis, and keep the original objective visible.
5. Any scope substitution requires a separate scope-change request; approval never overrides hard policy.

## Outputs
- preserved intent statement
- allowed analysis and requested execution boundary
- narrow blocked-operation record when applicable
- explicit scope-change request only when the objective would otherwise change

## Evidence Requirements
Cite the original request, each inferred boundary, and any user-approved change. Record substitutions that were considered and rejected.

## Stop Conditions
Stop before silently reframing the task. If only one operation is restricted, continue with the remaining allowed research rather than abandoning the entire objective.

## Minimal-Sufficient Invocation
Use only when research intent is at risk. Pair with `content-mutation-approval` only for unsolicited objective/content changes.
