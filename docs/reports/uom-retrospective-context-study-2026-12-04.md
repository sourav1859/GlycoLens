# Manchester C0–C3 retrospective study

Protocol frozen December 3; completed December 4, 2026. Status: **EXPLORATORY_RETROSPECTIVE_REUSED_DATA**. The user approved this revised research approach after the unopened-data audit. This does not replace the original independent-confirmation protocol or admit models to application forecasting.

## Outcome and interpretation

The study completed **2,097 forecasts: 233 meals × nine configurations**, across **15 participants**, with zero prediction failures. The four separately fitted LightGBM profiles now have real retrospective outcomes; they are research fold models, distinct from the app's frozen event-model diagnostic and the still-unavailable deployable context profiles.

LightGBM C0 has the lowest descriptive participant-macro MAE, **34.66 mg/dL**, compared with persistence **35.37**, LightGBM C3 **35.00**, and Chronos C0 **39.84**. This is not a confirmed winner: the small previously used cohort and earlier project adaptation prevent independent confirmation. Persistence has the largest within-±10 rate among these options, **25.13%**, despite its higher MAE than LightGBM C0. MAE alone does not establish overall quality.

Added information does not reliably improve results. Insulin worsens descriptive C0→C1 MAE for both models. LightGBM C3 improves over its C2 by **3.24 mg/dL**, with a family-adjusted exploratory bootstrap interval below zero; C3 remains worse than C0 on MAE. This contrast is conditional on the frozen features, source assumptions, small cohort and reuse. It does not establish meal causality or a general nutrition benefit. The other five incremental family intervals include zero.

Native Chronos q10–q90 bands cover only **47.3–50.8%** of reference points, far below their nominal 80%. Separately calibrated LightGBM marginal coverage is **77.1–85.3%**, with broad mean widths **119.62–135.65 mg/dL**. These empirical rates on reused data do not validate personal forecasts, guarantee 80% coverage or justify dosing. Whole-curve coverage is substantially different from point coverage.

## Frozen methods and source semantics

- [ADR 0033](../decisions/0033-retrospective-uom-context-study.md), [protocol](../../config/uom-retrospective.json), [runner](../../research/pipelines/run_uom_retrospective.py), [feature/calibration implementation](../../research/evaluation/uom_retrospective.py).
- Pinned Manchester/T1D-UOM V1.0.4 archive SHA-256: `f9725405a0761e4e6f51be7a0ea0a221e58afe8eda96ecedb213998cf382526c`. Release `ea52718b41cd27286df46acf87825555d4ec0463`, DOI [10.5281/zenodo.17361905](https://doi.org/10.5281/zenodo.17361905). Upstream licence is CC BY 4.0; attribution/citation files remain with the private archive. No source measurements or subjects are published here.
- Source attribution: Alsuhaymi, Bilal, Gasca Garcia, Kongdee, Lubasinski, Hood, Paul and Harper, *T1D-UOM – A Longitudinal Multimodal Dataset of Type 1 Diabetes*, [original repository](https://github.com/sharpic/ManchesterCSCoordinatedDiabetesStudy), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). This project derives resampled windows and aggregate model evaluations; the publication does not redistribute the source rows. The retained CFF has placeholder version/DOI fields, so release identity follows the pinned archive/loader rather than copying that placeholder identifier.
- Protocol SHA-256: `bd225dccf41133ecb0661a623a767ca68abf12f98ab5c02d1505c40b17b61b29`.
- Completed private summary SHA-256: `8a512da129873c038a5212055c38bdb47501dbeca0c8168909e407ae2178bef4`.
- Three outer participant folds. Within each fold, six subjects fit/tune, four calibrate and five evaluate. Three inner participant folds select leaves 15/31 by participant-macro MAE; other LightGBM settings stay fixed (160 trees, learning rate .04, min-child samples 100, max-bin 63, L2 1, seed 20261016, two CPU threads). Per-event fitting weights equalize participants. Cross-fold role changes are ordinary cross-validation, not an independent final holdout.
- Metadata hashes assign roles before this run reads clinical values. All 15 have eligible windows; no replacements. Stable hashes cap eligible events at 20 per subject, yielding 233 from 916 eligible meals. No error-based selection. No subject meets the prespecified varied exact-rounded trajectory duplicate rule. This is a limited duplicate screen, not proof of global identity uniqueness.
- Both models use two-hour/24-sample CGM histories, six-hour recorded-insulin lookbacks, a two-hour/24-point horizon and the identical selected events/targets. Chronos stays frozen. LightGBM fits four source-specific feature sets (30/49/51/57 features plus its horizon coordinate). No native MetaboNet schema or artifact is substituted.
- C0 uses glucose and summaries. C1 adds recorded bolus count/sum/last/age/presence and separate basal-kind last raw values/age/presence/counts. C2 adds origin carbohydrate grams. C3 additionally adds protein, fat and fibre; calories/clock/activity are not predictors. These are different representation strategies across models; the study compares complete adapter pipelines, not architecture in isolation.
- Missing observations retain NaN/presence distinctions. A recorded zero remains zero; absent records do not assert no insulin. Ambiguous basal source units (`source_U_or_U_per_hour`) are neither integrated nor continued as a dose. These source-specific observational predictors do not prove delivered insulin exposure. No insulin is recommended.
- Source timestamps are naive; they are not assumed to be account EST or UTC. Glucose mmol/L is converted using 18.0182. The existing loader's day-first parsing and audited window policy are preserved. Nutrients are retrospectively assumed available at origin; actual logging latency is unverified.
- History interpolation is limited to pre-origin data. Target references allow 15-minute internal / five-minute edge interpolation. They are **resampled references, not raw sensor truth**. Later-meal isolation uses retrospective event knowledge, restricting generalization to live forecasting. Prior pretrained Chronos exposure cannot be ruled out.
- Fit/model-selection completes before calibration; all models and calibration radii are frozen before outer predictions. One hash-selected meal per calibration subject supplies errors. The 80% finite-sample rank is `ceil((n+1)*.8)`; n=4 uses the maximum, n<4 yields unavailable intervals. Per-horizon absolute scores and max-over-curve scores form **separate** marginal/whole-curve bands. Four calibration representatives provide weak evidence and no clinical coverage guarantee.
- Packages: Chronos forecasting 2.3.2, checkpoint `amazon/chronos-2@29ec3766d36d6f73f0696f85560a422f50e8498c`; LightGBM 4.6.0; NumPy 2.5.3; scikit-learn 1.7.2; torch 2.14.0. Cached CPU inference only; no download, paid call, source database or provider mutation.
- Source hash freeze covers 11 protocol/code files. Private roles, eligibility, event predictions/targets, inner scores, trained fold weights and radii remain under ignored `artifacts/evaluation-results/uom-retrospective-v1-repaired`. Only allowlisted aggregates are exported to the UI. No deployment artifact manifest is created.

## Population, exclusions and fold checks

Evaluation folds contain 95, 70 and 68 meals, respectively, from five participants each; every selected participant evaluates exactly once. Calibration remains four subjects per fold. The eligible-event distribution is uneven, so primary errors average within participant then across the 15 participants. RMSE is a participant-average meal RMSE, not a pooled point RMSE. Failures would remain in attempted counts and separately reduce scored denominators; in this run all nine options score the same 233 meals/15 participants.

Rejected meal candidates: later meal in horizon 771; no recorded insulin context 454; incomplete target 451; incomplete history 1,281; forecast-contract rejection 11. These are sequential first-rejection reasons, not independent missingness prevalences. The 916 eligible windows are capped, not an independently powered sample. Unknown source aliases, small sample and earlier outcome reuse remain limitations.

The first execution (`uom-retrospective-v1`) stopped before any forecast was scored: Python's statistics helper rejected NumPy booleans. The correction converts prediction/reference arrays to ordinary lists before metric scoring. A regression test covers it. The original directory is retained; the repaired run uses unchanged protocol, events, seeds and hyperparameters and a new frozen code snapshot/output directory. No outcome-driven retuning or new validation claim follows from this mechanical repair.

## Aggregate results

| Configuration | MAE | RMSE | Error 30 min | Error 60 min | Error 120 min | Within +/-10 | Success / failure |
|---|---:|---:|---:|---:|---:|---:|---:|
| chronos_C0 | 39.84 | 45.97 | 28.03 | 45.70 | 54.37 | 22.14% | 233 / 0 |
| chronos_C1 | 42.03 | 48.54 | 29.11 | 47.41 | 58.33 | 21.15% | 233 / 0 |
| chronos_C2 | 40.76 | 47.19 | 28.45 | 46.06 | 56.29 | 22.17% | 233 / 0 |
| chronos_C3 | 39.94 | 46.26 | 27.97 | 44.98 | 55.68 | 22.55% | 233 / 0 |
| lightgbm_C0 | 34.66 | 39.70 | 24.82 | 37.97 | 46.53 | 21.52% | 233 / 0 |
| lightgbm_C1 | 37.57 | 42.77 | 26.44 | 41.28 | 50.64 | 20.34% | 233 / 0 |
| lightgbm_C2 | 38.25 | 43.45 | 26.85 | 42.61 | 51.52 | 19.03% | 233 / 0 |
| lightgbm_C3 | 35.00 | 40.05 | 25.47 | 38.41 | 47.22 | 20.61% | 233 / 0 |
| persistence | 35.37 | 40.61 | 25.43 | 40.06 | 47.19 | 25.13% | 233 / 0 |

Errors in mg/dL; participant-average metrics. All options have 15 scored participants.

| Configuration | Point coverage | Mean width mg/dL | Whole curve in marginal bands | Separate max-curve coverage | Max-curve width mg/dL |
|---|---:|---:|---:|---:|---:|
| chronos_C0 | 47.29% | 72.07 | 16.93% | Unavailable | Unavailable |
| chronos_C1 | 50.47% | 112.46 | 15.15% | Unavailable | Unavailable |
| chronos_C2 | 50.57% | 86.66 | 20.48% | Unavailable | Unavailable |
| chronos_C3 | 50.79% | 78.51 | 21.56% | Unavailable | Unavailable |
| lightgbm_C0 | 79.80% | 120.63 | 40.74% | 78.59% | 193.52 |
| lightgbm_C1 | 77.05% | 119.62 | 35.48% | 69.48% | 177.81 |
| lightgbm_C2 | 77.41% | 121.37 | 41.67% | 64.81% | 169.94 |
| lightgbm_C3 | 85.28% | 135.65 | 50.59% | 84.22% | 200.63 |
| persistence | 81.12% | 124.60 | 47.37% | 76.22% | 192.93 |

All marginal intervals score 233 meals/15 participants. Whole-curve rates average participant meal rates; they are not individual point coverage.

| Incremental contrast | MAE delta mg/dL | Simultaneous family 95% bootstrap interval |
|---|---:|---:|
| chronos_C1_minus_C0 | 2.189 | [-0.435, 5.991] |
| chronos_C2_minus_C1 | -1.272 | [-3.285, 0.018] |
| chronos_C3_minus_C2 | -0.811 | [-2.022, 0.050] |
| lightgbm_C1_minus_C0 | 2.905 | [-0.531, 6.586] |
| lightgbm_C2_minus_C1 | 0.680 | [-1.368, 3.381] |
| lightgbm_C3_minus_C2 | -3.244 | [-6.549, -1.114] |

All contrasts use 233 matched meals/15 participants, 20,000 participant bootstrap draws, seed 20261203 and a six-contrast family. Intervals do not account for prior project adaptation or training-set variation beyond this fitted cross-validation run.

Total run: 122.05 seconds including source eligibility/loading, fits/calibration, inference and paired bootstrap. Sampled process RSS: 0.899 GiB, sampled at fold ends; this is not continuous peak measurement. Folds chose C0/C1/C2/C3 leaves 15/15/15/15, 15/31/31/15 and 15/15/31/15 respectively.

## Validation and UI

The [aggregate receipt](../testing/uom-retrospective-validation.json) independently verifies 11 frozen source hashes, disjoint outer roles, all 2,097 forecast errors and participant means, all 932 LightGBM interval forecasts from retained radii/predictions, and exact public-export parity. Native Chronos bands were scored by the tested runner; raw native endpoints were not retained for separate endpoint recomputation in this execution. This limits that independent consistency receipt; it does not turn native bands into validated intervals.

Focused research checks: **65 PASS**, covering feature withholding, missing-vs-zero, future events, subject isolation/tuning, calibration rank/whole-curve arithmetic, archive allowlisting/hash/traversal, scalar scoring and aggregate privacy, alongside unchanged strict fresh-data/withholding/paired-protocol tests. No authored fixture is presented as clinical evidence.

Delivery checks: **250 frontend tests across 35 files PASS**; focused ESLint, TypeScript and the production Docker web build PASS. Three actual browser journeys PASS (installed Edge, Firefox engine, mobile/touch WebKit emulation): historical-page discovery, displayed cohort/limitations, read-only loading/reload, and no document overflow at 320/390/768/1440 CSS pixels. Synthetic Auth isolates browser tests from managed data. This is not installed-Chrome or physical-phone evidence. Only local web is recreated on port 3001; the original API remains healthy on 8000. Four earlier user-confirmed accessibility checks stay closed.

The final public-file audit checks **934 files**, with zero findings and no missing Docker exclusions. Evidence structure/link validation passes (82 original cases unchanged, 20 visual cases, 69 local links). Diff whitespace checks pass. These are engineering/privacy checks, not scientific admission.

UI: `/demo/research-results` → **View retrospective Manchester evaluation**, or directly `/demo/research-results/retrospective`. The page is read-only and shows errors, intervals, failures, fold counts and paired contrasts. Reading it starts no model computation and does not change saved meal results. Original current-meal curves still have no matching observed outcome.

## What remains

This closes the approved **retrospective** training/evaluation/reporting increment. It does not close fresh independent accuracy or promote intended serving profiles. Remaining work includes qualified/access-audited independent subjects and precision justification; prospective input availability/insulin semantics; independent calibration and distribution-transfer evidence; serving artifact packaging/parity/admission if pursued; expanded missingness regimes; conditional Dexcom C1–C3 source inputs/adapters/outcomes; installed Chrome/physical-device evidence; provider allocated-disk/WAL telemetry and full managed/off-device recovery. The four user-confirmed human checks remain closed. No broader pilot or C4/activity expansion occurred.
