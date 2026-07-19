<!--
Read AGENTS.md before submitting. Automated and agent-generated pull requests
must be opened as drafts and remain drafts until a human reviews the complete
diff, all required checks pass, and the human explicitly marks the PR ready.
-->

> **This fork targets `main`.** Do not retarget work to an inherited `dev`
> branch. Never push directly to `main`.

## Submission identity

| Field | Value |
|---|---|
| Model or agent | |
| Harness and version | |
| Execution environment | |
| Human owner | @Mellonelay |
| Human who reviewed the complete diff | Pending while draft |

## Mission and phase

- Mission anchor:
- Locked phase:
- Bounded PR unit:
- Explicitly excluded work:

## Problem

Describe the exact failure, missing capability, or governance defect. Include the
observed behavior and why the current system is insufficient.

## Change

Describe the bounded implementation. State whether this changes behavior,
authority, packaging, workflows, schemas, catalogs, or documentation.

## Core-library suitability

Explain why the change is generic and belongs in the shipped root plugin rather
than a project-specific skill, Devin procedure, external connector, or separate
plugin.

## Alternatives and prior art

- Alternatives considered:
- Open and closed PRs reviewed:
- Related PRs or issues:

## Authority impact

| Authority | Changed? | Evidence |
|---|---|---|
| Execution authority | NO / YES | |
| Completion authority | NO / YES | |
| Self-routing authority | NO / YES | |
| Network authority | NO / YES | |
| Human approval gates | NO / YES | |

Any `YES` requires a dedicated security and governance review.

## Governance invariants

- Core skill count:
- Governed-system count:
- Required-workflow count:
- Required-check count:
- New workflow added: YES / NO
- Package exclusions preserved:
- `.agents/` excluded: YES / NO
- `vendor/` excluded: YES / NO

## Evaluation and validation

- Exact head SHA:
- Baseline established:
- RED test or failure reproduced:
- GREEN implementation verified:
- Behavioral evaluations:
- Adversarial/security validation:
- Graphify evidence:
- Agnix result and baseline comparison:
- Package SHA-256:
- GitHub Actions result:

## Known risks and rollback

- Unresolved risks:
- Compatibility constraints:
- Rollback procedure:

## Human review

- [ ] A human has reviewed the complete proposed diff.
- [ ] All required same-head checks are terminal and successful.
- [ ] Conversations are resolved.
- [ ] The PR still matches the locked phase and bounded scope.

**Merge recommendation:**

- [ ] SAFE TO MERGE
- [ ] SAFE AFTER SPECIFIC FIX
- [ ] DO NOT MERGE

Agent-created PRs leave the human-review boxes unchecked and remain drafts.
