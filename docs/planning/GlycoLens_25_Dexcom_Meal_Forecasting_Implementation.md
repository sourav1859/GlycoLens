# Dexcom sandbox forecasting after meal logging

## December 6: unified Forecasts workspace implemented

Plan 27 adds Forecasts entry, compact frozen history, progress and validated saved-result navigation for Dexcom. The saved detail supports explicit resume/reconciliation. C0/CGM-only semantics, native leases/idempotency and C1-C3 non-executable readiness remain intact. [Implementation and actual validation](../reports/unified-forecast-workspace-implementation-2026-12-06.md); [72-case ledger](../testing/unified-forecast-workspace-results.json).

## December 4: Dexcom source readiness implemented

Existing CGM-only trend execution is unchanged. An additive readiness GET and Connections/meal-review panel explain why insulin/nutrition contexts remain blocked, using current owned imported records and account-local times. A completed glucose history does not admit Chronos event contexts or either LightGBM path. [Implementation, validation and remaining gates](../reports/dexcom-context-readiness-2026-12-04.md).


## December 4: provider audit and recovery preparation

Current provider /data/WAL snapshot is verified and local Dexcom key backup passes an authored recovery oracle again. This does not decrypt/refresh stored tokens, prove all historical key coverage, provide an off-device copy or enable any new Dexcom context. Physical snapshot freshness must be rechecked before retained operations. Full project recovery and deletion/session reconciliation remain required. [Evidence and next prerequisites](../reports/provider-recovery-readiness-2026-12-04.md).

## December 4: local engineering hardening delivered

A strict draft source-evidence contract and synthetic tests prepare future C1-C3 checks: aware occurrence/availability times, source/person identity, separate bolus U/basal-rate U/h, reviewed coverage and same-origin nutrients. It is not a connector/API/adapter change: every context remains non-executable in this assessment, and current sandbox remains C0 only. No source assertions become eligibility merely by carrying a hash or verification flag. [Evidence and remaining work](../reports/context-local-hardening-2026-12-04.md).

## December 3: conditional context readiness assessed without activation

Read-only imported aggregates contain 252 EGVs, one fast-acting insulin event, one blood-glucose event and no carbohydrates, with entered/incomplete event coverage. These counts prove neither usable alignment/freshness nor complete basal/insulin/nutrition or matched outcomes. A tested assessment-only helper respects updates/deletes and leaves C1–C3 non-executable; it is not an API/UI or admission change. Source-specific adapters, coverage semantics, paired nutrients and independent transfer/calibration evidence remain prerequisites. Existing Dexcom stays the one-account C0 CGM-only trend and frozen native C3 stays structurally unsupported. [Detailed readiness findings](../reports/context-withholding-exploratory-2026-12-03.md#conditional-dexcom-c1c3).

## December 3: research comparison implementation

Terminology clarification: the original project specification calls glucose-only input C0; historical Plan 25 “C1” identifiers/records are preserved as legacy names. The new C0–C3 comparison is virtual-only. Existing Dexcom execution, its one-account exception, and the unavailable native Dexcom options are not expanded by Plan 26. [Plan 26](GlycoLens_26_Context_Ablation_Comparison_Implementation.md) core engineering is implemented: owned saved C0–C3 virtual research comparisons, frozen LightGBM C0–C2 diagnostics, sequential recovery and persistent result views. [Actual evidence](../reports/context-comparison-implementation-2026-12-03.md) and the [82-case ledger](../testing/context-comparison-results.json) separate complete/partial/blocked/unrun variants. The separately approved local comparison pilot is enabled for the existing single disposable account; the shipped template stays default-off. Chronos C0–C3 and frozen LightGBM C0–C2 are offered only for virtual research. Human accessibility and off-device recovery remain pending under the explicit exception; newly trained profiles stay unavailable. Qualified new-profile data, independent calibration/accuracy, human accessibility and off-device recovery remain pending.

## December 3: account-local forecast times and truthful readiness

December 3 history-button follow-up: the Connections page presents **Saved sandbox trends** as a filled teal button. Each entry in the saved history now has its own **View result** button beside the account-local date and status; unfinished/failed entries offer **View status**. The responsive rows preserve the existing owned detail route and load saved data without rerunning inference. This is a visual discoverability change; saved results and model behavior are unchanged.

December 3 sync follow-up: all current saved accounts now use `America/New_York` after the user-authorized update of the sole UTC disposable test preference. Stored meal/glucose instants are preserved. A repeat-sync bug omitted the UTC suffix on `lastSyncTime`; this is repaired and installed locally with backend/UI regressions passing. During diagnosis, changes exceeding the 48-hour window required same-sandbox-user consent/reconnect and a fresh bounded import. The user subsequently completed that flow; a read-only aggregate check confirmed one succeeded request and one stored prediction. The source-age rule, model capability, pilot scope and formal gates are unchanged. See [sync repair and recovery evidence](../reports/dexcom-meal-forecast-implementation-2026-12-01.md#december-3-repeat-sync-repair-and-test-account-timezone-update).

The user chose the saved account timezone for forecast UI, matching meal-day grouping across devices. Review, source choices, simulation starts, Dexcom charts/tables and saved trend/request history now use that timezone consistently. Virtual starts are prefilled from the source and edited as local date/time; conversion to UTC rejects missing/repeated clock-change times instead of guessing. Stored/API timestamps, original meals and glucose, source-time policy and server history/five-minute checks are unchanged.

Complete-but-stale Dexcom history is distinguished from missing/invalid samples, with a link to manual sync and an explanation that availability refresh does not import readings. The existing one-account Chronos pilot remains enabled under the December 1 exception. Selected food does not influence its CGM-only curve: 24 five-minute future points cover two hours after the latest eligible source reading. The 48-hour age rule, conditional LightGBM/meal-response work and partial formal/human/recovery gates remain unchanged. See [UI validation evidence](../reports/dexcom-meal-forecast-implementation-2026-12-01.md#december-3-account-time-and-readiness-clarity).

Date: November 30, 2026 (America/New_York).
Status: **ONE-ACCOUNT LOCAL PILOT ENABLED BY EXPLICIT EXCEPTION; FORMAL ACCEPTANCE PARTIAL**.

December 1 approved local activation: the user explicitly approved enabling Chronos CGM-only trends for the existing single disposable account while human accessibility and off-device/full recovery remain pending. At 16:58 UTC, only the API worker was recreated; both execution controls are enabled and the allowlist remains exactly one account. Deployed checks report Chronos available with 24/24 aligned samples; a separate transient tagged Auth owner outside the allowlist receives 403 for capabilities and execution, then is deleted. LightGBM stays blocked. Meals are associated context and do not change the curve. The ledger is **57 PASS / 3 PARTIAL / 12 NOT_RUN**: normal runtime readiness is OBS, and the formal authored rollout case is partial. This local exception does not waive formal acceptance or authorize public/personal-CGM release. See [activation evidence](../reports/dexcom-meal-forecast-implementation-2026-12-01.md#approved-single-account-local-pilot).

Initial December 1 checkpoint, before the later activation exception: the user authorized core implementation. E0 contracts are frozen; E1-E6 code, managed-dev schema, typed APIs, meal review and history are implemented. Automated evidence does not close every required variant. E7 activation remains disabled; conditional L-CGM/M0 are unstarted. See the [implementation report](../reports/dexcom-meal-forecast-implementation-2026-12-01.md).

This expands Plan 24's conditional C0/L0 work after the user's request to plan
forecasting for connected test accounts. Implementation preserves the existing connector, legacy model defaults, weights and calibration, and adds a separate default-off execution flag. Previous acceptance ledgers are unchanged. The new ledger records actual outcomes; NOT_RUN is never inherited as PASS. See the [test catalog](../testing/dexcom-meal-forecast-test-cases.md),
[result ledger](../testing/dexcom-meal-forecast-results.json) and
[accepted ADR 0031](../decisions/0031-source-aware-sandbox-forecasting.md).

## 1. Recommendation and honest delivery boundary

Deliver a source-aware **Chronos glucose trend** after saving/selecting meals.
Show a model selector containing explicit availability and reasons. Add a separate
**CGM-only LightGBM** option only when a matching trusted artifact is available.
Keep the current event-based LightGBM bundle unavailable for Dexcom. A model that
uses dinner composition to estimate dinner effects is a separate research milestone.

| Option | Feasibility from current code | Meal nutrients used by model | Proposed release |
|---|---|---|---|
| Chronos, CGM-only trend | Existing research request/adapter support target-only input; new app executor/response needed | No; meals are associated context | Core E0-E7, after gates pass |
| Current Chronos C3 meal configuration | App builder requires simulator insulin; existing meal-sensitivity diagnostic failed | Nutrient channels supplied, useful response not demonstrated | Keep current virtual path; no new Dexcom meal-response claim |
| Current native LightGBM, 24h/events | Serving manifest, feature order, insulin semantics and calibration fixed to reviewed simulator recipe | Current carbohydrates only | Unavailable for Dexcom; no relabeling or invented insulin |
| New or already eligible CGM-only LightGBM artifact | Research extractor supports profile=cgm and 2/6/12/24h histories; serving/export currently fixed to events/24h | No | Conditional L-CGM |
| Meal-conditioned model with useful dinner/portion response | Requires a suitable input representation and independent evidence | Declared by a new reviewed model contract | Conditional M0; duration not promised |

Core completion provides a genuine model-executed CGM trend and durable results.
It **does not complete the user's broader meal-impact objective**: C1 trend outputs
do not change when dinner portions change while glucose history remains fixed.
UI must say this before execution and on saved results. No default fallback from
an unavailable selected model is allowed. Chronos remains the existing model-family
default; legacy simulator forecasts retain their exact contracts.

## 2. Verified baseline and affected files

The connected tagged account imported 264 glucose readings/two events. The last
read-only audit found Chronos 1/24 and LightGBM 2/288 exact grid matches. One of 263
adjacent pairs is drawn by the chart's equality predicate; 258 intervals are within
five seconds of five minutes, but two exceed 5m30s and one is about an hour. These
are exploratory provider observations, not formal fixtures or accuracy evidence.

Existing audit checks passed: 119 focused backend tests, 15 frontend tests and seven
independently authored contract/timing oracles. They remain baseline evidence and
do not pass any proposed Plan 25 case. No further inference is needed to draft this plan.

| Area | Current files to reuse/change | Required work |
|---|---|---|
| Meal creation and slots | `frontend/src/features/meal/MealComposer.tsx`, `MealCalendar.tsx`, `MealHistory.tsx`, `MealDetail.tsx`; `backend/app/api/meals.py` | Keep dinner/planned/eaten semantics; neutral after-save forecast wording; reuse server-resolved snapshots |
| Shared review | `frontend/src/features/forecast/MealForecastSelection.tsx`; `features/integrations/DexcomSandbox.tsx` | Explicit glucose context, model option, source origin, quality/age and renewed confirmation |
| Transport | `frontend/src/lib/application-api.ts`; `backend/app/api/integrations.py` | Typed new endpoints; existing loopback origin/session controls |
| Provider context | `backend/app/services/integrations/dexcom/{service,normalization,security}.py` | Preserve raw data; add versioned prepared inference context and capabilities |
| Inference | `backend/app/services/inference/{application,registry,selections,lightgbm_bundle,tabular_context}.py` | Add source-specific builders/registry entries; preserve all simulator guards |
| Research adapters | `research/models/adapters/{base,chronos2,metabonet_tabular,converters}.py` | Reuse regular-series/C1 support; no fitting during requests |
| Response/history | `backend/app/models/forecast.py`; forecast renderers/history | Separate v3 sandbox result with explicit source/time/model semantics |
| Database/privacy | Existing Dexcom/selection migrations and privacy export/delete | New additive owned tables/RPC; export/cascade and capacity guards |
| Artifacts | `scripts/dev/export_lightgbm_bundle.py`, native bundle loader | Optional new profile-specific exporter/manifest/calibration; no events-to-CGM profile switch |

The audit used the ACTIVE code graph for relationships, verified conclusions in
source and inspected migration SQL directly because the optional SQL graph parser
is absent. No ignored provider dataset, secrets or weights were scanned.

## 3. Requirements

| ID | Acceptance requirement |
|---|---|
| F01 | Verified active app session, tagged allowlisted owner and owned sandbox connection |
| F02 | Save/select dinner entries, slot or day; authoritative portions/revisions and dynamic totals |
| F03 | Explicit hypothetical source-time origin; preserve actual meal dates and personal totals |
| F04 | Versioned past-only quality/alignment policy; no hidden interpolation or future-origin samples |
| F05 | Raw-time chart shows isolated observations/jitter and preserves real gaps/censoring |
| F06 | Source/model/config-specific capabilities, truthful blockers and no silent fallback |
| F07 | Chronos C1 uses only glucose; meals remain metadata and shared-input groups share one prediction |
| F08 | Versioned typed inputs/results and immutable model/preprocessing identities; old contracts preserved |
| F09 | Immutable context/meal capture with availability, source generation/revision and reproducible digests |
| F10 | Atomic idempotency, claims/leases, model lock and late-result source/meal checks |
| F11 | Durable owned history, export, disconnect retention and hard-account-delete cascade |
| F12 | Shared capacity reserve, strict byte/count/compute admission and privacy-safe logs |
| F13 | Default-off execution flag, stable feature-off reads and generation-aware rollback |
| F14 | Accessible desktop/mobile UX with loading, error, stale-review and recovery states |
| F15 | Independent authored formal fixtures; provider observations and model accuracy kept separate |
| F16 | Optional CGM-only native artifact matches training features, history, digest and calibration |
| F17 | Meal effects require sensitivity plus untouched permitted matching-outcome evidence |
| F18 | No production/personal-source promotion, dosing feature or changed old simulator behavior |

## 4. Proposed time, preprocessing and model policies

E0 freezes these engineering contracts for the bounded core implementation. They are not clinical thresholds. The values below are implemented; current tests and unrun variants are recorded separately.

### Source time and meals

- First release supports `latest_available_source` only. Pin the latest exact CGM
  observation at/before capture as origin, plus connection generation/revision.
  Require explicit hypothetical-source confirmation; preserve dinner's original
  recorded/consumed timestamps in meal facts. Never silently use dinner time as
  source time. Actual-time/future-meal forecasting returns an unsupported-mode error.
- Show source origin, capture time and source age everywhere. Frozen retrospective
  admission ceiling is 48h source age; older sources require sync/review. This is
  an operational scenario limit, not a near-live or medical freshness guarantee.
- For C1 all selected meal groups at the same source/model input share one curve
  and one inference call within the request. Combined/independent interpretations
  still retain different food grouping/totals; neither chains predictions into later meals.
- Unknown nutrient values stay unknown. They do not block C1 if the saved meal is
  otherwise valid, because C1 does not consume nutrition. A future meal-conditioned
  option must declare and enforce its own required nutrients.

### Alignment candidate: `dexcom_cgm_alignment_v1`

1. Keep provider UTC timestamps, IDs/versions, imported/first-seen times and quality
   unchanged. Select only records known by capture and source observations <= origin.
2. Construct 24 five-minute model slots ending at the actual source origin for Chronos.
   A future native option uses its manifest's trained history length, not an arbitrary
   length selected to make current data pass.
3. Frozen matching tolerance is +/-30 seconds, inclusive. Require exactly one
   eligible exact-quality observation in each slot's tolerance window. Preserve raw
   time, model time and signed offset in the frozen context. Multiple candidates,
   duplicate source identities or empty slots reject admission. No point is reused.
4. Some past-slot matches may be slightly later than that slot's nominal time;
   every raw observation must still be <= the actual forecast origin and available
   by the declared capture cutoff. This is explicit alignment, never prospective
   evidence at an earlier decision time. No averaging, interpolation, forward-fill,
   censor-to-value conversion or long-gap filling is included.
5. Hash policy ID/parameters and original/canonical inputs. Existing strict review-v1
   snapshots retain their original meaning. A changed policy requires a new preview,
   identity, tests and confirmation; never reinterpret an old saved forecast.

The raw chart is independent: draw exact-quality observations at raw times, including
isolated point markers; frozen line rule is 0 < interval <=330s. Break longer gaps
and mark censored/missing readings separately. Test 330s boundaries. This display
rule must never be called to construct model input. Bound responsive chart height.

### Model/output contract

- Proposed option `chronos_dexcom_trend_v1`: 24 samples, five-minute cadence,
  24 forecast endpoints (+5 to +120m), context=cgm_only, meal_inputs_used=false.
  Reuse the pinned local Chronos revision; no remote model switch or new training.
- Model quantiles are model quantiles, not verified personal or clinical coverage.
  The native events artifact's old calibration must not be reused for C1/new domains.
- Proposed v3 result includes provider/environment/data_kind, origin/capture/lag,
  source generation/revision, raw/canonical history provenance, option/model/feature/
  preprocessing identity, input digest, purpose=glucose_trend, meal_inputs_used,
  associated meal groups, endpoints/quantiles and limitations. Validate finite ordered
  outputs. Keep v1/v2 validators and renderers unchanged rather than weaken their C3 rules.
- Capabilities separate loader availability, context readiness and meal-response
  evidence. Show unavailable native options with reasons. Never enable a model
  because there are merely enough records in the table.

## 5. API, storage and operations design

The following endpoints and tables exist in the controlled development implementation. New execution is default-off, with the explicit December 1 exception for the existing single local pilot account. Preview persists/reuses one immutable context only after both execution controls permit it. Create submits its context_id, reviewed digest and saved-meal references; the server rechecks current facts.

Under `/api/v1/integrations/dexcom/sandbox` add:

| Operation | Proposed suffix | Purpose |
|---|---|---|
| GET | `/forecast-capabilities` | Per-option availability, required inputs, blockers, limits and purpose |
| POST | `/forecast-previews` | Resolve owned saved meals, pin source/config, prepare context and return authoritative digest |
| POST | `/forecast-requests` | Persist confirmed preview with idempotency key; never trust submitted food/history totals |
| GET | `/forecast-requests` and `/forecast-requests/{id}` | Owned paginated status/history and frozen results |
| POST | `/forecast-requests/{id}/execute` | Claim one request, reuse shared C1 input, validate and commit durable result |

Proposed authenticated frontend history/detail routes are
`/research/dexcom/forecast-requests` and `/research/dexcom/forecast-requests/{id}`.
They carry an explicit sandbox research label and do not populate personal glucose
or the existing demo-only forecast history. Reuse the integration API origin routing.

Keep the old untyped `/execute` stub denied; no backward-compatible caller can
accidentally gain execution. Requests contain meal IDs/revisions, model option,
source-time mode and reviewed digest, never tokens or client-authored CGM arrays.
Capability reads may explain unavailable options; all mutations enforce allowlist,
active session, ownership, exact configured origin and the separate execution flag.

Additive proposed tables: `sandbox_forecast_contexts`, `sandbox_forecast_requests`,
`sandbox_forecast_groups`, `sandbox_forecast_predictions`. Share one immutable
glucose context and one C1 prediction across identical groups within a request.
Bind owner/connection with composite foreign keys, source generation/revision,
meal revision membership and immutable input/config hashes. Keep mutation state
separate from frozen inputs. Use owned SELECT RLS; no browser write grants. Narrow
service-only RPC operations recheck the exact managed Auth session and owner.
Do not add a fake simulator source, meal or insulin row to use an old RPC.

Add a service-only `private.sandbox_forecast_control` singleton with enabled state
and execution epoch. Default it off and rotate the epoch on each disable/enable
transition. Pin the epoch at preview/claim and recheck it atomically at finish.
The server environment flag and durable control must both permit execution.
An off-then-on toggle cannot revive an older attempt even when the connection's
own generation did not change. RLS/no browser grants protect the control; only
reviewed operator/server mutations may change it, never user profile metadata.

Suggested request states: READY, RUNNING, SUCCEEDED, FAILED_RETRYABLE, FAILED_FINAL,
INVALIDATED. Claim/finish use row locks, attempt IDs and CAS. Recheck current meal
revisions, connection generation and option identity at commit. An old completed
result remains readable; changed source/meal prevents a new or late execution.
Same idempotency key+same fingerprint returns the same request; different fingerprint
returns 409. A disconnected/disabled source must not admit pending work.
Guarantee single-flight admission and at-most-one committed result, not exactly-once
physical computation across a process crash. A reconciled new attempt may safely
recompute a pure prediction; stale attempts still cannot overwrite or double-commit.
Authenticated owners may read/export their retained results after pilot removal
or execution disable; that read permission never grants a new claim.

Frozen pilot caps: 50 meal references, 10 groups/request, five requests and 20
groups/owner, five shared contexts/owner, context <=128 KiB, meal input <=256 KiB/
request and output <=64 KiB/prediction. Reject oversize with an explained limit;
do not truncate portions. Count stored input/results/index costs and pending
reservations against the existing 100 MB reserve/400 MB logical operating limit.
Remeasure managed-provider physical/WAL headroom; the earlier ~16.4 MB logical
headroom is a dated pre-pilot observation, not guaranteed current capacity.

Reuse the shared model lock; the first rollout uses the existing single API worker.
Use durable single-flight claims even across accidental concurrent processes.
The authored offline profile measured cold/warm latency and true process RSS. The frozen single-worker policy has a 180s soft compute/commit ceiling, 300s durable lease and 2 GiB sampled process-RSS ceiling. Pinned Chronos weights are shared with the legacy adapter cache, not duplicated. Resource limits reject success; they do not kill computation or establish physical host capacity.
HTTP timeout does not terminate synchronous inference: record running state, require
status reconciliation and reject late commits. A hung model may require an operator
restart; a hard compute deadline would need a supervised child process within the
monolith. Do not promise cancellation or blindly start another model call after a
client timeout. No new hosted queue, paid service or multi-worker rollout is proposed.

Proposed execution flag `GLYCOLENS_DEXCOM_FORECAST_ENABLED=false` is separate from
connector enablement and any native-C1 artifact flag. Disabling it stops new claims
and invalidates in-flight execution generations; it does not disconnect OAuth or
erase imported records/history. Preserve account exports and add owned deletion
cascades. Never use schema drops or original meal/catalog deletion for rollback.
Rollback first disables durable control and rotates its epoch, then sets the
environment flag false and recreates the worker. If storage is unavailable, stop
workers and keep execution off; do not claim durable invalidation before it can
be reconciled. Re-enable rotates the epoch again. An HTTP cache or environment
toggle alone is insufficient protection against off/on races.

## 6. Phased implementation and exit gates

Estimates are provisional focused engineering days, not measured effort or dates.
Core total is approximately **6-12 days** after E0 resolves its decisions. This
supersedes Plan 24's smaller provisional C0 estimate for this expanded end-to-end
delivery. Dataset access, independent research and operational blockers add time.

| Phase | Estimate/dependencies | Deliverables | Exit gate and tests |
|---|---|---|---|
| E0: freeze capability/contracts | 0.5-1d; current audit | Proposed ADR review; exact C1 purpose, source-time/alignment parameters, option/error/v3 schema, fixtures, retention/resource and scope decisions | No unresolved assumption can silently fabricate insulin or meal effects; DF-E0-001..006 |
| E1: timing/readiness/chart | 1-2d; E0 | Pure versioned alignment module, raw point/gap chart, per-model missing-bin diagnostics and source lag | Authored boundary/quality/cutoff oracles pass; no bridge across long gaps; DF-E1-001..010 |
| E2: storage/API isolation | 1-2d; E0 | Reviewed forward migration, contexts/requests/groups/predictions, RLS/RPC, preview/create/read routes, export/delete and byte reservations | Exact managed-dev guard, two-owner/RLS and aggregate preservation/capacity checks; DF-E2-001..008 |
| E3: Chronos C1 executor | 1-2d; E1/E2 | Source-specific builder, option identity, pinned adapter, one shared computation, validated v3 output and durable claims/finish | Stubbed formal journey plus bounded authored-input real-model contract checks; timeout/concurrency/profile evidence; DF-E3-001..010 |
| E4: meal-to-forecast UX | 1-2d; E1-E3 | Neutral after-save review; per-entry/dinner/day dynamic selection; explicit source/model/time, C1 limitation and Run/retry states | Authoritative amounts and confirmation resets; desktop/mobile/keyboard paths; DF-E4-001..010 |
| E5: results/history | 0.5-1d; E2-E4 | Owned request/status/results routes, source-time chart, associated meal facts, prediction-sharing explanation and v3 history/export | Reload/replay, account switch, old v1/v2 compatibility and immutable provenance; DF-E5-001..006 |
| E6: integrated/nonfunctional | 0.5-1d; E0-E5 | Independent authored end-to-end fixtures, API snapshot, privacy/security/resource/accessibility regressions | No cross-owner effect, secret exposure or old simulator drift; failures and unrun variants remain explicit; DF-E6-001..006 |
| E7: controlled rollout/recovery | 0.5-1d; E6 | Default-off build; verify backup/headroom/workers; one scoped test owner; rollback/restart rehearsal; separate provider observation checklist | All core hard gates before general activation; explicit December 1 exception permits only the existing one-account local pilot with human/off-device checks pending; no public/real-person promotion; DF-E7-001..004 |

### Conditional L-CGM: optional LightGBM trend option

1. Inventory existing experiment metadata/rights and feature identities without
   scanning private datasets/weights. The research feature extractor supports C1;
   this does not establish that a trusted compatible serving artifact exists.
2. If an eligible frozen C1 artifact exists, build a separate native bundle/exporter
   with the exact profile/history/features and fresh appropriate calibration identity.
   Otherwise use a separately frozen permitted-data training/calibration/evaluation
   protocol; no new training, download or research scope is implied by this draft.
3. Keep split provenance and used cohorts explicit. Never reopen consumed primary/
   PEDAP tests for tuning or label a reused outcome set independent. Keep the events
   bundle unchanged. No setting profile=cgm on events-trained weights.
4. Add a distinct registry option, manifest-driven history requirements and matching
   v3 renderer. Compare prediction shapes, native export parity, persistence baseline,
   interval meaning, resource use and source-domain limitations.
5. Enable for the same scoped owners only after DF-LC-001..006 and reviewed transfer
   evidence. Approximately 2-5 additional engineering days if a suitable artifact is
   already available; otherwise research duration depends on data/protocol readiness.

### Conditional M0: actual meal-response capability

Freeze a model/configuration that actually consumes the declared meal features;
verify independently authored dose/portion/input contrasts and repeated baselines.
The current Chronos C3 failure is a baseline finding, not waived by this plan.
Nonzero prediction change alone is insufficient. Require a separately predeclared
matching-outcome protocol, permitted untouched data and participant/time leakage
controls. Compare persistence and C1 trends, trajectory/+30/+60/+120 errors,
uncertainty coverage/width, failures, strata and participant-level uncertainty.
Freeze minimum sample sizes, improvement/equivalence criteria and uncertainty
decision rules before viewing outcomes; missing evidence remains inconclusive.
Do not force monotonic food effects without a justified contract. Only after
DF-M0-001..006 and evidence review may a meal-conditioned option use an appropriate
name. No duration, clinical accuracy, dosing or genuine personal-CGM release is promised.

## 7. Test and validation execution policy

The linked catalog contains **72 new cases: 60 core, six L-CGM and six M0**.
Every described variant must pass for a case PASS. Baseline passes are not inherited; existing regressions were rerun. The new ledger contains actual PASS/PARTIAL/NOT_RUN results. Preserve Plan 23/24 ledgers unchanged.

Suggested new test locations: `backend/tests/test_dexcom_forecasting.py`,
`backend/tests/test_dexcom_forecast_alignment.py`,
`frontend/src/features/integrations/DexcomForecastReview.test.tsx`,
`frontend/e2e/dexcom-forecasting.spec.ts`, `tests/sql/dexcom_forecasting.sql`, and
`scripts/validation/validate_dexcom_forecasting.py`. Create them during implementation,
not as documentation-only placeholder tests that merely mirror code. The implementation report identifies the created runners and the remaining unrun integration/manual variants.

Validation ladder:

1. Pure authored alignment/meal/context/result oracles; deterministic stub adapter.
2. Authenticated API, RLS/RPC transaction+rollback and export/delete fixtures with
   exact managed-development target guards and at most two tagged disposable owners.
   Protect the existing live pilot; no blanket cleanup or hosted reset.
3. Focused frontend tests and desktop/mobile Playwright using authored API fixtures.
   Human screen-reader, 200% zoom and keyboard review are separate manual results.
4. Bounded real Chronos run on independently authored inputs; capture model/config/
   digest, finite ordered endpoints, repeat tolerance, latency and peak process RSS.
   No numerical-accuracy claim is obtained from a contract smoke or fake adapter.
5. Required API snapshot, typecheck/lint/build, scoped Python quality checks and
   legacy simulator/meal/privacy regression. Broaden only for changed behavior.
6. Capacity/concurrency/timeout/restart/rollback receipts and original aggregate
   meal/forecast preservation. Existing rows never appear in test output.
7. Optional real Dexcom exploration after core admission: observe log dinner ->
   source review -> trend -> reload/history under one owner. Record OBS outcomes
   separately; never turn captured data into fixtures, training, calibration or
   algorithm accuracy validation. Insufficient provider history is a valid blocked
   observation, not permission to synthesize missing values.

For each run record commit/build and environment, exact command, authored fixture/
run ID, expected/observed, all variants, cleanup and sanitized evidence path.
Use PASS/PARTIAL/FAIL/BLOCKED/NOT_RUN accurately. Core may finish with L-CGM/M0
unstarted, but that outcome must be described as a trend workflow, not completed
meal-impact forecasting. Existing off-device/physical/headroom/human operational
acceptance remains open until separately evidenced; no flag or secret was changed here.

## 8. Documentation impact and references

Reviewed planning 00/01/02/03/04/05/06/07/08/09/10/17/18/19/23/24 and the relevant model,
integration, meal and privacy contracts. Add proposed-plan cross-links to these
files and root README; retain their current implementation/acceptance statements.
Plan 07's literature conclusions need no changed claim:
no model ranking, validated scientific result or approved project scope changes.
ADR 0030 remains accepted for the connector; ADR 0031 records the bounded default-off core plus the later explicit one-account local activation exception; no broader activation is authorized.

- [Dinner audit in Plan 24](GlycoLens_24_Dexcom_Sandbox_Integration.md#dinner-to-forecast-code-audit-after-the-first-provider-import)
- [Existing meal-response diagnostic](../reports/meal-response-sensitivity-2026-11-12.md)
- [Meal-response validation protocol](../testing/meal-response-validation-protocol.md)
- [CGM-only versus events research features](../../research/models/adapters/metabonet_tabular.py)
- [Current fixed native serving bundle](../../backend/app/services/inference/lightgbm_bundle.py)
- [Current application C3 builder](../../backend/app/services/inference/application.py)
- [Current v2 response restrictions](../../backend/app/models/forecast.py)
- [Dexcom sandbox restrictions](https://developer.dexcom.com/docs/dexcom/sandbox-data): development exploration is separate from formal validation/training; simulated data may change.
- [Official Chronos repository](https://github.com/amazon-science/chronos-forecasting): univariate support establishes technical feasibility, not glucose accuracy or useful meal response.

Primary web references checked November 30, 2026. Local pinned versions and
identities remain the implementation authority; no package upgrade is proposed.


## Initial December 1 delivery checkpoint (superseded by the continuation above)

Core software is installed locally and additive migrations 20261201050156/20261201051334 are applied to the dedicated development project. The second is a forward timestamp-instant comparison fix; applied migration bodies remain immutable. The original five meals/four forecasts retain their checksums. The prepared account and imported 266 records are preserved.

Committed cross-transaction claim contention was rejected by automatic approval review because it would temporarily enable durable execution control. No setup ran. Existing selected SQL/RLS/epoch/lease tests run only inside rolled-back transactions; they are not concurrency PASS evidence. New model execution remains off. Complete managed-Auth happy-path, process-crash/restart, all limit variants, human accessibility, off-device restore and provider physical/WAL headroom remain open before scoped activation. No eligible native-CGM serving artifact or meal-response evidence was manufactured.

The initial contention rejection above was resolved by later explicit validation authorization. Those checks passed with exact cleanup; the subsequent scoped local activation is documented at the top of this plan. Human accessibility, off-device/full restore and the formal authored normal-runtime rollout repeat remain partial. Conditional model work remains unstarted.
