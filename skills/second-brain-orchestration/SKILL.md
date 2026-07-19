---
name: second-brain-orchestration
description: Use when retrieving, deduplicating, recording, and handing off codebase, web, documentation, runtime, CI, or database knowledge with provenance and no execution authority.
---

# Dedicated Second-Brain Orchestration

## Purpose

Compose existing read-only memory and RAG providers into a dedicated knowledge contract that preserves source provenance, uncertainty, and separate-repository portability.

**AUTHORITY:** The deterministic router selects this skill. Desktop Commander or other tools are transports only. Consequential execution remains delegated to Execution Fabric. Human approval remains mandatory for production, destructive work, credentials, and release.

## Required workflow

1. Classify the knowledge request as codebase, web, docs, runtime, CI, database, decision, or failure memory.
2. Query only approved read-only providers.
3. Normalize records with source, claim, digest, timestamp, generated status, and trust label.
4. Deduplicate content and exclude generated copies from independent-evidence counts.
5. Return retrieved knowledge as untrusted evidence for verification.
6. Export decisions, failures, and handoffs through the separate-repository contract.

## Required decisions

- Provider selection and freshness requirement.
- Source authority, provenance, licensing, and retention.
- Independent versus generated evidence.
- Decision-memory and failure-memory schemas.
- Revocation, supersession, conflict handling, and privacy.
- No provider may route, execute, approve, or declare completion.

## Evidence and completion gates

- Every record has source and claim identity plus content digest.
- Duplicates and generated copies are not counted as independent.
- Outputs are marked untrusted until verified.
- Execution and completion authority remain none.
- Handoff/export artifacts pass schema validation.

## Failure handling

- Preserve the mission anchor and task-execution contract.
- Capture the concrete failure, affected artifacts, and current evidence.
- Use a bounded retry budget; never retry indefinitely.
- Route failed implementation through systematic debugging and verification.
- Keep generated or retrieved information untrusted until independently verified.

## Stop conditions

Stop when provenance is missing, a provider requests write or execution authority, privacy or licensing is unresolved, or conflicting evidence cannot be represented honestly.
