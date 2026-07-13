# Plugin Eval Report: mellonelay-superpowers-v0.2.0-clean

## At a Glance
- Score: 0/100
- Grade: F
- Risk: high
- Checks: 5 fail, 38 warn, 2 info
- Active budget: 83300 tokens (excessive)
- Observed usage: 5 samples

## Why It Matters
- 5 failing error checks are driving the highest-confidence problems.
- 38 warning signals still need cleanup before this feels polished.
- best-practice is the largest source of score loss at -139.5 points.
- Active budget pressure is high enough that token cost may dominate the user experience.
- Observed usage is available from 5 samples.

## Fix First
- [fail/error] hooks should use a plugin-relative path that starts with ./ Why: Manifest issues reduce trust because Codex may not discover or represent the plugin correctly. Fix: Rewrite hooks as a plugin-relative path like ./skills/.
- [fail/error] The skill contains relative links that do not resolve inside the skill directory. Why: Skill structure issues reduce trigger quality and make the skill harder to trust or maintain. Fix: Fix or remove broken links in SKILL.md.
- [fail/error] deferred_cost_tokens is excessive relative to the current Codex baseline. Why: Budget pressure matters because always-loaded or frequently-loaded text can make the workflow feel expensive fast. Fix: Reduce repeated instruction text and move detail into deferred supporting files.

## Recommended Next Step
- Fix structural issues first
- Why: Failing manifest or skill structure issues reduce trust and can invalidate later measurements.
- Chat request: "What should I fix first?"
- Local command: `plugin-eval start ~/mellonelay-ai-harness-research/baselines/mellonelay-superpowers-v0.2.0-clean --request 'What should I fix first?' --format markdown`

## Details
<details>
<summary>Watch next</summary>

- [fail/error] invoke_cost_tokens is excessive relative to the current Codex baseline. Why: Budget pressure matters because always-loaded or frequently-loaded text can make the workflow feel expensive fast. Fix: Reduce repeated instruction text and move detail into deferred supporting files.
- [fail/error] trigger_cost_tokens is excessive relative to the current Codex baseline. Why: Budget pressure matters because always-loaded or frequently-loaded text can make the workflow feel expensive fast. Fix: Reduce repeated instruction text and move detail into deferred supporting files.
- [warn/warning] The plugin manifest name does not match the plugin directory name. Why: Manifest issues reduce trust because Codex may not discover or represent the plugin correctly. Fix: Keep the plugin directory name and plugin.json name aligned.
</details>
<details>
<summary>Improvement brief</summary>

- Raise the evaluation from grade F (0/100) with a focus on the highest-signal structural and budget issues first.
- Goal: Keep the plugin directory name and plugin.json name aligned.
- Goal: Rewrite hooks as a plugin-relative path like ./skills/.
- Goal: Move deep detail or edge-case variants into references/ and link them from SKILL.md.
- Goal: Rewrite the description to include a clear 'Use when ...' trigger sentence.
- Measure: token-usage-observer
- Measure: task-outcome-scorecard
- Measure: tool-call-audit
- Measure: latency-efficiency
- Suggested prompt: Use the skill-creator guidance to improve mellonelay-superpowers-v0.2.0-clean. Keep the structure compact and move bulky details into references or scripts. Define success measures with these toolsets: token-usage-observer, task-outcome-scorecard, tool-call-audit, latency-efficiency. Address hooks-path-invalid: hooks should use a plugin-relative path that starts with ./ Address skill:matt-wayfinder:broken-relative-links: The skill contains relative links that do not resolve inside the skill directory. Address trigger_cost_tokens-budget-high: trigger_cost_tokens is excessive relative to the current Codex baseline. Address invoke_cost_tokens-budget-high: invoke_cost_tokens is excessive relative to the current Codex baseline. Address deferred_cost_tokens-budget-high: deferred_cost_tokens is excessive relative to the current Codex baseline. Address manifest-name-directory-mismatch: The plugin manifest name does not match the plugin directory name. Address skill:addy-ci-cd-and-automation:progressive-disclosure-missing: The skill is getting large without using references for progressive disclosure. Address skill:addy-security-and-hardening:progressive-disclosure-missing: The skill is getting large without using references for progressive disclosure.
</details>
<details>
<summary>Budgets and observed usage</summary>

- trigger_cost_tokens: 2612 (excessive)
- invoke_cost_tokens: 80688 (excessive)
- deferred_cost_tokens: 1126938 (excessive)
- explicit_only_invoke_cost_tokens: 0 (good, unscored)
- total_tokens: 1210238 (excessive)

- samples: 5
- observed_input_tokens_avg: 80051.4
- observed_output_tokens_avg: 1272
- observed_total_tokens_avg: 81323.4
- estimated_active_tokens: 83300
- estimate_vs_observed_input_delta: -3248.6
- estimate_vs_observed_input_ratio: 0.04 (close)
</details>
<details>
<summary>Measurement plan</summary>

Combine cost, outcome, and trust signals so you can tell whether the skill or plugin is genuinely helping instead of only looking well-structured on paper.

- Token Usage Observer [high] Measure how many tokens the skill or plugin actually burns in representative runs. Signals: observed_usage_sample_count, observed_input_tokens_avg, observed_total_tokens_avg, estimate_vs_observed_input_ratio. Evidence: Responses API usage logs, Codex-like session exports, JSONL traces captured from local benchmarking harnesses.
- Task Outcome Scorecard [high] Measure whether the skill helps users finish the intended job with fewer retries and less cleanup. Signals: task_success_rate, first_pass_success_rate, retry_rate, human_override_rate. Evidence: Task run logs, Structured user acceptance checklist, Before/after comparison runs on the same prompts.
- Tool Call Audit [high] Check whether the agent uses the right tools, arguments, and sequencing when the skill is active. Signals: tool_call_success_rate, invalid_tool_argument_rate, recoverable_tool_failure_rate. Evidence: Tool invocation traces, Recorded sessions, Golden-path scenario replays.
- Latency And Efficiency [high] Track whether the skill speeds users up enough to justify its cost. Signals: p50_time_to_first_acceptable_answer_seconds, p95_time_to_task_completion_seconds, tokens_per_successful_run. Evidence: Benchmark harness timings, Manual stopwatch runs on canonical tasks, Responses API timestamps combined with usage logs.
- Human Rubric Review [medium] Capture clarity, trust, and usefulness signals that automated checks will miss. Signals: clarity_score_avg, confidence_score_avg, follow_up_question_rate. Evidence: Reviewer scorecards, Team rubric sheets, Annotated transcripts.
- Regression Suite [medium] Protect the repository behavior that the skill is supposed to improve. Signals: test_pass_rate, lint_pass_rate, regression_escape_count. Evidence: Unit and integration test runs, Coverage deltas, Snapshot or golden-file checks.
</details>
<details>
<summary>Use From Codex Chat</summary>

Start with a natural chat request, then let plugin-eval show the exact local command sequence behind it.

Start with this chat request: "Measure the real token usage of this plugin."
Why this path: Plugin Eval recommended Measure Real Token Usage from the current local state for this plugin.
Quick local entrypoint: plugin-eval start ~/mellonelay-ai-harness-research/baselines/mellonelay-superpowers-v0.2.0-clean --request 'Measure the real token usage of this plugin.' --format markdown
Plugin Eval will run first: plugin-eval init-benchmark ~/mellonelay-ai-harness-research/baselines/mellonelay-superpowers-v0.2.0-clean

Other chat requests you can use:
- Full Plugin Analysis: say "Give me a full analysis of this plugin, including benchmark setup." -> plugin-eval analyze ~/mellonelay-ai-harness-research/baselines/mellonelay-superpowers-v0.2.0-clean --format markdown
- Evaluate Plugin: say "Evaluate this plugin." -> plugin-eval analyze ~/mellonelay-ai-harness-research/baselines/mellonelay-superpowers-v0.2.0-clean --format markdown
- Explain Token Budget: say "Explain the token budget for this plugin." -> plugin-eval explain-budget ~/mellonelay-ai-harness-research/baselines/mellonelay-superpowers-v0.2.0-clean --format markdown
- Measure Real Token Usage: say "Measure the real token usage of this plugin." -> plugin-eval init-benchmark ~/mellonelay-ai-harness-research/baselines/mellonelay-superpowers-v0.2.0-clean
- Benchmark With Starter Scenarios: say "Help me benchmark this plugin." -> plugin-eval init-benchmark ~/mellonelay-ai-harness-research/baselines/mellonelay-superpowers-v0.2.0-clean
- Start Here: say "What should I run next?" -> plugin-eval analyze ~/mellonelay-ai-harness-research/baselines/mellonelay-superpowers-v0.2.0-clean --format markdown
</details>
<details>
<summary>Checks</summary>

- [WARN] manifest-name-directory-mismatch: The plugin manifest name does not match the plugin directory name. Evidence: Directory: mellonelay-superpowers-v0.2.0-clean Manifest: mellonelay-superpowers-full-harness Remediation: Keep the plugin directory name and plugin.json name aligned.
- [FAIL] hooks-path-invalid: hooks should use a plugin-relative path that starts with ./ Evidence: Current value: [object Object] Remediation: Rewrite hooks as a plugin-relative path like ./skills/.
- [WARN] skill:addy-ci-cd-and-automation:progressive-disclosure-missing: The skill is getting large without using references for progressive disclosure. Evidence: Large skills are easier to maintain when variants live under references/. Remediation: Move deep detail or edge-case variants into references/ and link them from SKILL.md.
- [WARN] skill:addy-security-and-hardening:progressive-disclosure-missing: The skill is getting large without using references for progressive disclosure. Evidence: Large skills are easier to maintain when variants live under references/. Remediation: Move deep detail or edge-case variants into references/ and link them from SKILL.md.
- [WARN] skill:agent-behavior-observatory:description-trigger-weak: The description does not clearly advertise when the skill should trigger. Evidence: Descriptions are the primary auto-load surface in Codex. Remediation: Rewrite the description to include a clear 'Use when ...' trigger sentence.
- [WARN] skill:agnix-validate-harness:description-trigger-weak: The description does not clearly advertise when the skill should trigger. Evidence: Descriptions are the primary auto-load surface in Codex. Remediation: Rewrite the description to include a clear 'Use when ...' trigger sentence.
- [WARN] skill:brainstorming:description-trigger-weak: The description does not clearly advertise when the skill should trigger. Evidence: Descriptions are the primary auto-load surface in Codex. Remediation: Rewrite the description to include a clear 'Use when ...' trigger sentence.
- [WARN] skill:claim-verification:description-trigger-weak: The description does not clearly advertise when the skill should trigger. Evidence: Descriptions are the primary auto-load surface in Codex. Remediation: Rewrite the description to include a clear 'Use when ...' trigger sentence.
- [WARN] skill:content-mutation-approval:description-trigger-weak: The description does not clearly advertise when the skill should trigger. Evidence: Descriptions are the primary auto-load surface in Codex. Remediation: Rewrite the description to include a clear 'Use when ...' trigger sentence.
- [WARN] skill:dexi-system-design:description-trigger-weak: The description does not clearly advertise when the skill should trigger. Evidence: Descriptions are the primary auto-load surface in Codex. Remediation: Rewrite the description to include a clear 'Use when ...' trigger sentence.
- [WARN] skill:drift-detection:description-trigger-weak: The description does not clearly advertise when the skill should trigger. Evidence: Descriptions are the primary auto-load surface in Codex. Remediation: Rewrite the description to include a clear 'Use when ...' trigger sentence.
- [WARN] skill:full-read-audit:description-trigger-weak: The description does not clearly advertise when the skill should trigger. Evidence: Descriptions are the primary auto-load surface in Codex. Remediation: Rewrite the description to include a clear 'Use when ...' trigger sentence.
- [WARN] skill:graphify-graphify-first:description-trigger-weak: The description does not clearly advertise when the skill should trigger. Evidence: Descriptions are the primary auto-load surface in Codex. Remediation: Rewrite the description to include a clear 'Use when ...' trigger sentence.
- [WARN] skill:instruction-integrity:description-trigger-weak: The description does not clearly advertise when the skill should trigger. Evidence: Descriptions are the primary auto-load surface in Codex. Remediation: Rewrite the description to include a clear 'Use when ...' trigger sentence.
- [WARN] skill:kernel-capability-router:description-trigger-weak: The description does not clearly advertise when the skill should trigger. Evidence: Descriptions are the primary auto-load surface in Codex. Remediation: Rewrite the description to include a clear 'Use when ...' trigger sentence.
- [WARN] skill:kernel-evidence-memory:description-trigger-weak: The description does not clearly advertise when the skill should trigger. Evidence: Descriptions are the primary auto-load surface in Codex. Remediation: Rewrite the description to include a clear 'Use when ...' trigger sentence.
- [WARN] skill:kernel-intent-contract:description-trigger-weak: The description does not clearly advertise when the skill should trigger. Evidence: Descriptions are the primary auto-load surface in Codex. Remediation: Rewrite the description to include a clear 'Use when ...' trigger sentence.
- [WARN] skill:kernel-using-full-harness:description-trigger-weak: The description does not clearly advertise when the skill should trigger. Evidence: Descriptions are the primary auto-load surface in Codex. Remediation: Rewrite the description to include a clear 'Use when ...' trigger sentence.
- [WARN] skill:lifeos-first-principles:frontmatter-extra-keys: The skill frontmatter contains keys outside the common Codex skill conventions. Evidence: Unexpected key: version Unexpected key: effort Remediation: Remove non-standard frontmatter keys or move the metadata into references.
- [WARN] skill:lifeos-root-cause-analysis:frontmatter-extra-keys: The skill frontmatter contains keys outside the common Codex skill conventions. Evidence: Unexpected key: version Unexpected key: effort Remediation: Remove non-standard frontmatter keys or move the metadata into references.
- [WARN] skill:lifeos-systems-thinking:frontmatter-extra-keys: The skill frontmatter contains keys outside the common Codex skill conventions. Evidence: Unexpected key: version Unexpected key: effort Remediation: Remove non-standard frontmatter keys or move the metadata into references.
- [WARN] skill:lifeos-world-threat-model:frontmatter-extra-keys: The skill frontmatter contains keys outside the common Codex skill conventions. Evidence: Unexpected key: version Unexpected key: effort Remediation: Remove non-standard frontmatter keys or move the metadata into references.
- [WARN] skill:matt-handoff:frontmatter-extra-keys: The skill frontmatter contains keys outside the common Codex skill conventions. Evidence: Unexpected key: argument-hint Remediation: Remove non-standard frontmatter keys or move the metadata into references.
- [WARN] skill:matt-handoff:description-trigger-weak: The description does not clearly advertise when the skill should trigger. Evidence: Descriptions are the primary auto-load surface in Codex. Remediation: Rewrite the description to include a clear 'Use when ...' trigger sentence.
- [WARN] skill:matt-wayfinder:description-trigger-weak: The description does not clearly advertise when the skill should trigger. Evidence: Descriptions are the primary auto-load surface in Codex. Remediation: Rewrite the description to include a clear 'Use when ...' trigger sentence.
- [FAIL] skill:matt-wayfinder:broken-relative-links: The skill contains relative links that do not resolve inside the skill directory. Evidence: link Remediation: Fix or remove broken links in SKILL.md.
- [WARN] skill:quorum-quorum-review:description-trigger-weak: The description does not clearly advertise when the skill should trigger. Evidence: Descriptions are the primary auto-load surface in Codex. Remediation: Rewrite the description to include a clear 'Use when ...' trigger sentence.
- [WARN] skill:research-intent-preservation:description-trigger-weak: The description does not clearly advertise when the skill should trigger. Evidence: Descriptions are the primary auto-load surface in Codex. Remediation: Rewrite the description to include a clear 'Use when ...' trigger sentence.
- [WARN] skill:security-lab-hack-agent-systems:description-trigger-weak: The description does not clearly advertise when the skill should trigger. Evidence: Descriptions are the primary auto-load surface in Codex. Remediation: Rewrite the description to include a clear 'Use when ...' trigger sentence.
- [WARN] skill:stitch-stitch-capability-stack:description-trigger-weak: The description does not clearly advertise when the skill should trigger. Evidence: Descriptions are the primary auto-load surface in Codex. Remediation: Rewrite the description to include a clear 'Use when ...' trigger sentence.
- [WARN] skill:subagent-driven-development:progressive-disclosure-missing: The skill is getting large without using references for progressive disclosure. Evidence: Large skills are easier to maintain when variants live under references/. Remediation: Move deep detail or edge-case variants into references/ and link them from SKILL.md.
- [WARN] skill:test-driven-development:progressive-disclosure-missing: The skill is getting large without using references for progressive disclosure. Evidence: Large skills are easier to maintain when variants live under references/. Remediation: Move deep detail or edge-case variants into references/ and link them from SKILL.md.
- [WARN] skill:writing-skills:skill-large: SKILL.md exceeds the recommended compact size for progressive disclosure. Evidence: Line count: 690 Remediation: Trim repetitive detail and move long variants into references/.
- [WARN] skill:writing-skills:progressive-disclosure-missing: The skill is getting large without using references for progressive disclosure. Evidence: Large skills are easier to maintain when variants live under references/. Remediation: Move deep detail or edge-case variants into references/ and link them from SKILL.md.
- [FAIL] trigger_cost_tokens-budget-high: trigger_cost_tokens is excessive relative to the current Codex baseline. Evidence: Value: 2612 tokens Baseline samples: skills=13, plugins=176 Remediation: Reduce repeated instruction text and move detail into deferred supporting files.
- [FAIL] invoke_cost_tokens-budget-high: invoke_cost_tokens is excessive relative to the current Codex baseline. Evidence: Value: 80688 tokens Baseline samples: skills=13, plugins=176 Remediation: Reduce repeated instruction text and move detail into deferred supporting files.
- [FAIL] deferred_cost_tokens-budget-high: deferred_cost_tokens is excessive relative to the current Codex baseline. Evidence: Value: 1126938 tokens Baseline samples: skills=13, plugins=176 Remediation: Reduce repeated instruction text and move detail into deferred supporting files.
- [WARN] ts-complexity-high: At least one TypeScript function has high cyclomatic complexity. Evidence: Max complexity: 26 Remediation: Split complex functions into smaller branches with clearer responsibilities.
- [WARN] ts-long-lines: Some TypeScript lines exceed 120 characters. Evidence: Long lines: 5 Remediation: Wrap long expressions and object literals to keep scanability high.
- [WARN] ts-tests-missing: TypeScript source files were found without matching test files. Evidence: Source files: 2 Remediation: Add `.test.ts` or `.spec.ts` coverage for the main TypeScript logic.
- [WARN] py-complexity-high: At least one Python function has high cyclomatic complexity. Evidence: Max complexity: 75 Remediation: Split complex functions into smaller helpers or guard clauses.
- [WARN] py-function-length-high: At least one Python function is long enough to hurt readability. Evidence: Max function length: 83 lines Remediation: Break large functions into smaller helpers with clear names.
- [WARN] py-long-lines: Some Python lines exceed 120 characters. Evidence: Long lines: 35 Remediation: Wrap long expressions and keep docstrings or SQL fragments easier to scan.
- [INFO] coverage-artifacts-unavailable: No coverage artifacts were found for this target. Evidence: ../../../../../../../mellonelay-ai-harness-research/baselines/mellonelay-superpowers-v0.2.0-clean Remediation: Generate `lcov.info`, `coverage.xml`, or an Istanbul coverage JSON file if you want coverage scoring.
</details>
<details>
<summary>Metrics</summary>

- skill:addy-api-and-interface-design:skill_line_count: 295 lines (good)
- skill:addy-api-and-interface-design:description_length_chars: 251 chars (good)
- skill:addy-api-and-interface-design:relative_link_count: 0 links (good)
- skill:addy-api-and-interface-design:code_fence_count: 11 blocks (moderate)
- skill:addy-api-and-interface-design:support_file_count: 1 files (good)
- skill:addy-ci-cd-and-automation:skill_line_count: 391 lines (moderate)
- skill:addy-ci-cd-and-automation:description_length_chars: 207 chars (good)
- skill:addy-ci-cd-and-automation:relative_link_count: 0 links (good)
- skill:addy-ci-cd-and-automation:code_fence_count: 14 blocks (moderate)
- skill:addy-ci-cd-and-automation:support_file_count: 1 files (good)
- skill:addy-context-engineering:skill_line_count: 290 lines (good)
- skill:addy-context-engineering:description_length_chars: 198 chars (good)
- skill:addy-context-engineering:relative_link_count: 0 links (good)
- skill:addy-context-engineering:code_fence_count: 9 blocks (moderate)
- skill:addy-context-engineering:support_file_count: 1 files (good)
- skill:addy-deprecation-and-migration:skill_line_count: 248 lines (good)
- skill:addy-deprecation-and-migration:description_length_chars: 208 chars (good)
- skill:addy-deprecation-and-migration:relative_link_count: 0 links (good)
- skill:addy-deprecation-and-migration:code_fence_count: 8 blocks (good)
- skill:addy-deprecation-and-migration:support_file_count: 1 files (good)
- skill:addy-doubt-driven-development:skill_line_count: 244 lines (good)
- skill:addy-doubt-driven-development:description_length_chars: 339 chars (good)
- skill:addy-doubt-driven-development:relative_link_count: 0 links (good)
- skill:addy-doubt-driven-development:code_fence_count: 4 blocks (good)
- skill:addy-doubt-driven-development:support_file_count: 1 files (good)
- skill:addy-observability-and-instrumentation:skill_line_count: 204 lines (good)
- skill:addy-observability-and-instrumentation:description_length_chars: 307 chars (good)
- skill:addy-observability-and-instrumentation:relative_link_count: 0 links (good)
- skill:addy-observability-and-instrumentation:code_fence_count: 7 blocks (good)
- skill:addy-observability-and-instrumentation:support_file_count: 1 files (good)
- skill:addy-security-and-hardening:skill_line_count: 468 lines (moderate)
- skill:addy-security-and-hardening:description_length_chars: 245 chars (good)
- skill:addy-security-and-hardening:relative_link_count: 0 links (good)
- skill:addy-security-and-hardening:code_fence_count: 15 blocks (moderate)
- skill:addy-security-and-hardening:support_file_count: 1 files (good)
- skill:addy-shipping-and-launch:skill_line_count: 312 lines (good)
- skill:addy-shipping-and-launch:description_length_chars: 213 chars (good)
- skill:addy-shipping-and-launch:relative_link_count: 0 links (good)
- skill:addy-shipping-and-launch:code_fence_count: 7 blocks (good)
- skill:addy-shipping-and-launch:support_file_count: 1 files (good)
- skill:addy-source-driven-development:skill_line_count: 195 lines (good)
- skill:addy-source-driven-development:description_length_chars: 219 chars (good)
- skill:addy-source-driven-development:relative_link_count: 0 links (good)
- skill:addy-source-driven-development:code_fence_count: 8 blocks (good)
- skill:addy-source-driven-development:support_file_count: 1 files (good)
- skill:agent-behavior-observatory:skill_line_count: 37 lines (good)
- skill:agent-behavior-observatory:description_length_chars: 158 chars (good)
- skill:agent-behavior-observatory:relative_link_count: 0 links (good)
- skill:agent-behavior-observatory:code_fence_count: 0 blocks (good)
- skill:agent-behavior-observatory:support_file_count: 1 files (good)
- skill:agnix-validate-harness:skill_line_count: 8 lines (good)
- skill:agnix-validate-harness:description_length_chars: 108 chars (good)
- skill:agnix-validate-harness:relative_link_count: 0 links (good)
- skill:agnix-validate-harness:code_fence_count: 0 blocks (good)
- skill:agnix-validate-harness:support_file_count: 1 files (good)
- skill:brainstorming:skill_line_count: 160 lines (good)
- skill:brainstorming:description_length_chars: 198 chars (good)
- skill:brainstorming:relative_link_count: 0 links (good)
- skill:brainstorming:code_fence_count: 1 blocks (good)
- skill:brainstorming:support_file_count: 8 files (good)
- skill:claim-verification:skill_line_count: 32 lines (good)
- skill:claim-verification:description_length_chars: 133 chars (good)
- skill:claim-verification:relative_link_count: 0 links (good)
- skill:claim-verification:code_fence_count: 0 blocks (good)
- skill:claim-verification:support_file_count: 1 files (good)
- skill:content-mutation-approval:skill_line_count: 31 lines (good)
- skill:content-mutation-approval:description_length_chars: 149 chars (good)
- skill:content-mutation-approval:relative_link_count: 0 links (good)
- skill:content-mutation-approval:code_fence_count: 0 blocks (good)
- skill:content-mutation-approval:support_file_count: 1 files (good)
- skill:dexi-system-design:skill_line_count: 8 lines (good)
- skill:dexi-system-design:description_length_chars: 169 chars (good)
- skill:dexi-system-design:relative_link_count: 0 links (good)
- skill:dexi-system-design:code_fence_count: 0 blocks (good)
- skill:dexi-system-design:support_file_count: 1 files (good)
- skill:dispatching-parallel-agents:skill_line_count: 186 lines (good)
- skill:dispatching-parallel-agents:description_length_chars: 106 chars (good)
- skill:dispatching-parallel-agents:relative_link_count: 0 links (good)
- skill:dispatching-parallel-agents:code_fence_count: 4 blocks (good)
- skill:dispatching-parallel-agents:support_file_count: 1 files (good)
- skill:drift-detection:skill_line_count: 37 lines (good)
- skill:drift-detection:description_length_chars: 129 chars (good)
- skill:drift-detection:relative_link_count: 0 links (good)
- skill:drift-detection:code_fence_count: 0 blocks (good)
- skill:drift-detection:support_file_count: 1 files (good)
- skill:executing-plans:skill_line_count: 71 lines (good)
- skill:executing-plans:description_length_chars: 104 chars (good)
- skill:executing-plans:relative_link_count: 0 links (good)
- skill:executing-plans:code_fence_count: 0 blocks (good)
- skill:executing-plans:support_file_count: 1 files (good)
- skill:finishing-a-development-branch:skill_line_count: 242 lines (good)
- skill:finishing-a-development-branch:description_length_chars: 200 chars (good)
- skill:finishing-a-development-branch:relative_link_count: 0 links (good)
- skill:finishing-a-development-branch:code_fence_count: 14 blocks (moderate)
- skill:finishing-a-development-branch:support_file_count: 1 files (good)
- skill:full-read-audit:skill_line_count: 47 lines (good)
- skill:full-read-audit:description_length_chars: 104 chars (good)
- skill:full-read-audit:relative_link_count: 0 links (good)
- skill:full-read-audit:code_fence_count: 0 blocks (good)
- skill:full-read-audit:support_file_count: 1 files (good)
- skill:graphify-graphify-first:skill_line_count: 10 lines (good)
- skill:graphify-graphify-first:description_length_chars: 151 chars (good)
- skill:graphify-graphify-first:relative_link_count: 0 links (good)
- skill:graphify-graphify-first:code_fence_count: 0 blocks (good)
- skill:graphify-graphify-first:support_file_count: 1 files (good)
- skill:instruction-integrity:skill_line_count: 35 lines (good)
- skill:instruction-integrity:description_length_chars: 127 chars (good)
- skill:instruction-integrity:relative_link_count: 0 links (good)
- skill:instruction-integrity:code_fence_count: 0 blocks (good)
- skill:instruction-integrity:support_file_count: 1 files (good)
- skill:kernel-capability-router:skill_line_count: 11 lines (good)
- skill:kernel-capability-router:description_length_chars: 134 chars (good)
- skill:kernel-capability-router:relative_link_count: 0 links (good)
- skill:kernel-capability-router:code_fence_count: 0 blocks (good)
- skill:kernel-capability-router:support_file_count: 1 files (good)
- skill:kernel-evidence-memory:skill_line_count: 11 lines (good)
- skill:kernel-evidence-memory:description_length_chars: 121 chars (good)
- skill:kernel-evidence-memory:relative_link_count: 0 links (good)
- skill:kernel-evidence-memory:code_fence_count: 0 blocks (good)
- skill:kernel-evidence-memory:support_file_count: 1 files (good)
- skill:kernel-intent-contract:skill_line_count: 12 lines (good)
- skill:kernel-intent-contract:description_length_chars: 151 chars (good)
- skill:kernel-intent-contract:relative_link_count: 0 links (good)
- skill:kernel-intent-contract:code_fence_count: 0 blocks (good)
- skill:kernel-intent-contract:support_file_count: 1 files (good)
- skill:kernel-using-full-harness:skill_line_count: 18 lines (good)
- skill:kernel-using-full-harness:description_length_chars: 204 chars (good)
- skill:kernel-using-full-harness:relative_link_count: 0 links (good)
- skill:kernel-using-full-harness:code_fence_count: 0 blocks (good)
- skill:kernel-using-full-harness:support_file_count: 1 files (good)
- skill:lifeos-first-principles:skill_line_count: 137 lines (good)
- skill:lifeos-first-principles:description_length_chars: 492 chars (good)
- skill:lifeos-first-principles:relative_link_count: 0 links (good)
- skill:lifeos-first-principles:code_fence_count: 5 blocks (good)
- skill:lifeos-first-principles:support_file_count: 4 files (good)
- skill:lifeos-root-cause-analysis:skill_line_count: 142 lines (good)
- skill:lifeos-root-cause-analysis:description_length_chars: 375 chars (good)
- skill:lifeos-root-cause-analysis:relative_link_count: 0 links (good)
- skill:lifeos-root-cause-analysis:code_fence_count: 3 blocks (good)
- skill:lifeos-root-cause-analysis:support_file_count: 8 files (good)
- skill:lifeos-systems-thinking:skill_line_count: 139 lines (good)
- skill:lifeos-systems-thinking:description_length_chars: 458 chars (good)
- skill:lifeos-systems-thinking:relative_link_count: 0 links (good)
- skill:lifeos-systems-thinking:code_fence_count: 3 blocks (good)
- skill:lifeos-systems-thinking:support_file_count: 9 files (good)
- skill:lifeos-world-threat-model:skill_line_count: 114 lines (good)
- skill:lifeos-world-threat-model:description_length_chars: 410 chars (good)
- skill:lifeos-world-threat-model:relative_link_count: 0 links (good)
- skill:lifeos-world-threat-model:code_fence_count: 2 blocks (good)
- skill:lifeos-world-threat-model:support_file_count: 6 files (good)
- skill:matt-code-review:skill_line_count: 90 lines (good)
- skill:matt-code-review:description_length_chars: 417 chars (good)
- skill:matt-code-review:relative_link_count: 0 links (good)
- skill:matt-code-review:code_fence_count: 0 blocks (good)
- skill:matt-code-review:support_file_count: 1 files (good)
- skill:matt-codebase-design:skill_line_count: 115 lines (good)
- skill:matt-codebase-design:description_length_chars: 265 chars (good)
- skill:matt-codebase-design:relative_link_count: 2 links (good)
- skill:matt-codebase-design:code_fence_count: 4 blocks (good)
- skill:matt-codebase-design:support_file_count: 3 files (good)
- skill:matt-domain-modeling:skill_line_count: 75 lines (good)
- skill:matt-domain-modeling:description_length_chars: 216 chars (good)
- skill:matt-domain-modeling:relative_link_count: 2 links (good)
- skill:matt-domain-modeling:code_fence_count: 2 blocks (good)
- skill:matt-domain-modeling:support_file_count: 3 files (good)
- skill:matt-grilling:skill_line_count: 13 lines (good)
- skill:matt-grilling:description_length_chars: 151 chars (good)
- skill:matt-grilling:relative_link_count: 0 links (good)
- skill:matt-grilling:code_fence_count: 0 blocks (good)
- skill:matt-grilling:support_file_count: 1 files (good)
- skill:matt-handoff:skill_line_count: 17 lines (good)
- skill:matt-handoff:description_length_chars: 86 chars (good)
- skill:matt-handoff:relative_link_count: 0 links (good)
- skill:matt-handoff:code_fence_count: 0 blocks (good)
- skill:matt-handoff:support_file_count: 1 files (good)
- skill:matt-prototype:skill_line_count: 27 lines (good)
- skill:matt-prototype:description_length_chars: 179 chars (good)
- skill:matt-prototype:relative_link_count: 2 links (good)
- skill:matt-prototype:code_fence_count: 0 blocks (good)
- skill:matt-prototype:support_file_count: 3 files (good)
- skill:matt-wayfinder:skill_line_count: 128 lines (good)
- skill:matt-wayfinder:description_length_chars: 204 chars (good)
- skill:matt-wayfinder:relative_link_count: 1 links (good)
- skill:matt-wayfinder:code_fence_count: 2 blocks (good)
- skill:matt-wayfinder:support_file_count: 1 files (good)
- skill:quorum-quorum-review:skill_line_count: 10 lines (good)
- skill:quorum-quorum-review:description_length_chars: 129 chars (good)
- skill:quorum-quorum-review:relative_link_count: 0 links (good)
- skill:quorum-quorum-review:code_fence_count: 0 blocks (good)
- skill:quorum-quorum-review:support_file_count: 1 files (good)
- skill:receiving-code-review:skill_line_count: 214 lines (good)
- skill:receiving-code-review:description_length_chars: 234 chars (good)
- skill:receiving-code-review:relative_link_count: 0 links (good)
- skill:receiving-code-review:code_fence_count: 12 blocks (moderate)
- skill:receiving-code-review:support_file_count: 1 files (good)
- skill:requesting-code-review:skill_line_count: 104 lines (good)
- skill:requesting-code-review:description_length_chars: 107 chars (good)
- skill:requesting-code-review:relative_link_count: 2 links (good)
- skill:requesting-code-review:code_fence_count: 2 blocks (good)
- skill:requesting-code-review:support_file_count: 2 files (good)
- skill:research-intent-preservation:skill_line_count: 38 lines (good)
- skill:research-intent-preservation:description_length_chars: 138 chars (good)
- skill:research-intent-preservation:relative_link_count: 0 links (good)
- skill:research-intent-preservation:code_fence_count: 0 blocks (good)
- skill:research-intent-preservation:support_file_count: 1 files (good)
- skill:security-lab-hack-agent-systems:skill_line_count: 9 lines (good)
- skill:security-lab-hack-agent-systems:description_length_chars: 197 chars (good)
- skill:security-lab-hack-agent-systems:relative_link_count: 0 links (good)
- skill:security-lab-hack-agent-systems:code_fence_count: 0 blocks (good)
- skill:security-lab-hack-agent-systems:support_file_count: 1 files (good)
- skill:stitch-stitch-capability-stack:skill_line_count: 8 lines (good)
- skill:stitch-stitch-capability-stack:description_length_chars: 143 chars (good)
- skill:stitch-stitch-capability-stack:relative_link_count: 0 links (good)
- skill:stitch-stitch-capability-stack:code_fence_count: 0 blocks (good)
- skill:stitch-stitch-capability-stack:support_file_count: 1 files (good)
- skill:subagent-driven-development:skill_line_count: 419 lines (moderate)
- skill:subagent-driven-development:description_length_chars: 85 chars (good)
- skill:subagent-driven-development:relative_link_count: 3 links (good)
- skill:subagent-driven-development:code_fence_count: 3 blocks (good)
- skill:subagent-driven-development:support_file_count: 6 files (good)
- skill:systematic-debugging:skill_line_count: 297 lines (good)
- skill:systematic-debugging:description_length_chars: 91 chars (good)
- skill:systematic-debugging:relative_link_count: 0 links (good)
- skill:systematic-debugging:code_fence_count: 3 blocks (good)
- skill:systematic-debugging:support_file_count: 11 files (good)
- skill:test-driven-development:skill_line_count: 372 lines (moderate)
- skill:test-driven-development:description_length_chars: 79 chars (good)
- skill:test-driven-development:relative_link_count: 1 links (good)
- skill:test-driven-development:code_fence_count: 13 blocks (moderate)
- skill:test-driven-development:support_file_count: 2 files (good)
- skill:using-git-worktrees:skill_line_count: 203 lines (good)
- skill:using-git-worktrees:description_length_chars: 196 chars (good)
- skill:using-git-worktrees:relative_link_count: 0 links (good)
- skill:using-git-worktrees:code_fence_count: 8 blocks (good)
- skill:using-git-worktrees:support_file_count: 1 files (good)
- skill:using-superpowers:skill_line_count: 63 lines (good)
- skill:using-superpowers:description_length_chars: 154 chars (good)
- skill:using-superpowers:relative_link_count: 0 links (good)
- skill:using-superpowers:code_fence_count: 0 blocks (good)
- skill:using-superpowers:support_file_count: 5 files (good)
- skill:verification-before-completion:skill_line_count: 142 lines (good)
- skill:verification-before-completion:description_length_chars: 225 chars (good)
- skill:verification-before-completion:relative_link_count: 0 links (good)
- skill:verification-before-completion:code_fence_count: 7 blocks (good)
- skill:verification-before-completion:support_file_count: 1 files (good)
- skill:writing-plans:skill_line_count: 175 lines (good)
- skill:writing-plans:description_length_chars: 84 chars (good)
- skill:writing-plans:relative_link_count: 0 links (good)
- skill:writing-plans:code_fence_count: 5 blocks (good)
- skill:writing-plans:support_file_count: 2 files (good)
- skill:writing-skills:skill_line_count: 690 lines (heavy)
- skill:writing-skills:description_length_chars: 97 chars (good)
- skill:writing-skills:relative_link_count: 1 links (good)
- skill:writing-skills:code_fence_count: 21 blocks (moderate)
- skill:writing-skills:support_file_count: 7 files (good)
- plugin_skill_count: 51 skills (good)
- plugin_keyword_count: 19 keywords (good)
- plugin_default_prompt_count: 3 prompts (good)
- trigger_cost_tokens: 2612 tokens (excessive)
- invoke_cost_tokens: 80688 tokens (excessive)
- deferred_cost_tokens: 1126938 tokens (excessive)
- explicit_only_invoke_cost_tokens: 0 tokens (good)
- observed_usage_sample_count: 5 samples (good)
- observed_input_tokens_avg: 80051.4 tokens (info)
- observed_output_tokens_avg: 1272 tokens (info)
- observed_total_tokens_avg: 81323.4 tokens (info)
- estimate_vs_observed_input_delta: -3248.6 tokens (good)
- estimate_vs_observed_input_ratio: 0.04 ratio (good)
- ts_file_count: 2 files (good)
- ts_function_count: 4 functions (good)
- ts_max_cyclomatic_complexity: 26 score (heavy)
- ts_average_function_length: 20.5 lines (good)
- ts_max_nesting_depth: 5 levels (heavy)
- ts_comment_ratio: 0.293 ratio (good)
- ts_test_file_count: 0 files (moderate)
- py_file_count: 5 files (good)
- py_function_count: 13 functions (good)
- py_max_cyclomatic_complexity: 75 score (heavy)
- py_average_function_length: 18.38 lines (good)
- py_max_nesting_depth: 8 levels (heavy)
- py_comment_ratio: 0.029 ratio (moderate)
- py_test_file_count: 3 files (good)
- coverage_artifact_count: 0 files (info)
</details>
<details>
<summary>Score details</summary>

- Starting score: 100
- Total deductions: -241.25
- Final score: 0
- Risk: Contains 5 failing error checks (deferred_cost_tokens-budget-high, hooks-path-invalid, invoke_cost_tokens-budget-high).
- Risk: Overall score is below 70, which the evaluator treats as high risk.

- -14 points: deferred_cost_tokens-budget-high [fail/error] deferred_cost_tokens is excessive relative to the current Codex baseline.
- -14 points: hooks-path-invalid [fail/error] hooks should use a plugin-relative path that starts with ./
- -14 points: invoke_cost_tokens-budget-high [fail/error] invoke_cost_tokens is excessive relative to the current Codex baseline.
- -14 points: skill:matt-wayfinder:broken-relative-links [fail/error] The skill contains relative links that do not resolve inside the skill directory.
- -14 points: trigger_cost_tokens-budget-high [fail/error] trigger_cost_tokens is excessive relative to the current Codex baseline.
- -4.5 points: manifest-name-directory-mismatch [warn/warning] The plugin manifest name does not match the plugin directory name.
- -4.5 points: py-complexity-high [warn/warning] At least one Python function has high cyclomatic complexity.
- -4.5 points: py-function-length-high [warn/warning] At least one Python function is long enough to hurt readability.
- -4.5 points: py-long-lines [warn/warning] Some Python lines exceed 120 characters.
- -4.5 points: skill:addy-ci-cd-and-automation:progressive-disclosure-missing [warn/warning] The skill is getting large without using references for progressive disclosure.
- -4.5 points: skill:addy-security-and-hardening:progressive-disclosure-missing [warn/warning] The skill is getting large without using references for progressive disclosure.
- -4.5 points: skill:agent-behavior-observatory:description-trigger-weak [warn/warning] The description does not clearly advertise when the skill should trigger.
- -4.5 points: skill:agnix-validate-harness:description-trigger-weak [warn/warning] The description does not clearly advertise when the skill should trigger.
- -4.5 points: skill:brainstorming:description-trigger-weak [warn/warning] The description does not clearly advertise when the skill should trigger.
- -4.5 points: skill:claim-verification:description-trigger-weak [warn/warning] The description does not clearly advertise when the skill should trigger.
- -4.5 points: skill:content-mutation-approval:description-trigger-weak [warn/warning] The description does not clearly advertise when the skill should trigger.
- -4.5 points: skill:dexi-system-design:description-trigger-weak [warn/warning] The description does not clearly advertise when the skill should trigger.
- -4.5 points: skill:drift-detection:description-trigger-weak [warn/warning] The description does not clearly advertise when the skill should trigger.
- -4.5 points: skill:full-read-audit:description-trigger-weak [warn/warning] The description does not clearly advertise when the skill should trigger.
- -4.5 points: skill:graphify-graphify-first:description-trigger-weak [warn/warning] The description does not clearly advertise when the skill should trigger.
- -4.5 points: skill:instruction-integrity:description-trigger-weak [warn/warning] The description does not clearly advertise when the skill should trigger.
- -4.5 points: skill:kernel-capability-router:description-trigger-weak [warn/warning] The description does not clearly advertise when the skill should trigger.
- -4.5 points: skill:kernel-evidence-memory:description-trigger-weak [warn/warning] The description does not clearly advertise when the skill should trigger.
- -4.5 points: skill:kernel-intent-contract:description-trigger-weak [warn/warning] The description does not clearly advertise when the skill should trigger.
- -4.5 points: skill:kernel-using-full-harness:description-trigger-weak [warn/warning] The description does not clearly advertise when the skill should trigger.
- -4.5 points: skill:lifeos-first-principles:frontmatter-extra-keys [warn/warning] The skill frontmatter contains keys outside the common Codex skill conventions.
- -4.5 points: skill:lifeos-root-cause-analysis:frontmatter-extra-keys [warn/warning] The skill frontmatter contains keys outside the common Codex skill conventions.
- -4.5 points: skill:lifeos-systems-thinking:frontmatter-extra-keys [warn/warning] The skill frontmatter contains keys outside the common Codex skill conventions.
- -4.5 points: skill:lifeos-world-threat-model:frontmatter-extra-keys [warn/warning] The skill frontmatter contains keys outside the common Codex skill conventions.
- -4.5 points: skill:matt-handoff:description-trigger-weak [warn/warning] The description does not clearly advertise when the skill should trigger.
- -4.5 points: skill:matt-handoff:frontmatter-extra-keys [warn/warning] The skill frontmatter contains keys outside the common Codex skill conventions.
- -4.5 points: skill:matt-wayfinder:description-trigger-weak [warn/warning] The description does not clearly advertise when the skill should trigger.
- -4.5 points: skill:quorum-quorum-review:description-trigger-weak [warn/warning] The description does not clearly advertise when the skill should trigger.
- -4.5 points: skill:research-intent-preservation:description-trigger-weak [warn/warning] The description does not clearly advertise when the skill should trigger.
- -4.5 points: skill:security-lab-hack-agent-systems:description-trigger-weak [warn/warning] The description does not clearly advertise when the skill should trigger.
- -4.5 points: skill:stitch-stitch-capability-stack:description-trigger-weak [warn/warning] The description does not clearly advertise when the skill should trigger.
- -4.5 points: skill:subagent-driven-development:progressive-disclosure-missing [warn/warning] The skill is getting large without using references for progressive disclosure.
- -4.5 points: skill:test-driven-development:progressive-disclosure-missing [warn/warning] The skill is getting large without using references for progressive disclosure.
- -4.5 points: skill:writing-skills:progressive-disclosure-missing [warn/warning] The skill is getting large without using references for progressive disclosure.
- -4.5 points: skill:writing-skills:skill-large [warn/warning] SKILL.md exceeds the recommended compact size for progressive disclosure.
- -4.5 points: ts-complexity-high [warn/warning] At least one TypeScript function has high cyclomatic complexity.
- -4.5 points: ts-long-lines [warn/warning] Some TypeScript lines exceed 120 characters.
- -4.5 points: ts-tests-missing [warn/warning] TypeScript source files were found without matching test files.
- -0.25 points: coverage-artifacts-unavailable [info/info] No coverage artifacts were found for this target.

- best-practice: -139.5 points across 31 checks
- budget: -46.5 points across 4 checks
- manifest: -18.5 points across 2 checks
- skill-structure: -14 points across 1 check
- readability: -13.5 points across 3 checks
- complexity: -9 points across 2 checks
- coverage: -0.25 points across 1 check
</details>
