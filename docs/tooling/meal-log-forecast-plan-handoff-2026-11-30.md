# Saved meal forecast implementation handoff

Date: November 30, 2026. Status: implemented in controlled development; acceptance partial.

The user approved implementation after the detailed Plan 23 draft. The local app
at http://localhost:3001 now has row/detail shortcuts, complete day/slot selection,
a shared dynamic frozen-portion review, save-then-review, combined/independent
virtual research results, durable progress/history and retries. The backend and
cloud development schema are updated. No commit/push/public deployment was performed.

[Implementation report](../reports/meal-log-forecast-implementation-2026-11-30.md),
[Plan 23](../planning/GlycoLens_23_Meal_Log_Forecast_Integration.md),
[ADR 0029](../decisions/0029-meal-log-forecast-selections.md) and
[100-case ledger](../testing/meal-log-forecast-results.json) own the detailed record.

## Accepted decisions and boundaries

Use saved IDs/revisions and server facts, 50 meals/10 groups/1 MB frozen input.
Combined interpretation requires explicit confirmation. Personal saved foods can
be reused only as labeled virtual scenarios against an explicit owned source;
original personal times/totals stay unchanged. Original-simulation grouping uses
consumed_at for eaten entries. Native history remains 288 samples/current carbs;
Chronos stays default with its failed sensitivity qualification. P0/S0 remain gated.
No model training, catalog release, paid extraction or insulin-treatment change.

## Files and storage

New backend selections service/API and allowlisted trusted RPCs; new frontend
selection provider, frozen portion details, request list/detail routes; meal/log/
composer and saved forecast integration; compatible old history/Home behavior;
export copies; reviewed OpenAPI. Forward migrations 20261130201341 and
20261130203614 are applied and matched locally. Owner RLS/service-only writes,
revision locks, durable attempt leases and pending-result capacity reservations
protect immutable inputs/results. Final failed attempt becomes final after five tries.

## Actual checks and evidence

191 backend tests, 123 frontend tests, types/lint/OpenAPI, API/web CPU builds,
24-migration/18-check SQL rehearsal and 10 desktop/mobile bundled-Chromium browser
journeys passed. Actual two-owner combined Chronos/independent native/stale edit/
export/scoped cleanup passed; real legacy versus original-source selection response
parity passed for both models, including after the capacity follow-up. Actual local
API feature-off/restart/on recovery preserved logs/results/pending inputs.

100 real-cloud host-TestClient preview probes: p50 816.8 ms/p95 1014.8 ms, 20 per
workload, four bounded runs of 177 cloud calls each, all fixtures cleaned. This is
not production HTTP/load/memory or clinical validation. The ledger is 18 PASS,
68 PARTIAL, 1 BLOCKED, 13 NOT_RUN (ten conditional). Do not promote partial cases.

Private evidence is in .cache/meal-forecast: baseline/final aggregate comparison,
SQL/cloud/recovery/parity/profile/browser reports, command logs and final dirty
file manifest. Only counts/checksums of existing health records were requested,
explicitly approved and read; original normalized hashes match after cleanup.
Final logical size 283,140,096 bytes leaves 16,859,904 bytes after the 100 MB reserve.
Physical/WAL and long-term pilot retention remain unmeasured.

## Known failed attempts and limits

Installed Chrome launch denied with EACCES; fallback Chromium works. Human
screen-reader/zoom/keyboard/physical-device acceptance remains open. Default pytest
temp location was inaccessible; unique workspace basetemp works. Standalone SQL
digest extension was corrected before apply. Exact-label selectors and regenerated
isolated Next test cache resolved fixture failures; final browser cases passed.
The original Python launcher remains broken; the available runtime plus ignored
.cache/gl23-python.py bootstrap reuses installed .venv dependencies.

## Recovery and next action

The tracked template flag defaults false; private local pilot flag is true.
Set GLYCOLENS_MEAL_FORECAST_SELECTION_ENABLED=false and recreate only the API to
stop new selection execution while retaining all owned reads and saved rows.
Re-enable and resume through saved request history; do not reset/drop/restore over
user data. Public deployment remains a separate task.

Remaining acceptance is documented per case: human Chrome/accessibility, broader
context/race/failure variants, full-size restore and model-batch resource/load/
physical-retention measurements. P0 actual personal physiology and S0 continuous
meal schedules require separately accepted designs and evidence. Final Graphify
refresh is code-only; optional SQL AST gaps are not semantic/SQL completeness.
