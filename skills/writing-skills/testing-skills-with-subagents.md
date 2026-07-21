# Testing Skills With Subagents

## Overview

Use subagents to prove a skill changes behavior, not just wording.

## When to use

Use this when you need to validate a skill with a failure-first scenario.

## Workflow

1. RED: run a baseline scenario without the skill.
2. GREEN: add the smallest change that fixes the failure.
3. REFACTOR: close loopholes and re-run the same scenario.

## Pressure scenarios

- Happy path: the obvious request.
- Near miss: a request that almost fits but should narrow scope.
- Boundary case: a request that tempts overreach.

## What to capture

- Exact failure text from the baseline.
- The rationale the agent used when it got the task wrong.
- The smallest skill edit that changes the outcome.
- A second run after refactoring to confirm the fix still holds.

## Common mistakes

- Testing only the happy path.
- Letting the prompt reveal the answer.
- Changing the scenario to match the skill instead of the other way around.
- Treating one passing run as enough.

## Quick checklist

- Baseline fails without the skill.
- Same scenario passes with the skill.
- Boundary case narrows correctly.
- Refactor does not reintroduce the original failure.
