# Phase 10 VM Evidence Import

This directory imports the immutable Phase 1–10 research package from `mellonelay-worker-01` into the Phase 11 GitHub control plane.

## Authoritative package

- Archive: `final-harness-synthesis.tar.gz`
- SHA-256: `b5477aab5f5b21610169fd0e726c3c4fd87421e55c015ef4d5a2bcb957291c42`
- Archive bytes: `4900536`
- Expected regular files: `61`
- Status: `COMPLETE_WITH_OPEN_FINDINGS`

The expanded 61-file corpus remains inside the archive. High-value compliance and provenance files are duplicated beside it for direct review.

## Boundaries

- No source repository or upstream checkout was imported.
- No merge, deployment, release, or Vibe promotion is authorized.
- The VM is used only for this one-time evidence transfer.
- GitHub-hosted runners validate the package after import.

## Phase 11 mapping

Issues `#13` through `#20` map to the eight remediation blockers recorded in `VM_EVIDENCE_IMPORT.json`.
