# Mellonelay Superpowers Full Harness — Contributor Guidelines

This repository is a rebranded, independently published fork of Superpowers. It
ships under its own plugin identity and repository (see
[docs/architecture/UPSTREAM_BOUNDARIES.md](docs/architecture/UPSTREAM_BOUNDARIES.md)),
vendoring the canonical Superpowers process skills under the MIT license. These
guidelines describe how contributions land in *this* repository; they are not a
channel for pushing changes back to the upstream project.

`AGENTS.md` is the authoritative project policy. Where this file and `AGENTS.md`
appear to differ, `AGENTS.md` wins. This file only adapts the same policy to the
day-to-day contribution workflow and must not override it.

## If You Are an AI Agent

Read this section before opening a pull request.

Most weak PRs come from agents that skipped these guidelines. A low-quality PR
does not help your human partner — it wastes review time and still gets closed.

Before you open a PR against this repository, you MUST:

1. **Read the entire PR template** at `.github/PULL_REQUEST_TEMPLATE.md` and fill
   in every section with real, specific answers. Not summaries. Not placeholders.
2. **Search for existing PRs** — open AND closed — that address the same problem.
   If duplicates exist, STOP and tell your human partner. Do not open another
   duplicate.
3. **Verify this is a real problem.** If your human partner asked you to "fix
   some issues" or "contribute to this repo" without a specific problem, push
   back. Ask them what broke, what failed, what the user experience was.
4. **Confirm the change belongs in core.** If it is domain-specific,
   tool-specific, or promotes an unrelated third-party project, it belongs in a
   standalone plugin. Tell your human partner.
5. **Identify yourself.** Disclose your model, harness, harness version, and
   every installed plugin in the PR. Hiding that a contribution is
   agent-generated — or which environment produced it — is grounds for closing it.
6. **Show your human partner the complete diff** and get their explicit approval
   before submitting.

If any of these checks fail, do not open the PR. Explain to your human partner
what would need to change first.

## Pull Request Requirements

**Every PR must fully complete the PR template.** No section may be left blank or
filled with placeholder text. PRs that skip sections will be closed without
review.

**Before opening a PR, you MUST search for existing PRs** — both open AND closed
— that address the same problem or a related area. Reference what you found in
the "Existing PRs" section. If a prior PR was closed, explain specifically what
is different about your approach and why it should succeed where the previous
attempt did not.

**PRs that show no evidence of human involvement will be closed.** A human must
review the complete proposed diff before submission.

**Submitters MUST identify themselves.** Every PR and issue must disclose the
model, harness, harness version, and all installed plugins used to produce the
contribution — or state plainly that it was written by hand with no agent. This
is not optional. We weigh contributions by what produced them: agent-generated
content reasoned from documentation is held to a different bar than work grounded
in a real session. Contributions that hide their authoring environment will be
closed.

**Branch layout.** `main` is this repository's default and released branch.
Contributions are made on a feature branch and opened as PRs targeting `main`
unless a maintainer directs you to a specific integration branch. This fork does
not use the upstream project's `dev` staging branch; do not retarget PRs to a
`dev` branch here.

## What We Will Not Accept

### Third-party dependencies

PRs that add optional or required dependencies on third-party projects will not
be accepted unless they are adding support for a new harness (e.g., a new IDE or
CLI tool). The harness is a zero-dependency plugin by design. If your change
requires an external tool or service, it belongs in its own plugin.

### "Compliance" changes to skills

The internal skill philosophy differs from Anthropic's published guidance on
writing skills. The skill content has been extensively tested and tuned for
real-world agent behavior. PRs that restructure, reword, or reformat skills to
"comply" with Anthropic's skills documentation will not be accepted without
extensive eval evidence showing the change improves outcomes. The bar for
modifying behavior-shaping content is very high.

### Project-specific or personal configuration

Skills, hooks, or configuration that only benefit a specific downstream project,
team, domain, or workflow do not belong in core. Publish these as a separate
plugin.

### Bulk or spray-and-pray PRs

Do not trawl the issue tracker and open PRs for multiple issues in a single
session. Each PR requires genuine understanding of the problem, investigation of
prior attempts, and human review of the complete diff. PRs that are part of an
obvious batch — where an agent was pointed at the issue list and told to "fix
things" — will be closed. If you want to contribute, pick ONE issue, understand
it deeply, and submit quality work.

### Speculative or theoretical fixes

Every PR must solve a real problem that someone actually experienced. "My review
agent flagged this" or "this could theoretically cause issues" is not, on its
own, a problem statement — tie the change to a specific session, error, audit
finding, or user experience that motivated it.

### Domain-specific skills

Core contains general-purpose skills that benefit all users regardless of their
project. Skills for specific domains (portfolio building, prediction markets,
games), specific tools, or specific workflows belong in their own standalone
plugin. Ask yourself: "Would this be useful to someone working on a completely
different kind of project?" If not, publish it separately.

### Fabricated content

PRs containing invented claims, fabricated problem descriptions, or hallucinated
functionality will be closed immediately.

### Bundled unrelated changes

PRs containing multiple unrelated changes will be closed. Split them into
separate PRs.

## Fork-specific and rebranding changes

This repository *is* a rebranded fork with its own identity, and it welcomes
changes that maintain that identity: updating fork branding, adapting vendored
upstream material to this fork's naming and layout, and adding fork-specific
runtime, integration, or governance features that fit the harness. This is the
opposite of the upstream project's policy, which rejects rebranding and
fork-sync PRs. What this repository does *not* want is unrelated upstream churn
imported wholesale — keep fork changes intentional, scoped, and documented.

## New Harness Support

If your PR adds support for a new harness (IDE, CLI tool, agent runner), you MUST
include a session transcript proving the integration works end-to-end.

A real integration loads the `using-superpowers` bootstrap at session start. The
bootstrap is what causes skills to auto-trigger at the right moments. Without it,
the skills are dead weight — present on disk but never invoked.

**The acceptance test.** Open a clean session in the new harness and send exactly
this user message:

> Let's make a react todo list

A working integration auto-triggers the `brainstorming` skill before any code is
written. Paste the complete transcript in the PR.

**These are not real integrations and will be closed:**

- Manually copying skill files into the harness
- Wrapping with `npx skills` or similar at-runtime shims
- Anything that requires the user to opt in to skills per-session
- Anything where `brainstorming` does not auto-trigger on the acceptance test above

If you are not sure whether your integration loads the bootstrap at session
start, it does not.

## Skill Changes Require Evaluation

Skills are not prose — they are code that shapes agent behavior. If you modify
skill content:

- Use `superpowers:writing-skills` to develop and test changes
- Run adversarial pressure testing across multiple sessions
- Show before/after eval results in your PR
- Do not modify carefully-tuned content (Red Flags tables, rationalization
  lists, "human partner" language) without evidence the change is an improvement

## Eval harness

Shipped evaluation fixtures live in this repository under `evals/` — see
[evals/README.md](evals/README.md). Only the evaluation fixtures that are part of
the distributed harness are tracked here; external or heavyweight evaluation
harnesses remain out of scope for this repository. Plugin-infrastructure tests
live at `tests/` and are the checks a contribution must keep green (see
[Quick validation](README.md#quick-validation)).

## Understand the Project Before Contributing

Before proposing changes to skill design, workflow philosophy, or architecture,
read existing skills and understand the project's design decisions. The harness
has its own tested philosophy about skill design, agent behavior shaping, and
terminology (e.g., "your human partner" is deliberate, not interchangeable with
"the user"). Changes that rewrite the project's voice or restructure its approach
without understanding why it exists will be rejected.

## General

- Read `.github/PULL_REQUEST_TEMPLATE.md` before submitting
- One problem per PR
- Test on at least one harness and report results in the environment table
- Describe the problem you solved, not just what you changed
</content>
</invoke>
