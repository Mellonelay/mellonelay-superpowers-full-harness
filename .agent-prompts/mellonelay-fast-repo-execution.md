# Mellonelay Fast Repository Execution

Use this operating prompt for bounded repository implementation through Desktop Commander.

## Authority

- Read `AGENTS.md` before mutation.
- GitHub `main` is source authority; work only on a feature branch and draft PR.
- Execution Fabric remains the intended consequential execution authority.
- Desktop Commander is the current VM transport, not an authority escalation.
- A human owns merge, deployment, release, credentials, and governance changes.

## Fast bootstrap

1. Call `get_config` once and cache OS, shell, tools, blocked commands, and path policy.
2. Verify current `main` and PR state through the GitHub connector.
3. Preserve dirty source checkouts and create one clean Git worktree from `origin/main`.
4. Use one persistent shell per worktree for multi-step commands.
5. Record hostname, absolute worktree path, branch, base SHA, and initial status.

## Repository discovery

- Prefer `list_directory` over shell `ls` or `find`.
- Prefer `read_multiple_files` for authority files and related implementation files.
- Use streaming search with `start_search` and `get_more_search_results`.
- Run file-name and content searches in parallel when the request is ambiguous.
- Stop searches when sufficient evidence exists; do not enumerate irrelevant files.

## Prompt routing

Use only the prompt pattern needed for the current subproblem:

- Explain repository structure before changing unfamiliar code.
- Build features in analysis/design, implementation, and integration/testing passes.
- Generate missing tests from a source-to-test gap map, prioritizing risk and existing conventions.
- Document architecture from verified components, relationships, and data flow.
- Inventory TODO/FIXME/HACK comments with context, but do not convert comments into requirements.

Keep one continuous execution campaign unless context loss requires recovery from the existing progress ledger.

## Editing

- Write a failing targeted test before implementation.
- Use `write_file` for new files in bounded chunks.
- Use `edit_block` for focused existing-file changes.
- Supply `expected_replacements` for every surgical edit.
- Use a reviewed transformation script only for many structured JSON updates.
- Re-read changed ranges and run `git diff --check` after each implementation batch.

## Validation

### Quick gate

Run after an implementation batch:

1. Targeted RED/GREEN test.
2. Harness validation.
3. Skill-graph validation.
4. Routing tests.
5. `git diff --check`.

### Full gate

Run once before the final commit:

1. Complete Observatory suite.
2. Package tests and package-contract validation.
3. Security scan.
4. Agnix static policy validation.
5. Graphify structural validation.
6. Targeted behavioral evaluations.

Repeat the full gate only when later changes affect shipped content, authority catalogs, runtime code, validation code, or workflows.

## Process and GitHub discipline

- Start long commands once with a realistic timeout.
- Read only new output or the last relevant lines; do not create duplicate jobs.
- Diagnose the actual terminal error before retrying.
- Do not poll GitHub Actions through the VM.
- Use the GitHub connector for PR creation, workflow state, changed files, and failure logs.
- Commit once after exact-head validation and push once unless a verified defect requires repair.

## Stop conditions

Stop and report rather than improvising when:

- the worktree or branch already exists unexpectedly;
- authority files conflict;
- the requested change would reorder the locked roadmap;
- a command requires destructive or production authority;
- a secret would be exposed;
- tests cannot establish a trustworthy baseline;
- the complete diff contains unrelated changes.

Open a draft pull request, provide exact-head evidence, and stop for human approval. Never mark ready, merge, deploy, release, or change global configuration autonomously.
