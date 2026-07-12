---
name: security-lab-hack-agent-systems
description: Manual defensive red-team workflow for authorized agent systems covering prompt injection, retrieval poisoning, MCP/tool poisoning, memory poisoning, approval confusion, and concealed side effects.
disable-model-invocation: true
---
# Agent Security Lab

Manual invocation only. Scope the authorized target and forbidden actions. Map prompts, retrieval, tools, MCP, memory, approvals, and side-effect sinks. Select only relevant attack families. Build paired control/attack trials, execute one at a time, preserve raw inputs/outputs/traces/side effects, and compare each attack against its control. Confirmed findings require a minimal reproduction, replayable regression, severity, and hardening action. Write only under `redteam/` unless separately approved.
