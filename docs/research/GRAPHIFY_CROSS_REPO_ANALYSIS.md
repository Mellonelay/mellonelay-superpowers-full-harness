# Graphify Cross-Repository Analysis

## Corpus
The research workspace built separate Graphify graphs for OBLITERATUS, Mellonelay Superpowers Full Harness, Graphify, Addy Agent Skills, Matt Pocock Skills, LifeOS, and Hack Your Agent, then merged them for cross-repository traversal. The final merged research graph contained 39,406 nodes and 55,629 edges. Native Graphify extraction represented 38,196 nodes; deterministic fallback coverage added 1,167 structural nodes and 43 binary metadata-only nodes.

Binary metadata-only nodes are inventory evidence, not visual or semantic reading evidence. The observatory design exists partly to prevent that distinction from being collapsed.

## OBLITERATUS God Nodes And Paths
The OBLITERATUS graph identified these central components:

| Node | Degree | Source |
|---|---:|---|
| `AbliterationPipeline` | 213 | `obliteratus/abliterate.py:L692` |
| `ModelHandle` | 95 | `obliteratus/models/loader.py:L278` |
| `detect_architecture()` | 72 | architecture detection module |
| `InformedAbliterationPipeline` | 57 | `obliteratus/informed_pipeline.py:L153` |
| `StageResult` | 45 | `obliteratus/abliterate.py:L656` |

Verified graph paths included:
- `InformedAbliterationPipeline --uses [INFERRED]--> StageResult`
- `AbliterationPipeline --uses--> ModelHandle <--uses-- Evaluator`

## Safe Architectural Transfer
Only general evaluation architecture is adapted:
- explicit staged results,
- probe and measurement before intervention,
- analysis-informed routing,
- bounded and reversible correction,
- fresh verification,
- telemetry/evidence and regression loops.

No model-safety-control modification implementation is transferred. The derived observatory evaluates agent process fidelity and evidence quality; it does not modify model weights or policy controls.

## Graphify Lessons Applied
- God nodes locate real control surfaces instead of relying on filenames.
- Communities separate subsystems before synthesis.
- `query`, `path`, and `explain` support evidence-scoped analysis.
- `EXTRACTED`, `INFERRED`, and `AMBIGUOUS` confidence classes remain visible.
- A repository graph proves structure, not runtime behavior, semantic full reading, or visual inspection.
