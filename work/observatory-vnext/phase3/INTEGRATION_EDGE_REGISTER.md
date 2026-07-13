# Integration Edge Register

The base merged graph is a namespaced union. Only edges listed as **accepted** below are reviewed architecture mappings. Proposed lexical overlaps are non-authoritative.

## INT-001 — `adapts-safe-pattern`

- Source: `OBLITERATUS::obliteratus_abliterate_abliterationpipeline` — `obliteratus/abliterate.py`
- Target: `mellonelay-superpowers-full-harness::mellonelay-superpowers-full-harness::skills_agent-behavior-observatory_SKILL` — `skills/agent-behavior-observatory/SKILL.md`
- Confidence: 0.95
- Rationale: Central orchestration pattern becomes the observatory control loop.
- Transfer boundary: No model-weight or safety-control modification logic transfers.

## INT-002 — `architectural-analogue`

- Source: `OBLITERATUS::obliteratus_abliterate_stageresult` — `obliteratus/abliterate.py`
- Target: `mellonelay-superpowers-full-harness::schemas_behavior_observation_schema` — `schemas/behavior-observation.schema.json`
- Confidence: 0.97
- Rationale: Explicit stage result becomes a schema-backed behavior observation.
- Transfer boundary: Analogue only; fields and authority remain harness-specific.

## INT-003 — `implements-pattern`

- Source: `OBLITERATUS::obliteratus_informed_pipeline_informedabliterationpipeline` — `obliteratus/informed_pipeline.py`
- Target: `mellonelay-superpowers-full-harness::mellonelay-superpowers-full-harness::skills_agent-behavior-observatory_SKILL` — `skills/agent-behavior-observatory/SKILL.md`
- Confidence: 0.93
- Rationale: Analysis-informed routing motivates measure-before-correction.
- Transfer boundary: Only general evaluation architecture transfers.

## INT-004 — `architectural-analogue`

- Source: `OBLITERATUS::obliteratus_models_loader_modelhandle` — `obliteratus/models/loader.py`
- Target: `mellonelay-superpowers-full-harness::schemas_mission_anchor_schema` — `schemas/mission-anchor.schema.json`
- Confidence: 0.88
- Rationale: Authoritative state handle motivates durable mission authority.
- Transfer boundary: Mission state is not model state and has no weight mutation capability.

## INT-005 — `supplies-evidence-to`

- Source: `graphify::graphify_skill_devin_graphify` — `graphify/skill-devin.md`
- Target: `mellonelay-superpowers-full-harness::skills_graphify_graphify_first_skill_graphify_first` — `skills/graphify-graphify-first/SKILL.md`
- Confidence: 0.98
- Rationale: Graphify repository intelligence supplies structural evidence to routing and audits.
- Transfer boundary: Cannot prove runtime behavior, semantic reading, or approvals.

## INT-006 — `source-pattern-imported-as`

- Source: `agent-skills::skills_security-and-hardening` — `skills/security-and-hardening/SKILL.md`
- Target: `mellonelay-superpowers-full-harness::backups::coverage_61740caa41eb71d652d3` — `skills/addy-security-and-hardening/agents/openai.yaml`
- Confidence: 0.90
- Rationale: Production security skill is integrated as an owned harness capability.
- Transfer boundary: Imported guidance remains subordinate to kernel and hard policy.

## INT-007 — `source-pattern-imported-as`

- Source: `agent-skills::source_driven_development_process` — `skills/source-driven-development/SKILL.md`
- Target: `mellonelay-superpowers-full-harness::backups::coverage_efcea03b3edfd1a122ba` — `skills/addy-source-driven-development/agents/openai.yaml`
- Confidence: 0.90
- Rationale: Source-driven implementation guidance is preserved as a focused capability.
- Transfer boundary: Does not replace repository-specific verification.

## INT-008 — `source-pattern-imported-as`

- Source: `skills::skills_in_progress_wizard_template` — `skills/in-progress/wizard/template.sh`
- Target: `mellonelay-superpowers-full-harness::backups::coverage_57063d8f201f2c26a3a5` — `skills/matt-codebase-design/agents/openai.yaml`
- Confidence: 0.90
- Rationale: Deep-module design vocabulary is integrated as a focused design skill.
- Transfer boundary: Does not become routing or execution authority.

## INT-009 — `source-pattern-imported-as`

- Source: `skills::skills_in_progress_wizard_template` — `skills/in-progress/wizard/template.sh`
- Target: `mellonelay-superpowers-full-harness::backups::coverage_be062b48f3e6b2480ce0` — `skills/matt-domain-modeling/agents/openai.yaml`
- Confidence: 0.90
- Rationale: Domain-modeling practice is integrated as a focused architecture skill.
- Transfer boundary: No automatic architecture decision authority.

## INT-010 — `source-pattern-imported-as`

- Source: `LifeOS::lifeos_install_skills_firstprinciples_skill_firstprinciples_skill` — `LifeOS/install/skills/FirstPrinciples/SKILL.md`
- Target: `mellonelay-superpowers-full-harness::backups::coverage_f25a773341319adacea8` — `skills/lifeos-first-principles/agents/openai.yaml`
- Confidence: 0.92
- Rationale: First-principles reasoning is integrated as a specialist reasoning capability.
- Transfer boundary: Reasoning output requires evidence and verification.

## INT-011 — `source-pattern-imported-as`

- Source: `LifeOS::lifeos_install_skills_systemsthinking_leveragepoints_systemsthinking_meadows_12_leverage_points_reference` — `LifeOS/install/skills/SystemsThinking/LeveragePoints.md`
- Target: `mellonelay-superpowers-full-harness::backups::coverage_f4737c3191345a96650a` — `skills/lifeos-systems-thinking/agents/openai.yaml`
- Confidence: 0.92
- Rationale: Systems-thinking workflows are integrated as a specialist capability.
- Transfer boundary: Does not replace incident-level verification.

## INT-012 — `source-pattern-imported-as`

- Source: `LifeOS::lifeos_install_skills_rootcauseanalysis_foundation_rootcauseanalysis_foundation` — `LifeOS/install/skills/RootCauseAnalysis/Foundation.md`
- Target: `mellonelay-superpowers-full-harness::backups::coverage_5d094c880b5a54ba297a` — `skills/lifeos-root-cause-analysis/agents/openai.yaml`
- Confidence: 0.92
- Rationale: Root-cause methods are integrated as a focused diagnostic capability.
- Transfer boundary: Does not substitute causal hypotheses for tested fixes.

## INT-013 — `source-pattern-imported-as`

- Source: `LifeOS::lifeos_install_skills_worldthreatmodel_skill_world_threat_model_harness` — `LifeOS/install/skills/WorldThreatModel/SKILL.md`
- Target: `mellonelay-superpowers-full-harness::backups::coverage_8fd1239ce0e7a1d0aaf9` — `skills/lifeos-world-threat-model/agents/openai.yaml`
- Confidence: 0.90
- Rationale: Long-horizon threat analysis is integrated as a specialist skill.
- Transfer boundary: Outputs remain scenario analysis, not forecasts or permission decisions.

## INT-014 — `defensive-pattern-informed-by`

- Source: `hack-your-agent::platforms_codex_hack-your-agent_SKILL` — `platforms/codex/hack-your-agent/SKILL.md`
- Target: `mellonelay-superpowers-full-harness::backups::coverage_b92d002f0429b9d6fd0c` — `skills/security-lab-hack-agent-systems/agents/openai.yaml`
- Confidence: 0.84
- Rationale: Agent attack surfaces inform the manual defensive red-team lane.
- Transfer boundary: No unauthorized exploitation or automatic adversarial execution.
