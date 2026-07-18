# crawl4ai-rag pinned source reference

Pinned upstream: `coleam00/mcp-crawl4ai-rag` @ `a1c16f675fe0ab1b0026f4ea1103cb205080792e`.

This directory is a non-shipped, non-runtime reference for Phase 3 registry admission. It is intentionally kept under `vendor/` so `scripts/package-codex-plugin.sh` rejects it from the Codex archive.

## Upstream tool surface captured for policy

Allowed through the harness adapter as distinct evidence capability IDs only:

- `web-rag-query` maps to upstream `perform_rag_query`
- `web-source-listing` maps to upstream `get_available_sources`
- `web-code-example-search` maps to upstream `search_code_examples`

Denied upstream tools:

- `crawl_single_page`
- `smart_crawl_url`
- `parse_github_repository`
- `check_ai_script_hallucinations`
- `query_knowledge_graph`
- any index/write/crawl/mutate tool

## Authority boundary

The upstream server is not imported, built, run, connected, or packaged by this harness. The governed adapter normalizes already-fetched read results only, tags them as untrusted external data, and has no execution, completion, network, self-routing, or self-approval authority.
