# Source reconciliation — Codex package readiness

Date: 2026-07-17
Route addition: `addy-source-driven-development`

## Sources read

1. OpenAI Codex manual, “Build plugins” and “Build skills” (fresh manual fetched 2026-07-17): https://learn.chatgpt.com/docs/build-plugins and https://learn.chatgpt.com/docs/build-skills
2. Attached complete “Build plugins” page: 728 lines, read end to end.
3. Notion “Agent Behavior Observatory vNext — Evidence Architecture Program” (page fetch as of 2026-07-13T15:40:10.324Z): https://app.notion.com/p/39ce187bccd78161bd75e99de8ea909b
4. Notion “plugins” (complete parent/index page fetch as of 2026-07-17T03:23:02.574Z): https://app.notion.com/p/c95e187bccd78267978181039cdaf9a8
5. Notion “07 — Codex Plugin Marketplace Map” (page fetch as of 2026-07-17T03:22:51.896Z): https://app.notion.com/p/618e187bccd782bf9a9881ca0f441b10

The “plugins” page contains an index plus a marketplace inventory update. Child plugin bodies were not represented as body content of the requested parent page and were not treated as if individually audited.

## Accepted requirements and repository effects

- Only `.codex-plugin/plugin.json` belongs in `.codex-plugin/`: removed the empty `.codex-plugin/hooks.json`.
- Hooks are optional and this package ships none: removed the manifest `hooks` field and asserted absence in package tests.
- Repo marketplace filesystem sources use `{"source":"local","path":"./"}`: replaced the invalid URL/path hybrid.
- Every marketplace entry retains installation policy, authentication policy, and category.
- Manual-only Codex skill behavior belongs in `agents/openai.yaml` as `policy.allow_implicit_invocation: false`: migrated four skills from unsupported `SKILL.md` frontmatter without changing their invocation intent.
- Plugin install, workspace sharing, public submission, activation, merge, tag, release, and deployment are distinct actions. Qualification authorizes none of them.
- Observatory proof classes remain separate: official documentation proves the product contract; repository tests prove local implementation; runtime/behavioral evidence proves execution; structural graphs do not substitute for behavior.
- External specialists remain catalogued, selectively approved, version-bound, and subordinate to core routing and completion authority.

## Rejected or bounded inputs

- The Notion marketplace map is a discovery snapshot, not a runtime authority or automatic install list.
- Root `agents/` and `commands/` seen in older marketplace samples are not added because the current official plugin structure does not document them as package components.
- Marketplace install counts are not quality evidence.
- The marketplace Superpowers v5.1.3 snapshot must not overwrite the authoritative local v6.0.3 process source.
- No plugin, skill collection, connector, deployment capability, or marketplace was installed or activated from the inventory.

## Verification consequences

- Recompiled and independently validated the full route with `addy-source-driven-development`.
- Fixed cross-process route nondeterminism caused by set iteration and added a multi-`PYTHONHASHSEED` regression test.
- Official plugin-creator validation is required after the frontmatter migration.
- Agnix `CC-SK-006` still demands the unsupported `disable-model-invocation` field. The release gate records that diagnostic as a compatibility exception only when the affected skill has the official `agents/openai.yaml` policy set to `allow_implicit_invocation: false`; every other Agnix error remains blocking.
- Package validation must prove hook omission, local marketplace resolution, explicit-invocation policy preservation, deterministic archives, and disposable extraction behavior.
