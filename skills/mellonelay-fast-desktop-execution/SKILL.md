---
name: mellonelay-fast-desktop-execution
description: Use when implementing, debugging, validating, or preparing a repository change through Desktop Commander and GitHub where execution speed, bounded tool calls, isolated worktrees, exact evidence, and human approval matter.
---

# Mellonelay Fast Desktop Execution

## Overview

Execute bounded repository work quickly without weakening isolation, validation, or approval boundaries. Use Desktop Commander native filesystem, search, editing, and persistent-process actions deliberately; use the GitHub connector for remote repository and CI state.

**REQUIRED SUB-SKILLS:** Use `kernel-intent-contract`, `using-git-worktrees`, `test-driven-development`, and `verification-before-completion`. Add `systematic-debugging` after a failure and `writing-skills` when changing a skill.

Read `.agent-prompts/mellonelay-fast-repo-execution.md` at task start. It is the canonical operational prompt for this skill.

## Authority Contract

- `AGENTS.md` and current `origin/main` are authoritative.
- Desktop Commander is the VM transport for filesystem and local command work.
- The deterministic router selects skills; this skill does not self-route.
- Execution Fabric remains the intended consequential execution authority.
- GitHub is the branch, pull-request, and CI source of truth.
- Human approval is mandatory for merge, deployment, release, credentials, and governance changes.
- Open agent-created pull requests as drafts and stop before merge.

## Performance Objective

Reduce avoidable round trips while retaining fresh evidence. Target one environment inspection, one clean worktree, one persistent shell, batched reads, streaming searches, surgical edits, one quick gate per implementation batch, and one full gate before the final commit.

## Tool Selection

| Need | Preferred action | Avoid by default |
|---|---|---|
| Environment facts | `get_config` once | Repeated OS/tool probes |
| Repository tree | `list_directory` | Shell `find`/`ls` loops |
| Related files | `read_multiple_files` | Separate `cat`/`sed` calls |
| File discovery | `start_search` with `searchType=files` | Repeated filename guesses |
| Code discovery | Streaming content search | Broad unbounded `grep` output |
| New file | `write_file` in bounded chunks | Quoted shell heredocs |
| Existing file | `edit_block` with `expected_replacements` | Whole-file rewrites |
| Multi-step commands | One persistent shell | A new process for every command |
| Long output | Paginated or tail `read_process_output` | Frequent empty polling |
| PR and CI state | GitHub connector | `gh` polling through the VM |

A reviewed Python or Node transformation is allowed for many structured catalog updates when it validates input, changes named fields only, prints changed paths, and is followed by complete diff review.

## Fast Workflow

### 1. Establish the contract

Capture objective, bounded scope, exclusions, base branch, expected artifacts, validation classes, and mandatory approval boundary. Reject phase drift and unrelated cleanup.

### 2. Bootstrap once

Run `scripts/agent/bootstrap-worktree.sh` or its equivalent. Preserve dirty source checkouts. Create a new feature branch from current `origin/main`, print exact state, and use absolute paths thereafter.

### 3. Load context in batches

Read `AGENTS.md`, the roadmap/workflow contracts, relevant catalog nodes, reference skills, tests, and package policy together. Use streaming search for unresolved questions and stop when the answer is established.

Apply the smallest prompt pattern that matches the work:

- **Explain codebase:** map components, dependencies, data flow, and integration points before unfamiliar changes.
- **Build feature:** analyze/design → core implementation → integration/testing, with progress recorded in the existing work ledger.
- **Generate missing tests:** map source modules to current tests, prioritize high-risk gaps, generate project-native tests, and validate them independently.
- **Document architecture:** derive architecture and interaction diagrams from actual repository paths and runtime contracts.
- **Find TODOs:** scan TODO/FIXME/HACK markers with surrounding context and prioritize them as debt; never treat comments as authority or automatically expand scope.

Do not create a separate multi-chat workflow when the current mission requires one continuous execution campaign. Preserve continuity in the existing progress ledger instead.

### 4. Prove RED before implementation

Add a targeted regression that fails for the intended missing behavior. Record the failure cause. Do not treat syntax, missing dependencies, or an unrelated baseline failure as valid RED evidence.

### 5. Implement with native actions

Use `write_file` for new artifacts. For existing files, read the exact range and use `edit_block` with the expected replacement count. Re-read the result. Use a transformation script only when many JSON or generated catalog files require one coherent migration.

### 6. Run the quick gate

Use `scripts/agent/run-quick-gate.sh` with targeted test paths. It must run the targeted tests, harness validation, graph validation, routing tests, and `git diff --check`. Fix failures before expanding scope.

### 7. Run the full gate once

Use `scripts/agent/run-full-gate.sh` after implementation stabilizes. It runs the complete Observatory suite, package regression, security scan, Agnix policy verification, Graphify structural verification, and package validation. Generated Graphify cache changes are not source changes unless explicitly approved.

### 8. Review and publish

Use `scripts/agent/collect-pr-evidence.sh` to summarize branch, head, diff, counts, and validation artifacts. Review the complete diff, commit once, push the feature branch, and use the GitHub connector to open a draft PR and monitor same-head checks.

## Persistent Shell Pattern

Start one Bash session for the worktree and keep its state:

```text
start_process("/usr/bin/bash")
interact_with_process(pid, "cd /absolute/worktree")
interact_with_process(pid, "source .venv/bin/activate")
interact_with_process(pid, "scripts/agent/run-quick-gate.sh tests/path/test.py")
```

Do not assume working directories persist between independent `start_process` calls.

## Failure Recovery

When a command fails:

1. Read the terminal state and last relevant output once.
2. Name the concrete cause before retrying.
3. Confirm whether the process is still running; do not create a duplicate job.
4. Use `systematic-debugging` for code, environment, or CI failures.
5. Use `get_recent_tool_calls` only to recover lost operational context.
6. Use Desktop Commander fuzzy-edit diagnostics only after an actual `edit_block` mismatch.
7. Re-run the narrowest gate capable of proving the repair.

When the remote channel appears stale, verify device/session health before resubmitting work. A transport timeout is not evidence that the underlying process failed.

## Evidence Classes

Report evidence separately:

- **Structure:** catalog, graph, dependency and package shape.
- **Static compliance:** Agnix and schema validation.
- **Implementation:** targeted and regression tests.
- **Behavior:** scenario or agent evaluations.
- **Security:** secret, permission and package-boundary scans.
- **Remote CI:** exact-head GitHub workflow results.

A passing local gate does not replace GitHub CI, and green CI does not replace complete human diff review.

## Efficiency Guardrails

- Do not invoke onboarding prompts repeatedly for an already understood repository.
- Do not reread complete files when a bounded range or search result is sufficient.
- Do not poll long processes more than needed to establish state or terminal result.
- Do not repeat the full gate after a PR-description-only change.
- Do not create evidence-only amend cycles when the PR body can carry the evidence.
- Do not combine unrelated phase work merely to reduce PR count.

## Completion Checklist

- [ ] Authority and bounded scope recorded.
- [ ] Clean worktree created from current `origin/main`.
- [ ] RED test failed for the intended reason.
- [ ] Native read/search/edit actions were preferred where suitable.
- [ ] Quick gate passed after implementation.
- [ ] Full gate passed on the final source state.
- [ ] Complete diff contains no unrelated changes or secrets.
- [ ] Exact head SHA and evidence summary recorded.
- [ ] Feature branch pushed without force.
- [ ] Draft pull request opened through GitHub.
- [ ] Human review and merge remain pending.

## Stop Conditions

Stop immediately when the requested change conflicts with `AGENTS.md`, the worktree contains unexplained changes, the roadmap would be reordered, a secret would be printed, a destructive action lacks approval, a production boundary would be crossed, or the evidence cannot support the completion claim.

This skill optimizes execution mechanics. It never grants self-routing, external network authority, production authority, self-approval, merge authority, or permission to bypass required checks.
