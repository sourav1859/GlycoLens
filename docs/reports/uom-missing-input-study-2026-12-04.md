# Manchester missing-input stress study

December 4, 2026. Separate exploratory continuation of [the retrospective C0–C3 study](uom-retrospective-context-study-2026-12-04.md), under the user's explicit approval of the recommended next task. This uses previously examined Manchester data and saved fold weights. It is not independent confirmation, model promotion or a change to application forecasting.

## Frozen design and acceptance criteria

[Protocol](../../config/uom-missingness.json), [availability/paired-metric helper](../../research/evaluation/uom_missingness.py), [runner](../../research/pipelines/run_uom_missingness.py), [ADR 0033 continuation](../decisions/0033-retrospective-uom-context-study.md).

The study must preserve the original 233 meals/15 participants, exact targets, source parsing/interpolation, two-hour glucose histories, six-hour insulin lookback and three outer roles. Every selected participant is evaluated once, under the original held-out fold model. No fitting, hyperparameter selection, recalibration, replacement subjects or error-based event selection is allowed. Twelve original LightGBM fold-weight hashes and the parent summary/code hashes are verified before new clinical processing. The new protocol/code hashes are frozen before source parsing. Replaying recorded-context medians must agree with the original saved models within 0.001 mg/dL, otherwise execution stops.

Both models and all C0–C3 levels are evaluated under eight conditions:

| Condition | Availability intervention |
|---|---|
| Recorded context | Preserve the original request |
| Insulin absent | Remove every recorded insulin observation/channel |
| Recent insulin delayed | Remove observations in `(origin − 30 minutes, origin]`; never shift timestamps |
| Sparse insulin | Remove observations when the frozen hash of seed/event/channel/time is even; expected 50%, not exact half per meal |
| Carbs absent | Remove the current carbohydrate descriptor |
| Protein/fat/fibre absent | Remove the three non-carbohydrate descriptors |
| All nutrients absent | Remove all current meal descriptors |
| Delayed insulin + nutrients absent | Combine recent-insulin unavailability with missing meal descriptors |

The sparse mask is independent of recorded values, targets and model errors. Masks are assigned per meal scenario, not as one continuous missingness timeline. These are simulated **availability** interventions; the data does not provide reliable arrival timestamps or measured real-world missingness probabilities. Records left available retain their original value, timestamp and units, including observed zero. Missing insulin is not zero delivered insulin. Missing meal nutrition is not a zero-carbohydrate or zero-fat meal.

Chronos omits unavailable channels from its recorded-event payload. Fixed-schema LightGBM recomputes recorded insulin features after removal; unavailable nutrient values become NaN and their presence fields become zero. No residual nutrient total/derived feature leaks hidden values. The original source-specific feature builder is preserved. Calories/clock/activity are not introduced, and CGM/history are not perturbed in this study.

C0 is an invariance control. Conditions affecting unused descriptors are also unchanged-input controls. Such responses reuse the exact recorded-context median and endpoints; they are counted separately from newly executed calls. This avoids claiming repeated identical calls as new independent observations. Missing-input results are not pooled across models or contexts to manufacture a winner.

## Errors, uncertainty and denominators

There are 64 model/context/availability options and 14,912 attempted evaluation rows (64 × 233). Failed predictions remain failures, with no fabricated errors or bands. Primary scores average meal errors within participant, then participants. Per-option errors and coverage use successful rows; every row shows scored/failure/interval denominators. Each perturbed condition is paired with recorded context within the same model and input level, using identical events/references and reporting unpaired rows explicitly.

All 56 non-observed-vs-observed contrasts belong to one frozen exploratory family. Participant bootstrap uses 20,000 draws, seed 20261204, and quantile tails `0.05/(2×56)` for a simultaneous family interval. Negative MAE change favours the perturbed condition on these data. It does not establish that withholding information is generally useful. These intervals do not undo earlier outcome reuse, account fully for model-training variability or establish prospective statistical/clinical validity.

Chronos returns native q10/q90 estimates for the available request. LightGBM keeps its original observed-context calibration radii and max-curve radius; no outcome-dependent recalibration occurs. This deliberately measures **transfer of the original intervals under incomplete inputs**, without claiming that those regimes are calibrated. Calibration still used only four separate participants per fold in the parent study. Point coverage and all-24-points-inside-marginal-bands coverage are distinct; max-curve-band metrics remain separately recorded privately. Raw lower/upper endpoints are retained privately in this continuation for independent recomputation.

## Actual results

**Completed:** 14,912 scored rows / 64 options / 233 meals / 15 participants, zero prediction failures. There were 8,640 newly executed calls and 6,272 identical-input responses reused. All eight recorded-context model/level replay maximum median differences are exactly zero. Original twelve fold-weight hashes remain unchanged.

Protocol SHA-256: `6f1d347638f17e5cb54b0b54e0bee7871fb206a67bf0bbe188a62ac916530ee0`. Completed private summary SHA-256: `21a4ef58a4b3c97611fa20a2ce8f09a79238f7af4cc7531f2efe69be56ea9d48`. Runner processing time: 544.08 seconds before final artifact serialization/export.

### Main findings

C0 medians and bounds are invariant across every condition. Removing unused nutrient channels from C1/C0 is also invariant. With all nutrients absent, frozen Chronos C2/C3 reconstructs its C1 request; C1 with no insulin reconstructs C0. Independently fitted LightGBM profiles are not expected to match each other when inputs are removed.

Added insulin/nutrition does not show consistent useful effects. For C3, LightGBM MAE falls from 35.00 to 32.73 mg/dL when insulin observations are hidden; Chronos changes from 39.94 to 39.53. Every C3 stress-vs-recorded family interval includes zero. These results do not prove missing inputs help. They are compatible with noisy/confounded recorded context, limited sample precision, representation effects or overfitting; this experiment does not identify the cause.

Two of the 56 exploratory family intervals exclude zero: sparse insulin under LightGBM C1 (delta -1.323; interval [-2.911,-0.024]) and C2 (-1.549; [-3.141,-0.151]). Neither establishes confirmed superiority, reliable insulin response or a reason to discard known records. No regimen/model is retuned or promoted.

Under C3, Chronos point coverage stays near 49-51%, despite changing widths. Removing all nutrients widens its mean band from 78.51 to 112.46 mg/dL while MAE worsens to 42.03. LightGBM C3 widths stay exactly 135.65 mg/dL across conditions, as expected from frozen calibration, while empirical coverage changes. Unchanged width is not evidence of valid calibration under missingness.

### C3 results (primary readable example)

| Model | Condition | MAE mg/dL | Paired change | Point coverage | Whole curve in marginal bands | Mean width mg/dL |
|---|---|---:|---:|---:|---:|---:|
| chronos | Recorded context | 39.94 | Reference | 50.79% | 21.56% | 78.51 |
| chronos | Insulin absent | 39.53 | -0.411 | 50.15% | 21.59% | 76.00 |
| chronos | Recent insulin delayed | 40.05 | 0.107 | 49.76% | 21.11% | 77.15 |
| chronos | Sparse insulin | 40.15 | 0.205 | 50.20% | 21.59% | 78.46 |
| chronos | Carbs absent | 40.14 | 0.196 | 50.89% | 21.59% | 80.09 |
| chronos | Protein/fat/fibre absent | 40.76 | 0.811 | 50.57% | 20.48% | 86.66 |
| chronos | All nutrients absent | 42.03 | 2.083 | 50.47% | 15.15% | 112.46 |
| chronos | Delayed insulin + nutrients absent | 42.33 | 2.389 | 48.59% | 16.41% | 109.03 |
| lightgbm | Recorded context | 35.00 | Reference | 85.28% | 50.59% | 135.65 |
| lightgbm | Insulin absent | 32.73 | -2.270 | 87.11% | 50.19% | 135.65 |
| lightgbm | Recent insulin delayed | 33.43 | -1.572 | 85.96% | 49.74% | 135.65 |
| lightgbm | Sparse insulin | 33.80 | -1.202 | 86.04% | 49.85% | 135.65 |
| lightgbm | Carbs absent | 34.45 | -0.557 | 84.58% | 47.56% | 135.65 |
| lightgbm | Protein/fat/fibre absent | 35.57 | 0.569 | 85.52% | 48.22% | 135.65 |
| lightgbm | All nutrients absent | 34.67 | -0.333 | 85.24% | 46.56% | 135.65 |
| lightgbm | Delayed insulin + nutrients absent | 33.33 | -1.676 | 85.63% | 45.63% | 135.65 |

All options score 233 meals/15 participants and all intervals are available. Tables report participant-average meal metrics, not a pooled point sample.

### Intervention intensity

| C3 condition | Affected meals | Removed insulin observations | Removed nutrient channels |
|---|---:|---:|---:|
| Recorded context | 0 | 0 | 0 |
| Insulin absent | 233 | 1824 | 0 |
| Recent insulin delayed | 134 | 253 | 0 |
| Sparse insulin | 174 | 926 | 0 |
| Carbs absent | 233 | 0 | 233 |
| Protein/fat/fibre absent | 233 | 0 | 699 |
| All nutrients absent | 233 | 0 | 932 |
| Delayed insulin + nutrients absent | 233 | 253 | 932 |

Counts are meal-window observations/channels, not unique clinical events. Overlapping windows can contain the same source record. Sparse removal hides 926 of 1,824 available insulin observations (50.77%) and affects 174 meals; recent-delay removal affects 134 meals. The other delay windows retain their observed response.

### All model/context conditions

| Option | MAE mg/dL | Error 30 min | Error 60 min | Error 120 min | Point coverage | Failures |
|---|---:|---:|---:|---:|---:|---:|
| chronos_C0_carbs_absent | 39.84 | 28.03 | 45.70 | 54.37 | 47.29% | 0 |
| chronos_C0_delay30_nutrition_absent | 39.84 | 28.03 | 45.70 | 54.37 | 47.29% | 0 |
| chronos_C0_insulin_absent | 39.84 | 28.03 | 45.70 | 54.37 | 47.29% | 0 |
| chronos_C0_insulin_delay30 | 39.84 | 28.03 | 45.70 | 54.37 | 47.29% | 0 |
| chronos_C0_insulin_sparse50 | 39.84 | 28.03 | 45.70 | 54.37 | 47.29% | 0 |
| chronos_C0_noncarb_absent | 39.84 | 28.03 | 45.70 | 54.37 | 47.29% | 0 |
| chronos_C0_nutrition_absent | 39.84 | 28.03 | 45.70 | 54.37 | 47.29% | 0 |
| chronos_C0_observed | 39.84 | 28.03 | 45.70 | 54.37 | 47.29% | 0 |
| chronos_C1_carbs_absent | 42.03 | 29.11 | 47.41 | 58.33 | 50.47% | 0 |
| chronos_C1_delay30_nutrition_absent | 42.33 | 29.07 | 47.55 | 58.80 | 48.59% | 0 |
| chronos_C1_insulin_absent | 39.84 | 28.03 | 45.70 | 54.37 | 47.29% | 0 |
| chronos_C1_insulin_delay30 | 42.33 | 29.07 | 47.55 | 58.80 | 48.59% | 0 |
| chronos_C1_insulin_sparse50 | 42.16 | 29.13 | 47.71 | 58.66 | 49.26% | 0 |
| chronos_C1_noncarb_absent | 42.03 | 29.11 | 47.41 | 58.33 | 50.47% | 0 |
| chronos_C1_nutrition_absent | 42.03 | 29.11 | 47.41 | 58.33 | 50.47% | 0 |
| chronos_C1_observed | 42.03 | 29.11 | 47.41 | 58.33 | 50.47% | 0 |
| chronos_C2_carbs_absent | 42.03 | 29.11 | 47.41 | 58.33 | 50.47% | 0 |
| chronos_C2_delay30_nutrition_absent | 42.33 | 29.07 | 47.55 | 58.80 | 48.59% | 0 |
| chronos_C2_insulin_absent | 39.26 | 27.88 | 44.80 | 53.00 | 47.99% | 0 |
| chronos_C2_insulin_delay30 | 41.01 | 28.62 | 46.39 | 56.00 | 49.07% | 0 |
| chronos_C2_insulin_sparse50 | 41.20 | 28.53 | 46.81 | 57.23 | 49.56% | 0 |
| chronos_C2_noncarb_absent | 40.76 | 28.45 | 46.06 | 56.29 | 50.57% | 0 |
| chronos_C2_nutrition_absent | 42.03 | 29.11 | 47.41 | 58.33 | 50.47% | 0 |
| chronos_C2_observed | 40.76 | 28.45 | 46.06 | 56.29 | 50.57% | 0 |
| chronos_C3_carbs_absent | 40.14 | 28.06 | 45.22 | 55.81 | 50.89% | 0 |
| chronos_C3_delay30_nutrition_absent | 42.33 | 29.07 | 47.55 | 58.80 | 48.59% | 0 |
| chronos_C3_insulin_absent | 39.53 | 28.01 | 44.62 | 54.86 | 50.15% | 0 |
| chronos_C3_insulin_delay30 | 40.05 | 28.04 | 45.23 | 55.49 | 49.76% | 0 |
| chronos_C3_insulin_sparse50 | 40.15 | 27.93 | 45.38 | 56.06 | 50.20% | 0 |
| chronos_C3_noncarb_absent | 40.76 | 28.45 | 46.06 | 56.29 | 50.57% | 0 |
| chronos_C3_nutrition_absent | 42.03 | 29.11 | 47.41 | 58.33 | 50.47% | 0 |
| chronos_C3_observed | 39.94 | 27.97 | 44.98 | 55.68 | 50.79% | 0 |
| lightgbm_C0_carbs_absent | 34.66 | 24.82 | 37.97 | 46.53 | 79.80% | 0 |
| lightgbm_C0_delay30_nutrition_absent | 34.66 | 24.82 | 37.97 | 46.53 | 79.80% | 0 |
| lightgbm_C0_insulin_absent | 34.66 | 24.82 | 37.97 | 46.53 | 79.80% | 0 |
| lightgbm_C0_insulin_delay30 | 34.66 | 24.82 | 37.97 | 46.53 | 79.80% | 0 |
| lightgbm_C0_insulin_sparse50 | 34.66 | 24.82 | 37.97 | 46.53 | 79.80% | 0 |
| lightgbm_C0_noncarb_absent | 34.66 | 24.82 | 37.97 | 46.53 | 79.80% | 0 |
| lightgbm_C0_nutrition_absent | 34.66 | 24.82 | 37.97 | 46.53 | 79.80% | 0 |
| lightgbm_C0_observed | 34.66 | 24.82 | 37.97 | 46.53 | 79.80% | 0 |
| lightgbm_C1_carbs_absent | 37.57 | 26.44 | 41.28 | 50.64 | 77.05% | 0 |
| lightgbm_C1_delay30_nutrition_absent | 35.78 | 25.66 | 39.42 | 47.63 | 78.85% | 0 |
| lightgbm_C1_insulin_absent | 34.72 | 25.99 | 37.58 | 45.76 | 79.62% | 0 |
| lightgbm_C1_insulin_delay30 | 35.78 | 25.66 | 39.42 | 47.63 | 78.85% | 0 |
| lightgbm_C1_insulin_sparse50 | 36.24 | 25.90 | 39.59 | 48.65 | 78.26% | 0 |
| lightgbm_C1_noncarb_absent | 37.57 | 26.44 | 41.28 | 50.64 | 77.05% | 0 |
| lightgbm_C1_nutrition_absent | 37.57 | 26.44 | 41.28 | 50.64 | 77.05% | 0 |
| lightgbm_C1_observed | 37.57 | 26.44 | 41.28 | 50.64 | 77.05% | 0 |
| lightgbm_C2_carbs_absent | 37.18 | 26.62 | 41.13 | 50.12 | 78.98% | 0 |
| lightgbm_C2_delay30_nutrition_absent | 35.34 | 26.02 | 38.99 | 47.34 | 80.76% | 0 |
| lightgbm_C2_insulin_absent | 34.64 | 25.29 | 38.06 | 46.62 | 80.68% | 0 |
| lightgbm_C2_insulin_delay30 | 35.95 | 25.47 | 40.05 | 48.06 | 79.67% | 0 |
| lightgbm_C2_insulin_sparse50 | 36.70 | 26.00 | 40.83 | 49.20 | 79.09% | 0 |
| lightgbm_C2_noncarb_absent | 38.25 | 26.85 | 42.61 | 51.52 | 77.41% | 0 |
| lightgbm_C2_nutrition_absent | 37.18 | 26.62 | 41.13 | 50.12 | 78.98% | 0 |
| lightgbm_C2_observed | 38.25 | 26.85 | 42.61 | 51.52 | 77.41% | 0 |
| lightgbm_C3_carbs_absent | 34.45 | 25.09 | 38.04 | 46.37 | 84.58% | 0 |
| lightgbm_C3_delay30_nutrition_absent | 33.33 | 25.33 | 36.07 | 45.24 | 85.63% | 0 |
| lightgbm_C3_insulin_absent | 32.73 | 24.60 | 35.22 | 44.21 | 87.11% | 0 |
| lightgbm_C3_insulin_delay30 | 33.43 | 24.58 | 36.24 | 44.75 | 85.96% | 0 |
| lightgbm_C3_insulin_sparse50 | 33.80 | 24.96 | 36.85 | 45.64 | 86.04% | 0 |
| lightgbm_C3_noncarb_absent | 35.57 | 25.86 | 38.98 | 48.24 | 85.52% | 0 |
| lightgbm_C3_nutrition_absent | 34.67 | 25.38 | 37.94 | 47.38 | 85.24% | 0 |
| lightgbm_C3_observed | 35.00 | 25.47 | 38.41 | 47.22 | 85.28% | 0 |

Exact aggregate values, all 56 paired family intervals and matched counts are in the [published UI data](../../frontend/src/features/context-comparison/uom-missingness-results.json). The [independent aggregate receipt](../testing/uom-missingness-validation.json) recomputes errors and all retained intervals without publishing any trajectories.

## Critical limitations

- All outcomes were already examined in earlier project work. The study extends retrospective sensitivity/robustness evidence; it cannot satisfy the untouched-data gate.
- The parent selection requires usable CGM, some recorded insulin context and complete origin nutrients. This artificial withholding study is conditioned on that cohort. It is not an audit of a naturally missing-data population or proof of complete insulin capture.
- Event recording times are not arrival times. Delayed availability does not simulate physiology or moving the meal/insulin event itself.
- Basal values retain ambiguous raw dose/rate semantics. No dose integration or continuation is inferred. This source-specific experiment does not transfer automatically to Dexcom entered events or another dataset.
- Removing a channel can alter a frozen multivariate model's behaviour. A smaller error under missing inputs does not establish causality, a sensible meal response or a general model improvement.
- Glucose targets remain resampled references; meal availability and later-meal isolation are retrospective. Naive study times are not assigned account timezone. Relative forecast horizons are used.
- Four calibration representatives and 15 evaluated participants provide weak precision/coverage evidence. Wider intervals can raise coverage while reducing usefulness. No clinical safety/dosing claim follows from the results.

## UI and validation

Open `/demo/research-results/retrospective` → **View missing-input evaluation**, or `/demo/research-results/retrospective/missing-inputs`. Select Chronos/LightGBM and C0–C3 to inspect eight conditions using an MAE bar view, compact score/coverage/failure table and expandable horizon/paired intervals. C0 explicitly explains its unchanged-input control. This static aggregate viewer starts no inference and changes no saved scenario, source, pilot or model admission.

Seven new unit tests pass, including cutoff/value invariance, unknown-vs-zero, hidden-nutrient poison, omitted Chronos channels, C0/unused inputs, pairing failures and export privacy. The combined research regression is **72 PASS**. The saved-output validator independently checks all 14,912 retained intervals, point errors, participant averages, original model hashes, C0/reuse identity, lower-context Chronos equivalence and exact public-summary parity. Its receipt is PASS_SAVED_STRESS_CONSISTENCY; all twelve weights remain unchanged and no scored rows fail.

Delivery checks: **252 frontend tests across 36 files PASS**, focused ESLint/TypeScript and production Docker build PASS. Six browser journeys PASS across installed Edge, Firefox engine and mobile WebKit emulation: both research pages, model/context selection including C0, expanded score tables, 320/390/768/1440 CSS-pixel widths and no computation calls. These are automated engine checks, not installed-Chrome or physical-phone evidence. Only local web was recreated on 3001; API 8000 remains healthy and unchanged. The original four user-confirmed human checks stay closed.

Public-file audit: **945 files**, zero findings, no missing Docker exclusions. Evidence/link validation passes with 77 local links, unchanged 82-case core and 20-case visual supplement; focused Python lint/format and whitespace checks pass. Private endpoints, source rows and model weights are excluded from Git, Docker context and Graphify.

## Remaining work

This completes the approved expanded **retrospective artificial input-missingness** increment. Natural missingness/arrival provenance, qualified independent replication, model packaging/admission, prospective accuracy/coverage, conditional Dexcom C1–C3, broader device evidence and outstanding provider/off-device operational checks remain separate. Original core acceptance and the 20-case visualization supplement are not relabelled by this study. The four previously confirmed human checks stay closed.
