# GitHub Repository Safety Baseline

This document records the intended GitHub-side controls for the private Mellonelay Full Harness repository. Repository UI/API settings are not stored in Git, so this file is the reviewable authority for their expected values.

## Repository merge settings

- Default branch: `main`
- Merge commits: enabled
- Squash merging: disabled
- Rebase merging: disabled
- Auto-merge: disabled
- Delete merged branches: enabled
- Suggest/update pull-request branches: enabled

## GitHub Actions settings

- Actions: enabled
- Allowed actions: GitHub-owned and verified Marketplace actions only
- Default `GITHUB_TOKEN`: read-only
- Workflows may approve pull requests: disabled
- Fork pull-request workflows: disabled
- Write tokens to fork workflows: disabled
- Secrets and variables to fork workflows: disabled
- Actions/workflows shared with other repositories: disabled

Workflow files must request the smallest explicit permission required by each job. Write permission is limited to narrowly scoped automation such as the `catalog-sync/**` synchronization job.

## Pull-request policy

- All work uses a feature branch and a pull request targeting `main`.
- Automated or agent-generated pull requests are drafts.
- The agent does not mark its own PR ready, approve it, or merge it.
- A human reviews the complete diff and same-head evidence before merging.
- Consequential actions remain outside ordinary CI and require explicit human approval.

## Code ownership

`.github/CODEOWNERS` assigns repository ownership to `@Mellonelay`, including ownership of governance, workflows, policy, catalogs, runtime integrations, packaging, and behavior-shaping skills.

## Plan limitation

The repository is private under a GitHub Free personal account. Active repository rulesets and equivalent protected-branch enforcement are not available for this configuration. The repository therefore relies on:

- draft-first agent behavior;
- human-only merge decisions;
- CODEOWNERS review requests;
- read-only default workflow tokens;
- same-head CI evidence;
- no workflow self-approval;
- no fork secrets or write tokens;
- explicit authority and release checks.

When the repository moves to a plan that supports private-repository rulesets, activate a `main` ruleset requiring pull requests, one human approval, stale-approval dismissal, conversation resolution, current-branch status, required same-head checks, and blocked force pushes.

## Audit procedure

Periodically compare the live repository settings with this file using the GitHub REST API. Any deviation that widens write, secret, approval, fork, merge, or external-workflow access requires explicit human approval and a recorded rationale.
