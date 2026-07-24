# Mellonelay Fast Repository Execution

Use this operating prompt for bounded repository implementation through Desktop Commander.

## Authority

- Read `AGENTS.md` before mutation.
- In Git mode, GitHub `main` is source authority; work only on a feature branch and draft PR.
- In intentional non-Git mode, the approved absolute root and source manifest/digest define source identity; never initialize or repair Git implicitly.
- Execution Fabric remains the intended consequential execution authority.
- Desktop Commander is the current VM transport, not an authority escalation.
- A human owns merge, deployment, release, credentials, and governance changes.

## Fast bootstrap

1. Call `get_config` once and cache OS, shell, tools, blocked commands, and path policy.
2. Verify current `main` and PR state through the GitHub connector.
3. Select one workspace mode: Git or intentional non-Git.
4. In Git mode, preserve dirty source checkouts and create one clean worktree from `origin/main`. In non-Git mode, record the approved absolute root, source manifest/digest, allowed paths, and output paths.
5. Use one persistent shell per workspace for multi-step commands.
6. Record hostname, workspace mode, absolute workspace path, initial status, and either branch/base SHA or the non-Git source identity.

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
- In Git mode, use the GitHub connector for PR creation, workflow state, changed files, and failure logs.
- In Git mode, commit once after exact-head validation and push once unless a verified defect requires repair.
- In non-Git mode, do not create Git state; preserve a bounded change/evidence ledger instead.

## Stop conditions

Stop and report rather than improvising when:

- the selected workspace, worktree, or branch conflicts with recorded source identity;
- authority files conflict;
- the requested change would reorder the locked roadmap;
- a command requires destructive or production authority;
- a secret would be exposed;
- tests cannot establish a trustworthy baseline;
- the complete diff contains unrelated changes.

In Git mode, open a draft pull request and provide exact-head evidence. In non-Git mode, provide the bounded change/evidence ledger. Stop for human approval. Never mark ready, merge, deploy, release, initialize Git, or change global configuration autonomously.
