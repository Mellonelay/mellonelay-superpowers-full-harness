---
name: mellonelay-external-skill-audit
description: Governed review of the external Vibe registry of specialist skills for the Mellonelay harness. Use when evaluating, selecting, or approving an external (non-core) specialist skill before it may be discovered, loaded, or executed.
triggers: ["user"]
---
# Mellonelay External Skill Audit

The 51 core skills are authoritative. External specialists come from the governed Vibe registry and are subject to a fail-closed selection policy — discovery is not approval.

## Sources of truth
- `catalog/external-skills.json` — the imported external records (registry pinned by `source_repository` + `source_commit`).
- `catalog/external-skill-policy.json` — the governance policy: per-status capabilities (`eligible`, `manual_review`, `quarantined`) and whether selection / body-loading / execution is allowed.
- `scripts/select_external_specialist.py`, `scripts/validate_external_registry.py`, `scripts/validate_external_registry_schemas.py`, `scripts/verify_external_registry_graph.py` — selection and validation entrypoints (see `tests/routing/test_external_router.py`).

## Procedure
1. **Validate the registry** against its schemas before trusting any record: run the `validate_external_registry*` scripts and the graph verifier.
2. **Check status.** Only `eligible` records are selectable; `manual_review` and `quarantined` are discoverable but must not be selected/loaded/executed.
3. **Require version-bound approval.** Selection needs an explicit, version-bound approval contract; stale bindings and revoked/tampered contracts must fail closed (the external router enforces this — do not bypass it).
4. **Load body only after selection; execute only after approval.** Never load an external skill body or run it ahead of the policy gates.
5. Report findings with proof class = static compliance / permission enforcement, citing the exact `source_commit` reviewed.

## Rules
Do not promote an external specialist into core. Do not modify the pinned commit or policy statuses to make a skill selectable — escalate instead.
