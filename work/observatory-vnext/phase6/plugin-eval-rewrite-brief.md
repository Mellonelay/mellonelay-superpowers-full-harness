{
  "title": "Improve mellonelay-superpowers-full-harness",
  "target": {
    "kind": "plugin",
    "path": "/root/mellonelay-ai-harness-research/repos/mellonelay-superpowers-full-harness",
    "entryPath": "/root/mellonelay-ai-harness-research/repos/mellonelay-superpowers-full-harness/.codex-plugin/plugin.json",
    "name": "mellonelay-superpowers-full-harness",
    "relativePath": "../../../../../../../mellonelay-ai-harness-research/repos/mellonelay-superpowers-full-harness"
  },
  "summary": "Raise the evaluation from grade F (0/100) with a focus on the highest-signal structural and budget issues first.",
  "goals": [
    "Rewrite hooks as a plugin-relative path like ./skills/.",
    "Move deep detail or edge-case variants into references/ and link them from SKILL.md.",
    "Rewrite the description to include a clear 'Use when ...' trigger sentence."
  ],
  "measurementGoals": [
    "token-usage-observer",
    "task-outcome-scorecard",
    "tool-call-audit",
    "latency-efficiency"
  ],
  "requiredFixes": [
    {
      "id": "hooks-path-invalid",
      "message": "hooks should use a plugin-relative path that starts with ./",
      "remediation": [
        "Rewrite hooks as a plugin-relative path like ./skills/."
      ]
    },
    {
      "id": "skill:matt-wayfinder:broken-relative-links",
      "message": "The skill contains relative links that do not resolve inside the skill directory.",
      "remediation": [
        "Fix or remove broken links in SKILL.md."
      ]
    },
    {
      "id": "trigger_cost_tokens-budget-high",
      "message": "trigger_cost_tokens is excessive relative to the current Codex baseline.",
      "remediation": [
        "Reduce repeated instruction text and move detail into deferred supporting files."
      ]
    },
    {
      "id": "invoke_cost_tokens-budget-high",
      "message": "invoke_cost_tokens is excessive relative to the current Codex baseline.",
      "remediation": [
        "Reduce repeated instruction text and move detail into deferred supporting files."
      ]
    },
    {
      "id": "deferred_cost_tokens-budget-high",
      "message": "deferred_cost_tokens is excessive relative to the current Codex baseline.",
      "remediation": [
        "Reduce repeated instruction text and move detail into deferred supporting files."
      ]
    }
  ],
  "recommendedFixes": [
    {
      "id": "skill:addy-ci-cd-and-automation:progressive-disclosure-missing",
      "message": "The skill is getting large without using references for progressive disclosure.",
      "remediation": [
        "Move deep detail or edge-case variants into references/ and link them from SKILL.md."
      ]
    },
    {
      "id": "skill:addy-security-and-hardening:progressive-disclosure-missing",
      "message": "The skill is getting large without using references for progressive disclosure.",
      "remediation": [
        "Move deep detail or edge-case variants into references/ and link them from SKILL.md."
      ]
    },
    {
      "id": "skill:agent-behavior-observatory:description-trigger-weak",
      "message": "The description does not clearly advertise when the skill should trigger.",
      "remediation": [
        "Rewrite the description to include a clear 'Use when ...' trigger sentence."
      ]
    },
    {
      "id": "skill:agnix-validate-harness:description-trigger-weak",
      "message": "The description does not clearly advertise when the skill should trigger.",
      "remediation": [
        "Rewrite the description to include a clear 'Use when ...' trigger sentence."
      ]
    },
    {
      "id": "skill:brainstorming:description-trigger-weak",
      "message": "The description does not clearly advertise when the skill should trigger.",
      "remediation": [
        "Rewrite the description to include a clear 'Use when ...' trigger sentence."
      ]
    }
  ],
  "suggestedPrompt": "Use the skill-creator guidance to improve mellonelay-superpowers-full-harness. Keep the structure compact and move bulky details into references or scripts. Define success measures with these toolsets: token-usage-observer, task-outcome-scorecard, tool-call-audit, latency-efficiency. Address hooks-path-invalid: hooks should use a plugin-relative path that starts with ./ Address skill:matt-wayfinder:broken-relative-links: The skill contains relative links that do not resolve inside the skill directory. Address trigger_cost_tokens-budget-high: trigger_cost_tokens is excessive relative to the current Codex baseline. Address invoke_cost_tokens-budget-high: invoke_cost_tokens is excessive relative to the current Codex baseline. Address deferred_cost_tokens-budget-high: deferred_cost_tokens is excessive relative to the current Codex baseline. Address skill:addy-ci-cd-and-automation:progressive-disclosure-missing: The skill is getting large without using references for progressive disclosure. Address skill:addy-security-and-hardening:progressive-disclosure-missing: The skill is getting large without using references for progressive disclosure. Address skill:agent-behavior-observatory:description-trigger-weak: The description does not clearly advertise when the skill should trigger."
}
