# Skill Authoring Best Practices

## Core principles

- Be concise. Every sentence should justify its token cost.
- Describe when the skill should trigger, not the workflow it will follow.
- Match specificity to risk: use high-level prose when many approaches are valid, and scripts when the sequence is fragile.
- Keep references one level deep from `SKILL.md`.
- Put reusable code in scripts, not prose.
- Avoid repeating the same guidance in both the main skill and the reference.

## Writing `SKILL.md`

- Frontmatter should stay small and predictable.
- Description should be a single trigger sentence, usually starting with `Use when...`.
- Body should cover scope, core steps, and hard constraints only.
- Examples belong in references unless they are essential to the trigger.

## Good references

- Long examples, edge cases, and variant-specific setup belong in `references/`.
- If a reference grows large, add a short table of contents.
- Keep references readable in isolation.

## Common mistakes

- Describing workflow in the description.
- Duplicating the same rule in several files.
- Burying the trigger under theory.
- Adding deep reference chains.
- Keeping optional examples in the main file after they outgrow the core guidance.

## Quick checklist

- Can the trigger be understood in one sentence?
- Does the body fit comfortably in context?
- Does each reference file earn its keep?
- Is the main file smaller than the supporting material?
