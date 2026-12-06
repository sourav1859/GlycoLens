# Unified Forecasts implementation handoff

December 6 timing follow-up: after the main implementation commit, the user asked
to fix the meal-detail forecast-time inconsistency. The shared review is now the
single action when available; unsafe direct requests require review. Local services
are updated and healthy. [Correction, tests and compatibility boundaries](../reports/meal-forecast-time-consistency-2026-12-06.md)
record 290 frontend tests, 157 backend tests, 14 browser journeys and four installed
checks. This follow-up remains separate from the earlier implementation commit.

## Goal

Implement the user-approved Plan 27: shared simulation/app theme, Forecasts entry
for both research sources, descriptive frozen history and reliable progress/navigation.

## Accepted decisions

Reuse native source/model/request contracts, personal/simulation partitions and
canonical saved URLs. No schema migration, model admission, provider sync change
or new background worker. Dexcom remains CGM-only research. UI rollback is the
public build flag documented in ADR 0036.

## Current repository state

Implementation is local; the user approved a local commit after reviewing it. No
push or production deployment is authorized. Existing
local web/API images have been rebuilt and installed on 3001/8000; both services
reported healthy. The unrelated port 3000 service was not touched.

## Files changed

AppFrame/navigation/layouts; ForecastWorkspace/activity DTO/list; backend activity
router/projections/models; native history summaries; source-aware selection,
Dexcom result navigation/resume, progress and scope guards; local-time/Quick Add
dialogs; OpenAPI/build flag; focused unit/browser tests and validation scripts.
Use the implementation commit diff for the exact list.

## Documentation reviewed/updated

Plans 00/01/03/04/06/08/09/17/19/22–27, ADR 0036/index, responsive architecture,
root README, test catalog/index, actual ledger and implementation report. Existing
scientific/model/data and earlier acceptance ledgers were not promoted.

## Checks completed

Frontend lint, 285 unit tests, typecheck and production build; 249 focused backend
tests; Ruff and reviewed OpenAPI check; 88 authored browser journeys; 11 installed
source/history/navigation smokes and four installed dialog checks. Seven distinct
zero-row schema projections passed and were rechecked after the normalized-child
comparison fix. No live model/paid call or existing health-record read.

## Known failures or blockers

The temporary hosted-account smoke was rejected before execution by automatic
approval review because external account creation/deletion lacked specific
authorization. The safe alternative was GET/limit=0 schema verification. New human
screen-reader/zoom/color and physical-device variants remain separate. The ledger
has 52 PASS / 17 PARTIAL / 1 BLOCKED / 2 NOT_APPLICABLE.

## Remaining risks

Selective history filters can exceed the default eight-read target; a 160-read
ceiling produces an explicit refine-filter error. Worst-case production timing is
unmeasured. Historical missing provenance stays unknown. No hard cancellation or
browser-independent batch completion is promised.

## Next action

Use the app at localhost:3001/forecasts. If specifically approved, run the guarded
single-disposable-owner hosted smoke; do not bypass its earlier rejection. Keep
new human/device acceptance and any operator rollback rehearsal explicit rather
than converting historical passes into new evidence.
