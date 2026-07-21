# CLAUDE.md Skill Testing Example

## Goal

Validate that a documentation skill changes agent behavior.

## Baseline

Prompt: `Write a CLAUDE.md for this repo.`
Observed failure: the agent writes a generic README-style file.

## Skill change

Add a compact skill that says when to use it, what belongs in the file, and how to validate the result.

## Green run

Prompt again.
Expected: the agent writes a focused `CLAUDE.md`, keeps the main file compact, and links details to references.

## Lesson

A pressure scenario should show the failure before the skill exists, then the improvement after the skill is added.
