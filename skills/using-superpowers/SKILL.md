---
name: using-superpowers
description: Use when starting any conversation - establishes how to find and use skills, requiring skill invocation before ANY response including clarifying questions
---

<SUBAGENT-STOP>
If you were dispatched as a subagent to execute a specific task, ignore this skill.
</SUBAGENT-STOP>

<EXTREMELY-IMPORTANT>
If you think there is even a 1% chance a skill might apply to what you are doing, you ABSOLUTELY MUST invoke the skill.

IF A SKILL APPLIES TO YOUR TASK, YOU DO NOT HAVE A CHOICE. YOU MUST USE IT.

This is not negotiable. You cannot rationalize your way out of this.
</EXTREMELY-IMPORTANT>

## Mandatory Harness Routing

For every request that is not a bounded subagent task:

1. Invoke `kernel-using-full-harness` as the mandatory entry router.
2. Classify the request as `minimal`, `iteration`, or `full`.
3. For `iteration` or `full`, invoke `kernel-intent-contract` before capability selection.
4. Invoke `kernel-capability-router`.
5. Evaluate candidates against every installed entry in `catalog/skills.json`.
6. Expand prerequisites, completion gates, profile constraints, manual-only controls, and ordering from `catalog/skill-graph.json`.
7. Execute only the resulting minimum-sufficient route. Evaluating all skill metadata never means loading all skill bodies.
8. In `full` mode, persist `work/<id>/SKILL_ROUTE.json` and validate it with `scripts/skill_router.py validate-route` before the first consequential action.
9. Recompile the route when the objective, phase, profile, available tools, or risk changes.

### Exact router CLI contract

Use a real subcommand before the request text:

```bash
python3 scripts/skill_router.py suggest --request "$REQUEST" --profile engineering
python3 scripts/skill_router.py compile --request "$REQUEST" --use-suggestions --mode iteration --profile engineering --stage discovery
```

Do not use the request as the command name. A single quoted free-form request is accepted only as a suggestion-only compatibility path; it never substitutes for `compile`. `suggest` discovers candidates, while `compile` performs the required dependency closure and ordering.

Do not route from memory when the catalog and graph are available. A selected manual-only skill requires explicit user approval. A missing, stale, cyclic, profile-invalid, or otherwise unverifiable graph blocks full-mode execution.

## The Rule

**Invoke relevant or requested skills BEFORE any response or action** — including clarifying questions, exploring the codebase, or checking files. If it turns out wrong for the situation, you don't have to use it.

**Before entering plan mode:** if you haven't already brainstormed, invoke the brainstorming skill first.

Then announce "Using [skill] to [purpose]" and follow the skill exactly. If it has a checklist, create a todo per item.

## Skill Priority

When multiple skills apply, process skills come first — they set the approach, then implementation skills (frontend-design, etc.) carry it out. Brainstorming and systematic-debugging are Superpowers' most common process skills, but the rule holds for any of them.

- "Let's build X" → superpowers:brainstorming first, then implementation skills.
- "Fix this bug" → superpowers:systematic-debugging first, then domain skills.

The validated route order is authoritative when it is more specific than these examples.

## Red Flags

These thoughts mean STOP—you're rationalizing:

| Thought | Reality |
|---------|---------|
| "This is just a simple question" | Questions are tasks. Check for skills. |
| "I need more context first" | Skill check comes BEFORE clarifying questions. |
| "Let me explore the codebase first" | Skills tell you HOW to explore. Check first. |
| "I can check git/files quickly" | Files lack conversation context. Check for skills. |
| "Let me gather information first" | Skills tell you HOW to gather information. |
| "This doesn't need a formal skill" | If a skill exists, use it. |
| "I remember this skill" | Skills evolve. Read current version. |
| "This doesn't count as a task" | Action = task. Check for skills. |
| "The skill is overkill" | Simple things become complex. Use it. |
| "I'll just do this one thing first" | Check BEFORE doing anything. |
| "This feels productive" | Undisciplined action wastes time. Skills prevent this. |
| "I know what that means" | Knowing the concept ≠ using the skill. Invoke it. |
| "The router probably knows the dependency" | Validate the current graph; do not rely on memory. |
| "Full mode can proceed without a route artifact" | Full mode fails closed until the route validates. |

## Platform Adaptation

If your harness appears here, read its reference file for special instructions:

- Codex: `references/codex-tools.md`
- Pi: `references/pi-tools.md`
- Antigravity: `references/antigravity-tools.md`

## User Instructions

User instructions (CLAUDE.md, AGENTS.md, GEMINI.md, etc, direct requests) take precedence over skills, which in turn override default behavior. Only skip skill workflows or instructions when your human partner has explicitly told you to.
