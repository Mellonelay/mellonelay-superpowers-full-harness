# Graph Evidence Class Matrix

| Evidence class | Artifacts | Proof value | Limitation |
|---|---:|---|---|
| `community_labels` | 17 | Human/model labels for clusters | Labels are navigation aids, not authority |
| `community_or_cluster_analysis` | 13 | Subsystem grouping and navigation | Community labels can be noisy |
| `corpus_inventory` | 16 | Discovery and file inventory | Does not prove files were semantically read |
| `extraction_runtime_state` | 2 | Extraction provenance and failures | Operational metadata, not architecture proof |
| `narrative_report` | 15 | Human-readable synthesis | Derived artifact; must trace to graph/source |
| `other_graphify_artifact` | 18 | Supporting evidence | Requires explicit classification |
| `semantic_extraction_cache` | 11 | Model-derived semantic candidates | May be partial, truncated or provider-dependent |
| `structural_graph` | 17 | Repository structure, source locations and graph relations | Not runtime or semantic-read proof |
