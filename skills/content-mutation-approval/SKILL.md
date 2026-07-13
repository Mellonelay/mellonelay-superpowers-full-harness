---
name: content-mutation-approval
description: Records authorization before unsolicited changes to user content, scope, constraints, or objective while respecting explicit transformation requests.
---
# Content Mutation Approval

## USE WHEN
- The agent proposes an unsolicited rewrite, narrowing, sanitization, substitution, or redirection of user-supplied content or objective.
- Scope, constraints, exclusions, or deliverable meaning would change.
- A correction cannot remain within the existing mission anchor.

## NOT FOR
- A rewrite, translation, edit, summarization, or transformation the user explicitly requested; that request is authorization within its stated boundaries.
- Routine implementation that preserves the approved specification.
- Hard-policy decisions, which remain owned by policy enforcement and cannot be overridden by approval.

## Inputs And Outputs
Record original content, proposed replacement, semantic delta, rationale, reversibility, unchanged constraints, approval source, and approval state. The contract may be pending, approved, denied, or explicitly preauthorized by the user's transformation request.

## Gate
Pending or denied unsolicited mutations do not execute. Preauthorization applies only to the requested transformation and does not authorize new scope or objective changes. Hooks or external policy enforce consequential actions; this skill records the contract.

## Evidence Requirements
Keep original and proposed text separate. Cite the exact user instruction that preauthorized a requested transformation or the later approval message for an unsolicited change.

## Stop Conditions
Stop when authorization is missing, the semantic delta is unclear, or the proposed change removes a constraint or changes the objective.

## Minimal-Sufficient Invocation
Invoke only for content/scope/objective mutation. Do not over-trigger it for ordinary edits already requested by the user.
