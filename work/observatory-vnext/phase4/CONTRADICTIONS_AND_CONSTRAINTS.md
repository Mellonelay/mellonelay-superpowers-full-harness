# Contradictions and Resolved Constraints

- **Session storage can be the sole state authority.** Rejected: SessionABC stores conversation items; durable mission/workflow/approval/evidence state must be separate.
- **Handoffs are the natural default for specialists.** Rejected for this architecture: they transfer conversational control; Agent.as_tool() better preserves manager authority.
- **Tracing provides enforcement.** Rejected: traces and spans are observational unless consumed by deterministic policy and state-transition code.
- **A schema-valid or structured output is verified.** Rejected: syntax and shape do not establish factual or behavioral correctness.
- **The merged Graphify union proves cross-repository paths.** Rejected: Phase 1 measured zero literal cross-repository edges; explicit reviewed integration edges are required.
