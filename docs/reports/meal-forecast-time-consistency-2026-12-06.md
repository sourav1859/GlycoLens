# Meal forecast time consistency correction

Date: December 6, 2026. Scope: the user-requested correction to the two simulation
meal-detail forecast actions after the Planned/Eaten explanation.

## Problem and decision

The shared selection executor uses `consumed_at` for Eaten (`logged`) simulation
meals and `recorded_at` for Planned meals. The older direct executor always uses
`recorded_at`. Its existing database commit contract also requires that original
time. Changing only the Python origin would fail persistence; changing the meal's
timestamp would corrupt its provenance.

When shared review is available, meal detail now offers that one forecast action
and keeps model selection inside the review. It displays the applicable event time
in the account timezone. The authoritative group preview says **Forecast starts
at**. A fresh review still precedes execution.

The compatibility action remains available when shared review is unavailable and
its start time is correct. A new Eaten request whose consumed time is different,
missing or invalid is blocked before history retrieval, model prediction or writes
with 422 `REVIEW_REQUIRED`, directing the user to shared review. The UI disables
that unsafe fallback and explains its availability. Timestamp comparisons use the
instant, so equivalent UTC/offset representations are accepted.

Matching existing idempotency receipts are returned before the new guard; stale
meal/model receipts still conflict. Saved readers, snapshots, portion scenarios,
actuals, database schema, model inputs/admission and Dexcom CGM-only behavior are
unchanged. Personal-food reuse retains its separately reviewed virtual origin.

## Requirement-to-check mapping

| Requirement | Check |
|---|---|
| One simulation meal forecast entry when shared review is available | MealDetail component test and browser journey; no direct POST |
| Planned meal time / actual Eaten time displayed in account timezone | Both component and browser status cases |
| Unsafe direct fallback cannot compute | Component disabled-action check; backend asserts no history/model/write calls |
| Equal instants and Planned legacy compatibility | Backend UTC/offset and Planned cases; component result navigation |
| Old saved forecast remains immutable/reusable | Existing receipt returns old identity without inference/write |
| Changed revision remains a conflict | Backend stale receipt returns 409 |
| Shared review still uses source-aware authoritative inputs | Existing selection/comparison/Dexcom regressions; preview browser assertion |

## Observed validation

The new tests reproduced the bug before the fix: three backend cases and four
component cases failed. After the correction, all eight new backend cases and all
five component cases passed. The broader focused backend run passed 157 tests;
the reviewed OpenAPI contract matches. Ruff passed for the changed backend files.
The full frontend check passed lint, 290 tests across 41 files, type checking and
production build. All 14 relevant desktop/mobile browser journeys passed, including
the new Planned/Eaten meal-detail cases. Four additional checks against the installed
web image on localhost:3001 passed. Local API/web images were rebuilt and installed;
both services reported healthy on the existing 8000/3001 ports. Port 3000 was not
used by this correction. No manual accessibility or physical-device pass is implied.

Regression sources: [backend guard and receipt tests](../../backend/tests/test_legacy_forecast_origin.py),
[meal-detail component tests](../../frontend/src/features/meal/MealDetail.test.tsx),
[shared-review browser journeys](../../frontend/e2e/meal-forecast-selection.spec.ts).

All fixtures are authored synthetic inputs; model predictions and database access
are mocked. These checks establish execution/timing behavior, not prediction
accuracy, human accessibility acceptance or live cloud persistence. Earlier formal
acceptance ledgers retain their existing qualifications.

After reviewing the installed correction, the user authorized committing and
pushing it to GitHub. No database or provider mutation is part of this correction.
