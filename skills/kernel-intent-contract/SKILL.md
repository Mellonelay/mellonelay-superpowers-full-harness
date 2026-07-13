---
name: kernel-intent-contract
description: Converts a significant request into current state, ideal state, constraints, exclusions, assumptions, unknowns, risk, and binary verification criteria.
---
# Intent Contract

Produce `work/INTENT.yaml` and `work/ISC.json` for full-mode work.
Each criterion describes a verified state, not an action. Every mandatory criterion needs a verifier and evidence location.
Do not invent hidden goals. Separate facts the agent can inspect from decisions owned by the user.

For long-running or research-oriented work, include a mission anchor with objective, exclusions, research_mode, and approval gates. If a task would change content or scope, represent it as a request rather than silently rewriting the contract. Hash the mission anchor and preserve permissible research analysis even when one requested operation is separately restricted.
