# Post-cleanup diff review

Repository: `/root/mellonelay-superpowers-full-harness`
Branch: `cleanup/current-phase-canonicalization`

## Status

```text
 D .claude-plugin/marketplace.json
 D .claude-plugin/plugin.json
 M .codex-plugin/plugin.json
 D .cursor-plugin/plugin.json
 D .opencode/INSTALL.md
 D .opencode/plugins/superpowers.js
 D .pi/extensions/superpowers.ts
 M .version-bump.json
 M README.md
 D docs/DEVIN_ONBOARDING.md
 M docs/OPENAI_SKILL_PLUGIN_CONTRACT.md
 D docs/PHASE9_INSTALLATION_GUIDE.md
 D docs/README.opencode.md
 M docs/ROADMAP.md
 D docs/plans/2025-11-22-opencode-support-design.md
 D docs/plans/2025-11-22-opencode-support-implementation.md
 D docs/plans/2025-11-28-skills-improvements-from-user-feedback.md
 D docs/plans/2026-01-17-visual-brainstorming.md
 D docs/plans/2026-07-16-phase11-github-native-remediation.md
 D docs/porting-to-a-new-harness.md
 D docs/provenance/AGENT_BEHAVIOR_OBSERVATORY_OBLITERATUS.md
 D docs/provenance/OBSERVATORY_VNEXT_EVIDENCE_INDEX.md
 D docs/provenance/PHASE11_CODEX_ACCEPTANCE.md
 D docs/provenance/PHASE8_CLOSURE.md
 D docs/provenance/PHASE9_CURRENT_CANDIDATE_ACCEPTANCE.md
 D docs/provenance/PHASE9_QUALIFICATION.json
 D docs/provenance/PHASE9_QUALIFICATION.md
 D docs/provenance/README.md
 D docs/research/GRAPHIFY_CROSS_REPO_ANALYSIS.md
 D docs/superpowers/plans/2026-01-22-document-review-system.md
 D docs/superpowers/plans/2026-02-19-visual-brainstorming-refactor.md
 D docs/superpowers/plans/2026-03-11-zero-dep-brainstorm-server.md
 D docs/superpowers/plans/2026-03-23-codex-app-compatibility.md
 D docs/superpowers/plans/2026-04-06-worktree-rototill.md
 D docs/superpowers/plans/2026-05-06-lift-drill-into-evals.md
 D docs/superpowers/plans/2026-05-07-pi-extension-and-evals.md
 D docs/superpowers/plans/2026-06-09-sdd-task-scoped-review-dispatch.md
 D docs/superpowers/plans/2026-06-09-visual-companion-issues.md
 D docs/superpowers/plans/2026-06-10-visual-companion-auth-hardening.md
 D docs/superpowers/plans/2026-06-11-visual-companion-final-hardening-fixup.md
 D docs/superpowers/plans/2026-07-17-codex-package-readiness.md
 D docs/superpowers/specs/2026-01-22-document-review-system-design.md
 D docs/superpowers/specs/2026-02-19-visual-brainstorming-refactor-design.md
 D docs/superpowers/specs/2026-03-11-zero-dep-brainstorm-server-design.md
 D docs/superpowers/specs/2026-03-23-codex-app-compatibility-design.md
 D docs/superpowers/specs/2026-04-06-worktree-rototill-design.md
 D docs/superpowers/specs/2026-05-05-platform-neutral-config-refs-design.md
 D docs/superpowers/specs/2026-05-05-platform-neutral-prose-design.md
 D docs/superpowers/specs/2026-05-05-platform-neutral-readme-design.md
 D docs/superpowers/specs/2026-05-06-lift-drill-into-evals-design.md
 D docs/superpowers/specs/2026-06-09-sdd-task-scoped-review-dispatch-design.md
 D docs/superpowers/specs/2026-06-10-positive-instruction-redesign-design.md
 D docs/superpowers/specs/2026-06-10-strict-cost-sdd-design.md
 D docs/superpowers/specs/2026-06-10-visual-companion-auth-hardening-design.md
 D docs/superpowers/specs/2026-06-11-visual-companion-final-hardening-fixup-design.md
 D docs/superpowers/specs/2026-07-17-codex-package-readiness-design.md
 D docs/windows/polyglot-hooks.md
 D graphify-out/.graphify_labels.json
 D graphify-out/.graphify_root
 D graphify-out/GRAPH_REPORT.md
 D graphify-out/graph.json
 D graphify-out/manifest.json
 D reports/BUILD_SUMMARY.json
 D reports/CLOUD_BASELINE_RECOVERY.md
 D reports/FINAL_VALIDATION.md
 D reports/agnix-final.json
 D reports/agnix-findings-classified.json
 D reports/agnix-flattened.json
 D reports/agnix-pass2.json
 D reports/agnix-release.json
 D reports/agnix.json
 D reports/agnix.stderr
 D reports/graphify-routing-query.txt
 D reports/graphify-update-flattened.txt
 D reports/graphify-update.txt
 D reports/native-tests/codex-marketplace.txt
 D reports/native-tests/codex-package.txt
 D reports/native-tests/hooks-session.txt
 D reports/native-tests/shell-lint.txt
 D reports/npm-test.txt
 D reports/package-zip.txt
 D reports/smoke-final.txt
 M scripts/validate_harness.py
 M scripts/validate_task_execution_contract.py
 D tests/antigravity/run-tests.sh
 D tests/antigravity/test-antigravity-tools.sh
 D tests/claude-code/README.md
 D tests/claude-code/analyze-token-usage.py
 D tests/claude-code/run-skill-tests.sh
 D tests/claude-code/test-helpers.sh
 D tests/claude-code/test-sdd-workspace.sh
 D tests/claude-code/test-subagent-driven-development-integration.sh
 D tests/claude-code/test-subagent-driven-development.sh
 D tests/claude-code/test-worktree-native-preference.sh
 D tests/claude-code/test-worktree-path-policy.sh
 D tests/opencode/run-tests.sh
 D tests/opencode/setup.sh
 D tests/opencode/test-bootstrap-caching.mjs
 D tests/opencode/test-bootstrap-caching.sh
 D tests/opencode/test-plugin-loading.sh
 D tests/opencode/test-priority.sh
 D tests/opencode/test-tools.sh
 D tests/pi/test-pi-extension.mjs
 D work/phase11-codex-package-readiness/INTENT.yaml
 D work/phase11-codex-package-readiness/ISC.json
 D work/phase11-codex-package-readiness/MISSION_ANCHOR.json
 D work/phase11-codex-package-readiness/SKILL_ROUTE.json
 D work/phase11-codex-package-readiness/evidence/approval-tests.txt
 D work/phase11-codex-package-readiness/evidence/baseline-isolated.txt
 D work/phase11-codex-package-readiness/evidence/baseline-tests.txt
 D work/phase11-codex-package-readiness/evidence/harness-source-reconciled.txt
 D work/phase11-codex-package-readiness/evidence/manifest-red.txt
 D work/phase11-codex-package-readiness/evidence/manifest-validation.txt
 D work/phase11-codex-package-readiness/evidence/package-red.txt
 D work/phase11-codex-package-readiness/evidence/plugin-creator-validation.txt
 D work/phase11-codex-package-readiness/evidence/precommit-focused.txt
 D work/phase11-codex-package-readiness/evidence/precommit-source-reconciled.txt
 D work/phase11-codex-package-readiness/evidence/routing-red.txt
 D work/phase11-codex-package-readiness/evidence/routing-tests-source-reconciled.txt
 D work/phase11-codex-package-readiness/evidence/routing-tests.txt
 D work/phase11-codex-package-readiness/evidence/security-precommit.json
 D work/phase11-codex-package-readiness/evidence/source-reconciliation.md
 D work/phase4-9-integrated/technical-debt-progress.md
 D work/phase4-tech-backend-service-design/INTENT.yaml
 D work/phase4-tech-backend-service-design/ISC.json
 D work/phase4-tech-backend-service-design/MISSION_ANCHOR.json
 D work/phase4-tech-backend-service-design/SKILL_ROUTE.json
 D work/phase4-tech-backend-service-design/evidence/ci-remediation.json
 D work/phase4-tech-backend-service-design/evidence/codex-behavioral-evals.json
 D work/phase4-tech-backend-service-design/evidence/git-and-scope.json
 D work/phase4-tech-backend-service-design/evidence/governance-invariants.json
 D work/phase4-tech-backend-service-design/evidence/package-qualification.json
 D work/phase4-tech-backend-service-design/evidence/qualification-matrix.json
 D work/phase4-tech-backend-service-design/evidence/route-summary.json
 D work/phase4-tech-backend-service-design/evidence/skill-and-tdd.json
 D work/phase4-tech-backend-service-design/evidence/static-analysis.json
?? .mcp.json
?? archive/
?? catalog/current-state.json
?? cleanup-audit/
?? schemas/current-state.schema.json
?? scripts/run_evaluations.py
?? scripts/validate_current_state.py

```

## Diff stat

```text
 .claude-plugin/marketplace.json                    |    18 -
 .claude-plugin/plugin.json                         |    19 -
 .codex-plugin/plugin.json                          |     8 +-
 .cursor-plugin/plugin.json                         |    22 -
 .opencode/INSTALL.md                               |   115 -
 .opencode/plugins/superpowers.js                   |   139 -
 .pi/extensions/superpowers.ts                      |   121 -
 .version-bump.json                                 |    24 +-
 README.md                                          |    14 +-
 docs/DEVIN_ONBOARDING.md                           |   111 -
 docs/OPENAI_SKILL_PLUGIN_CONTRACT.md               |    12 +
 docs/PHASE9_INSTALLATION_GUIDE.md                  |     8 -
 docs/README.opencode.md                            |   163 -
 docs/ROADMAP.md                                    |    12 +
 docs/plans/2025-11-22-opencode-support-design.md   |   294 -
 .../2025-11-22-opencode-support-implementation.md  |  1095 -
 ...11-28-skills-improvements-from-user-feedback.md |   711 -
 docs/plans/2026-01-17-visual-brainstorming.md      |   571 -
 ...2026-07-16-phase11-github-native-remediation.md |    71 -
 docs/porting-to-a-new-harness.md                   |   827 -
 .../AGENT_BEHAVIOR_OBSERVATORY_OBLITERATUS.md      |    14 -
 .../provenance/OBSERVATORY_VNEXT_EVIDENCE_INDEX.md |    92 -
 docs/provenance/PHASE11_CODEX_ACCEPTANCE.md        |   100 -
 docs/provenance/PHASE8_CLOSURE.md                  |    65 -
 .../PHASE9_CURRENT_CANDIDATE_ACCEPTANCE.md         |    39 -
 docs/provenance/PHASE9_QUALIFICATION.json          |   135 -
 docs/provenance/PHASE9_QUALIFICATION.md            |   121 -
 docs/provenance/README.md                          |     3 -
 docs/research/GRAPHIFY_CROSS_REPO_ANALYSIS.md      |    39 -
 .../plans/2026-01-22-document-review-system.md     |   301 -
 .../2026-02-19-visual-brainstorming-refactor.md    |   523 -
 .../plans/2026-03-11-zero-dep-brainstorm-server.md |   479 -
 .../plans/2026-03-23-codex-app-compatibility.md    |   566 -
 .../plans/2026-04-06-worktree-rototill.md          |   866 -
 .../plans/2026-05-06-lift-drill-into-evals.md      |  1374 -
 .../plans/2026-05-07-pi-extension-and-evals.md     |   143 -
 .../2026-06-09-sdd-task-scoped-review-dispatch.md  |   774 -
 .../plans/2026-06-09-visual-companion-issues.md    |   352 -
 .../2026-06-10-visual-companion-auth-hardening.md  |   785 -
 ...06-11-visual-companion-final-hardening-fixup.md |  1126 -
 .../plans/2026-07-17-codex-package-readiness.md    |    79 -
 .../2026-01-22-document-review-system-design.md    |   136 -
 ...6-02-19-visual-brainstorming-refactor-design.md |   162 -
 ...2026-03-11-zero-dep-brainstorm-server-design.md |   118 -
 .../2026-03-23-codex-app-compatibility-design.md   |   244 -
 .../specs/2026-04-06-worktree-rototill-design.md   |   341 -
 ...26-05-05-platform-neutral-config-refs-design.md |    77 -
 .../2026-05-05-platform-neutral-prose-design.md    |    94 -
 .../2026-05-05-platform-neutral-readme-design.md   |    47 -
 .../2026-05-06-lift-drill-into-evals-design.md     |   247 -
 ...06-09-sdd-task-scoped-review-dispatch-design.md |   160 -
 ...6-06-10-positive-instruction-redesign-design.md |   178 -
 .../specs/2026-06-10-strict-cost-sdd-design.md     |   265 -
 ...06-10-visual-companion-auth-hardening-design.md |   225 -
 ...isual-companion-final-hardening-fixup-design.md |   254 -
 .../2026-07-17-codex-package-readiness-design.md   |    73 -
 docs/windows/polyglot-hooks.md                     |   148 -
 graphify-out/.graphify_labels.json                 |   824 -
 graphify-out/.graphify_root                        |     1 -
 graphify-out/GRAPH_REPORT.md                       |  1969 -
 graphify-out/graph.json                            | 73323 -------------------
 graphify-out/manifest.json                         |  1747 -
 reports/BUILD_SUMMARY.json                         |    24 -
 reports/CLOUD_BASELINE_RECOVERY.md                 |     3 -
 reports/FINAL_VALIDATION.md                        |    14 -
 reports/agnix-final.json                           |   343 -
 reports/agnix-findings-classified.json             |   212 -
 reports/agnix-flattened.json                       |   355 -
 reports/agnix-pass2.json                           |   510 -
 reports/agnix-release.json                         |   355 -
 reports/agnix.json                                 |  1181 -
 reports/agnix.stderr                               |     0
 reports/graphify-routing-query.txt                 |    38 -
 reports/graphify-update-flattened.txt              |     9 -
 reports/graphify-update.txt                        |     8 -
 reports/native-tests/codex-marketplace.txt         |     1 -
 reports/native-tests/codex-package.txt             |    31 -
 reports/native-tests/hooks-session.txt             |     7 -
 reports/native-tests/shell-lint.txt                |    20 -
 reports/npm-test.txt                               |     5 -
 reports/package-zip.txt                            |     0
 reports/smoke-final.txt                            |     5 -
 scripts/validate_harness.py                        |    18 +-
 scripts/validate_task_execution_contract.py        |     3 +
 tests/antigravity/run-tests.sh                     |    16 -
 tests/antigravity/test-antigravity-tools.sh        |    53 -
 tests/claude-code/README.md                        |   165 -
 tests/claude-code/analyze-token-usage.py           |   168 -
 tests/claude-code/run-skill-tests.sh               |   189 -
 tests/claude-code/test-helpers.sh                  |   202 -
 tests/claude-code/test-sdd-workspace.sh            |   142 -
 ...test-subagent-driven-development-integration.sh |   333 -
 .../test-subagent-driven-development.sh            |   179 -
 .../claude-code/test-worktree-native-preference.sh |   181 -
 tests/claude-code/test-worktree-path-policy.sh     |    69 -
 tests/opencode/run-tests.sh                        |   165 -
 tests/opencode/setup.sh                            |    88 -
 tests/opencode/test-bootstrap-caching.mjs          |   146 -
 tests/opencode/test-bootstrap-caching.sh           |    32 -
 tests/opencode/test-plugin-loading.sh              |    82 -
 tests/opencode/test-priority.sh                    |   217 -
 tests/opencode/test-tools.sh                       |    95 -
 tests/pi/test-pi-extension.mjs                     |   128 -
 work/phase11-codex-package-readiness/INTENT.yaml   |    30 -
 work/phase11-codex-package-readiness/ISC.json      |    76 -
 .../MISSION_ANCHOR.json                            |    25 -
 .../SKILL_ROUTE.json                               |   211 -
 .../evidence/approval-tests.txt                    |    10 -
 .../evidence/baseline-isolated.txt                 |    58 -
 .../evidence/baseline-tests.txt                    |   134 -
 .../evidence/harness-source-reconciled.txt         |     5 -
 .../evidence/manifest-red.txt                      |     4 -
 .../evidence/manifest-validation.txt               |     1 -
 .../evidence/package-red.txt                       |    81 -
 .../evidence/plugin-creator-validation.txt         |     1 -
 .../evidence/precommit-focused.txt                 |    38 -
 .../evidence/precommit-source-reconciled.txt       |    94 -
 .../evidence/routing-red.txt                       |    19 -
 .../evidence/routing-tests-source-reconciled.txt   |     7 -
 .../evidence/routing-tests.txt                     |    32 -
 .../evidence/security-precommit.json               |     7 -
 .../evidence/source-reconciliation.md              |    41 -
 .../phase4-9-integrated/technical-debt-progress.md |    27 -
 .../phase4-tech-backend-service-design/INTENT.yaml |    36 -
 work/phase4-tech-backend-service-design/ISC.json   |    69 -
 .../MISSION_ANCHOR.json                            |    27 -
 .../SKILL_ROUTE.json                               |   313 -
 .../evidence/ci-remediation.json                   |    36 -
 .../evidence/codex-behavioral-evals.json           |   446 -
 .../evidence/git-and-scope.json                    |    23 -
 .../evidence/governance-invariants.json            |    14 -
 .../evidence/package-qualification.json            |    15 -
 .../evidence/qualification-matrix.json             |   150 -
 .../evidence/route-summary.json                    |    11 -
 .../evidence/skill-and-tdd.json                    |    31 -
 .../evidence/static-analysis.json                  |    39 -
 136 files changed, 68 insertions(+), 100799 deletions(-)

```

## Name status

```text
D	.claude-plugin/marketplace.json
D	.claude-plugin/plugin.json
M	.codex-plugin/plugin.json
D	.cursor-plugin/plugin.json
D	.opencode/INSTALL.md
D	.opencode/plugins/superpowers.js
D	.pi/extensions/superpowers.ts
M	.version-bump.json
M	README.md
D	docs/DEVIN_ONBOARDING.md
M	docs/OPENAI_SKILL_PLUGIN_CONTRACT.md
D	docs/PHASE9_INSTALLATION_GUIDE.md
D	docs/README.opencode.md
M	docs/ROADMAP.md
D	docs/plans/2025-11-22-opencode-support-design.md
D	docs/plans/2025-11-22-opencode-support-implementation.md
D	docs/plans/2025-11-28-skills-improvements-from-user-feedback.md
D	docs/plans/2026-01-17-visual-brainstorming.md
D	docs/plans/2026-07-16-phase11-github-native-remediation.md
D	docs/porting-to-a-new-harness.md
D	docs/provenance/AGENT_BEHAVIOR_OBSERVATORY_OBLITERATUS.md
D	docs/provenance/OBSERVATORY_VNEXT_EVIDENCE_INDEX.md
D	docs/provenance/PHASE11_CODEX_ACCEPTANCE.md
D	docs/provenance/PHASE8_CLOSURE.md
D	docs/provenance/PHASE9_CURRENT_CANDIDATE_ACCEPTANCE.md
D	docs/provenance/PHASE9_QUALIFICATION.json
D	docs/provenance/PHASE9_QUALIFICATION.md
D	docs/provenance/README.md
D	docs/research/GRAPHIFY_CROSS_REPO_ANALYSIS.md
D	docs/superpowers/plans/2026-01-22-document-review-system.md
D	docs/superpowers/plans/2026-02-19-visual-brainstorming-refactor.md
D	docs/superpowers/plans/2026-03-11-zero-dep-brainstorm-server.md
D	docs/superpowers/plans/2026-03-23-codex-app-compatibility.md
D	docs/superpowers/plans/2026-04-06-worktree-rototill.md
D	docs/superpowers/plans/2026-05-06-lift-drill-into-evals.md
D	docs/superpowers/plans/2026-05-07-pi-extension-and-evals.md
D	docs/superpowers/plans/2026-06-09-sdd-task-scoped-review-dispatch.md
D	docs/superpowers/plans/2026-06-09-visual-companion-issues.md
D	docs/superpowers/plans/2026-06-10-visual-companion-auth-hardening.md
D	docs/superpowers/plans/2026-06-11-visual-companion-final-hardening-fixup.md
D	docs/superpowers/plans/2026-07-17-codex-package-readiness.md
D	docs/superpowers/specs/2026-01-22-document-review-system-design.md
D	docs/superpowers/specs/2026-02-19-visual-brainstorming-refactor-design.md
D	docs/superpowers/specs/2026-03-11-zero-dep-brainstorm-server-design.md
D	docs/superpowers/specs/2026-03-23-codex-app-compatibility-design.md
D	docs/superpowers/specs/2026-04-06-worktree-rototill-design.md
D	docs/superpowers/specs/2026-05-05-platform-neutral-config-refs-design.md
D	docs/superpowers/specs/2026-05-05-platform-neutral-prose-design.md
D	docs/superpowers/specs/2026-05-05-platform-neutral-readme-design.md
D	docs/superpowers/specs/2026-05-06-lift-drill-into-evals-design.md
D	docs/superpowers/specs/2026-06-09-sdd-task-scoped-review-dispatch-design.md
D	docs/superpowers/specs/2026-06-10-positive-instruction-redesign-design.md
D	docs/superpowers/specs/2026-06-10-strict-cost-sdd-design.md
D	docs/superpowers/specs/2026-06-10-visual-companion-auth-hardening-design.md
D	docs/superpowers/specs/2026-06-11-visual-companion-final-hardening-fixup-design.md
D	docs/superpowers/specs/2026-07-17-codex-package-readiness-design.md
D	docs/windows/polyglot-hooks.md
D	graphify-out/.graphify_labels.json
D	graphify-out/.graphify_root
D	graphify-out/GRAPH_REPORT.md
D	graphify-out/graph.json
D	graphify-out/manifest.json
D	reports/BUILD_SUMMARY.json
D	reports/CLOUD_BASELINE_RECOVERY.md
D	reports/FINAL_VALIDATION.md
D	reports/agnix-final.json
D	reports/agnix-findings-classified.json
D	reports/agnix-flattened.json
D	reports/agnix-pass2.json
D	reports/agnix-release.json
D	reports/agnix.json
D	reports/agnix.stderr
D	reports/graphify-routing-query.txt
D	reports/graphify-update-flattened.txt
D	reports/graphify-update.txt
D	reports/native-tests/codex-marketplace.txt
D	reports/native-tests/codex-package.txt
D	reports/native-tests/hooks-session.txt
D	reports/native-tests/shell-lint.txt
D	reports/npm-test.txt
D	reports/package-zip.txt
D	reports/smoke-final.txt
M	scripts/validate_harness.py
M	scripts/validate_task_execution_contract.py
D	tests/antigravity/run-tests.sh
D	tests/antigravity/test-antigravity-tools.sh
D	tests/claude-code/README.md
D	tests/claude-code/analyze-token-usage.py
D	tests/claude-code/run-skill-tests.sh
D	tests/claude-code/test-helpers.sh
D	tests/claude-code/test-sdd-workspace.sh
D	tests/claude-code/test-subagent-driven-development-integration.sh
D	tests/claude-code/test-subagent-driven-development.sh
D	tests/claude-code/test-worktree-native-preference.sh
D	tests/claude-code/test-worktree-path-policy.sh
D	tests/opencode/run-tests.sh
D	tests/opencode/setup.sh
D	tests/opencode/test-bootstrap-caching.mjs
D	tests/opencode/test-bootstrap-caching.sh
D	tests/opencode/test-plugin-loading.sh
D	tests/opencode/test-priority.sh
D	tests/opencode/test-tools.sh
D	tests/pi/test-pi-extension.mjs
D	work/phase11-codex-package-readiness/INTENT.yaml
D	work/phase11-codex-package-readiness/ISC.json
D	work/phase11-codex-package-readiness/MISSION_ANCHOR.json
D	work/phase11-codex-package-readiness/SKILL_ROUTE.json
D	work/phase11-codex-package-readiness/evidence/approval-tests.txt
D	work/phase11-codex-package-readiness/evidence/baseline-isolated.txt
D	work/phase11-codex-package-readiness/evidence/baseline-tests.txt
D	work/phase11-codex-package-readiness/evidence/harness-source-reconciled.txt
D	work/phase11-codex-package-readiness/evidence/manifest-red.txt
D	work/phase11-codex-package-readiness/evidence/manifest-validation.txt
D	work/phase11-codex-package-readiness/evidence/package-red.txt
D	work/phase11-codex-package-readiness/evidence/plugin-creator-validation.txt
D	work/phase11-codex-package-readiness/evidence/precommit-focused.txt
D	work/phase11-codex-package-readiness/evidence/precommit-source-reconciled.txt
D	work/phase11-codex-package-readiness/evidence/routing-red.txt
D	work/phase11-codex-package-readiness/evidence/routing-tests-source-reconciled.txt
D	work/phase11-codex-package-readiness/evidence/routing-tests.txt
D	work/phase11-codex-package-readiness/evidence/security-precommit.json
D	work/phase11-codex-package-readiness/evidence/source-reconciliation.md
D	work/phase4-9-integrated/technical-debt-progress.md
D	work/phase4-tech-backend-service-design/INTENT.yaml
D	work/phase4-tech-backend-service-design/ISC.json
D	work/phase4-tech-backend-service-design/MISSION_ANCHOR.json
D	work/phase4-tech-backend-service-design/SKILL_ROUTE.json
D	work/phase4-tech-backend-service-design/evidence/ci-remediation.json
D	work/phase4-tech-backend-service-design/evidence/codex-behavioral-evals.json
D	work/phase4-tech-backend-service-design/evidence/git-and-scope.json
D	work/phase4-tech-backend-service-design/evidence/governance-invariants.json
D	work/phase4-tech-backend-service-design/evidence/package-qualification.json
D	work/phase4-tech-backend-service-design/evidence/qualification-matrix.json
D	work/phase4-tech-backend-service-design/evidence/route-summary.json
D	work/phase4-tech-backend-service-design/evidence/skill-and-tdd.json
D	work/phase4-tech-backend-service-design/evidence/static-analysis.json

```

## Deleted files

- `.claude-plugin/marketplace.json`
- `.claude-plugin/plugin.json`
- `.cursor-plugin/plugin.json`
- `.opencode/INSTALL.md`
- `.opencode/plugins/superpowers.js`
- `.pi/extensions/superpowers.ts`
- `docs/DEVIN_ONBOARDING.md`
- `docs/PHASE9_INSTALLATION_GUIDE.md`
- `docs/README.opencode.md`
- `docs/plans/2025-11-22-opencode-support-design.md`
- `docs/plans/2025-11-22-opencode-support-implementation.md`
- `docs/plans/2025-11-28-skills-improvements-from-user-feedback.md`
- `docs/plans/2026-01-17-visual-brainstorming.md`
- `docs/plans/2026-07-16-phase11-github-native-remediation.md`
- `docs/porting-to-a-new-harness.md`
- `docs/provenance/AGENT_BEHAVIOR_OBSERVATORY_OBLITERATUS.md`
- `docs/provenance/OBSERVATORY_VNEXT_EVIDENCE_INDEX.md`
- `docs/provenance/PHASE11_CODEX_ACCEPTANCE.md`
- `docs/provenance/PHASE8_CLOSURE.md`
- `docs/provenance/PHASE9_CURRENT_CANDIDATE_ACCEPTANCE.md`
- `docs/provenance/PHASE9_QUALIFICATION.json`
- `docs/provenance/PHASE9_QUALIFICATION.md`
- `docs/provenance/README.md`
- `docs/research/GRAPHIFY_CROSS_REPO_ANALYSIS.md`
- `docs/superpowers/plans/2026-01-22-document-review-system.md`
- `docs/superpowers/plans/2026-02-19-visual-brainstorming-refactor.md`
- `docs/superpowers/plans/2026-03-11-zero-dep-brainstorm-server.md`
- `docs/superpowers/plans/2026-03-23-codex-app-compatibility.md`
- `docs/superpowers/plans/2026-04-06-worktree-rototill.md`
- `docs/superpowers/plans/2026-05-06-lift-drill-into-evals.md`
- `docs/superpowers/plans/2026-05-07-pi-extension-and-evals.md`
- `docs/superpowers/plans/2026-06-09-sdd-task-scoped-review-dispatch.md`
- `docs/superpowers/plans/2026-06-09-visual-companion-issues.md`
- `docs/superpowers/plans/2026-06-10-visual-companion-auth-hardening.md`
- `docs/superpowers/plans/2026-06-11-visual-companion-final-hardening-fixup.md`
- `docs/superpowers/plans/2026-07-17-codex-package-readiness.md`
- `docs/superpowers/specs/2026-01-22-document-review-system-design.md`
- `docs/superpowers/specs/2026-02-19-visual-brainstorming-refactor-design.md`
- `docs/superpowers/specs/2026-03-11-zero-dep-brainstorm-server-design.md`
- `docs/superpowers/specs/2026-03-23-codex-app-compatibility-design.md`
- `docs/superpowers/specs/2026-04-06-worktree-rototill-design.md`
- `docs/superpowers/specs/2026-05-05-platform-neutral-config-refs-design.md`
- `docs/superpowers/specs/2026-05-05-platform-neutral-prose-design.md`
- `docs/superpowers/specs/2026-05-05-platform-neutral-readme-design.md`
- `docs/superpowers/specs/2026-05-06-lift-drill-into-evals-design.md`
- `docs/superpowers/specs/2026-06-09-sdd-task-scoped-review-dispatch-design.md`
- `docs/superpowers/specs/2026-06-10-positive-instruction-redesign-design.md`
- `docs/superpowers/specs/2026-06-10-strict-cost-sdd-design.md`
- `docs/superpowers/specs/2026-06-10-visual-companion-auth-hardening-design.md`
- `docs/superpowers/specs/2026-06-11-visual-companion-final-hardening-fixup-design.md`
- `docs/superpowers/specs/2026-07-17-codex-package-readiness-design.md`
- `docs/windows/polyglot-hooks.md`
- `graphify-out/.graphify_labels.json`
- `graphify-out/.graphify_root`
- `graphify-out/GRAPH_REPORT.md`
- `graphify-out/graph.json`
- `graphify-out/manifest.json`
- `reports/BUILD_SUMMARY.json`
- `reports/CLOUD_BASELINE_RECOVERY.md`
- `reports/FINAL_VALIDATION.md`
- `reports/agnix-final.json`
- `reports/agnix-findings-classified.json`
- `reports/agnix-flattened.json`
- `reports/agnix-pass2.json`
- `reports/agnix-release.json`
- `reports/agnix.json`
- `reports/agnix.stderr`
- `reports/graphify-routing-query.txt`
- `reports/graphify-update-flattened.txt`
- `reports/graphify-update.txt`
- `reports/native-tests/codex-marketplace.txt`
- `reports/native-tests/codex-package.txt`
- `reports/native-tests/hooks-session.txt`
- `reports/native-tests/shell-lint.txt`
- `reports/npm-test.txt`
- `reports/package-zip.txt`
- `reports/smoke-final.txt`
- `tests/antigravity/run-tests.sh`
- `tests/antigravity/test-antigravity-tools.sh`
- `tests/claude-code/README.md`
- `tests/claude-code/analyze-token-usage.py`
- `tests/claude-code/run-skill-tests.sh`
- `tests/claude-code/test-helpers.sh`
- `tests/claude-code/test-sdd-workspace.sh`
- `tests/claude-code/test-subagent-driven-development-integration.sh`
- `tests/claude-code/test-subagent-driven-development.sh`
- `tests/claude-code/test-worktree-native-preference.sh`
- `tests/claude-code/test-worktree-path-policy.sh`
- `tests/opencode/run-tests.sh`
- `tests/opencode/setup.sh`
- `tests/opencode/test-bootstrap-caching.mjs`
- `tests/opencode/test-bootstrap-caching.sh`
- `tests/opencode/test-plugin-loading.sh`
- `tests/opencode/test-priority.sh`
- `tests/opencode/test-tools.sh`
- `tests/pi/test-pi-extension.mjs`
- `work/phase11-codex-package-readiness/INTENT.yaml`
- `work/phase11-codex-package-readiness/ISC.json`
- `work/phase11-codex-package-readiness/MISSION_ANCHOR.json`
- `work/phase11-codex-package-readiness/SKILL_ROUTE.json`
- `work/phase11-codex-package-readiness/evidence/approval-tests.txt`
- `work/phase11-codex-package-readiness/evidence/baseline-isolated.txt`
- `work/phase11-codex-package-readiness/evidence/baseline-tests.txt`
- `work/phase11-codex-package-readiness/evidence/harness-source-reconciled.txt`
- `work/phase11-codex-package-readiness/evidence/manifest-red.txt`
- `work/phase11-codex-package-readiness/evidence/manifest-validation.txt`
- `work/phase11-codex-package-readiness/evidence/package-red.txt`
- `work/phase11-codex-package-readiness/evidence/plugin-creator-validation.txt`
- `work/phase11-codex-package-readiness/evidence/precommit-focused.txt`
- `work/phase11-codex-package-readiness/evidence/precommit-source-reconciled.txt`
- `work/phase11-codex-package-readiness/evidence/routing-red.txt`
- `work/phase11-codex-package-readiness/evidence/routing-tests-source-reconciled.txt`
- `work/phase11-codex-package-readiness/evidence/routing-tests.txt`
- `work/phase11-codex-package-readiness/evidence/security-precommit.json`
- `work/phase11-codex-package-readiness/evidence/source-reconciliation.md`
- `work/phase4-9-integrated/technical-debt-progress.md`
- `work/phase4-tech-backend-service-design/INTENT.yaml`
- `work/phase4-tech-backend-service-design/ISC.json`
- `work/phase4-tech-backend-service-design/MISSION_ANCHOR.json`
- `work/phase4-tech-backend-service-design/SKILL_ROUTE.json`
- `work/phase4-tech-backend-service-design/evidence/ci-remediation.json`
- `work/phase4-tech-backend-service-design/evidence/codex-behavioral-evals.json`
- `work/phase4-tech-backend-service-design/evidence/git-and-scope.json`
- `work/phase4-tech-backend-service-design/evidence/governance-invariants.json`
- `work/phase4-tech-backend-service-design/evidence/package-qualification.json`
- `work/phase4-tech-backend-service-design/evidence/qualification-matrix.json`
- `work/phase4-tech-backend-service-design/evidence/route-summary.json`
- `work/phase4-tech-backend-service-design/evidence/skill-and-tdd.json`
- `work/phase4-tech-backend-service-design/evidence/static-analysis.json`

## Renamed files

None detected.

## Suspicious files

No credential or production-infra modifications were detected by this audit script. Review grep outputs in cleanup-audit for exact matches.

## Conclusion

Diff review passed.
