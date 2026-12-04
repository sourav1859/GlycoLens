# Comparison selection and scale follow-up

Date: December 3, 2026.

## Findings and acceptance criteria

1. Preparing a 48-hour virtual source remounted the comparison review using the selection signature. Model/context choices were local to that component and incorrectly returned to defaults. Preserve these preferences within the existing owner/timezone/workspace scope, while invalidating the old source review, acknowledgement and save key.
2. A read-only aggregate inspection of the approved disposable pilot's latest comparison confirmed three succeeded frozen LightGBM variants, C0–C2, with 288 history readings each and 24 distinct five-minute forecast points from +5 to +120 minutes. They share one origin, glucose history snapshot and model identity. There were no execution errors, nonfinite points, off-grid horizons or reversed intervals. No forecast was executed or database row changed during this inspection. This verifies engineering completion, not accuracy or interval coverage.
3. Hide bands fits median values. Compare bands also fits enabled lower/upper values, which can substantially expand the glucose range and flatten median slopes. Both modes plot the same saved q50 values. Overview adds the last 24 history readings, changing the time support and, under automatic fitting, the glucose range; native LightGBM still received all 288 history readings. It does not rerun the model, replace forecast points, or interpolate additional predictions.
4. Add an explicit glucose-scale lock and plain-language explanation. Keep manual/locked glucose limits through time-focus switches; Fit/Reset or unlocking restores fitting. Continue showing clipping warnings when history or intervals exceed fixed limits. Overview necessarily allocates horizontal space to history, so even with locked glucose limits its forecast segment has a different horizontal width.

## Implementation

`MealForecastSelection` owns the model/context preferences and supplies them to the signature-keyed `ComparisonReview`. The keyed review is retained to invalidate source-specific approvals and prevent late responses from repopulating the new source. Account/timezone/workspace changes still remount the owning scope; preferences are not persisted to shared storage or another account. Source preparation preserves selected meal snapshots and original meal dates.

`ComparisonPanel` offers **Keep glucose scale fixed** and explains automatic scaling. Time-focus changes preserve manual glucose limits. Existing clipping, exact limits, median/interval rendering, patterns, colors, separate model panels and read-only views remain intact. No adapter, model, input policy or admission control changed.

## Verification

- The new source-preparation regression first reproduced the reset failure, then passed after the fix. It verifies retained LightGBM/C0–C2 choices, a new source/start, unchanged meal facts, a discarded old review, a fresh unchecked acknowledgement and no execution request.
- A geometry regression reconstructs every plotted median from the SVG coordinates and active axes for forecast/overview × hidden/compared bands. All 24 saved points per variant agree with the original values; input data stays unchanged.
- A scale-lock regression covers band changes, history focus, clipping, unlock and Fit reset.
- Frontend unit/component suite: **247 PASS** across 34 files. Changed-file ESLint and TypeScript checks pass.
- Production Docker web build passes and the updated local web container is installed on port 3001; the API container was not recreated.
- Focused Playwright comparison/visualization checks: **16 PASS**, including source-preparation retention and scale-lock behavior on desktop and touch viewports. Chart interactions issue no API writes. These use authored fixtures; the saved pilot result was checked separately using read-only database aggregates.
- Final diff whitespace validation passes. No model execution, schema migration, credential change or activation expansion was performed for this follow-up.

Existing Plan 26 scientific, dataset and external recovery limitations remain unchanged. This follow-up does not reopen the user's completed four human checks or convert sensitivity curves into accuracy measurements. Formal core/visual ledgers retain their previous evidence; these regressions are supplemental.
