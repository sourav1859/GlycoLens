# Meal log forecast integration implementation plan

## December 6: meal log Edit and Delete from log

Meal edits invalidate reviewed forecast inputs; deleted IDs are removed from selection, with owned cross-tab invalidation. Saved forecasts retain exact prior meal revisions. Meal-log actions reuse existing revision/cancellation contracts. [Implementation and validation](../reports/meal-log-edit-delete-2026-12-06.md).

## December 6: meal forecast time consistency correction

The planned/eaten original-simulation time policy is now enforced at the meal-detail entry. Shared review replaces the duplicate direct action when available. A new legacy request with a different eaten time requires shared review; matching old receipts remain reusable without rewriting their snapshots. [Actual correction and validation](../reports/meal-forecast-time-consistency-2026-12-06.md).

## December 6: unified Forecasts workspace implemented

Plan 27 reuses the saved-meal launcher from Forecasts and meal shortcuts, adds source/task discovery, request progress and late-intent guards, and retains combined/independent semantics and durable native request IDs. Saving/reading is still separate from computation. [Implementation and actual validation](../reports/unified-forecast-workspace-implementation-2026-12-06.md); [72-case ledger](../testing/unified-forecast-workspace-results.json).

## December 3: retain comparison preferences during source preparation

Preparing the comparison's 48-hour virtual source preserves selected foods, original personal meal dates and chosen model/context preferences. It clears the old source-specific review and acknowledgement, requiring another input review before saving. Preferences remain scoped to the existing account/timezone/workspace. Saved charts now explain axis fitting and provide an explicit glucose-scale lock. [Follow-up evidence](../reports/context-comparison-selection-scale-followup-2026-12-03.md).

## December 3: engineering acceptance closure

Breakfast/lunch/dinner/snack review/save/run journeys pass on desktop/touch, alongside existing entry/day selection. Comparison history offers **View historical research evaluation** for labelled prior research aggregates; the selected meal scenario still has no matching outcome score. Source ownership, immutable portions and account-local times are preserved. Dexcom food remains associated C0 context and does not alter the glucose-only curve. [Completion evidence](../reports/context-comparison-completion-2026-12-03.md). This latest checkpoint supersedes earlier dated open engineering lists below.

## December 3: four human checks confirmed complete

The user confirmed that keyboard navigation, 200% browser zoom, screen-reader use and color differentiation all passed. These four items are recorded as user-verified and removed from the remaining-work list. Current comparison acceptance is 29 PASS / 46 PARTIAL / 7 BLOCKED / 0 NOT_RUN; the visual supplement is 19 PASS / 1 PARTIAL (the separate logout/Back matrix remains open). Broader device/journey coverage, scientific evaluation and operational recovery remain separate. [User-reported acceptance evidence](../reports/context-comparison-human-acceptance-2026-12-03.md). Earlier checkpoints below retain their historical status.

## December 3: saved comparison visualizations installed

Band-recognition follow-up: C0/Teal, C1/Orange, C2/Blue and C3/Purple now have an explicit Band color key with matching texture swatches, colored isolation cards and stronger interval outlines. Context hues stay pinned across model/order/visibility changes. Overlaps still blend; Isolate shows one original interval clearly.

The saved comparison result page now provides zoom, matrices/differences and curve-matched interval inspection. Meal selection, revisions, source mapping and explicit save/run boundaries are preserved. Users can inspect existing results through Input comparisons → View comparison result without running the models again. This change does not extend Dexcom model eligibility or make meals influence a CGM-only trend. [Delivery evidence](../reports/context-comparison-visualizations-2026-12-03.md).

## December 3: forecast task and result navigation clarity

The virtual review now has an explicit **Single forecast / Compare C0–C3 inputs** task choice; only the chosen workflow's controls are shown. **Save and open comparison** closes the modal and opens the validated saved comparison page, where **Run or resume comparison** generates the curves and announces saved-result progress. Saving/reading never starts inference. A completed single forecast opens its result, while multiple/unfinished groups open their saved request status; closing or changing scope prevents late redirects. The local web update passed 225 frontend tests and 16 authored desktop/mobile browser checks. API/model contracts, scoped admission, account-local time, scientific acceptance and pending human/recovery checks are preserved. [Observed UI checks](../reports/context-comparison-implementation-2026-12-03.md#december-3-ui-follow-up-separated-tasks-and-saved-page-navigation).

## December 3: research comparison implementation

The same saved-entry/day/meal-slot review now launches a separate context comparison in its virtual branch. This does not change the breakfast/lunch/dinner/snack selection semantics or old combined/independent forecast contracts. New history/result buttons and explicit save/run controls are separate from the existing selected-meal request tables. [Plan 26](GlycoLens_26_Context_Ablation_Comparison_Implementation.md) core engineering is implemented: owned saved C0–C3 virtual research comparisons, frozen LightGBM C0–C2 diagnostics, sequential recovery and persistent result views. [Actual evidence](../reports/context-comparison-implementation-2026-12-03.md) and the [82-case ledger](../testing/context-comparison-results.json) separate complete/partial/blocked/unrun variants. The separately approved local comparison pilot is enabled for the existing single disposable account; the shipped template stays default-off. Chronos C0–C3 and frozen LightGBM C0–C2 are offered only for virtual research. Human accessibility and off-device recovery remain pending under the explicit exception; newly trained profiles stay unavailable. Qualified new-profile data, independent calibration/accuracy, human accessibility and off-device recovery remain pending.

## December 3: account-local forecast times and truthful readiness

December 3 sync follow-up: all current saved accounts now use `America/New_York` after the user-authorized update of the sole UTC disposable test preference. Stored meal/glucose instants are preserved. A repeat-sync bug omitted the UTC suffix on `lastSyncTime`; this is repaired and installed locally with backend/UI regressions passing. During diagnosis, changes exceeding the 48-hour window required same-sandbox-user consent/reconnect and a fresh bounded import. The user subsequently completed that flow; a read-only aggregate check confirmed one succeeded request and one stored prediction. The source-age rule, model capability, pilot scope and formal gates are unchanged. See [sync repair and recovery evidence](../reports/dexcom-meal-forecast-implementation-2026-12-01.md#december-3-repeat-sync-repair-and-test-account-timezone-update).

The user chose the saved account timezone for forecast UI, matching meal-day grouping across devices. Review, source choices, simulation starts, Dexcom charts/tables and saved trend/request history now use that timezone consistently. Virtual starts are prefilled from the source and edited as local date/time; conversion to UTC rejects missing/repeated clock-change times instead of guessing. Stored/API timestamps, original meals and glucose, source-time policy and server history/five-minute checks are unchanged.

Complete-but-stale Dexcom history is distinguished from missing/invalid samples, with a link to manual sync and an explanation that availability refresh does not import readings. The existing one-account Chronos pilot remains enabled under the December 1 exception. Selected food does not influence its CGM-only curve: 24 five-minute future points cover two hours after the latest eligible source reading. The 48-hour age rule, conditional LightGBM/meal-response work and partial formal/human/recovery gates remain unchanged. See [UI validation evidence](../reports/dexcom-meal-forecast-implementation-2026-12-01.md#december-3-account-time-and-readiness-clarity).

## December 1: Dexcom CGM-only trend engineering, execution disabled

[Plan 25](GlycoLens_25_Dexcom_Meal_Forecasting_Implementation.md) core engineering now includes versioned alignment, separate source-aware requests/results, meal review, explicit model blockers and owned history. The managed-dev additive schema/forward fix and local build retain execution **off**. [Actual implementation evidence](../reports/dexcom-meal-forecast-implementation-2026-12-01.md) and the [72-case ledger](../testing/dexcom-meal-forecast-results.json) separate automated checks from partial/unrun acceptance. This is a CGM-only trend with meals as associated context; LightGBM C1 and meaningful meal effects remain conditional. Prior dated checkpoints below retain their original meaning.

## November 30: proposed Dexcom meal-to-forecast follow-up

[Plan 25](GlycoLens_25_Dexcom_Meal_Forecasting_Implementation.md) proposes an executable sandbox branch from this shared meal selection. Authoritative portions/revisions remain shared; C1 groups with the same source/model input share a trend rather than imply different dinner effects. Existing virtual execution remains implemented and unchanged.

Related implemented follow-up: [Plan 24](GlycoLens_24_Dexcom_Sandbox_Integration.md)
adds an explicit Dexcom sandbox context to this shared saved-meal review, including
server totals, quality/eligibility and immutable hypothetical research snapshots.
Sandbox execution stays blocked and personal-source P0, future-schedule S0 and
meal-response accuracy gates remain open. Legacy virtual execution is preserved.
The user-approved single-owner local connector pilot has observed consent and
a successful first 24h import; this does not enable sandbox forecast execution.

Date: November 30, 2026 (America/New_York).
Status: **IMPLEMENTED IN CONTROLLED DEVELOPMENT; ACCEPTANCE PARTIAL**.

Connect saved meal selections to the existing predictor without re-entering foods.
Place the primary action in Meal Log, preserve the Forecasts results/history area,
and keep personal glucose predictions distinct from virtual-patient scenarios.
The subsequent user instruction authorized implementation. F0-F8 engineering, the
additive development migration and local rollout are implemented. The execution
record below distinguishes completed checks from remaining acceptance variants.
P0/S0, model training and public deployment remain outside this delivery.

Companions: [100-case test catalog](../testing/meal-log-forecast-test-cases.md),
[execution ledger](../testing/meal-log-forecast-results.json),
[accepted ADR 0029](../decisions/0029-meal-log-forecast-selections.md), and
[handoff](../tooling/meal-log-forecast-plan-handoff-2026-11-30.md).

## 1. Outcomes and delivery boundaries

The initial delivery, F0-F8, lets a person select saved meals, inspect the exact
portions/nutrients used, choose a supported interpretation, and obtain durable
research results using an explicitly identified owned simulation source.

Two source policies are implemented:

| Policy | Inputs and origin | Meaning |
|---|---|---|
| original_simulation | Simulation meals from one owned source, using their validated event times and eligible pre-origin context | Forecast an existing simulated meal event |
| virtual_scenario | Personal saved food/portion snapshots, explicitly reused at a chosen owned source's eligible virtual origin | Test these foods with a virtual patient; not the person's historical or future glucose |

A request has one input workspace and one execution source. Mixed personal and
simulation selections, or mixed original simulation sessions, are rejected.
For virtual_scenario, original meal times remain provenance; they are never
rewritten to the virtual epoch. Separate selected meals can be independent
comparisons at the same disclosed virtual context. This does not reconstruct
breakfast-to-dinner physiology.

P0 is a separately gated future phase for genuine personal glucose/context
integration. S0 is a separately gated research phase for timed future-meal schedules
or a continuous day forecast. Neither is required to call F0-F8 engineering
complete, and F0-F8 must not be described as complete personal forecasting.

Retain the monorepo, modular monolith, managed cloud development Supabase, current
adapter interface, Chronos default and opt-in LightGBM. No catalog release or
nutrition admission change, prescription, insulin recommendation, clinical meal
grade, foundation-model training, cohort reuse, new paid model API, or automatic
model promotion is included.

## 2. Baseline and unresolved product limits

Source inspected during the preceding review:

| Area | Current behavior | Implementation consequence |
|---|---|---|
| Meal Log | MealCalendar selections support copying; slot rows use the current page | Add an explicit forecast selection mode and complete bounded day/slot resolution |
| Save | MealComposer returns a durable meal ID and dispatches meals-changed | Extend successful-save handling; never forecast an unsaved or stale draft |
| Forecast API | ForecastCreate accepts one meal_id | Add selection endpoints while retaining the old endpoint |
| Eligibility | forecast_meal rejects personal meals | Preserve this guard; virtual food reuse must be explicit, separate and labeled |
| Context time | Inference uses recorded_at; eaten grouping uses consumed_at | Define group origin independently; never rewrite old forecasts |
| LightGBM history | Previous carbs come from simulator meal_events metadata | Keep source events for virtual execution; use real logged event history only in P0 |
| Storage | A forecast is tied to one meal/revision through app_commit_forecast | Add group input provenance and a new trusted commit path |
| Results | Personal history is empty; SavedForecast redirects outside demo | Add typed result dispatch and preserve legacy links; P0 extends personal routing |
| Capacity | Latest documented logical reserve headroom is small | Remeasure before retaining tables, indexes, snapshots or pilot forecasts |

The preceding review ran 29 existing offline tests covering workspace/context/model/
transport/concurrency behavior. This is baseline evidence, not acceptance for any
new selection case. No new model inference or matching-outcome accuracy was tested.

The [existing sensitivity report](../reports/meal-response-sensitivity-2026-11-12.md)
records Chronos FAIL_INVARIANT at the declared tolerance and only limited synthetic
carbohydrate sensitivity for LightGBM. The latter's current-meal features do not
use protein, fat or fiber. Preserve these findings and interval qualifications.
The current [recorded-events encoding](../../research/models/adapters/covariates.py)
supports one origin meal and zero future meal impulses. Generic library future-
covariate support does not make a meal schedule implemented or validated.

## 3. User experience and selection semantics

### Placement

- Add a compact Forecast action to an eligible meal entry/detail. It opens the
  same review with one selected ID; it does not start inference immediately.
- Add Select breakfast/lunch/dinner/snack shortcuts and a Select meals for this
  day action. Meal type is a selection convenience, never a timing inference.
- Show a persistent Review forecast (N) bar when entries are selected. Use a
  sticky mobile bar above navigation and a desktop summary. Review exposes
  blocked entries and lets the user remove them explicitly.
- Keep copying a separately labeled action. Existing copy checkboxes must not
  silently acquire a forecast meaning. Avoid nested buttons inside MealRows links.
- After durable saving, offer Save and review forecast / Add saved meal to selection.
  Saving and inference have separate receipts: model failure leaves one saved meal.

### Interpretation

combined_meal requires explicit confirmation that the selected entries constitute
one event, plus a confirmed origin. Sum saved portion totals exactly once. A
multi-item saved meal is one selected entity, not an invitation to add its items
again. For original_simulation, all selected event instants must already agree;
changing a historical event time requires a separately reviewed scenario.

independent creates one group per selected meal, with one result/failure per group.
original_simulation uses each group's eligible event context. virtual_scenario
compares separate food scenarios at the same explicitly selected virtual origin.
Never concatenate these curves, add their glucose values, use predicted glucose
as observed history, or title this a day forecast.

A user can intentionally model several distinct entries as a new combined virtual
meal, but review must disclose their original different times and confirm the new
scenario interpretation. No automatic time threshold or same-slot grouping.

### Dynamic behavior

Store selection as owner + input workspace + source policy + scope + meal ID/revision.
Deduplicate IDs, retain selection across pages within the scope, and display count
and summaries for the full selection, not just visible rows. Day/slot selection is
an explicit snapshot of matching IDs; new unseen meals are not silently added.
A saved new meal joins only through the explicit add action.

Edits, cancellation, timezone/date/workspace/source/account changes invalidate
affected review state; cancellation removes eligibility with a visible notice.
Cancel stale requests using a generation token or AbortController. Source changes
require a new review. Clear private selection on logout/account switch; do not put
meal names/nutrition or Auth tokens into URLs or persistent browser storage.

Automatically refresh a debounced read-only preview after stable changes. Show
calculating, failed/retry, true unknown and confirmed numeric zero separately.
Do not run inference on every checkbox or portion edit. No silent exclusion or
partial-day interpretation is allowed.

Adopted initial bounds are 50 selected saved meals and 10 execution groups per
request. The implementation also caps frozen inputs at 1 MB and input-event history
at 600, with five execution attempts and five-minute recoverable leases. An oversized day is
reported as oversized; no truncation or hidden second batch. These are bounded development engineering limits, not clinical thresholds.

## 4. Implemented API and immutable input contract

The endpoints below are implemented. GET capabilities and paginated request history
are also available; the reviewed OpenAPI snapshot records their exact contracts.

| Endpoint | Responsibility |
|---|---|
| POST /api/v1/forecast-selections/resolve | Resolve explicit IDs or a day/slot filter into a complete bounded owned ID/revision set; no writes |
| POST /api/v1/forecast-selections/preview | Build groups, authoritative saved totals, eligibility, source/origin disclosure and expected-input digest; no writes/model call |
| POST /api/v1/forecast-requests | Revalidate the confirmed preview, freeze inputs and create an idempotent request/group receipt |
| GET /api/v1/forecast-requests/{id} | Return owned group states/results and recover after navigation or lost responses |
| POST /api/v1/forecast-requests/{id}/groups/{group_id}/execute | Execute one claimed, frozen group and durably commit a validated result |
| GET /api/v1/forecasts/models | Add capabilities; keep old fields and default compatible |

A preview/create contract includes selection_schema_version, mode, source_policy,
input_workspace, meals [{meal_id, expected_revision}], explicit execution source
and origin policy, model_key, and the expected preview digest on create. A create
also has an idempotency key. Derive the owner from verified Auth. Do not accept
client nutrient totals, owner IDs, arbitrary model paths, or raw CGM as authority.

Resolve filters on the server using the confirmed profile IANA timezone and
consumed_at for logged meals / recorded_at for planned meals. Use a consistent
query/snapshot and inspect at least cap+1 matches to detect overflow. Never rely
on the calendar's 20-row page. Re-resolve stale revisions before creation.

Return stable reason codes: NO_PERSONAL_SOURCE, REVIEW_REQUIRED, STALE_REVISION,
CANCELLED_MEAL, INCOMPLETE_NUTRITION, MIXED_SOURCE, INVALID_ORIGIN,
INSUFFICIENT_HISTORY, SOURCE_UNAVAILABLE, UNSUPPORTED_SCHEDULE and LIMIT_EXCEEDED.
Use 401 for invalid sessions, non-enumerating 404 for inaccessible IDs, 409 for
stale/conflicting requests, 422 for invalid/unsupported inputs, 429 for temporary
capacity, and 503 for unavailable validated model/storage. Freeze exact status/
reason mapping in F0 rather than exposing database error strings.

A preview digest is an optimistic concurrency check, not an authorization token.
Recompute/validate all inputs on create. Bind it to exact membership/revisions,
mode/group mapping, policy/workspaces, origin/timezone, source/context identity,
snapshot values and model identity. Canonicalize unordered selections. A changed
selection or model requires new review and a new key.

Client selection and filter resolution deduplicate repeated IDs. A malformed
explicit preview/create payload containing duplicate meal IDs is rejected with
422; a meal cannot belong to multiple groups in the same request.

Capability additions should identify required nutrients/history/event coverage,
required protocol, supports_combined_origin, supports_future_meals=false, and the
meal-response limitation. Model availability is separate from meal eligibility.
Chronos requires the existing 24 regular five-minute samples, insulin and four
nutrition channels. LightGBM requires 288 samples, verified protocol/events/masks,
current carbs and exact bundle/calibration identity. Unknown unused macros may
remain unknown for LightGBM if capability-specific validation confirms this; never
invent values to satisfy the old generic UI gate.

## 5. Proposed persistence and trust boundaries

Use additive request/group records; do not create a fake logged aggregate meal.

- forecast_requests: verified owner, input/execution workspace, mode/policy,
  canonical payload hash, idempotency key, schema version and timestamps.
- forecast_request_meals: request + group membership, source meal ID/revision,
  original event time, immutable saved portion/nutrition/provenance snapshot.
- forecast_request_groups: request, stable ordinal, explicit origin/source,
  frozen aggregate/model context and digest, state, attempt/lease metadata,
  result reference and privacy-safe error category.
- forecasts: optional unique request_group_id. Group results use null meal_id
  and meal_revision; membership is in the input records. Legacy results keep
  their existing single-meal fields. Add checks permitting only a valid legacy
  anchor or group anchor, with compatibility for inspected legacy rows.

F0/F3 must inspect all current constraints before choosing exact DDL. Retain
forecast_points and inner forecast response schemas/interval definitions.
Introduce a new trusted preparation/commit RPC instead of relaxing
app_commit_forecast's one-meal/source/origin guarantees. Only server-owned
derived writes are allowed; ordinary reads remain Auth/RLS scoped. Verify owner
consistency for every request, group, selected revision, source and result.
New RPCs require explicit grants/revokes, trusted-call allowlisting and forged-
payload tests; do not expose them through an unrestricted privileged function.

Creation locks/rechecks selected meal revisions and source identity before freezing.
At result commit recheck relevant current meal revisions/cancellation, claimed
attempt, input hash and model identity. A change during inference yields a stale
group requiring review, not a result presented against a newer meal. Changes
after successful commit do not alter the historical result or its inputs.

Do not overwrite original personal meal timestamps, states, quantities or totals.
Virtual food reuse executes under simulation and stores its original personal
provenance only in owned input snapshots. It neither creates an eaten meal nor
imports personal meal events into the virtual patient's physiological history.

Existing forecast lists remain compatible: legacy clients do not receive group
rows with unexpected null single-meal fields. New clients opt into a typed union
or versioned list contract. Direct result reads identify input_kind and actual
execution workspace. Do not infer that every future result belongs to /demo.

Extend account export/deletion and retention together. Deletion removes owned
input copies/results under the existing immediate-deletion policy. Do not create
a new archival copy of personal health records or silently prune old forecasts
to make room. Measure actual snapshot/point/index/receipt growth before cloud apply.

## 6. Clock, context and execution rules

For a new original_simulation group, use consumed_at for logged meals and the
confirmed planned event time for planned meals. Show recorded_at separately
when different. Normalize to an eligible five-minute origin through an explicit
reviewed alignment policy: reject off-grid events initially rather than silently
rounding. Preserve the user's exact original event timestamp as provenance.
No old meal or forecast receives timestamp normalization.

For virtual_scenario, the chosen virtual origin is independent of personal event
time and is visibly confirmed. No real-now glucose claim, future source-clock
borrowing or timestamp shifting is permitted.

Historical context must contain only source readings/events available at or before
origin, including ingestion/availability cutoffs where recorded. Simulator
meal_events remain the historical meal source for virtual execution. Current
selected nutrients enter once at origin and are excluded from previous-carb bins.
Unselected earlier source meals remain valid background history. Personal meal
history enters actual personal physiological context only under P0.

The current one-process model lock is retained. The server claims one group with
a bounded lease/attempt token before inference; the client may sequence requests
for progress but cannot supply/alter their frozen inputs. A competing request
gets busy/in-progress status. A lost response is reconciled through GET before
retry. An expired lease can be reclaimed only with compare-and-set attempt rules;
a late old worker cannot overwrite a newer attempt or produce another result.

Group transitions: READY -> RUNNING -> SUCCEEDED, FAILED_RETRYABLE, FAILED_FINAL
or STALE_REVIEW_REQUIRED. Retrying preserves the same frozen inputs and only
retries eligible failed groups. A successful group is never rerun by a batch retry.
Request summaries derive from group states, including partial completion.
No new background queue or always-on worker is required for this first bounded,
resumable per-group design. Multiple-worker rollout needs a separate capacity/
locking assessment beyond the present single-worker runtime.

New group results initially disable legacy actuals and portion-scenario actions
unless their handlers explicitly support the group input schema with tests.
Keep existing single-meal features operational. In particular, preset simulator
future is not matching ground truth for arbitrary reused personal foods.

## 7. Phase sequence and exits

F0-F8 are sequential at their dependency boundaries. UI scaffolding may proceed
against frozen fixtures once F0 is complete; later phases cannot bypass their
data/model gates. Estimates are focused developer days, not course commitments.

| Phase | Dependencies | Estimate | Output | Exit cases |
|---|---|---:|---|---|
| F0: contracts, baseline and fixtures | This draft and current source | 1 | Frozen scope, modes, limits, schemas, independent oracles, baseline | GL23-F0-01 through 08 |
| F1: selection and button placement | F0 | 1-2 | Per-entry/day/slot selection, complete resolution and scoped state | GL23-F1-01 through 10 |
| F2: preview, grouping and eligibility | F0; F1 fixtures | 2 | Read-only authoritative preview, time/policy/model validation | GL23-F2-01 through 12 |
| F3: durable inputs and trusted writes | F2; capacity/DDL review | 2-3 | Additive migration/RLS/RPC, snapshots, retries and export/deletion | GL23-F3-01 through 12 |
| F4: model execution and batch recovery | F3 | 2-3 | Frozen input builders, per-group execution, busy/retry/recovery | GL23-F4-01 through 12 |
| F5: logging-to-review integration | F1-F4 | 1-2 | Shared responsive review and save/add handoff | GL23-F5-01 through 10 |
| F6: results and compatibility | F4-F5 | 1-2 | Group result/history, links, truthful scope, old-route compatibility | GL23-F6-01 through 10 |
| F7: integrated validation and performance | F0-F6 | 2-3 | Real scoped dev evidence, accessibility, regressions and measurements | GL23-F7-01 through 08 |
| F8: controlled local rollout and handoff | F7 exits and evidence | 0.5-1 | Capability rollout, recovery rehearsal and final result package | GL23-F8-01 through 08 |
| P0: personal source integration | Separate source/privacy/protocol decision | Estimate after source selection | Personal clock/context, logged past meals, real-source routing and evidence | GL23-P0-01 through 06 |
| S0: scheduled-meal research | Separate scientific scope and frozen protocol | Estimate after protocol | Versioned timed covariates, baseline comparison and new validation | GL23-S0-01 through 04 |

F0-F8 total: approximately 13-19 focused engineering days plus human review and
external prerequisites. Re-estimate after F0. No deadline in Plan 06 is changed.

### F0 work and gate

Capture commit/dirty-tree manifest, actual runtime capability and old/new route
contracts without reading secret values into evidence. Define all 100 case rows,
fixture versions, stable reasons, input/result schemas and exact oracle outputs.
Freeze source policy and timing semantics, caps and output compatibility. Record
old personal/simulation meal/forecast digests privately before eventual live work.
Exit requires the designed contracts to reject unsupported day/schedule and
personal-source paths, plus deterministic fixture/oracle review. This is not
approval to enable the phase or run cloud changes during drafting.

### F1 work and gate

Refactor linked MealRows into accessible content/actions, add forecast selection
mode and complete bounded resolve calls, preserve separate copy behavior, and
share one selection state keyed to owner/workspace/source/date scope. Add empty/
oversized/error/loading states and explicit save-to-selection hook shape.
Exit requires complete off-page membership, duplicate prevention, truthful counts,
and all invalidation/recovery cases; screenshot-only evidence is insufficient.

### F2 work and gate

Build one selection service for snapshot resolution, mode/group construction,
totals, origin alignment, missingness and capabilities. Distinguish original
simulation from explicit virtual food reuse. Return full inputs, block reasons
and expected digest without writing data or invoking a model.
Exit requires exact synthetic nutrient oracles, context cutoff/coverage tests,
mixed-source denial, race/out-of-order protection and no hidden excluded meals.

### F3 work and gate

Inspect current DDL/grants and implement compatible request/group/membership
storage, trusted preparation/commit, direct-write denial and account lifecycle
coverage. Validate full-size migration replay and logical plus projected growth
capacity before any reviewed dedicated development apply.
Exit requires atomic failure, ownership/RLS/forgery tests, idempotency/concurrency
checks, unchanged original meal/catalog/model/forecast facts and verified cleanup.
No cloud apply if required capacity cannot be established.

### F4 work and gate

Translate frozen groups through the common adapter, retaining feature dimensions,
units, masks and exact model/bundle/calibration identities. Introduce attempt
claims, per-group progress/retry and failure redaction. Keep model changes out of
selection toggles and preserve default/optional model behavior.
Exit requires single-entry parity, combined nutrient delivery exactly once,
independent-context separation, leakage tests, timeout/restart recovery and
durable duplicate prevention. Synthetic input sensitivity is reported separately.

### F5 work and gate

Connect new/detail/log/quick-add flows to one review, displaying selected foods,
saved portions, grouping, original/execution times, model limits and source.
Reuse AdaptiveDialog and current tokens. Preserve URL/scroll/focus, safe-area
clearance and current authoritative preview/save behavior. Ensure no nested
dialog/list action triggers a second save, row navigation or selection.
Exit requires successful-save-only handoff, no duplicate meals, responsive
geometry, keyboard/focus tests, slow-network errors and stale-result rejection.

### F6 work and gate

Add typed legacy/group results and compatible list/history filtering. Show every
contributing meal revision and exact virtual source/origin. Use the existing chart,
summary/table and units. Add group membership backlinks to meal details without
claiming the result follows a later revision. Gate unsupported actuals/scenarios.
Exit requires old bookmark/read/export compatibility, no wrong-workspace redirect,
truthful labels, preserved values after later edits and owned deletion/export.

### F7 work and gate

Run the narrow-to-broad validation ladder below. Use run-scoped synthetic owners
against the exact approved cloud-development target, a cached genuine model/
simulator path for declared transport tests, and installed Chrome for human/manual
acceptance. Keep intercepted fixture, headless, real-browser and human results
separate. Measure cold/warm performance, failures and capacity.
Exit requires all applicable case variants observed, no unresolved integrity/
authorization/source defect and an explicit report of partial/manual evidence.
Passing engineering does not overturn Chronos capability failure or prove accuracy.

### F8 work and gate

Add a server-owned proposed capability flag
GLYCOLENS_MEAL_FORECAST_SELECTION_ENABLED, default false, consumed by the frontend.
Unknown/off restores existing compatible UI/reads and rejects new selection
execution while preserving owned results and receipts. Do not disable source/
ownership guards. An already valid claimed attempt may finish its commit after
disablement; no new group claims start. Rehearse compatible schema -> API -> UI deployment ordering,
stale clients, off/on, interrupted group recovery and scoped cleanup.
Exit requires the result ledger, final manifest, data-preservation report, residual
risk/handoff and observed recovery; public deployment is a separate task.

### P0 conditional work and gate

Select an approved personal data source, provider rights/latency/retention model,
consent/privacy boundary, credential handling and timestamp/availability semantics.
A sandbox feed is not personal physiological validation. Design real insulin/event
coverage and distinguish no recorded event from unknown coverage. Personal
logged meal history supplies earlier carbohydrates with deduplication; later-
known events/outcomes cannot enter a prospective forecast.

Implement source-aware personal storage, eligibility, forecast list/detail/Home
routing and outcomes under a separate accepted design. Do not drop personal
rejection until these paths and source rights pass. Source connector technical
acceptance and scientific forecast acceptance are separate; sparse/stale/
unsupported context remains unavailable. No provider is selected by this draft.

### S0 conditional work and gate

Freeze a separate schedule feature version, known-at-origin future meals, horizon
and evaluation conditions. The current origin-only representation must fail
closed on scheduled meals. Compare against the unchanged origin-only model and
persistence on a newly approved, properly split source. Do not reopen consumed
cohorts as untouched tests, invent future glucose/insulin, fit calibration on
test outcomes, or label stitched independent predictions a continuous forecast.

## 8. File and documentation impact

| Area | Existing entry points | Proposed additions/change |
|---|---|---|
| Selection | frontend/src/features/meal/MealCalendar.tsx, MealHistory.tsx, MealDetail.tsx | Shared selection hook/component; accessible row actions |
| Saving/review | MealComposer.tsx, QuickAddMeal.tsx, MealDrafts.tsx, useMealPreview.ts | Durable-ID handoff and one shared forecast review |
| Results | frontend/src/features/forecast/ForecastHistory.tsx, SavedForecast.tsx, ScenarioPanel.tsx | Typed group results, progress/history and guarded actions |
| Client contracts | frontend/src/lib/application-api.ts, meal-facts.ts; types/forecast.ts | Versioned selection envelope; retain inner chart schemas |
| API/service | backend/app/api/forecasts.py; services/inference/application.py, registry.py, tabular_context.py | Selection routes/service and frozen-group builder/runner |
| Storage/security | backend/app/db/trusted.py; supabase/migrations | New allowlisted RPCs, additive tables/constraints/RLS; migration 20261130201341 applied in controlled development |
| Lifecycle/context | source/workspace, profile export/deletion and home/nutrition APIs | Owner cleanup, compatible source/result dispatch; P0 context later |
| Tests | backend/tests; frontend/src feature tests; frontend/e2e and e2e-live; tests/sql | Case-mapped unit/API/SQL/browser/live suites |
| Governance | plans 00/01/02/03/04/05/06/08/09/17/18/19/22, README | Implemented development status and evidence links; new Plan 23, ADR/test catalog/ledger/handoff |

Plan 07 and research protocols 11-16 are reviewed by relevance and unchanged:
this draft introduces no new literature ranking, dataset, model training,
split, cohort result or calibration. Existing catalog Plans 20/21 and ADRs
0024-0028 remain authoritative and are not rewritten. Any implementation change
to source eligibility or research protocol triggers their relevant review.

## 9. Test execution and evidence rules

The companion catalog has 90 initial-delivery cases and 10 conditional cases.
Every new case starts NOT_RUN. P0/S0 carry scope-gated applicability, not a false
PASS/WAIVED status. The ledger records requirement, fixture, expected values,
variants, observed values, execution time, revision/config, evidence and attempts.
A case is PASS only when all required variants/layers for that case have evidence.
PARTIAL, FAIL, BLOCKED, NOT_RUN and explicitly agreed WAIVED remain separate.
Append failures/retests; never overwrite an unsuccessful attempt with a later pass.

Validation ladder:

1. Documentation/schema/traceability checks and deterministic numerical oracles.
2. Lowest-effective-layer backend and frontend unit/component/contract checks
   with real network denied; include current context/registry/meal/forecast tests.
3. API/SQL transaction, RLS, concurrency and migration tests using synthetic data.
4. Fixture Playwright on an isolated owned port; actual Chrome/manual checks
   separately. Do not contend with port 3001 or assume unrelated port 3000.
5. Explicitly opted-in development Auth/API/native-model/simulator journeys with
   disposable owners, target guards, call limits and exact cleanup inventory.
6. Relevant production lint/typecheck/build, performance/capacity, feature-off
   compatibility and interruption recovery; do not rerun unrelated research suites.

Existing runner families, to be instantiated with actual implemented filenames:

- Backend: available Python runtime -m pytest -p scripts.quality.offline_pytest -q
  followed by the affected backend/tests and contract tests.
- Frontend: pnpm.cmd --dir frontend test -- followed by affected test files;
  pnpm.cmd --dir frontend lint; pnpm.cmd --dir frontend typecheck;
  pnpm.cmd --dir frontend build.
- Browser: set GLYCOLENS_E2E_PORT to a verified unused owned test port and invoke
  the implemented specs through pnpm.cmd --dir frontend e2e. Set
  GLYCOLENS_BROWSER_CHANNEL=chrome only when testing installed Chrome.
- SQL/live runners: new scoped runner names and target/run guards must be
  implemented/reviewed before invocation. No guessed commands, hosted reset,
  broad cleanup, paid recipe calls or unapproved private-data fixtures.

The existing .venv launcher points to an unavailable host interpreter in the
current sandbox. The prior baseline used available Python 3.12 with installed
project dependencies. F0 must record the real runner; do not alter user runtimes
or install packages solely to claim a draft validation.

Performance budgets proposed for F7, not measured claims:

- At most one debounce-resolved preview per stable change (proposed 300 ms);
  source-scope changes cancel/invalidate prior responses.
- Resolve/preview warm p95 <=1.5 s at the configured 50-meal/10-group bounds,
  over >=100 probes covering grouping, missingness, pagination and failures.
- No model execution on selection changes, no per-card catalog refetch, and no
  extra provider/LLM call required to forecast saved immutable nutrition.
- Measure cold/warm model-only and end-to-end p50/p95/error rate separately,
  including 1, 5 and 10 groups and two competing clients. Set final model timeout/
  lease budgets from observed deployment measurements; no invented latency promise.
- Capture response/snapshot/index/point bytes and query plans. Logical DB +
  measured retained additions + projected agreed pilot workload + 100,000,000-byte
  reserve must remain <=400,000,000 bytes. Physical/WAL headroom is a separate
  observation. No automatic quota upgrade or deletion of history/archive.

## 10. Acceptance, rollout and recovery

F0-F8 engineering acceptance requires: complete selected membership; exact saved
portion inputs; explicit combined/independent and original/virtual semantics;
eligible past-only context; durable retry-safe results; owner/source separation;
legacy compatibility; usable mobile/keyboard flow; preserved original records;
and actual evidence for all applicable case variants.

Scientific disposition remains separate: input plumbing can pass while meal-
response capability fails; matching-outcome accuracy requires the existing
separate GL-P09-012 protocol or a newly accepted equivalent. Show the present
model limitations in review/results. Do not set numerical accuracy/monotonicity
thresholds after observing new outputs.

Capture private baseline digests and capacity before any controlled development
apply. Use additive migration and compatible readers, then gated API/UI. Rollback
means disable new selection execution, preserve accepted records/results and
correct forward. Do not drop user inputs, reset cloud, move virtual meals into
personal totals, replace the default model or rewrite prior forecast snapshots.
Interruption preserves successful groups and recoverable attempts.

Draft completion means local linked artifacts, 100 unique catalog/ledger cases,
all statuses NOT_RUN, validated document consistency and reported Graphify scope.
Implementation completion requires F8 evidence and explicit remaining P0/S0
status. Public release, clinical validation and course milestone acceptance are
not inferred from either.

## 11. Reference evidence

- [Plan 19 workspace boundary](GlycoLens_19_Personal_and_Simulation_Workspaces.md)
- [Plan 18 model integration](GlycoLens_18_M2_Closure_and_LightGBM_Integration.md)
- [Plan 22 current logging UI](GlycoLens_22_Figma_UI_Refresh_Implementation.md)
- [Meal response sensitivity](../reports/meal-response-sensitivity-2026-11-12.md)
- [Forecast API](../../backend/app/api/forecasts.py)
- [Inference and personal-source rejection](../../backend/app/services/inference/application.py)
- [LightGBM context builder](../../backend/app/services/inference/tabular_context.py)
- [Existing trusted forecast commit](../../supabase/migrations/20261113031950_forecast_model_identity_and_calibrated_intervals.sql)
- [Official Chronos future covariate API](https://github.com/amazon-science/chronos-forecasting/blob/main/src/chronos/chronos2/pipeline.py)
- [Carbon selected-record batch actions](https://www.carbondesignsystem.com/building-blocks/core/components/data-table/guidelines)
- [Supabase owner RLS](https://supabase.com/docs/guides/database/postgres/row-level-security)


## 11. November 30 implementation and acceptance record

The user approved complete implementation after the draft. The shared review is
mounted once per account/workspace/timezone and retains ID/revision selection in
memory. Day/view changes clear scope; paging preserves it. Complete server day/slot
resolution does not depend on the displayed page. Original-simulation grouping
uses consumed_at for logged entries and recorded_at for planned entries. Personal
food reuse requires an explicit owned virtual source and reviewed origin.

Meal row/detail shortcuts and optional save-then-review enter this same flow.
Review shows original times, frozen portions, five saved nutrient totals, unknown
values/known subtotals and model/source limitations. Edits invalidate confirmation;
Refresh saved revisions reloads current facts explicitly. Cross-tab invalidation
uses an owner-scoped BroadcastChannel, with server revision checks authoritative.
No inference runs on selection/preview. Independent requests have per-group durable
states and resume from saved history after navigation; successful groups are reused.

Migration 20261130201341 adds requests/groups/memberships and a nullable unique
group anchor on forecasts. Owner reads use RLS and active sessions; trusted RPCs
bind the independently verified owner, validate frozen facts/context, lock revisions,
claim attempts and atomically store 24 output points. Old list clients exclude group
rows by default; new clients opt in. Existing charts retain their original schemas.
Exports and account cascades include copied inputs. Group actuals/portion comparisons
are unavailable. A forward capacity follow-up (migration 20261130203614) reserves pending result copies.\nA 1 MB input cap and logical-size-plus-growth-plus-100 MB reserve
guard bound retained development writes; physical/WAL capacity is not certified.

See [the implementation report](../reports/meal-log-forecast-implementation-2026-11-30.md)
and [actual case ledger](../testing/meal-log-forecast-results.json) for commands,
measured outcomes, failed attempts/retests and missing variants. Engineering is
implemented and the local pilot is enabled; phase acceptance is not uniformly PASS.
Human Chrome/screen-reader acceptance, wider model-batch resource/load distributions
and the full interruption/failure matrix remain open. P0/S0 stay NOT_RUN and gated.
