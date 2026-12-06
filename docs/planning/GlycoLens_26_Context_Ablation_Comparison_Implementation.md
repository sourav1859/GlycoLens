# GlycoLens Context Comparison Implementation Plan

## December 6: unified Forecasts workspace implemented

Plan 27 adds app-theme simulation navigation and descriptive comparison history/detail summaries. Explicit save versus Run/resume, sequential scheduling, model/context gates, charts and frozen predictions are preserved. New UI acceptance is not silently inherited from the prior four human checks. [Implementation and actual validation](../reports/unified-forecast-workspace-implementation-2026-12-06.md); [72-case ledger](../testing/unified-forecast-workspace-results.json).

## December 3: ordered data qualification audit completed

The data-first audit corroborates earlier numeric aggregate access for all 649 later-unselected MetaboNet identities. None satisfies the current literal unopened gate; this does not prove fitting exposure or universal statistical unusability. The user's Manchester archive has licensed full-nutrition documentation but matches consumed UOM V1.0.4. A scoped Downloads search found no further relevant rights/identity/access record. Pinned metadata-only qualification and 41 focused tests pass. No fresh cohort is admitted, so fresh evaluation/new profiles/Dexcom expansion remain gated. Current counts stay **61 PASS / 15 PARTIAL / 6 BLOCKED**, visualization **20 PASS**. [Full decision and requested evidence](../reports/context-data-qualification-2026-12-03.md).

## December 3: exploratory study and browser follow-up completed

The metadata audit, bounded previously used validation diagnostic, added browser coverage and conditional Dexcom assessment are delivered. V2 completed **324 predictions / 36 meals / 18 subjects** without fitting/promoting models or opening unused outcomes. Added-input benefit is not established; new profiles/independent confirmation remain blocked. CA-P6-007 moves from BLOCKED to PARTIAL for the completed bounded study, leaving **61 PASS / 15 PARTIAL / 6 BLOCKED**, visualization **20 PASS**. Auth readiness is repaired locally; 248 frontend tests and 27 Edge/Firefox/mobile-WebKit journeys pass. Installed Chrome launch and physical-phone evidence remain incomplete. [Research findings](../reports/context-withholding-exploratory-2026-12-03.md), [browser evidence](../reports/context-device-readiness-2026-12-03.md). This supersedes earlier same-day backlog counts.

## December 3: remaining engineering completed

Current acceptance: **61 PASS / 14 PARTIAL / 7 BLOCKED / 0 NOT_RUN**; visualization: **20 PASS**. All P1–P5 cases are closed with new boundary/Auth/SQL/browser and actual transport/process/reader-rollback evidence. The historical study viewer is installed at `/demo/research-results`. The user has no additional research dataset, so new model training/independent calibration and accuracy cannot be completed. Operational/device prerequisites remain explicitly partial. [Latest completion report](../reports/context-comparison-completion-2026-12-03.md). This supersedes earlier same-day engineering-open counts below.

## December 3: four human checks confirmed complete

The user confirmed that keyboard navigation, 200% browser zoom, screen-reader use and color differentiation all passed. These four items are recorded as user-verified and removed from the remaining-work list. Current comparison acceptance is 29 PASS / 46 PARTIAL / 7 BLOCKED / 0 NOT_RUN; the visual supplement is 19 PASS / 1 PARTIAL (the separate logout/Back matrix remains open). Broader device/journey coverage, scientific evaluation and operational recovery remain separate. [User-reported acceptance evidence](../reports/context-comparison-human-acceptance-2026-12-03.md). Earlier checkpoints below retain their historical status.

## December 3: forecast task and result navigation clarity

The virtual review now has an explicit **Single forecast / Compare C0–C3 inputs** task choice; only the chosen workflow's controls are shown. **Save and open comparison** closes the modal and opens the validated saved comparison page, where **Run or resume comparison** generates the curves and announces saved-result progress. Saving/reading never starts inference. A completed single forecast opens its result, while multiple/unfinished groups open their saved request status; closing or changing scope prevents late redirects. The local web update passed 225 frontend tests and 16 authored desktop/mobile browser checks. API/model contracts, scoped admission, account-local time, scientific acceptance and pending human/recovery checks are preserved. [Observed UI checks](../reports/context-comparison-implementation-2026-12-03.md#december-3-ui-follow-up-separated-tasks-and-saved-page-navigation).

Date: December 3, 2026.
Status: IMPLEMENTATION AUTHORIZED December 3; core research comparison engineering is implemented, with formal acceptance partial and conditional real-data research blocked.
Implementation: managed-dev schema and local reader/API build installed; the separately approved single-account local pilot is enabled. The shipped template stays off and full acceptance remains partial. See the actual ledger rather than treating planned cases as passes.
Visualization extension: VIS-ZOOM, VIS-COMPARE and VIS-BANDS are implemented; their 20 supplementary checks now record 20 PASS, separate from the original 82-case acceptance ledger. Core acceptance is 61 PASS / 14 PARTIAL / 7 BLOCKED / 0 NOT_RUN. Sections 13 and 16 supersede earlier dated intermediate counts. The source-preparation and scale-interpretation follow-up in section 17 is installed and verified by 247 frontend tests and 16 focused desktop/touch browser checks.

This plan adds a saved research comparison of glucose forecasts using progressively richer inputs. It separates frozen-model input withholding, separately trained LightGBM profiles, synthetic engineering checks and accuracy measured against matching observations. Working software can display null or negative scientific findings; it must not manufacture different curves or imply that added inputs improve accuracy.

[Test catalog](../testing/context-comparison-test-cases.md) · [Actual results ledger](../testing/context-comparison-results.json)

## December 3 implementation checkpoint

[Plan 26](GlycoLens_26_Context_Ablation_Comparison_Implementation.md) core engineering is implemented: owned saved C0–C3 virtual research comparisons, frozen LightGBM C0–C2 diagnostics, sequential recovery and persistent result views. [Actual evidence](../reports/context-comparison-implementation-2026-12-03.md) and the [82-case ledger](../testing/context-comparison-results.json) separate complete/partial/blocked/unrun variants. The separately approved local comparison pilot is enabled for the existing single disposable account; the shipped template stays default-off. Chronos C0–C3 and frozen LightGBM C0–C2 are offered only for virtual research. Human accessibility and off-device recovery remain pending under the explicit exception; newly trained profiles stay unavailable. Qualified new-profile data, independent calibration/accuracy, human accessibility and off-device recovery remain pending.

Chronos C0–C3 and frozen LightGBM C0–C2 execute through distinct saved variants; frozen C3 is visibly unsupported. Authored candidate training and paired-metric tooling are implemented, while real-data qualification, calibration and artifact admission remain conditional. See [ADR 0032](../decisions/0032-research-context-comparisons.md). The source-qualified candidate inventory did not open outcomes or establish untouched people. No bulk invalidation migration is shipped: operator epoch changes fence late work, while explicitly confirmed owner-scoped close releases an unfinished request. Multi-worker direct legacy inference is not an admitted topology.

The phase criteria below remain the acceptance contract; engineering delivery is not full scientific or rollout completion.

## December 3 approved local activation exception

The user explicitly approved: **“Enable this scoped local pilot with checks pending.”** This is a separate Plan 26 decision, limited to the existing single disposable local account and virtual research sources. At 16:04 UTC (11:04 EST), deployed capabilities offered Chronos C0–C3 and the frozen LightGBM C0–C2 diagnostic. Frozen LightGBM C3 remains unsupported and newly trained profiles remain unavailable. Human accessibility and off-device recovery stay pending under this exact exception; formal acceptance and independent accuracy are not marked complete.

The old account's existing signed disposable tag was verified and its missing server-managed `synthetic=true` marker was added without changing other account metadata. Both environment and durable comparison admission are enabled for that same one owner. A fresh verifier session passed; an unlisted generated tagged account was denied and removed. Existing browser sessions must refresh their token (sign out/in once) before their signed claims include the new marker. The legacy Dexcom controls and shipped default-off template were preserved. No provider/model invocation or retained comparison write occurred during activation. See [activation observations](../reports/context-comparison-implementation-2026-12-03.md#approved-single-account-local-comparison-pilot).

## 1. Scope decisions and proposed delivery order

The user confirmed these three scope choices on December 3:

1. Start in the research/virtual workspace. Add Dexcom contexts only when their source-specific inputs and adapters qualify.
2. Include both LightGBM experiments, with frozen-weight input withholding first and separately trained profiles conditional on suitable data.
3. Preserve the evaluated C3 definition: carbohydrates, protein, fat and fibre. Display calories as nutrition information. Adding calories as a predictor is outside this initial scope and would require a new feature/context version and separate evaluation.

C4 activity/time is a separate extension, outside this implementation. Saved account timezone remains the display/day-grouping authority. Timezone formatting is not an activity or clock-time model input.

The first useful release is Chronos comparison plus saved results, with truthful unsupported/blocked states. Frozen LightGBM diagnostics and new profile training are later increments. A read-only viewer of existing published aggregate research can ship earlier, but it is not the live comparison implementation or new validation.

### Exact context definitions

| Level | Predictor information | Required identity |
|---|---|---|
| C0 | Glucose history only | cgm_only |
| C1 | C0 + recorded insulin channels and observation/coverage metadata | cgm_insulin |
| C2 | C1 + reviewed current carbohydrate and any explicitly declared prior-carbohydrate channels | cgm_insulin_carbohydrates |
| C3 | C2 + current protein/fat/fibre and any explicitly declared historical nutrient channels | cgm_insulin_nutrition |
| C3 with energy, conditional | C3 + separately sourced calories | New version; never relabel legacy C3 |
| C4, deferred | Activity/calendar features defined and trained/evaluated explicitly | Future protocol |

Context IDs alone are insufficient. Save the exact feature list, lookback, event encoding and model profile. Historical Chronos C2 did not use precisely the same prior-meal feature set as the native LightGBM event model. Those results remain reproducible with their original representations.

Some Plan 25 prose calls Dexcom CGM-only execution C1. In the original specification it is C0. Correct current explanatory terminology during P0; preserve dated reports and stored model/config identities with an explicit legacy mapping.

### Separate experiments

- **Frozen Chronos context comparison:** same pinned checkpoint, source, origin, history and target grid; change only supplied context channels.
- **Frozen LightGBM information withholding:** retain the 127-feature events schema plus horizon column; represent withheld inputs through supported missingness masks. Label C0-like/C1-like conditions as information available to an events-trained model, not CGM-only-trained artifacts.
- **Separately trained LightGBM profiles:** fit a distinct intended C0/C1/C2/C3 schema, using the same declared history and development protocol within the context experiment.
- **Meal perturbation diagnostic:** hold context fixed and change reviewed food amounts. This measures sensitivity, not accuracy or a causal meal effect.
- **Accuracy evaluation:** compare predictions with truly matching later CGM from a permitted source. Hypothetically moving an app meal onto a sandbox/virtual timeline does not provide this truth.

### Proposed new LightGBM profile specification

All four new trained profiles use the same 24-hour CGM history and six-hour event lookback so the primary comparison isolates context. The initial feature design reuses the audited summary definitions; it does not reuse weights under a different schema.

| New trained profile | Feature groups | Derived features before horizon | Booster columns including horizon |
|---|---|---:|---:|
| C0 | Existing 89 glucose lag/mask/summary/slope features | 89 | 90 |
| C1 | C0 + 12 bolus and 12 basal recorded-summary/missingness features | 113 | 114 |
| C2 | C1 + 12 prior-carbohydrate features + current carbohydrate value/presence | 127 | 128 |
| C3 | C2 + current protein/fat/fibre values and their three presence flags | 133 | 134 |

Calories are excluded as confirmed by the user. Historical protein/fat/fibre are outside this first new profile and require an explicitly versioned extension; the earlier full-nutrition refinement is not silently equated with this schema. The P0 feature-name/unit/order manifest and independent count checks must match these proposed definitions before fitting.

Proposed bounded P7 search: two leaf counts (15/31), three source-stratified subject folds per profile, otherwise the existing fixed 160-tree/0.04-learning-rate recipe and participant-equal weights. This is eight candidates/24 fold fits plus four final refits, not an open-ended search. Freeze exact parameters, seeds, data sufficiency and availability policy before reading outcomes. Any change requires a revised development protocol, not test-driven adjustment.

T1D-UOM is a possible nutrition source, not an automatically compatible native-LightGBM training source: ambiguous basal dose/rate units must be resolved from source evidence. If compatible insulin context and full nutrients cannot coexist, P7 C3 remains blocked; do not invent a conversion or quietly remove a required channel.

## 2. Current evidence and constraints

The December 3 code/database review found:

- Research C0–C3 enum/converter, pinned Chronos covariate adapter and M2 evaluation already exist. Application virtual Chronos fixes C3 instead of exposing four contexts.
- M2 Chronos macro MAE: C0 39.348, C1 39.301, C2 38.539, C3 37.920 mg/dL; persistence 33.957 on the common-success table. This is historical evidence, not a new application result.
- The later synthetic Chronos meal diagnostic was FAIL_INVARIANT: 60/60 eligible contrasts indistinguishable at 0.001 mg/dL. Do not make changed curves a software acceptance condition.
- Earlier full-nutrition LightGBM direct/residual candidates were studied. The deployed native model is the later MetaboNet 24-hour events model, not those candidates.
- Native LightGBM requires 288 five-minute CGM values, six-hour event summaries/masks and current carbs; 127 derived features plus the horizon column. Protein/fat/fibre/calories are not inputs to its frozen weights.
- Dexcom v3 contract fixes CGM-only purpose, 24 history points, 24 future points, meal_inputs_used=false and one prediction per request. New comparison contracts must be additive.
- The approved Dexcom pilot is one disposable account. Its existing exception does not automatically authorize another execution feature.
- Aggregate database observations: six meals with all five nutrition fields populated (three personal logged, one simulation logged, two simulation planned); 1,396 simulated CGM records, seven basal and 20 bolus records; no activity records. These counts do not establish source-specific window completeness.
- The active sandbox source had 252 current CGM records, an approximately 59.96-minute gap, one manually recorded fast-acting insulin event and one blood-glucose event. It cannot supply the current strict 24-hour native LightGBM context.
- Research datasets stay outside the application database. Existing primary/PEDAP and earlier research test cohorts are consumed; they cannot become new independent tests.
- A dated November capacity checkpoint reported little remaining managed-dev headroom after reserve. Measure current logical and provider physical capacity before retained new objects/results; never delete existing records to create room.

Evidence: [M2](../reports/milestone-2-model-results.md), [meal sensitivity](../reports/meal-response-sensitivity-2026-11-12.md), [earlier refinement](../reports/model-refinement-results-2026-10-16.md), [direct-model development](../reports/metabonet-phase4-training-2026-10-16.md), [independent results](../reports/metabonet-phase6-independent-2026-10-16.md), [Plan 25](GlycoLens_25_Dexcom_Meal_Forecasting_Implementation.md).

## 3. Repository impact and implementation map

Existing files are reuse points, not an instruction to weaken their legacy guards.

| Area | Verified current files | Planned work |
|---|---|---|
| Input/context semantics | research/models/adapters/{base,converters,covariates,chronos2}.py | New comparison context policy/builder; retain original converter/version |
| Native tabular features | research/models/adapters/metabonet_tabular.py; backend/app/services/inference/{tabular_context,lightgbm_bundle}.py | Source-specific translator and diagnostic profiles; never mutate frozen feature order |
| Research design/scoring | research/evaluation/{protocol,metrics,runner}.py; research/pipelines/run_m2_benchmark.py; run_metabonet_training.py; run_refinement.py | New explicitly versioned protocol, withheld-input runner and fresh-profile runner; do not reuse old test-selection paths |
| Model registry | backend/app/services/inference/{registry,application,selections}.py | Source/context/profile capability resolver for new feature; leave existing defaults intact |
| Dexcom | backend/app/services/integrations/dexcom/{normalization,forecast_alignment,forecasting,forecast_resources,security}.py; backend/app/api/integrations.py | Reuse provenance/leases; new opt-in translators and capabilities only after eligibility |
| New API/contracts, proposed | backend/app/api/context_comparisons.py; backend/app/models/context_comparison.py; backend/app/services/inference/context_comparisons/ | Typed comparison endpoints/service; source adapters outside route handlers |
| Storage | supabase/migrations/20261201050156_dexcom_source_forecasting.sql; earlier selection/workspace migrations | New migration generated with Supabase CLI at implementation time; no edits to applied migrations or v3 checks |
| Privacy | backend/app/api/privacy.py; backend/app/services/account_deletion.py | Export inclusion, ownership/cascade/cleanup tests for new tables |
| Selection/review | frontend/src/features/forecast/{MealForecastSelection,ForecastModelPicker}.tsx; frontend/src/features/integrations/{DexcomForecastReview,DexcomForecastHistory}.tsx | Explicit Compare inputs entry, source/data readiness and navigation; keep existing action semantics |
| Charts/history | frontend/src/features/forecast/{ForecastDemo,SavedForecast,ForecastHistory,ForecastRequests}.tsx; new features/context-comparison/ | Reuse visual conventions; multi-curve renderer, accessible table, durable list/detail |
| Proposed UI routes | /demo/context-comparisons and /demo/context-comparisons/[id] | Initial virtual comparison list/detail |
| Conditional UI routes | /research/context-comparisons and /research/context-comparisons/[id] | Source-labelled Dexcom or approved replay comparison; no research-dataset browser |
| Existing coverage | backend/tests/test_{m2_context,lightgbm_context,forecast_selections,dexcom_forecast_alignment,dexcom_forecasting}.py; tests/research/models/test_chronos2_adapter.py; existing forecast/Dexcom Vitest and Playwright suites | Reuse focused baseline checks; add new independent oracles rather than copy the implementation |

Graphify was ACTIVE with 5,415 nodes during discovery; cross-file graph relationships were checked against source. The optional SQL parser is unavailable, so SQL is inspected directly. Documentation semantic extraction is not authorized.

Mandatory planning 00/01 and affected model/UX/architecture/evaluation/schedule/literature/safety/spec/workspace/meal/Dexcom documents were reviewed and updated in the implementation cycle. Their earlier implementation claims remain historical/current as dated. The actual report and ledger distinguish engineering delivery, remaining acceptance variants and blocked conditional research.

## 4. Canonical input and capability contract

Each comparison freezes: schema/protocol version; owner/workspace; source kind and identity; source generation/revision; original meal IDs/revisions/portions and dates; hypothetical event mapping if any; origin; capture time; availability cutoff; history/preprocessing version; requested models/contexts; feature lists; observed/unknown/withheld masks; artifact and calibration digests; execution epoch; input/review digests.

Do not put future target CGM or participant identity into ForecastRequest. A separate evaluation-only structure holds targets and source-qualified research IDs outside the app DB.

- Glucose uses mg/dL. Events use source-verified units. Basal rate times actual interval duration produces delivered amount only when that source meaning is verified.
- Missing basal delivery is not a zero dose; a long-acting injection is not a basal pump rate. Presence masks do not establish completeness of a manually entered log.
- Store JSON null/omitted values and explicit masks, not NaN JSON; internal numerical arrays may use NaN where the admitted extractor expects it.
- C0 requires no meal nutrition or insulin. Richer contexts require only their actual declared features, with per-profile missingness policy. Incomplete recorded-only context may be offered as a labelled diagnostic, never described as complete delivery.
- Source/capture/as-of availability are separate clocks. Strict retrospective accuracy uses only information available at the declared decision cutoff; unknown event availability blocks a prospective/as-of claim.
- Retrospective isolated-meal evaluation may exclude later meals under the frozen protocol, but this uses later knowledge for cohort selection. The live comparison cannot know that no later meal will occur. Display the no-follow-up-meal assumption and report restricted retrospective eligibility separately; never use future meal/insulin observations as model inputs.
- Current hypothetical app-food mapping preserves original dates and totals. A scenario date is separate metadata, never a meal timestamp rewrite.
- Preserve current Dexcom alignment v1 unchanged: 24 points, five-minute grid, ±30 seconds, exact-quality 40–400 mg/dL, 48-hour source-age limit, no imputation. New 288-point policies need their own versions and evaluation.
- Preserve original UOM timezone-naive semantics in historical replication. Do not guess UTC/New York. App timezone-aware instants display using saved IANA account timezone; ambiguous/nonexistent input times fail explicitly.

Chronos within-model comparison fixes 24 five-minute history samples for its primary application path. The new LightGBM profile study fixes 288 samples for its primary context comparison. Cross-model results at these native histories are labelled native-configuration comparisons; they do not isolate model architecture from history length. A matched-history study is a separate, validated experiment.

Capability output gives eligibility per source/model/profile/context/group, exact required/supplied samples and events, missing reasons, meal inputs actually used, interval method and diagnostic/accuracy status. Selection never silently drops a requested context or falls back to another model.

## 5. Proposed API, schema and execution

### API

New /api/v1/research/context-comparisons endpoints:

- GET /capabilities: validated source and context-specific requirements; no inference/provider sync.
- POST /previews: resolve authoritative meals/source and freeze a reviewed digest; no inference.
- POST /: idempotently create an immutable reviewed batch.
- GET / and GET /{id}: owned paginated history and status/results.
- POST /{id}/execute-next: claim at most one eligible unfinished variant, then return authoritative status.
- POST /{id}/invalidate: optional stop-scheduling operation; explicitly does not cancel in-flight computation. A commit is rejected when its epoch/attempt becomes invalid.

Schemas are strict with a new context-comparison-1 discriminator, separate from legacy sandbox 3.0. Model/artifact paths are server-owned allowlists. Review must be renewed on changed meals, source generation, units, preprocessing, profile/artifact/calibration identity or execution policy. Owner/session checks also apply to status and preview. Return stable, bounded reason codes; do not include private source payloads in errors.

### Additive storage

Proposed tables (final names/schema reviewed in P3):

1. context_comparison_requests: owned batch, reviewed spec/digest, idempotency key, execution epoch and parent state.
2. context_comparison_groups: immutable original meal snapshots and explicit scenario mapping.
3. context_comparison_inputs: canonical frozen input snapshots, source/preprocessing provenance and digest.
4. context_comparison_variants: logical context/model/profile identity, input reference, attempt/lease/state, immutable final response and metrics provenance.
5. context_comparison_group_variants: owned request-scoped links when groups share a computation.

Deduplicate only complete canonical input plus model/context/profile/artifact/calibration/time identity within the same owned batch. Different C2/C3 meal inputs require distinct predictions. Equal numerical outputs from different contexts are not a reason to merge their identities. Composite ownership/request foreign keys and immutable-result enforcement are required.

Parent states: READY, RUNNING, SUCCEEDED, PARTIAL, FAILED, INVALIDATED. Variant states include BLOCKED, READY, RUNNING, SUCCEEDED, FAILED_RETRYABLE, FAILED_FINAL, INVALIDATED. BLOCKED/unsupported variants stay visible and cannot become successful predictions. Parent SUCCEEDED requires every requested variant to succeed; partial successes survive other failures.

### Bounded execution

Start with persisted sequential execute-next orchestration, reusing the modular monolith. UI schedules the next variant only after saved status confirms completion. Closing the page stops scheduling new work; in-flight model work can finish. Reopening offers Resume. This does not introduce a durable external worker or promise browser-independent batch completion.

Use one shared process/DB compute lease across new and existing model paths, not competing locks in each service. Claim/finish use attempt fencing, exact artifact identity and execution epoch. Reconcile timeout/restart before retry; never repeat a succeeded variant.

Proposed initial caps, to freeze or revise before P0 approval and before any test results:

- 50 meal references; 10 independent groups; 4 contexts; 2 model families.
- At most 8 unique executable variants after canonical deduplication, with at most two model/experiment configurations per batch. Frozen LightGBM diagnostics and separately trained LightGBM profiles use separate batches/study labels; they are not merged under one LightGBM curve label. Reject oversized choices with an explanation; never silently truncate.
- One global active computation, existing per-variant soft limit 180 seconds, lease 300 seconds and sampled process RSS limit 2 GiB. Soft limits are admission/commit rules, not hard cancellation.
- Per input snapshot 256 KiB; reviewed request 256 KiB; forecast response 64 KiB; aggregate stored JSON plus outstanding 64 KiB/executable-result reservations ≤4 MiB/batch; 10 retained batches/owner for this initial pilot.
- Capacity reservations include projected index/row overhead and outstanding reservations. Admission requires current logical size + reservations + retained-write estimate + existing configured reserve ≤ configured provider limit, all expressed in bytes. Provider physical headroom is separately verified.
- Count/byte/age boundaries are tested at the limit and one unit beyond. Any changed caps receive a new policy version and review before execution.

These are maxima, not promised capacity. If current provider headroom cannot satisfy a reservation, persistence is blocked without deleting old data. Existing reads stay available.

## 6. Phases and exit criteria

| Phase | Work and deliverables | Dependencies | Tests and exit gate |
|---|---|---|---|
| P0 Scope/protocol freeze | Record confirmed choices; standardize terminology; source/feature/coverage matrix; data rights/consumed-cohort register; versioned limits; reviewed ADR for accepted design | Draft review | CA-P0-001–006; requirements and scientific/engineering gates frozen; implementation remains default-off |
| P1 Canonical contexts | Source-specific past-only builders, availability cutoffs, nutrient aggregation, masks/units, account-time review and deterministic digests | P0 | CA-P1-001–010; independent request/feature oracles pass; eligible and blocked levels are explicit |
| P2 Chronos comparison | Reuse pinned local adapter; exact C0–C3 calls; output validation; real synthetic sensitivity/repeat observations and persistence baseline | P1 | CA-P2-001–008; correct channels delivered; legacy compatibility passes; capability outcome may remain FAIL_INVARIANT |
| P3 Storage/ownership | Generate/preview additive migration; RLS/composite keys/immutability; idempotent atomic creation; export/delete; storage reservations | P0/P1; can proceed alongside P2 after contracts freeze | CA-P3-001–009; preservation aggregates match; two-owner/RLS/atomicity/capacity tests pass on scoped managed dev |
| P4 Execution/recovery | Typed endpoints, sequential claims, resume/status, partial failures, shared compute lease, epoch/attempt fencing | P2/P3 | CA-P4-001–008; timeout/restart/concurrency and late-result tests pass; no double execution/commit |
| P5 Comparison UI | Research entry from all meal slots; authoritative review; visible readiness; overlay/table; progress; standalone saved list/detail; keyboard/zoom/screen-reader checks | P1/P4 | CA-P5-001–010; identical curves stay honest; history survives modal closure and refresh; automated and human results separated |
| P6 Frozen LightGBM diagnostic | Strict 127+1 schema; source translator; withheld masks; parity; missingness stress and honest interval status | P1–P4; permitted development protocol/artifact | CA-P6-001–007; no events→CGM artifact relabel; C3 remains unsupported; diagnostic evidence does not enable app execution automatically |
| P7 New LightGBM profiles | Rights/sufficiency gate; fixed-history C0/C1/C2/C3 features; train-only subject CV/refits; separate calibration; native manifests/parity | P0/P1; suitable data and untouched holdout | CA-P7-001–008; correct feature use, frozen states and independently evaluable artifacts; data-unavailable contexts remain blocked |
| P8 Scientific evaluation | Exact matching outcomes, paired contexts, failure accounting, baseline/uncertainty/horizon reports, participant uncertainty, reproducible positive/null/negative results | Relevant frozen P2/P6/P7 variants; rights/data protocol | CA-P8-001–008; run accepted as evidence only for its declared cohort/task; promotion criteria assessed separately |
| P9 Regression/rollout | Focused regressions; capacity/resource profiling; human acceptance; kill-switch rollback/recovery; default-off scoped pilot; current docs/ledger/Graphify | P0–P5 engineering; conditional model gates for each newly offered option | CA-P9-001–008; exact enabled scope and actual gaps recorded; existing pilot exception is not generalized |

Implement P0–P5 and the applicable P9 gates first. P6–P8 may remain conditional without preventing a clearly labelled engineering/research comparison of eligible Chronos contexts. This does not count the complete two-model research scope as achieved.

## 7. Scientific protocol and claim gates

### Data and experiment freeze

Predeclare source rights, subject IDs/splits, origin/availability policy, gap handling, meal isolation, eligibility, history, context features, seed, parameters, tuning budget, calibration and primary metrics before outcomes. Never train on Dexcom sandbox data or the application's six meals.

Reuse original public research only for labelled replication/development where permitted. New independent confirmation requires previously untouched data/subjects. No foundation pretraining-overlap guarantee can be inferred from downstream subject splits.

For trained LightGBM profiles, split source-qualified subjects before window construction and horizon-row expansion. Fit every transform/selection on training only. Freeze profile artifacts before validation and independent calibration/test access. C3 requires matching observed nutrient data; a recipe catalog cannot retroactively identify what a research participant ate.

### Metrics

Report participant-macro trajectory MAE as primary, RMSE, absolute error at 30/60/120 minutes, within ±10 mg/dL, pooled p95 error, attempted/successful counts, failure types, interval coverage/width/pinball, latency and sampled RSS. Do not call averaged event RMSE pooled RMSE. Do not infer exact CRPS from three quantiles.

Pair C1−C0, C2−C1 and C3−C2 on predeclared common-eligible requests with identical targets. Report coverage/exclusion loss beside this common cohort and each option's eligible/attempted population. Do not compare raw MAE across different datasets as model superiority. Split overlapping histories/targets with the declared subject/temporal purge policy, and audit cross-source identity/duplicate-sequence overlap before claiming independent generalization.

Participant-cluster bootstrap uses a frozen seed (proposed 20261203) and 20,000 draws. Report descriptive 95% intervals. If asserting an incremental benefit across the six primary Chronos/new-profile-LightGBM context comparisons, freeze that inferential family and simultaneous/Bonferroni-adjusted interval procedure before outcomes; do not shrink the family after seeing unavailable or negative results. Frozen-LightGBM withholding diagnostics are a separately predeclared study, not additional unadjusted opportunities to claim benefit. P0 must document precision/sample-size justification using permitted development assumptions before holdout access. If there are too few independent subjects or matching nutrient outcomes, report exploratory estimates or BLOCKED confirmation instead of inventing a universal sufficient sample count. Small subject counts and unknown cross-source identity overlap limit claims.

### Different meanings of acceptance

| Gate | Exact meaning |
|---|---|
| Engineering | Correct input delivery, shapes, chronology, immutable saving, ownership, UI and recovery. Identical curves can pass. |
| Input sensitivity | Repeat noise and changed-input differences measured; use the existing 0.001 mg/dL diagnostic tolerance for continuity, frozen before runs. This is a software/model diagnostic, not a clinically useful effect threshold. |
| Incremental context benefit | Paired macro-MAE delta is negative with the prespecified simultaneous upper confidence bound below zero, no new output failures, and no deterioration in prespecified within-10/p95 safeguards. Otherwise report no demonstrated improvement. |
| New artifact advancement | Proposed continuity gate: ≥10% lower macro MAE than matched persistence, within-10 nondecrease, p95 nonincrease and zero failed forecasts. This research rule is not clinical acceptance. Freeze it before new research. |
| Accuracy validation | Matching observed meal/source outcomes, untouched evaluation and honest coverage/failure accounting. Synthetic fixtures and sandbox observations do not satisfy it. |
| Rollout | Engineering/privacy/resource/human/operational checks for the exact offered feature and account scope; scientific claim labels match actual evidence. |

Failed scientific benefit gates do not require hiding a research comparison. They prevent unsupported improvement/meal-response claims and automatic promotion. Do not force curve separation, monotonic meal response, clipping or a winner.

Quantiles/bands remain distinct: Chronos native quantiles; old LightGBM calibrated marginal bands; any whole-curve bands separately identified. A newly withheld regime cannot borrow verified coverage from the old fully supplied event regime. If old radii are displayed diagnostically, clearly label unvalidated transfer; never present duplicated point values as calibrated intervals.

## 8. Test execution and evidence

The [82-case catalog](../testing/context-comparison-test-cases.md) maps every requirement to fixtures, actions, expected observations and test layers. The [ledger](../testing/context-comparison-results.json) now records actual complete, partial, blocked and unrun variants. Existing passes are regression evidence, not automatic acceptance of a new case.

At implementation, record command, commit, runtime/hardware, fixture/run ID, exact variants observed, sanitized output/evidence link, cleanup and residual limitations for each case. PARTIAL/BLOCKED/NOT_RUN are not PASS. Cases with multiple variants require all variants to pass.

Use independent hand-authored arithmetic, input-channel capture and clock schedules. Never derive an oracle by calling the function being tested. Synthetic fixtures must not copy provider/dataset rows.

Expected runners, with exact test locations added alongside implementation:

- Python unit/contract: python -m pytest tests/research/models/test_chronos2_adapter.py tests/research/test_m2_metrics.py backend/tests/test_lightgbm_context.py backend/tests/test_forecast_selections.py backend/tests/test_dexcom_forecast_alignment.py backend/tests/test_dexcom_forecasting.py plus new comparison tests.
- Frontend: pnpm --dir frontend test, lint, typecheck and build scripts; add comparison Vitest tests at the feature and real Playwright coverage under frontend/e2e.
- Database: scoped managed-dev transactional fixtures with exact target guards and tagged disposable owners; no hosted reset or broad cleanup.
- Real models: opt-in synthetic input diagnostic and approved dataset runner, each with frozen artifacts/protocol/compute budget. Stub tests do not prove numerical model response.
- Human: keyboard, 200% zoom and screen-reader observations, separate from automated checks.
- Documentation: validate local links, unique case IDs, complete requirement coverage, phase counts and JSON status totals. This validates the plan only, not implementation.

Actual added suites are backend/tests/test_context_comparison_{contexts,contracts,execution}.py, tests/research/test_context_comparison_{protocol,profiles}.py, frontend/src/features/context-comparison/*.test.tsx and frontend/e2e/context-comparison.spec.ts. Real privacy/export/deletion, concurrency and native model transport are exercised by scripts/validation/validate_context_comparison_cloud.py; managed transactional checks live at supabase/tests/context_comparison.test.sql. Exact executed commands and residual variants are in the implementation report.

## 9. Delivery estimates and dependency handling

Provisional focused engineering effort, excluding permission/data waiting: P0 0.5–1 day; P1/P2 2–3 days; P3/P4 2–3 days; P5/P9 2–4 days. Approximate Chronos comparison increment: 7–11 working days, subject to fixture, capacity and human-test findings. These are planning estimates, not committed dates.

P6 adds roughly 1–3 days after data/profile prerequisites. P7/P8 require an additional research cycle, provisionally 5–10 working days after suitable data, untouched holdouts and protocol freeze; acquisition/approval may dominate or block C3. Do not promise all LightGBM contexts by a fixed date before this audit.

The documented course schedule has December 6 poster and December 11 report/defense dates. Full new training/independent confirmation is unlikely to fit that remaining interval. If those dates remain binding, prioritize a labelled historical-results viewer, source-safe Chronos comparison and honest current limitations; do not relabel a prototype or consumed-cohort rerun as completed independent research.

## 10. Rollback and handoff

Ship the new additive schema and read-only reader support before enabling execution, behind separate default-off comparison controls. Preserve legacy virtual and Dexcom paths. A normal rollback disables new claims/commits via epoch and restores a pretested reader-compatible image/routing; it does not drop new immutable research copies. Read-only saved history remains available to its owner through that compatible reader. A full revert to a pre-Plan-26 image preserves stored rows but lacks these new readers; do not claim UI history access in that state.

Do not replace old artifacts or recompute old results in place. Retention is bounded admission with explicit owned deletion policy, not automatic eviction of health records. Existing immediate account deletion and export semantics remain effective.

Before enabling the new local feature, record the exact owner/source/models/contexts, applied migration, artifact digests, resource/capacity checks, human acceptance and any separately approved exception. The prior single-account pilot exception remains scoped to its existing feature. Local recovery evidence is not off-device recovery.

After supported edits, update affected living docs and the actual evidence report, check exclusions, and run at most one explicit local Graphify update if needed. Code-only graph refresh does not imply semantic documentation indexing.

## 11. Primary external references

- [Chronos 2.3.2 input contract](https://github.com/amazon-science/chronos-forecasting/blob/v2.3.2/src/chronos/chronos2/pipeline.py): covariate keys/shapes and differing-schema calls.
- [LightGBM 4.6 missing values](https://lightgbm.readthedocs.io/en/v4.6.0/Advanced-Topics.html): missing is distinct from numeric zero.
- [LightGBM feature shape checks](https://lightgbm.readthedocs.io/en/v4.6.0/Parameters.html#predict_disable_shape_check): do not bypass training feature compatibility.
- [Dexcom sandbox limitations](https://developer.dexcom.com/docs/dexcom/sandbox-data): integration exploration, not formal validation/training.
- [Dexcom events](https://developer.dexcom.com/docs/swaggerv3/other/geteventsv3): manually recorded event availability is device-dependent.
- [T1D-UOM V1.0.4](https://zenodo.org/records/17361905): potential rich-context research source, subject to original access/split history.
- [MetaboNet-Bench](https://arxiv.org/abs/2606.18640): multimodal benefit depends on model; standardized matched evaluation matters.

## 12. December 3 result review and visualization extension

### 12.1 Observed result, distinct from an accuracy evaluation

A read-only aggregate review of the approved account's newer completed comparison confirms **SUCCEEDED: four Chronos contexts, each with 24 saved forecast points from +5 through +120 minutes**. All four use one origin, one checkpoint/version and one history snapshot. All four responses retain `NO_MATCHED_OUTCOME`. An older unexecuted request also exists; it is not the completed run shown in the user's screenshots and was not modified.

| Context | Maximum absolute predicted difference from C0, mg/dL | Mean absolute predicted difference from C0, mg/dL | Maximum absolute change from preceding context, mg/dL |
|---|---:|---:|---:|
| C0 | 0 | 0 | Not applicable |
| C1 | 0.682602 | 0.213550 | 0.682602 |
| C2 | 1.103310 | 0.409437 | 0.420708 |
| C3 | 1.195496 | 0.503523 | 0.125519 |

These are descriptive differences between saved model predictions, calculated on matched horizons before rounding. They are **not errors against observations, an accuracy improvement, a causal nutrient effect, or evidence of clinical usefulness**. Only derived status/difference aggregates were returned; no raw meal/glucose records or matched research outcomes were returned or opened. This observation must not become a regression fixture or training data.

Earlier authored nutrient/portion perturbations held a feature schema fixed. This run compares progressively different supplied feature sets. A small change across feature sets does not overturn the earlier failed meal-response perturbation gate. Both findings remain reported with their original experiment definitions.

### 12.2 Pre-implementation view limitations

Before this increment, `ComparisonChart.tsx` used a fixed SVG viewBox and linear mappings, with no adjustable data domain, brush, cursor or zoom controls. Its -115…+120-minute span gives roughly half the plot to earlier history. Its y-domain includes all visible curves' q10/q90 values even when uncertainty bands are hidden, then adds 10 mg/dL padding and rounds outward to tens. This can compress a roughly 1.2 mg/dL separation into a few pixels. Browser magnification enlarges labels and lines together; it is not sufficient data-domain zoom.

The previous table listed all 24 points for C0, then all points for C1, and so on: 96 rows for four curves or up to 192 for eight curves. Repeating full account-local dates and placing corresponding horizons far apart makes comparison harder. Table text is rounded to one decimal; stored values and all difference calculations must retain their original precision.

The previous band selector permitted only one interval at a time. Its SVG polygon had a fixed `#5a8d82` fill at 0.18 opacity, even when the selected curve uses a different hue. Matching each band to its own curve is feasible in the existing SVG; multiple overlapping fills also need explicit isolation controls and visual checks, as specified in VIS-BANDS below.

### 12.3 Critical comparison of display options

| Option | Benefit | Limitation / decision |
|---|---|---|
| Zoomable overlay with a shared time cursor | Preserves the current familiar glucose graph; inspect all contexts at one selected minute | Requires real x/y domain controls and explicit axis labels; zoom cannot separate identical predictions |
| Difference-from-C0 line chart | Most direct way to inspect the small changes in this run; zero means the same predicted value | Labels must say prediction difference, not accuracy or meal effect; joint difference uncertainty is not available |
| Compact checkpoint matrix | Four context rows × +30/+60/+90/+120-minute columns makes comparisons visible without 96 rows | These are selected exact checkpoints, not all readings or interval averages; label that sampling explicitly |
| Full annotated heatmap/matrix | All 24 horizons × contexts fit compactly on desktop; color exposes patterns quickly | Provide exact numbers and a zero-centered difference legend; color alone and tiny touch cells are insufficient; mobile needs a horizon window |
| Shared-axis small multiples | Useful for separate model panels, avoiding eight overlapping curves | Additional vertical space and eye movement; lower priority than overlay, difference and matrix views |
| Summary cards | Maximum/mean absolute predicted difference and +120-minute comparison are concise | Supplement the time series; they can hide timing/direction and must not be called accuracy metrics |

**Recommended first extension:** Curves / Differences / Matrix / Values views, with a shared selected horizon. Keep an accessible exact-values fallback, but make it secondary to the visual views. Avoid pie/radar charts for this time-series comparison and avoid separate automatic y-scales that make panels appear more different.

The existing native SVG/React implementation can support this small dataset without new server endpoints, model calls, result storage or chart dependencies. At most eight curves × 24 points is 192 forecast points. Prefer extending it with pure view-data/domain helpers and a semantic HTML matrix. A short implementation spike may select locally bundled modular D3 if that simplifies bounded zoom/brush behavior; no dependency or CDN script is approved merely by this plan. Record measured bundle/interaction/accessibility tradeoffs before changing the stack. [D3 supports bounded SVG zoom and rescaled axes](https://d3js.org/d3-zoom). [Plotly demonstrates range selection](https://plotly.com/javascript/range-slider/) and [annotated/missing-cell heatmaps](https://plotly.com/javascript/heatmaps/), but replacing the existing chart requires an explicit bundle and interaction comparison rather than assuming it is necessary.

### 12.4 Task VIS-ZOOM: readable, bounded curve inspection

Status: **IMPLEMENTED_ACCEPTANCE_PARTIAL**. Zoom engineering is installed locally; human accessibility acceptance remains pending. Requirements below describe the delivered controls unless explicitly optional.

1. Add **Overview** and **Forecast only** views. Overview retains history and the origin marker; Forecast only gives +5…+120 minutes the full plot width and explicitly labels the start/timezone.
2. Add keyboard-operable **Zoom in / Zoom out / Fit forecast / Reset view** controls, separate time/glucose-axis targeting, and five-minute-aligned range presets/inputs. Pan through buttons or inputs as well as any optional gesture. Clamp x to stored time support; retain at least two saved points. Never invent intermediate predictions.
3. Compute Fit from displayed medians and every explicitly visible uncertainty band; include history only in Overview. Hidden uncertainty bands must not silently determine the fitted range. Keep a shared y-domain across displayed contexts and freeze manual limits until explicit Fit/Reset so toggling a curve does not silently rescale the comparison. Show the active range and a zoomed-view label.
4. Add a discrete shared cursor: mouse hover, tap and a keyboard minute selector all inspect the same saved five-minute point. Show one compact inspector with every displayed context's median, lower/upper values and difference from the declared baseline. Use account-local time and elapsed horizon together.
5. Redraw axes and clip paths/bands correctly when zooming; mark clipping rather than implying a clipped band ends there. Do not displace curves, smooth in synthetic samples or round values before plotting. Identical curves stay identical, with the existing 0.001 mg/dL overlap tolerance stated as a display tolerance, not statistical equivalence.
6. Supply context labels and distinguishable patterns/markers as well as color. Keep page scrolling and browser zoom usable; wheel/pinch capture, if added, must be opt-in within the chart and have equivalent button/input controls. [W3C dragging guidance](https://www.w3.org/WAI/WCAG22/Understanding/dragging-movements.html) and [keyboard guidance](https://www.w3.org/WAI/WCAG22/Understanding/keyboard.html) support these alternatives.

### 12.5 Task VIS-COMPARE: visual comparison with less scrolling

Status: **IMPLEMENTED_ACCEPTANCE_PARTIAL**. Curves/Differences/Matrix/Values are installed locally; human and further logout/Back variants remain pending. Optional incremental-baseline mode was not added; the shipped baseline is explicitly C0.

1. **Differences view:** plot `predicted median(context, minute) − predicted median(C0, minute)` in mg/dL, with a visible zero reference and positive/negative labels. An optional explicitly labelled incremental mode may show C1−C0, C2−C1 and C3−C2. Use unrounded saved values. A missing baseline produces an explanation or explicit alternate-baseline choice; never silently substitute a different context.
2. Compare within the same model experiment, origin, history policy and valid horizon grid. Separate Chronos and frozen-LightGBM panels/tabs; their two-hour/24-hour histories do not form an isolated model-choice experiment. Unavailable or failed contexts are `Not available`, never zero. Different source origins/groups cannot be overlaid or subtracted silently.
3. **Matrix view:** start with context rows and four exact checkpoint columns (+30/+60/+90/+120). Toggle **All 24 readings** for the full horizon matrix/heatmap. On narrow screens show a clearly labelled six-horizon window with Previous/Next controls and fixed context labels; do not require 96 vertical rows. Sampled checkpoints and window ranges must be explicit, never presented as averages or complete data.
4. Offer Absolute prediction and Difference from C0 matrix modes. Difference colors use a symmetric, zero-centered scale labelled with mg/dL; zero is neutral and positive/negative are higher/lower predictions, not better/worse outcomes. Keep comparable scales within each declared group/model; disclose any adaptive range. Numeric text, patterns/focus indicators and accessible cell names supplement color, following [W3C use-of-color guidance](https://www.w3.org/WAI/WCAG22/Understanding/use-of-color.html).
5. Clicking/focusing a matrix cell or moving the chart cursor synchronizes the selected horizon across views. The compact inspector supplies exact source values and individual model intervals. **Do not subtract marginal q10/q90 endpoints and call the result a calibrated interval for the difference**: no joint prediction distribution has been established.
6. Keep **Values** as a semantic numeric fallback with side-by-side contexts at a common time, rather than context-major 96-row repetition. The selected-point inspector can expose lower/upper bounds without forcing 12 extra columns. Preserve every stored point, account-time labels and interval/source limitations. Charts need text/data alternatives; [W3C complex-image guidance](https://www.w3.org/WAI/tutorials/images/complex/) supports a structured description and data table.
7. Optional compact summaries report maximum/mean absolute **prediction difference** and its timing, with a declared baseline/window and count of paired points. They must not be named MAE, accuracy improvement, risk score or meal effect. Values below the display tolerance can be labelled `<0.001 mg/dL`; rounding must not alter the underlying comparison or manufacture a separation.

### 12.6 Implementation sequence and validation gates

| Increment | Deliverable and affected files | Gate |
|---|---|---|
| U0 View-data contract | Pure helpers beside `ComparisonChart.tsx`; group by experiment/origin, validate saved points, derive unrounded deltas/checkpoints and independent authored arithmetic/domain oracles | Freeze labels, baseline, fit/rounding/missingness rules; CA-VIS-001/009/010 planned |
| U1 VIS-ZOOM | Extend `ComparisonChart.tsx` with domains, controls, cursor and clipping; responsive styles and accessible names | CA-VIS-001–008; correct axes/values, no forced separation, no new inference; authored desktop/mobile checks |
| U1b VIS-BANDS | Share curve/band palette and legend, add single/multiple-band controls, isolation, ordered translucent fills and non-color outlines; reuse U1 axes/clipping | CA-VIS-017–020; exact interval geometry, readable overlaps, keyboard/touch access and unchanged saved values; review on actual chart backgrounds |
| U2 VIS-COMPARE | Add view controls, delta plot, compact/full matrix, inspector and semantic Values view; integrate with `ComparisonView.tsx` and existing saved routes | CA-VIS-009–016; independently checked arithmetic, missing-cell behavior, linked selection and consistent source/model identity |
| U3 Acceptance and local delivery | Regression, bundle/interaction measurement, human keyboard/200%-zoom/screen-reader review, documentation, production web build and one final local code-graph refresh | Record real observations; human gaps remain pending unless performed; preserve existing pilot scope and saved results |

The supplementary [CA-VIS-001–020 test catalog](../testing/context-comparison-test-cases.md#supplementary-visualization-tests-planned-december-3) and `visualization_extension` block in the [results ledger](../testing/context-comparison-results.json) record **15 PASS / 5 PARTIAL** after local implementation. The five partial cases retain human or additional navigation variants; they are not waived. Original 82-case counts are not altered by a successful manual run or by writing this plan.

Use authored equal, tiny-difference, signed-difference, flat, partial/missing, mixed-origin/model and eight-curve fixtures. Check plotting/table/inspector consistency against hand-calculated values, not helpers used by the implementation. Verify immutable saved objects and zero POST/execute calls from zoom, view changes, cursor movement and history reads. Test 320/390/768/1440px, keyboard-only controls, pointer/touch alternatives, missing baseline, all-hidden curves, selected-band clipping and DST across the two-hour horizon. Any paint-latency target (provisionally p95 ≤100ms for at most 192 points) is measured on named hardware/build; no performance pass is inferred from point count. Human accessibility stays separate from automated assertions.

Historical engineering estimate including VIS-BANDS: approximately 4–6 focused working days across U0–U3, subject to findings and excluding human-review waiting (the earlier two-task estimate was 3–5 days). Prioritize explicit controls, forecast focus, matched single-band inspection, a baseline-difference view and the compact checkpoint matrix before optional gesture/heatmap polish. The existing December 6/11 academic dates are not silently changed, and this estimate does not promise completion of data-dependent scientific work.

### 12.7 Task VIS-BANDS: matching, readable uncertainty shading

Status: **IMPLEMENTED_ACCEPTANCE_PARTIAL**. Matching single/multiple-band views, isolation, outlines and forced-colors fallback are installed. Color-perception/human accessibility checks remain pending.

Band-recognition follow-up: C0/Teal, C1/Orange, C2/Blue and C3/Purple now have an explicit Band color key with matching texture swatches, colored isolation cards and stronger interval outlines. Context hues stay pinned across model/order/visibility changes. Overlaps still blend; Isolate shows one original interval clearly. The compact key sits directly above the plot. C0 uses rising diagonals, C1 falling diagonals, C2 dots and C3 horizontal lines. The pattern polygon uses the exact same saved bounds as the color fill; all fills/patterns stay behind the median lines. This is a readability correction; no new input, interval, model capability or accuracy claim is introduced. The follow-up passed 38 focused comparison tests, six desktop/touch checks, lint, TypeScript and the production web build. The 15 PASS / 5 PARTIAL visual acceptance status is unchanged; human checks remain pending.

1. Use one shared palette definition for each curve, its band and legend swatch. Retain the existing C0 teal, C1 orange, C2 blue and C3 purple family within each separately labelled model panel. A band means that curve's saved lower/upper estimates; hue never denotes accuracy, risk or a better context. Supported SVG fill, fill-opacity and stroke properties make this feasible without another chart library: [W3C SVG painting specification](https://www.w3.org/TR/SVG2/painting.html#FillOpacity).
2. Provide **Hide bands / One curve / Compare bands** modes. Keep bands hidden initially, preserving the uncluttered current default. One curve isolates a named context; Compare bands lets users explicitly enable bands for visible curves, up to four within one model panel. Hiding a curve hides its band. Keep band choice and the shared time cursor distinct, and label the active mode and interval sources.
3. Start visual trials with light fills around 0.08–0.12 opacity for multiple bands and 0.15–0.20 for an isolated band, tuned on the actual app backgrounds. These are provisional styling values, not validated accessibility thresholds or confidence levels. Draw all fills behind crisp median lines and thin, distinguishable lower/upper outlines; use context-specific line patterns/markers and labelled swatches so color is not the only cue. Keep focus indicators and text readable independently of fill opacity. Review monochrome, color-vision simulations and forced-colors mode; use an outline/Values fallback where translucent fills are suppressed.
4. Add keyboard- and touch-operable **Isolate this band / Show enabled bands** actions. Hover/focus may preview highlighting, but must not be the only way to inspect an interval. Use deterministic context ordering independent of response completion; an isolated/highlighted fill may render last among fills, with all median lines still above every fill. Dim other fills only for an explicitly labelled highlight state, without changing their bounds.
5. Overlapping translucent colors can blend and look darker; this is a rendering effect, not more confidence or combined probability. Explain it in the legend and offer isolation rather than promising every overlapping band will remain separately visible. Identical curves/bands must coincide. Never stack intervals, shift curves, inflate narrow bands or combine their envelopes to manufacture separation. Compare Chronos and native LightGBM in their separate experiment panels as required by VIS-COMPARE.
6. Render each polygon from that result's exact saved lower/upper values, with the same axes/clipping as its median. Fit includes all explicitly enabled bands; manual zoom stays fixed until Fit/Reset and clipping remains indicated. Missing/unsupported intervals stay unavailable. Chronos q10–q90 remains unvalidated model quantiles for this scenario; native legacy-calibration coverage under withheld inputs remains unestablished. On Differences view, keep these intervals in the individual-value inspector: do not subtract marginal endpoints to invent an uncertainty band for prediction differences.
7. Validate the palette, outline patterns, overlap order and isolation with authored disjoint, crossing, nested, identical and very narrow intervals on desktop/mobile. Record keyboard/touch and human 200%-zoom/screen-reader observations separately. All band controls remain read-only client views of immutable saved results, issuing zero execution calls. CA-VIS-017–020 cover this task, alongside shared zoom/inspector tests. [W3C use-of-color guidance](https://www.w3.org/WAI/WCAG22/Understanding/use-of-color.html) supports the non-color alternatives; compliance is not inferred from choosing these hues.

### 12.8 December 3 delivery evidence

All three visualization tasks are installed on the local saved-comparison route. The existing SVG stack was retained, with pure data helpers, separate compatible model panels, semantic matrices/Values and ResizeObserver sizing that keeps axis text readable on narrow screens. No dependency, model call, API/schema change or data rewrite was introduced. Automated evidence is 239 frontend tests across 33 files, 22 desktop/touch browser checks, focused ESLint, TypeScript and the production Docker web build. The exact-values inspector retains unrounded values; the matrix and summary displays use labelled rounding. Native C3 remains unsupported by existing weights; the eight-curve stress fixture is authored engineering data, not artifact admission. [Full delivery report](../reports/context-comparison-visualizations-2026-12-03.md).

Original core scientific/operational acceptance remains unchanged. Human accessibility/color perception and additional logout/Back matrix variants remain pending, represented by CA-VIS-007/014/016/018/020 PARTIAL.

## 13. Remaining work after engineering closure

Current core ledger: **61 PASS / 15 PARTIAL / 6 BLOCKED / 0 NOT_RUN** after the bounded exploratory follow-up. P1–P5 engineering and the **20 PASS** visualization supplement are complete. Actual source/clinical/research qualification is not inferred from authored test success. The four named human checks are closed and will not be requested again.

| Remaining area | Required next step / dependency |
|---|---|
| P0 qualification | Pinned audit completed: all 649 candidates have earlier source-wide numeric aggregate exposure and zero satisfy the current literal unopened gate. Repeated strings are not verified person matches. The supplied licensed Manchester archive is the consumed UOM release; Downloads yielded no relevant terms/identity/access evidence. Appropriate rights, aliases/access, source semantics, paired new nutrients, untouched roles and precision justification remain |
| P6 scientific missingness study | Bounded consumed-development observed/withheld/sparse/recent-event diagnostic completed, with errors/failures/coverage and matched cohorts. Eight prespecified artificial availability regimes and retained per-horizon endpoint checks are delivered in section 21; natural missingness/arrival evidence, qualified independent replication and new-regime calibration remain. Original native event-model weights permanently lack C3; the four UOM fold profiles are a separate experiment |
| P7 newly trained LightGBM | Approved reused-UOM retrospective four-profile fitting/evaluation is delivered (section 20). Quarantine packaging/parity for the available UOM folds is delivered (section 22). Intended final serving profiles still need qualified independent people, frozen serving schemas, independent calibration/final-fit design, compatible adapters and admission. Private fold models are not serving artifacts |
| P8 fresh accuracy | Common eligible matched outcomes and an access-audited untouched holdout; paired participant inference and interval/whole-curve coverage. Metric/baseline arithmetic and historical viewer are delivered |
| P9 operations | Provider /data filesystem/WAL snapshot is now verified (section 24); recheck before retained writes. Representative real-data profiling and eight variants only when eligible artifacts exist; complete managed-project/off-device recovery. Seven-variant and separate quarantine-family authored profiling now includes process/cgroup evidence. Authored restore uses external byte-integrity verification, a fresh target cluster and actual application-reader ownership checks. Existing real crash recovery and previous-image reader rollback remain done |
| Broader device evidence | User has Windows PC/Chrome; 27 additional installed-Edge/Firefox-engine/mobile-WebKit-emulation journeys pass after sign-in readiness repair. Installed Chrome remains EACCES and is now deferred by the user; physical-phone observations remain absent. CA-P9-006 stays partial; the four confirmed human checks are not reopened |
| Conditional source expansion | Versioned Dexcom source/capture timing assessment and owner-scoped API/UI are implemented (section 25). C1–C3 execution remains disabled: insulin/basal completeness, source-matched meals/full nutrients, compatible model inputs/artifacts and reviewed transfer/evaluation are still required. Sandbox serving remains C0; C4/activity stays deferred |

The existing same-computer vault does not satisfy off-device recovery. The exact one-account local exception remains in place. These dependencies are not silently waived or marked complete. Full details and the explicit remaining case IDs are in the [completion report](../reports/context-comparison-completion-2026-12-03.md) and [ledger](../testing/context-comparison-results.json).

## 14. December 3 repository delivery checkpoint

The user accepted the revised fixed-context color key and band presentation and explicitly requested updated plans, a commit/push of all accumulated changes and a Graphify refresh. This records ordinary visual approval only. It does not close CA-VIS-007/014/016/018/020, waive a scientific or recovery gate, admit new model weights or expand the one-account pilot.

Delivery scope includes the saved comparison API, additive owned-storage migrations, frozen-model context adapters and diagnostic safeguards, new-profile training/evaluation scaffolding, reviewed test fixtures, navigation, all three visualization tasks, evidence and synchronized planning. Research datasets, model weights, credentials, private runtime files and generated graph output remain excluded from Git.

Final publication-review checks passed **240 frontend tests across 33 files**, **75 focused offline comparison/backend/research tests**, focused Python lint and the **891-file public-file audit with zero findings and no missing image exclusions**. The unchanged installed web build, TypeScript/ESLint, six latest band-key browser checks and earlier 22-check desktop/touch regression remain valid evidence; no cloud, provider, dataset-outcome or real-model calls were repeated merely for publication. Evidence/link consistency and final code-only Graphify status are recorded in the result ledger. The graph refresh does not request semantic document extraction.

The implementation status is **core engineering delivered; visualization engineering complete; formal acceptance partial**. Section 13 remains the authoritative backlog: bounded engineering/security/recovery variants and human/operational checks can proceed on the current implementation; newly trained LightGBM profiles and independent forecasting evaluation require qualified data and untouched evaluation subjects first. Frozen event-weight C3 is unsupported rather than unfinished; C4/activity is deferred outside this increment. No deadline or clinical/model-accuracy claim changes at this checkpoint.

## 15. Human-check confirmation after publication

The user explicitly confirmed that all four named checks passed: keyboard navigation, 200% browser zoom, screen reader and color differentiation. They are recorded as user-reported PASS and removed from section 13's open work. This supersedes the earlier ordinary-visual-approval checkpoint in section 14. CA-VIS-007/014/018/020 and CA-P5-009 are now PASS. CA-VIS-016 still tracks dedicated logout/Back variants; CA-P9-006 is PARTIAL for broader device-specific observations, with the four named checks closed. Current totals are 29 PASS / 46 PARTIAL / 7 BLOCKED / 0 NOT_RUN for the core catalog and 19 PASS / 1 PARTIAL for visualizations. No additional device, browser or assistive-tool versions are inferred. [Acceptance evidence](../reports/context-comparison-human-acceptance-2026-12-03.md).

This documentation-only update changes no UI, API, model admission, research-data gate, account scope, stored forecast or recovery requirement. Previous automated checks are reused; evidence/link consistency and the code-only graph are refreshed for the documentation change.

## 16. Final execution-state and validation clarification

The existing parent state expresses scheduling first: RUNNING during work, READY while an eligible pending/retryable variant remains, SUCCEEDED only when all requested variants succeed, and PARTIAL for terminal mixed outcomes with saved successes. Individual blocked/retryable/final reasons remain visible throughout. CA-P4-005 now proves both pending and terminal cases. This clarifies the earlier generic PARTIAL expectation without weakening reservation accounting or marking resumable work complete.

Source integrity and stored-JSON/result-reservation fixes are installed by two additive migrations; six comparison migrations total. Actual final evidence is 574 backend/research tests, 244 frontend tests, 56 desktop/touch browser checks, 43 managed SQL checks, an actual five-minute worker-lease recovery, reader-compatible old-image rollback and matching local restored fixture rows. Offline supported-seven profiling and exact native reload parity are engineering evidence only. The user confirmed no additional dataset, so P7/P8 empirical prerequisites remain unmet.

## 17. Source-preparation preferences and scale interpretation

The December 3 user follow-up exposed a preference-reset defect: the source-specific review key also discarded model/context selections. Keep those preferences in the existing owner/timezone/workspace parent scope and continue remounting the review to discard stale previews, acknowledgements and save keys. A newly prepared 48-hour source does not rewrite the selected food or its original meal date. Repeat Review comparison inputs before saving against the new source.

Hide/Compare bands use identical saved medians. Automatic fit includes enabled intervals, while Overview additionally includes earlier glucose and extends the horizontal range. These intentional coordinate changes can alter apparent slopes and separation. The installed UI provides **Keep glucose scale fixed**, explanatory copy, and preserves manually set glucose limits across time-focus changes. It retains clipping warnings and explicit Fit/Reset/unlock actions. Overview still compresses the forecast horizontally to make room for history. Saved predictions are neither shifted nor recomputed to force matching screen geometry.

Supplemental acceptance: preserve model/context selections after source preparation, reject stale review approval, reconstruct identical saved median values in all four view combinations, preserve fixed glucose limits, retain clipping warnings, and issue no execution calls from chart controls. These are engineering regressions, separate from the existing formal and scientific gates. [Actual findings and verification](../reports/context-comparison-selection-scale-followup-2026-12-03.md).

## 18. Bounded research and device readiness follow-up

The checked-in v2 diagnostic freezes subject/protocol/code metadata before previously used validation-role iteration. Twenty selected metadata subjects yield 18 eligible subjects/36 meals; two are not replaced. Native C0–C2 plus sparse25/recent60 missingness, Chronos C0–C2 and persistence yield 324 successful predictions. Explicit masks keep unknown events distinct from zero, redundant insulin totals cannot leak into C0, and sparse failures cannot shrink the complete-context cohort. The superseded v1 harness problems and corrections are retained in the report. No unused/test outcomes, new weights/calibration or app promotion occur.

Participant-macro MAE is 35.841/33.812/36.151 mg/dL for native C0/C1/C2 and 48.941/47.490/46.363 for Chronos, under different native histories. All four descriptive paired incremental MAE intervals include zero. Point coverage ranges from 65.05–73.38% for native regimes and 54.17–55.32% for Chronos; interval transfer remains unvalidated. These exploratory findings do not satisfy independent confirmation or establish meal causality. Full aggregate methods/results and data/Dexcom qualification blockers are in the [research report](../reports/context-withholding-exploratory-2026-12-03.md).

The new readiness helper is assessment-only, grants no execution and has no API/UI exposure. Current app scenarios retain NO_MATCHED_OUTCOME; the research study does not attach accuracy to their curves. The exact one-owner pilot and defaults are unchanged.

The new browser matrix records actual installed Edge and Playwright Firefox/WebKit engines, including versions and corrected performance attachments. A reproduced early-input-loss regression is fixed using the existing account initialization guard; 248 frontend tests, 27 complete browser journeys and three corrected performance probes pass. Chrome's OS launch permission failure and physical-device gaps remain explicit. See [device evidence](../reports/context-device-readiness-2026-12-03.md). The public-file/evidence review is recorded in the supplemental ledger; the final code-only Graphify outcome is reported at delivery and does not imply semantic extraction.

## 19. Ordered candidate qualification and user-specified document search

The user approved qualification → fresh evaluation → new intended profiles → conditional Dexcom expansion, then authorized the Manchester archive/Downloads search. The qualification investigation is complete with no fresh admission. A new hash-pinned metadata/aggregate reader corroborates that the older intake profiled the entire 761-Loop/188-ReplaceBG population, including all later 649 unselected IDs. Source-wide aggregate QA is not proof of individual model-fitting exposure, but is incompatible with the current literal never-opened requirement. No revised protocol is silently adopted.

The archive's root licence is CC BY 4.0 and its documentation includes full nutrients; its `ea52718` release marker matches already-consumed UOM V1.0.4. The recursive targeted Downloads search indexes 26,785 names/139 archive inventories and 54 relevant-kind text documents without opening clinical data; no pertinent rights, identity mapping or access log is found. No study rows are re-read to manufacture novelty or candidate window counts.

The [full qualification decision](../reports/context-data-qualification-2026-12-03.md) records hashes, source terms, namespace cautions, 41 passing focused tests, scope limits and exact evidence dependencies. The dependent fresh-evaluation/training/Dexcom stages remain blocked; they are not claimed complete because their audit tooling passes. Current acceptance totals, user-confirmed human checks and the one-account pilot are unchanged.


## 20. December 4: approved retrospective study delivered

The approved retrospective extension now supplies actual C0-C3 outcomes for frozen Chronos and separately fitted source-specific LightGBM profiles, with persistence, disjoint fitting/calibration/evaluation participants, errors/coverage/failures and an aggregate research viewer. This is a labelled exploratory deliverable using already-consumed Manchester data. Independent confirmation, intended serving artifact qualification and conditional Dexcom inputs remain unfinished scientific requirements. [Retrospective methods/results](../reports/uom-retrospective-context-study-2026-12-04.md).

The revised protocol is separate from the original fresh manifest: same two-hour CGM history, six-hour recorded insulin, original C3 nutrients without calories, three participant-separated outer folds, three inner folds and four separate calibration subjects per fold. Stable hashes select 233 of 916 eligible meals across 15 previously used participants. All 2,097 attempted forecasts succeed. Independent consistency checks recompute point errors and LightGBM coverage and match exported aggregates; source/code hashes are frozen. See ADR 0033 and the report for all assumptions, failed first-run retention and actual checks.

P7 now has real retrospective fitting/evaluation for four source-specific LightGBM profiles. These private fold models do not satisfy intended serving-profile packaging/parity/admission or untouched independent evaluation. P6 broader missingness and P8 fresh accuracy remain partial/blocked under original gates. P9 operations, wider device evidence and conditional Dexcom C1-C3 remain as listed in section 13. Existing core 61 PASS / 15 PARTIAL / 6 BLOCKED and visual 20 PASS are not relabelled by this supplemental study. No reopened human checks or automatic pilot expansion.


## 21. December 4: expanded frozen-input stress study

The approved missing-input continuation is complete: eight frozen availability regimes, both models and C0-C3, 14,912 scored rows / 233 meals / 15 reused participants, zero failures. Recorded-context medians replay exactly and all 12 LightGBM weight hashes are unchanged. Every retained interval is independently recomputed. The read-only viewer is `/demo/research-results/retrospective/missing-inputs`. This extends retrospective P6 evidence without independent confirmation or model admission; original 61 PASS / 15 PARTIAL / 6 BLOCKED and visual 20 PASS stay unchanged. [Methods/results](../reports/uom-missing-input-study-2026-12-04.md).

Delivered: frozen eight-regime protocol; source/role/weight/replay guards; value-independent masking and unknown/zero distinctions; both models at C0-C3; fixed calibration transfer; 56 participant-paired bootstrap contrasts; all saved endpoints/metrics independently checked; aggregate-only model/context viewer. The original study and serving weights are not overwritten. Natural missingness/arrival evidence, independent qualified subjects/precision, serving packaging/admission, conditional Dexcom and device/operations gates remain. Four confirmed human checks stay closed.


## 22. December 4: quarantine packaging and reload verification

Quarantine packaging engineering is complete for twelve UOM C0-C3 fold models: strict native manifests, feature/unit/missing-value contracts, retained calibration, 24 cold loads and exact parity across 7,456 requests / 536,832 endpoint values. All source weights remain unchanged and all twelve legacy app loads are rejected. A separate dataset-free recheck verifies completed packages. This does not admit application serving profiles; original core 61 PASS / 15 PARTIAL / 6 BLOCKED and visual 20 PASS remain unchanged. [Packaging evidence and remaining gates](../reports/context-profile-packaging-2026-12-04.md).

Delivered: ADR 0034/versioned native-only packages; 30/49/51/57-feature UOM contracts plus horizon; strict units/grid/lookback/origin and unknown/zero handling; externally anchored hashes/bounded file reads; original four-subject calibration; dataset-free completion recheck; 7,456 exact saved requests / 536,832 endpoints; all twelve legacy application-loader rejections and explicit registry/config denial tests. No training/recalibration, fold-winner selection or automatic admission.

Remaining intended-serving work: qualified independent population/identity/access/precision, source semantics and actual input availability, reviewed final-fit/calibration design, final serving schema/adapter compatibility and separately reviewed registry admission. Existing retrospective packages cannot be relabelled to satisfy those gates. P6 natural missingness, P8 fresh accuracy, conditional Dexcom and broader device/provider/off-device work remain. Four confirmed human checks stay closed.


## 23. December 4: work independent of new data

The user-approved work independent of new data is delivered: acceptance observations reconciled, two offline resource runs (114 authored predictions), externally anchored backup verification and fresh-container restore/application-reader checks, and a strict assessment-only source-context contract. Installed Chrome still fails before app launch with OS EACCES. No runtime/pilot/model admission changes. Core 61 PASS / 15 PARTIAL / 6 BLOCKED and visual 20 PASS remain; human checks stay closed. [Detailed methods, reproduction and remaining dependencies](../reports/context-local-hardening-2026-12-04.md).

Acceptance rows now preserve previous observations and reference the latest retrospective/stress/quarantine evidence without changing original status gates. New tests validate source identity/units/availability/coverage/unknown-vs-zero rules, externally anchored backup byte identity and sampler teardown. Real local restore verifies owner and foreign-owner application reads through authenticated SQL. Chrome launch remains blocked rather than marked passed. Provider telemetry, physical phones, whole-project/off-device recovery, independent data, final serving models and actual Dexcom C1-C3 eligibility remain conditional.


## 24. December 4: provider operations and recovery inventory

Read-only provider audit and whole-project recovery preparation are complete. Provider /data available space is measured (1,452,068,864 bytes), WAL agrees across SQL/metrics, and the stricter app additional budget is 9,749,248 bytes at capture. An eleven-component manifest/runbook identifies remaining access, capture, off-device, target and deletion-reconciliation dependencies. No export/restore/provider change; Chrome is deferred by the user. [Audit, validation and exact prerequisites](../reports/provider-recovery-readiness-2026-12-04.md).

Core 61 PASS / 15 PARTIAL / 6 BLOCKED and visual 20 PASS remain unchanged: the current read-only snapshot is not a retrospective pre-write check or full managed recovery. Provider telemetry itself is now observed rather than unavailable. All 33 remote/local migration versions match; body equivalence is not inferred. The runbook requires encrypted off-device readback, an isolated managed target, hosted settings, source/model assets and deleted-account/session reconciliation. Independent data/model/Dexcom gates remain intact.

## 25. December 4: Dexcom C1–C3 assessment preparation delivered

The user approved implementing the source/timing observation adapter and visible readiness checks before any conditional activation. [ADR 0035](../decisions/0035-dexcom-retrospective-readiness.md) and the [delivery report](../reports/dexcom-context-readiness-2026-12-04.md) distinguish retrospective capture-time availability from the earlier strict origin-time research contract. The new GET reads one owned imported connection, rechecks source identity/revision/state and returns aggregate history/event/blocker evidence. Connections and Dexcom meal review display the assessment in account time. Existing sync is reused; no new importer, persisted request, model input execution or registry admission is added.

| Phase | Current state / validation |
|---|---|
| Source/timing observation adapter | Implemented: capture cutoff, source-origin event cutoff, latest revisions/deletions, scope/conflict checks, dose versus rate units, zero versus missing |
| Read-only API | Implemented: configured owner plus trusted tag, user-session/RLS reads, source-change 409, aggregate-only literal-false contract and reviewed OpenAPI |
| UI readiness | Implemented: all C1–C3 unavailable, account-local evidence, clean refresh, owner/source response disposal, C0 flow preserved |
| Engineering verification / local installation | Actual final results and commands are in the delivery report; authored checks do not qualify source data |
| Source insulin and meals/nutrition | Still blocked: verified completeness/provenance and linkage to this same source patient are absent; personal food cannot be assumed matched |
| Model transfer / activation | Still blocked: reviewed executable source adapters and compatible artifacts; current native weights cannot represent C3, and offline fold packages remain quarantined |
| Fresh scientific confirmation | Still blocked: qualified independent matched outcomes/calibration/precision; sandbox data cannot establish formal algorithm accuracy |

Core **61 PASS / 15 PARTIAL / 6 BLOCKED** and visual **20 PASS** remain unchanged. The four confirmed human checks stay closed, Chrome stays deferred, and broader physical-device/managed/off-device recovery prerequisites remain independent tasks. Completing this assessment does not enable Dexcom C1–C3 or promise that adding inputs improves predictions.
