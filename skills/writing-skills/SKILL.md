---
name: writing-skills
description: Use when creating or editing Codex skills, or checking a skill before deployment.
---

# Writing Skills

Use this skill to author small, durable skill docs.

## Core rule

Keep the main skill body short. Put broad guidance, examples, and edge cases in references or scripts.

## Authoring workflow

1. Define the trigger: what user phrases, symptoms, or tasks should load the skill.
2. Decide the scope: what the skill does and what it should not do.
3. Write the smallest possible `SKILL.md`.
4. Put long examples, rationale, and variant-specific detail in reference files.
5. Validate the skill against a failure-first scenario, then re-run after edits.
6. Refactor until the trigger stays obvious and the file stays easy to scan.

## What belongs where

- `SKILL.md`: trigger, scope, core steps, and hard constraints.
- `anthropic-best-practices.md`: compact authoring rules and SDO reminders.
- `testing-skills-with-subagents.md`: baseline / green / refactor loop.
- `persuasion-principles.md`: only when the skill depends on adoption or compliance.
- `examples/CLAUDE_MD_TESTING.md`: one worked example.
- `render-graphs.js`: render diagrams when a visual check helps.

## Rules that matter most

- Descriptions should say when to use the skill, not what it does internally.
- Start descriptions with `Use when...`.
- Keep references one level deep from `SKILL.md`.
- Avoid repeating the same guidance in multiple files.
- Split the skill before it becomes hard to scan or hard to load.
- Prefer deterministic scripts when a repeated task is brittle.

## Testing loop

- RED: run a baseline scenario without the skill and record the failure.
- GREEN: add the smallest change that fixes that failure.
- REFACTOR: close loopholes, narrow overbroad wording, and re-run the same scenario.
- If the skill is large or fragile, validate the highest-risk path first.

## Common mistakes

- Workflow text in the description.
- Long examples in `SKILL.md`.
- Multiple nested reference hops.
- Project-specific conventions mixed into a reusable skill.
- Leaving optional theory in the main file when a reference is enough.

## Read when needed

- `anthropic-best-practices.md` for the compact rules.
- `testing-skills-with-subagents.md` for pressure testing.
- `persuasion-principles.md` for compliance framing.
- `examples/CLAUDE_MD_TESTING.md` for a worked example.
- `graphviz-conventions.dot` for diagram style rules.
