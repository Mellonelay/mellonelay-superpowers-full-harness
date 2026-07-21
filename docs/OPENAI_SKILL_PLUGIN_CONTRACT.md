# OpenAI Skill and Plugin Authoring Contract

This repository follows the current OpenAI skill and plugin authoring model.

## Skill contract

- Each reusable workflow is one focused directory under `skills/<name>/`.
- Repository-native Codex operating skills live under `.agents/skills/`; installable plugin-bundled skills live under the manifest-declared root `skills/` directory. These scopes are complementary and are not merged.
- `SKILL.md` is required and begins with YAML frontmatter containing `name` and `description`.
- The `name` matches the directory name and is unique.
- Descriptions front-load the trigger and scope because Codex initially sees only the name, description, and path.
- Instructions use imperative steps with explicit inputs, outputs, stop conditions, and authority boundaries.
- `agents/openai.yaml` is present for every packaged skill. It contains `interface.display_name` and a concise `interface.short_description`; optional invocation policy and tool dependencies may be added only when needed.
- Scripts are used only where deterministic behavior or external tooling is required.

## Plugin contract

- `.codex-plugin/plugin.json` is the required entry point and the only file inside `.codex-plugin/`.
- The stable plugin identifier is kebab-case.
- Bundled skills live at the plugin root in `skills/` and the manifest points to `./skills/`.
- Component and visual-asset paths are plugin-root-relative and begin with `./`.
- Hooks, MCP configuration, apps/connectors, and assets remain at the plugin root rather than inside `.codex-plugin/`.
- This is a skills-only candidate: it does not declare an app, MCP server, or lifecycle hooks.

## Enforcement

Run:

```bash
python3 scripts/sync_openai_skill_metadata.py --check
python3 scripts/validate_openai_plugin_contract.py
python3 tests/observatory/test_openai_plugin_contract.py
```

The deterministic metadata generator truncates only at word boundaries. The validator fails closed on manifest layout drift, unsafe paths, missing skill metadata, duplicate names, or hard-truncated UI descriptions.

<!-- MELLONELAY-CURRENT-STATE -->

## Canonical current state

- Core runtime skills: **62** from `catalog/skills.json` and `skills/`.
- Governed external Vibe records: **257** records; these are provenance/governance records, not installed runtime skill bodies.
- Graphify role: advisory repository intelligence only; it is not routing, execution, approval, or completion authority.
- Second Brain MCP role: memory/context/provenance only; it has no shell, deploy, routing, self-approval, or completion authority.
- Execution Fabric remains the sole consequential execution authority.
- Human/quorum gates remain mandatory for merge, release, deployment, destructive operations, credential use, and governance changes.

