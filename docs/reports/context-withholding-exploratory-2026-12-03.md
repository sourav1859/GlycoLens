# Exploratory input withholding and source readiness

Later qualification follow-up: the retained October intake aggregates establish prior source-wide numeric access for all 649 later-unselected candidates. The inventory's no-new-outcome-read flag did not attest historical non-access. The [qualification decision](context-data-qualification-2026-12-03.md) supersedes that earlier unknown-access finding, records the already-used Manchester archive and authorized Downloads search, and retains zero fresh admissions. The exploratory results below are unchanged.

Date: December 3, 2026 (America/New_York). Status: **DEVELOPMENT DIAGNOSTIC COMPLETED; INDEPENDENT CONFIRMATION BLOCKED**.

The authorized order was: audit data readiness without opening unused outcomes, evaluate withheld/missing inputs on previously used development data, broaden browser evidence, and assess conditional Dexcom contexts. This report records the first, second and fourth items; [device evidence](context-device-readiness-2026-12-03.md) records the third. No weights, calibration, app admission, pilot scope or database schema changed.

## Protocol and population

The checked-in [configuration](../../config/context-withholding-exploratory.json), [runner](../../research/pipelines/run_context_withholding.py) and [input policy](../../research/evaluation/context_withholding.py) freeze metadata before opening the already-used validation role. Stable hash ranking selects at most 20 subjects and two eligible meal windows per subject. Eighteen of the 20 selected subjects had eligible windows: **36 meals, nine variants, 324 completed predictions, zero final failures**. The other two were not replaced. The prepared reader opens the previously used validation role before filtering selected windows; it does not open candidate, reserved or test outcomes.

Each forecast has 24 five-minute target points covering two hours. Native frozen LightGBM uses 24 hours of glucose history; pinned Chronos uses two hours. Context changes are compared within each model. Their different native-history policies prevent attributing the between-model difference solely to model choice. Persistence repeats the last glucose value and has no calibrated uncertainty interval.

- C0 withholds insulin and meal event channels; C1 adds recorded insulin; C2 also supplies carbohydrates under the existing five-minute-delay source policy. No future observed insulin is supplied.
- `C2_sparse25` deterministically withholds approximately one quarter of observed past event bins, using hashes rather than outcomes. This is a bin-level artificial missingness experiment, not a claim about the real missing-event distribution.
- `C2_recent60_missing` withholds observed past insulin/previous-meal event bins in the most recent 60 minutes. Current known meal carbohydrates and CGM remain unchanged.
- Explicit presence masks distinguish unobserved events from observed zero. Redundant `insulin_total` is excluded to prevent leaking withheld insulin. Removing the only observation omits its value channel while retaining its mask.
- No sparse-CGM policy, C3 nutrient accuracy experiment, training, refitting or recalibration is introduced. Full paired protein/fat/fibre data is unavailable here.

The v2 protocol/config SHA-256 is `5945ea718c8dda59e4d2f36e4c12798db513cfbc2e1dd409704c263ca7cd9f3c`. The private retained aggregate-summary SHA-256 is `82798139e0b9b670f5b6bde074f0cbb9011227727656adc118375b20f6e06005`. Frozen runner/helper hashes and config were verified unchanged at delivery. The trusted native artifact loader verifies its manifest anchor; Chronos uses the existing pinned offline cache. Private frozen subject metadata, code snapshots and event predictions/targets remain ignored under `artifacts/evaluation-results/context-withholding-exploratory-v2/`; no participant identifiers or rows are published.

## Observed errors and coverage

Every row below scores the same 36 meals from 18 subjects. MAE, coverage and width are averaged within participant and then across participants. Lower MAE is better. Coverage measures how often observed glucose falls inside the saved lower/upper interval; wider intervals can increase coverage without improving the median prediction.

| Frozen model / regime | MAE mg/dL | Point coverage | Entire curve inside marginal bands | Mean width mg/dL |
|---|---:|---:|---:|---:|
| LightGBM C0 | 35.841 | 70.14% | 16.67% | 96.732 |
| LightGBM C1 | 33.812 | 73.38% | 19.44% | 96.732 |
| LightGBM C2 | 36.151 | 70.14% | 22.22% | 96.732 |
| LightGBM C2 sparse25 | 36.662 | 68.06% | 16.67% | 96.732 |
| LightGBM C2 recent60 missing | 40.878 | 65.05% | 5.56% | 96.732 |
| Chronos C0 | 48.941 | 54.17% | 30.56% | 131.579 |
| Chronos C1 | 47.490 | 55.09% | 27.78% | 121.605 |
| Chronos C2 | 46.363 | 55.32% | 30.56% | 113.748 |
| Persistence | 39.104 | Not calibrated | Not calibrated | Not calibrated |

Chronos bands are q10–q90 estimates; native bands reuse legacy frozen calibration. These measurements do not validate transfer calibration for withheld inputs. “Entire curve” means all 24 observed points lie inside their individual marginal bands; it is not a calibrated simultaneous-curve guarantee. The low observed coverage is a reason to retain the warnings, not to relabel these intervals as validated confidence bands.

Descriptive participant-cluster bootstrap uses seed 20261203 and 20,000 draws, with paired event matching. Delta is later context minus earlier context; negative values favor the added input.

| Within-model contrast | MAE delta mg/dL | Descriptive 95% interval |
|---|---:|---:|
| LightGBM C1 − C0 | −2.028 | [−5.626, 2.071] |
| LightGBM C2 − C1 | 2.338 | [−0.807, 6.076] |
| Chronos C1 − C0 | −1.451 | [−3.707, 0.375] |
| Chronos C2 − C1 | −1.127 | [−2.458, 0.100] |

All four intervals include zero. Added inputs have **not demonstrated an incremental accuracy benefit** in this bounded sample. These intervals are exploratory and are not family-adjusted confirmatory tests under the original six-comparison research family. Recent missing event information worsened LightGBM's descriptive MAE relative to C2 (40.878 versus 36.151), but the artificial masking policy does not establish real-world missingness performance.

## Harness correction and validation

The first v1 exploratory run exposed two harness problems: removing the only event created an invalid empty value channel, and a summary over every regime allowed sparse-regime failures to shrink the complete-context comparison cohort. That run is retained privately and superseded, not silently overwritten. V2 freezes corrected source and protocol before the new run. Own-population summaries and explicit per-model/missingness matched cohorts are now separate. Regression tests cover the empty-channel case, zero-versus-unknown masks, insulin leakage, fixed target/history alignment, interval arithmetic, forbidden role/overlap selection, metadata privacy and sparse failure denominator independence.

Focused research/backend verification: **44 tests passed**, with Python lint/format checks passing. This validates the harness and read-only assessment; it does not make the sample independent. No candidate/test outcomes were reopened merely for delivery, and no new model computations were repeated to refresh documentation.

## Candidate data audit

The existing subject manifest SHA-256 is `e2927b56401bf449bcac03c01910e9dbd0f191efcd25dfb4e8489862b678ee2e`. A [metadata-only audit](../../scripts/research/context_comparison_readiness.py) found 300 selected development IDs and **649 unselected source-qualified candidate IDs**: Loop train/validation/calibration 432/89/90; ReplaceBG 31/3/4. Candidate keys had zero duplicates, invalid time ranges or overlap with selected/reserved source-qualified keys.

All 649 are in publisher training metadata. Thirteen raw IDs recur across source namespaces; this does not prove that they are the same people, or prove that they are different people. Rights, cross-dataset identity/alias evidence and complete outcome-access attestations have not been supplied. Thus **zero subjects are currently qualified for fresh independent confirmation**, which means unqualified, not proven unsuitable. This audit did not read candidate glucose/outcomes, reserve candidates or promote a split. The prepared development projection filters selected source/ID pairs before projecting values, but that code alone cannot attest every earlier access or publisher-model training exposure.

The user has no additional dataset. Existing consumed October cohorts and the available small nutrition study cannot be relabelled fresh. New intended LightGBM C0–C3 profiles need qualified training/selection data, paired nutrient channels, audited/purged subject splits, separate calibration and an untouched confirmation role with a precision justification. P7/P8 remain blocked on those prerequisites.

## Conditional Dexcom C1–C3

Read-only aggregate inspection of the approved local account found 252 imported EGV records, one fast-acting insulin event, one blood-glucose event, zero carbohydrate events and `user_entered_incomplete` event coverage. Counts do not establish 252 usable aligned points, freshness, complete insulin delivery, basal coverage or source-matched meal outcomes.

The new [assessment helper](../../backend/app/services/integrations/dexcom/context_readiness.py) respects existing update/delete normalization, rejects invalid/nonfinite/boolean insulin amounts and **always leaves C1–C3 non-executable**. It is not wired into an API or UI, and does not modify capability or execution admission. One or many entered doses cannot certify complete observation coverage.

Dexcom's [event documentation](https://developer.dexcom.com/docs/swaggerv3/other/geteventsv3) describes manually entered, device-dependent event types; it does not establish a complete basal-delivery stream. Its [sandbox documentation](https://developer.dexcom.com/docs/dexcom/sandbox-data) describes simulated data with limitations for validation. The sandbox is unsuitable for establishing real meal-response accuracy or training an intended clinical model.

Before conditional expansion, require source-matched CGM and timed insulin with units/type/coverage and basal semantics, verified carbohydrate events and matching meal times, full paired nutrients for C3, a source-specific adapter, outcome/leakage checks and independent transfer/calibration evidence. Existing frozen LightGBM C3 remains structurally unsupported by its weights. Personal logged food cannot be treated as observed nutrition consumed by a simulated Dexcom patient. Current Dexcom remains the approved C0 trend; selected food does not change its curve.

## Remaining acceptance

Plan 26 now records **61 PASS / 15 PARTIAL / 6 BLOCKED** and visualization **20 PASS**. CA-P6-007 moves from BLOCKED to PARTIAL because the bounded development diagnostic is complete; broader prespecified regimes, independent replication and calibrated/per-horizon evidence remain. Fresh independent accuracy/calibration, newly trained profiles and Dexcom C1–C3 are not completed. Broader device evidence, provider physical/WAL telemetry, representative eligible-model profiling and complete managed/off-device recovery retain their documented limits. The four user-confirmed human checks remain passed.

For reproduction on a newly authorized consumed-development run only, use the existing pinned research environment and offline caches:

```text
python -m research.pipelines.run_context_withholding --previously-used-development-only --output artifacts/evaluation-results/NEW_PRIVATE_RUN --native-manifest-sha256 TRUSTED_MANIFEST_HASH
```

Set `HF_HUB_OFFLINE=1`. The output must be a new directory under ignored evaluation results. Do not reuse this command for candidate/test outcomes or treat another development run as independent confirmation.
