# Testing Documentation

Dynamic Profile macros: [reference policy and actual checks](../reports/profile-macro-targets-2026-12-06.md)
cover calorie-driven calculations, custom priority, dated references, provenance,
personal/simulation separation and responsive Profile/summary browser cases.

Profile calorie-target checks: [requirement mapping and actual results](../reports/profile-calorie-targets-2026-12-06.md)
cover explicit presets, dated goals, conflicts/retries, scope exit, owner isolation,
cross-tab summaries, preserved drafts and responsive browser journeys. Authored
fixtures do not establish hosted persistence or human/device acceptance.

- [Unified Forecasts and simulation workspace test design](unified-forecast-workspace-test-cases.md): Plan 27 traceability/fixtures and [actual 72-case ledger](unified-forecast-workspace-results.json), with 52 PASS / 17 PARTIAL / 1 BLOCKED / 2 NOT_APPLICABLE. [Execution evidence](../reports/unified-forecast-workspace-implementation-2026-12-06.md) records 285 frontend tests, 249 backend regressions, an 88-case browser matrix, installed-build smoke checks and read-only hosted schema validation. Human/hosted-owner variants remain separately qualified.

- [Figma UI refresh test design](figma-ui-refresh-test-cases.md): 78 Plan 22 cases
  across U0-U9 with fixtures, actions, expected outcomes and implementation targets.
  [Original result ledger](figma-ui-refresh-results.json): 12 PASS / 66 PARTIAL.
  Twelve additional meal-log/calorie regressions have a separate
  [follow-up ledger](figma-ui-followup-results.json) and
  [execution report](../reports/figma-ui-followup-2026-11-30.md).

- [Full catalog app integration test design](catalog-full-app-test-cases.md): 48 Plan 21 case designs; [execution ledger](catalog-full-app-results.json) records actual PASS/PARTIAL observations and missing variants. See the [execution report](../reports/catalog-full-app-integration-2026-11-24.md); full acceptance is not claimed.

- [Workspace separation catalog](workspace-separation-test-cases.md): 44 Plan 19 cases; [actual results](workspace-separation-results.json) record 28 PASS/16 PARTIAL. Engineering is implemented; manual and other qualified acceptance remains open.

- [Current implementation plan](../planning/GlycoLens_17_Webapp_Implementation_Plan.md): phases, prerequisites, validation and release gates.
- [Cloud web application test cases](webapp-cloud-test-cases.md): 146 designed cases across 11 phases with expected outcomes.
- [Validation results](webapp-validation-results.json): all cases initially NOT_RUN; update only with actual observations and redacted evidence.
- [Cloud setup](../tooling/cloud-supabase-setup.md): dedicated managed development target; local Supabase reset tooling is historical.

Store test strategy, traceability, environment, accessibility, performance, and release-readiness guidance here.

- [Meal-log Edit/Delete implementation and requirement-to-test mapping](../reports/meal-log-edit-delete-2026-12-06.md)
