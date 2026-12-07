# Unified Forecasts and simulation workspace implementation plan

## December 6: meal log Edit and Delete from log

Meal-log Edit/Delete from log actions now accompany shared forecast entry. Changes invalidate forecast review and refresh matching logs/totals without computing or rewriting saved forecasts. Nutrition-page read-only rows do not display inactive mutation controls. [Implementation and validation](../reports/meal-log-edit-delete-2026-12-06.md).

## December 6: meal forecast time consistency correction

The meal-detail shortcut now uses one shared forecast review when available, displaying the event time and authoritative forecast start. The direct compatibility executor cannot silently use a different eaten time. Existing saved inputs and rollback-compatible equal-time requests remain intact. [Actual correction and validation](../reports/meal-forecast-time-consistency-2026-12-06.md).

Date: December 6, 2026 (America/New_York). Status: **APPROVED AND IMPLEMENTED; ACCEPTANCE QUALIFIED**.

The user approved complete implementation after the initial analysis. The shared
frame, Forecasts hub, compact history API/UI, local-time dialogs and progress/recovery
changes are implemented. [Actual implementation and validation](../reports/unified-forecast-workspace-implementation-2026-12-06.md)
and the [72-case result ledger](../testing/unified-forecast-workspace-results.json)
record completed checks and remaining variants. Earlier findings below describe
the pre-change baseline; proposed details are governed by the implementation record.
Execution controls, model admission, stored snapshots and earlier acceptance results
remain unchanged. No database schema migration was required.

Companions: [ADR 0036](../decisions/0036-unified-forecast-workspace.md)
and [test cases and validation protocol](../testing/unified-forecast-workspace-test-cases.md).

## 1. Recommendation and acceptance outcomes

Use one reusable application frame and one Forecasts entry, with explicit source
and task choices. Reuse the existing source-specific preview, save, execution and
result contracts. Share the user journey without merging personal and synthetic
records or pretending the two sources support the same models and inputs.

Acceptance means:

1. Every `/demo` page has the app's sidebar, header, spacing, typography, buttons,
   active navigation and mobile navigation, with persistent simulation identity.
2. From Forecasts, an eligible user can select a source, review saved meals,
   prepare a virtual source or check Dexcom readiness, run an eligible task and
   reach its saved result/status. Meal-log shortcuts enter the same review.
3. History identifies the frozen meals/recipes, execution source, model(s), input
   configuration, grouping method, source origin, creation time and saved progress.
4. Every slow forecast action acknowledges activation, shows a truthful operation
   state, prevents duplicate submission and reaches the correct result/status.
5. Source/account changes, navigation, timeout and partial failure cannot produce
   a late redirect, cross-owner display, duplicate run or false success.
6. Existing saved URLs and frozen values remain readable, including after pilot
   execution is disabled. Personal consumption and clocks retain their boundaries.

## 2. What the repository currently does

### Evidence and root causes

| Finding | Evidence in current source | Consequence and proposed fix |
|---|---|---|
| Simulation is outside the app frame | `frontend/src/app/(app)/layout.tsx` mounts `AccountGate` and `AppShell`; `frontend/src/app/demo/layout.tsx` mounts only `SimulationShell` | Share frame primitives/configuration, preserving the separate route workspace and demo entry behavior. Adding colors to the comparison page alone cannot fix navigation. |
| Simulation navigation is an unstructured banner | `features/simulation/SimulationShell.tsx` renders plain links inside `main.public-main`, with no active-route treatment | Replace the large banner with a compact workspace strip; move navigation to the common sidebar/header/mobile structure. |
| Oversized headings have a concrete CSS cause | `app/globals.css` sets global `h1` up to `5.2rem`; `app/responsive.css` gives smaller headings only under `.app-main`, while demo uses `.public-main` | Make page-title typography an explicit shared component/token. Keep intentional public landing-page heroes separate. |
| Forecasts is principally a history page | Both forecast route pages mount `ForecastHistory`; the component links to virtual comparisons, selected-meal requests and simulation history, but has no source/run controls and no Dexcom history entry | Replace the main route content with a workspace hub. Retain `ForecastHistory` as a reusable history view/legacy reader. |
| Personal forecast history cannot supply the proposed combined history | `backend/app/api/forecasts.py:list_forecasts` intentionally returns an empty personal list | Add a research activity read model. Do not change this endpoint to misclassify research results as personal predictions. |
| There is already substantial shared workflow logic | `MealForecastSelection.tsx` resolves saved meals, selects virtual/Dexcom context, supports virtual single/comparison tasks, and handles virtual result navigation | Extract this logic into a reusable launcher/controller rather than build another independent forecasting implementation. |
| Source selection is discovered late and is coupled to another flag | The selection review fetches Dexcom status only after opening; Dexcom choice is personal-workspace-only; the entire modal and selection bar depend on `/forecast-selections/capabilities.enabled` | Load independent capability states in Forecasts. A virtual workflow flag should not accidentally make an independently eligible Dexcom flow undiscoverable. Server execution controls remain authoritative. |
| Model/source semantics differ | `DexcomForecastReview`, `context-comparison/contracts.ts`, ADRs 0032/0035 | Dexcom currently runs a synthetic CGM-only Chronos trend; C1–C3 readiness is assessment-only. Virtual Chronos offers C0–C3; frozen LightGBM withholding supports C0–C2 with the reviewed long source. The generic virtual LightGBM forecast is a different existing option. |
| Comparison history omits descriptive child records | The original history GET selects `id,created_at,state,review`; its normalized review excludes groups/variants. Frozen meals and definitions live in owned child tables, while frontend `History` shows only date/status | Embed the frozen child groups/definitions into a compact summary. No backfill or current-catalog lookup is needed. |
| Recipe names differ from meal names | Comparison preparation uses `MEAL_FIELDS`, including `nutrition_provenance`; the review freezes full meals. Frontend `MealSnapshot` exposes a smaller subset | Display both the user-named meal and original recipe/product/ingredient snapshots. Reuse provenance patterns from `FrozenMealFacts`; do not assume `meal.name` is the recipe identity. |
| History is split across four record families | `ForecastHistory`, `ForecastRequests`, `ComparisonHistory`, `DexcomForecastHistory` and their corresponding APIs | Give these a common summary interface and one hub, while keeping their native records and detail renderers. Group-created forecasts must not appear twice as independent activity. |
| Slow-operation feedback is inconsistent | Virtual selection changes its button label and redirects; Dexcom renders its result inside the review; comparison save navigates before a separate explicit run; direct meal forecasts and portion scenarios have their own busy states | Introduce shared progress presentation and explicit destination rules, backed by each operation's existing durable identity. |
| Route loading covers only one route group | `(app)/loading.tsx` and `(app)/error.tsx` exist; equivalent demo boundaries do not | Add demo and forecast-specific fallbacks/errors. Keep component-level loading for API calls that start after the route renders. |
| Fetch has no common timeout/reconciliation policy | `lib/application-api.ts` supports an optional signal but defines no timeout; `use-resource.ts` suppresses late responses but does not abort reads | Add scoped abort support for obsolete reads. Keep execution timeout handling separate because stopping a fetch does not stop model work. |
| Existing lifecycle protections are uneven | Shared selection and comparison run have generation/alive/lock guards; `MealDetail` directly pushes after a forecast response; `ForecastRequests` runs an async group loop without an unmount/stop guard; selection `prepareSource` lacks its run path's generation checks | Reuse a scope/operation ticket for all affected actions. Fix these paths before adding automatic navigation to more operations. These are static-code risks, not claims of reproduced live failures. |
| Quick Add cannot be copied into simulation unchanged | `QuickAddMeal.tsx` requests `workspace=personal`, uses personal favorite/copy destinations; `AppShell` provides its catalog-status context | Extract workspace-aware behavior first. A simulation header must never open a personal meal action under a simulation label. |
| The supplied Quick Add screenshot exposes technical time input | `MealComposer.tsx` uses a text input containing an offset/Z ISO timestamp and describes the selected-date noon default | Use the existing account-local time conversion helpers for an ordinary date/time field, preserving stored UTC instants and explicit timezone/DST validation. |

The supplied screenshots support the layout/history findings. Code inspection
supports the flow and contract findings. Live pilot flags, provider readiness,
runtime latency and new visual behavior were not measured in this review.

### Existing execution sequence

| Task | Current sequence | Current destination |
|---|---|---|
| Virtual single/selected groups | resolve → preview → create request → execute each unfinished group → read status | One succeeded group opens `/demo/forecasts/{id}`; multiple/unfinished groups open `/demo/forecast-requests/{id}`. |
| Virtual input comparison | preview → acknowledge → save → open saved comparison → explicit Run/resume → sequential execute-next | `/demo/context-comparisons/{id}`; saved reads do not compute. |
| Dexcom sandbox trend | capabilities → preview → acknowledge → create → read/execute → reconcile | Result remains in the modal; saved copy is under `/research/dexcom/forecast-requests/{id}`. |
| Legacy virtual meal / portion scenario | Direct requested POST using an idempotency key | Meal detail navigates to a saved forecast; portions refresh their saved scenario list. |

## 3. Architecture choice

Scores below are design judgments, not measurements. Weights reflect the existing
single-developer modular monolith and the established source/security contracts.

| Option | Delivery 25% | Source correctness 30% | Reliability 20% | Maintainability 15% | Reversibility 10% | Weighted / 5 |
|---|---:|---:|---:|---:|---:|---:|
| Cosmetic demo refresh and additional links | 5 | 3 | 2 | 2 | 5 | 3.35 |
| Shared frame, Forecasts hub, typed source adapters, existing executors | 4 | 5 | 5 | 4 | 5 | **4.60** |
| Replace existing flows with one universal executor/table/result schema | 1 | 2 | 2 | 2 | 1 | 1.65 |

The recommended option reuses immutable requests, leases, model locks and readers,
and removes UI duplication without reinterpreting saved data. A universal executor
adds migration and compatibility risk without providing a required user benefit.
A cosmetic-only change leaves the fragmented run journey and history unresolved.

No new queue, worker, model training, provider integration, UI framework or chart
library is required. Revisit durable background orchestration only if completion
after closing the browser becomes a separately agreed requirement.

## 4. Simulation redesign

### Shared frame and navigation

Extract an `AppFrame` from `AppShell`, with explicit navigation, location title,
workspace strip and action slots. Keep `AppShell` as the personal configuration;
make `SimulationShell` the simulation configuration. Render one `main` landmark.
Share the existing teal/plain-CSS tokens, icon components, button variants,
breakpoints, skip link, focus styles and footer.

| Location | Personal behavior | Simulation behavior |
|---|---|---|
| Brand / overview | `/home` | `/demo`; opens setup/selected session overview. |
| Search | `/search` | `/demo/search`. |
| Meals | `/meals` | `/demo/meals`; saved meals retain original session. |
| Forecasts | `/forecasts` | `/demo/forecasts`; same hub components with explicit simulation meal scope. |
| Fifth mobile destination | Nutrition | Sessions; simulation nutrition stays in the selected session view, because `/demo/nutrition` does not exist. |
| Header primary action | Add meal | Add simulation meal; require a selected owned session or open session setup. |
| Workspace strip | Research source disclosure when applicable | Always show “Virtual simulation”, selected session/protocol and virtual clock, plus Exit simulation. |
| Account actions | Existing profile/settings/notifications/sign out | Reuse applicable account actions; links leaving simulation make that transition clear. Keep sign out separate from Exit. |
| Secondary navigation | Existing account collection | Favorites, comparisons, saved requests, research evaluations and legacy history in a compact secondary section/menu. |

Retain all existing deep links. Add source-aware route grouping and nested titles
for `/demo/...` and `/research/dexcom/...` in `navigation.ts`. A saved Dexcom result
should activate Forecasts; details should not fall back to the generic GlycoLens
header title. Do not merely prepend `/demo` to every personal destination.

Preserve the current anonymous/demo entry capability. `/demo` currently does not
apply the personal `AccountGate`; blindly wrapping it in that gate would change
guest and onboarding behavior. Logged-in users get applicable account controls;
guests get the existing demo/sign-in entry and honest unavailable actions. APIs
continue to enforce authenticated ownership.

Exit clears tab-local simulation selection and outstanding operation intent.
When launched from Forecasts, an explicitly validated return destination may be
`/forecasts`; otherwise retain the existing `/home` default. Never accept an
arbitrary external return URL.

### Comparison list and detail

Use a compact page title and a short source/task description. On detail, show a
summary of frozen meals, source, models/input levels and saved progress before
the chart. Present Run/resume, Refresh status and Back to history once. Hide the
self-link “Open saved comparison” when already on that exact saved page.

Keep existing chart modes, fixed-scale behavior, bands, context colors/textures,
tables and input limitations. Put the longer provenance/technical explanation in
an expandable section. Keep the essential “virtual research / no matching outcome”
interpretation visible. Show partial results as they finish; a progress view must
not cover already saved curves indefinitely.

### Quick Add and shared dialogs

The third screenshot is part of this review. Keep the authoritative portion and
nutrition preview, serving basis and confirmation. Improve its usability by:

- Giving dialogs explicit header/body/action areas, with reachable sticky actions
  and one intentional scrolling body. The current header already has partial
  sticky styling; evolve it rather than add competing sticky ancestors.
- Using a wider desktop layout for the complex forecast review, while retaining
  the compact food dialog and mobile bottom-sheet behavior.
- Showing nutrition as a wrapping grid and long meal/recipe names without overflow.
- Displaying local meal/eaten date/time plus the account timezone, using
  `accountTimeInput` / `accountInputToUtc`. Reject invalid/repeated DST times under
  the existing policy. Keep the selected-date noon prefill explicit until reviewed.
- Scoping recent meals, drafts, copy sources, links and saves by workspace/source.
  Shared catalog discovery/favorites may remain account-wide, but the resulting
  meal draft must have explicit workspace/time/source authority.
- Ensuring a new simulation Add button cannot use Quick Add's hardcoded personal
  query or require a context provider that only exists in the personal shell.

## 5. One Forecasts journey

### Hub structure

`/forecasts` becomes the central research entry with three views: **New run**,
**History**, and **Input comparisons**. New run contains a source selector with
Virtual simulation and Dexcom sandbox. Show unavailable source cards with their
specific reason and a useful setup/refresh action. Keep real personal CGM clearly
unavailable under the current implementation.

Use URL state for nonprivate navigation such as view/source/status/model filters.
Do not put meal names, nutrition, tokens, raw CGM or full reviewed specifications
in URLs/localStorage. Resolve all IDs under the active authenticated owner.

The wizard order is:

1. **Source and readiness.** Select virtual or Dexcom sandbox. For virtual, choose
   an owned session or explicitly prepare the original/48-hour protocol. For
   Dexcom, show connection, saved-source origin/age, aligned history and model
   blockers; manual sync remains explicit and separate from readiness refresh.
2. **Task and food scope.** Virtual offers single forecast or input comparison.
   Dexcom offers its CGM-only trend, with C1–C3 readiness visible as non-executable
   information. Choose personal food snapshots or original simulation meals where
   the existing source contract permits them. Changing food workspace is an
   explicit transition; it never changes meal ownership/classification.
3. **Meals and grouping.** Pick saved meals/day/slot using server resolution and
   full-selection counts. Retain combined-event confirmation and independent
   group limits. Missing required nutrition blocks only the applicable model/context.
4. **Review and acknowledge.** Show authoritative portions, original meal times,
   hypothetical/source origin, exact model/input use and limitations. Source,
   revision, time, task, model or context changes invalidate review/confirmation.
5. **Save, run and result.** Apply the destination/progress rules in section 7.

Meal-log, Home, detail and simulation shortcuts invoke the same launcher, seeded
with their existing owned meal IDs/revisions and source policy. The main Forecasts
page can open it without a pre-existing meal selection. Extract reusable source
setup and meal-picker pieces; do not embed the entire legacy `MealWorkflow` in
Forecasts, which would duplicate composer, saving and forecast controls.

Both `/forecasts` and `/demo/forecasts` use the same hub implementation. The latter
retains simulation meal scope and its workspace strip. Personal foods mapped to a
virtual scenario remain personal foods; their saved result may still open under
the established `/demo` result route. A consistent shell and Back to Forecasts
action make that transition understandable. Replacing every canonical result URL
is unnecessary for this increment.

### Capability-driven behavior

Use a discriminated source/task interface, not a single universal boolean or a
single model dropdown. Keep capability loading, unavailable and failed distinct.
Derive actions independently for virtual single, virtual comparison and Dexcom;
retain final server enforcement and never silently downgrade the selected task.

| Source/task | Current capability to preserve |
|---|---|
| Virtual ordinary single | Existing Chronos/default and capability-qualified native LightGBM; preserve their actual context/model identities. |
| Virtual input comparison | Chronos C0–C3; frozen LightGBM withholding C0–C2 on the reviewed 48-hour source. Unsupported C3 remains visibly blocked. |
| Dexcom sandbox | Chronos `chronos_dexcom_trend_v1`, CGM-only, meals associated but unused by prediction. All groups share the trend. |
| Dexcom richer context | Assessment only; data readiness never enables execution/model admission. |

The original Dexcom plan sometimes used “C1” to mean CGM-only. Current comparison
terminology defines CGM-only as C0. Display “Glucose only / CGM-only” and the saved
native option identity; do not rewrite old identifiers or map old labels by guess.

## 6. History that answers what was run

### Visible information

Each history row/card should have:

- A primary title from frozen meal names, with a bounded recipe/item summary and
  “+N more”; preserve complete information in its detail/expansion.
- Explicit source: Virtual simulation, Virtual replay, or Dexcom sandbox; a separate
  food-workspace label when personal foods were used in a research scenario.
- Task: single forecast, selected-meal request, or input comparison. Grouping:
  combined meal or independent entries; for Dexcom, separate food groups share
  one trend. These are different dimensions, so avoid a vague “method” field.
- Actual model labels/options, context levels and inputs used. Multiple models
  must remain visible. Advanced details show model version, experiment, interval
  kind, history requirement, feature/preprocessing version and saved provenance.
- Created time and source origin as separate account-local times. Dexcom also
  exposes capture/age. Do not use virtual January origin as the run's creation date.
- Friendly status and counts: for example “3/4 results saved; 1 blocked”, with raw
  per-variant status/reasons available. Do not infer success from a nonempty result.
- A state-aware action: Open and run, View progress, Resume where eligible,
  View partial results, or View result. Read/navigation never executes inference.

Example layout using illustrative fields, not a claim about a saved account:

> Chicken a La Impress Me · 1 serving · Lunch
>
> Virtual simulation · Personal food snapshots · Input comparison
>
> Chronos: C0–C3 · Combined meal · 4/4 results saved
>
> Created: account-local time · Scenario origin: separate virtual time · View result

For a user-renamed meal, include the original frozen recipe name below the meal
title. For recipes/products/ingredients read `catalog_snapshots`; for customized
recipes read the saved parent and consumed-servings snapshot; for other food
methods use saved food snapshots/provider names. Keep an explicit “Details not
recorded in this older result” fallback. Never query today's catalog or current
meal revision to invent historical labels or recalculate historical portions.

### Read model and pagination

Add a versioned `ForecastActivitySummary` DTO and runtime validator. Suggested
fields: `kind`, `id`, `created_at`, native `state`, display progress counts,
`execution_source`, `food_workspace`, `task`, `grouping`, bounded frozen meal/item
summaries, models/contexts, origin range, optional Dexcom capture/age, limitations
flags and a validated internal detail destination. Treat recipe identity/amount
as nullable on legacy records. Do not weaken existing result validators.

The comparison API already selects full `review`. Introduce an opt-in compact
summary projection first and update the history UI to consume it. Do the same for
Dexcom, selected-meal requests and standalone forecasts. New fields must be added
to backend response models as well as TypeScript; Dexcom's `TrendHistoryItem`
currently permits only id/state/time/error.

Then expose a read-only `/api/v1/forecast-activity` aggregation over these existing
families. Apply owner/session/RLS reads and server-side source/task/status/model
filters **before** page limits. Derive request status from its native groups when
there is no parent status. Do not introduce a new mutable activity table.

Return one activity per selected-meal request, comparison request or Dexcom request,
plus standalone legacy forecasts. Exclude child forecasts with `request_group_id`
from the standalone feed and show them within their parent request instead.

Use a global descending `(created_at, kind, id)` cursor, with deterministic kind
ordering. Query up to page-size+1 eligible rows per relevant family with the same
seek boundary, merge on the server and return 20 plus `has_more`/next cursor.
Implement and test the equal-timestamp kind/id cases explicitly. Bind cursors to
the normalized filters/version and never treat a cursor as authorization. Do not
merge separately paginated first pages in the browser: that produces gaps,
duplicates and misleading order/counts.

Project only list metadata from frozen JSON. Batch-fetch small group/variant
metadata for the visible candidate requests when needed; never perform one detail
GET per row, include curves/raw input arrays, or send entire reviews to the list.
Prefer existing owner-scoped database reads and narrow JSON projections. If the
actual query plan needs a SQL helper/index, review an additive versioned migration,
RLS/grants, database budget and explicit cloud target before implementation. No
schema migration or backfill is assumed necessary for the initial UI/projections.

During rollout retain native history routes. If one family fails, show its
unavailable state explicitly; an aggregate response must not silently present an
incomplete page as complete “all history”. Existing saved reads remain available
without compute capability or an active Dexcom connection.

## 7. Loading, execution and destination rules

### Three different waits

1. **Route transition:** add forecast-specific skeletons under the personal and
   demo trees and a demo error boundary. Preserve the header/sidebar. Use a subtle
   pending indicator for a slow Link; do not use a timer as evidence of navigation.
2. **Client data preparation:** show separate source-check, loading-meals,
   preparing-source and calculating-preview states in the current page/dialog.
   Abort obsolete reads and ignore responses from previous scopes.
3. **Requested model computation:** replace the review body with a progress panel
   or use an inline saved-page panel while keeping its scheduler mounted. Show
   saving → saved → computing → checking saved status → opening result, with
   actual saved group/variant counts. Keep errors/recovery visible.

`loading.tsx` is a Suspense route fallback; most relevant data here is fetched in
client effects/click handlers after the route is mounted. It cannot replace the
second and third states. Next documents route fallbacks and Link pending feedback
separately: [loading convention](https://nextjs.org/docs/app/api-reference/file-conventions/loading),
[useLinkStatus](https://nextjs.org/docs/app/api-reference/functions/use-link-status).
Verify the hook export against the pinned Next 16.3.7 installation before use;
current online documentation describes a newer latest release. No dependency
upgrade is part of this plan.

Do not navigate to a generic loading route while leaving an unowned promise behind.
Unmounting the existing comparison/selection controller can stop scheduling or
invalidate its completion action. The first increment keeps the controller alive
through progress and then navigates. A later status-page scheduler must be an
explicit transfer of orchestration with duplicate-execution tests.

### Per-task completion

| Action | Feedback and destination |
|---|---|
| Select/open a saved forecast | Navigate immediately with route/data skeleton; never call create/execute. |
| Prepare virtual source | Show Preparing simulation; validate active scope before selecting it. Remain at review; source preparation is not a forecast result. |
| Virtual single/group run | Show saved request link and group progress; navigate to one validated succeeded forecast, otherwise to saved multi-group/unfinished status. |
| Save input comparison | Show Saving comparison; open the saved comparison after a validated save/read. Clearly say “Saved, ready to run”; do not silently start inference. |
| Run/resume comparison | Show per-variant progress on the saved page, retain partial curves, and finish in the same result view. An optional smooth reveal/focus is sufficient; a second redirect is unnecessary. |
| Dexcom run | Show saved request identity and Computing trend; after a validated success, close review and open its saved detail route. On uncertain outcome, offer/open known saved status with an explanatory state, never claim success. |
| Portion comparison / remaining legacy direct run | Use the same progress language. Preserve the existing idempotency key. These paths may have no request-status ID before completion; do not manufacture one. Prefer the shared request-based launcher for new meal entry points. |

Keep one foreground operation lock and owner/workspace/source/task/review-generation
ticket. Every awaited result and redirect checks that ticket and mounted intent.
Closing, Back, source/account change or another launch withdraws redirect intent;
it does not claim to kill model computation. Never update a different scope's
source or acknowledgement after a delayed source-preparation response.

For uncertain create outcomes, retry the same body with the same idempotency key.
For uncertain execute outcomes, read the existing saved request first. Polling is
bounded, GET-only, backs off and pauses when hidden/unmounted. Do not automatically
POST execute because a client timeout elapsed. Respect server state, lease and
attempt policy; the existing 180-second soft compute limit and 300-second lease
are not a promise of cancellation or an automatic retry schedule.

Progress needs an accessible name, `aria-busy`, a polite status region, useful
nonanimated text and reduced-motion support. Avoid invented percentages/ETAs.
Use real completed/total counts where available and an indeterminate indicator
otherwise. Give a long wait a reassurance and saved-status link rather than an
endless unexplained spinner. Prevent duplicate submission immediately; do not add
an artificial minimum waiting period to a fast response.

## 8. File impact

Paths below are relative to the repository; new names are proposed.

| Area | Existing files to change/reuse | Proposed additions |
|---|---|---|
| Frame/navigation | `frontend/src/components/layout/AppShell.tsx`, `features/simulation/SimulationShell.tsx`, `lib/navigation.ts`, both route layouts, `app/responsive.css`, `app/ui-refresh.css`, `components/layout/PageIntro.tsx` | `components/layout/AppFrame.tsx`, workspace-aware navigation/configuration. |
| Providers/scope | `features/auth/AccountProvider.tsx`, `features/simulation/Workspace.tsx`, `lib/ui-refresh.tsx`, `features/meal/MealDrafts.tsx` | A scoped forecast launch/controller interface; keep personal/anonymous gates deliberate. |
| Hub/review | Both forecast page routes, `features/forecast/MealForecastSelection.tsx`, `ForecastModelPicker.tsx`, `features/integrations/DexcomForecastReview.tsx`, `DexcomContextReadiness.tsx`, `features/context-comparison/ComparisonReview.tsx` | `features/forecast/ForecastWorkspace.tsx`, source/task steps, saved-meal picker, source adapters. |
| History/detail | `ForecastHistory.tsx`, `ForecastRequests.tsx`, `SavedForecast.tsx`, `DexcomForecastHistory.tsx`, `ComparisonHistory.tsx`, `ComparisonView.tsx`, `context-comparison/contracts.ts`, `FrozenMealFacts.tsx` | `ForecastActivity.tsx`, `ForecastActivityRow.tsx`, typed summary validators and formatters. |
| Slow actions | `MealForecastSelection.tsx`, `ComparisonRun.tsx`, `DexcomForecastReview.tsx`, `ForecastRequests.tsx`, `features/meal/MealDetail.tsx`, `MealWorkflow.tsx`, `ScenarioPanel.tsx`, `lib/use-resource.ts`, `lib/application-api.ts` | `ForecastProgress.tsx`, scoped operation helper, route skeletons and demo error/loading boundaries. |
| Food dialogs | `components/ui/AdaptiveDialog.tsx`, `features/meal/QuickAddMeal.tsx`, `MealComposer.tsx`, `CatalogLogDialog.tsx`, `lib/account-time.ts` | Workspace-aware dialog options; no parallel nutrition calculator. |
| API summaries/feed | `backend/app/api/context_comparisons.py`, `forecast_selections.py`, `forecasts.py`, `integrations.py`, backend router registration, `models/sandbox_forecast.py` | Strict summary/feed models, owner-scoped read service and `forecast_activity.py` router. |
| Stored evidence | Existing comparison/selection/Dexcom frozen reviews, `MEAL_FIELDS`, source metadata, immutable legacy forecast snapshots | No rewrite of sealed JSON; optional query helper/index only after measured need. |
| Tests | Existing selection/comparison/Dexcom/dialog/navigation unit suites; `frontend/e2e` source/shell/workspace fixtures; backend comparison/selection/Dexcom tests | Feed projection/cursor tests, hub/progress unit tests and authored end-to-end journeys. |

## 9. Ordered delivery with exit gates

| Phase | Work | Dependency | Required exit |
|---|---|---|---|
| U0: freeze and baseline | Approve exact shell navigation, source/task matrix, DTO, status labels, cursor, progress/destination rules; capture synthetic old-route fixtures and request-count/size baselines | None | Requirement/test mapping agreed; all new cases initially NOT_RUN; scope boundaries encoded in fixtures. |
| U1: shared frame | Extract frame; configure demo/mobile navigation; nested titles; compact comparison pages; dialog/time-field improvements | U0 | Visual/responsive/focus checks and guest/personal/simulation/back/reload tests pass; no personal quick-add leakage. |
| U2: descriptive history | Add compact frozen-summary projections and validators; enrich comparison/Dexcom/request/legacy rows; implement read-only activity feed with correct cursor/deduplication | U0 | Frozen-label, ownership, legacy, filtered paging, byte/query-budget and zero-computation read tests pass. |
| U3: Forecasts workspace | Add hub/views/source/task steps; extract shared launcher; saved-meal selection; independent capability gates and scoped setup/return links | U1/U2 | Both source journeys start from Forecasts; meal shortcuts reuse them; source changes invalidate exact reviews; unavailable contexts stay blocked. |
| U4: progress and lifecycle | Shared progress; route/client loading; Dexcom success navigation; safe retry/status reconciliation; guard direct/legacy/group loops against stale scheduling/redirects | U0/U3 | Deterministic slow/create/execute/timeout/close/account/source tests pass; at most one inference is active; partial work stays recoverable. |
| U5: regression and controlled release | Narrow-to-broad checks; authored browser matrix; human visual/accessibility review; read-preserving rollback rehearsal; update actual evidence and living documents | U1–U4 | All required new cases pass or have an explicit reviewed deferral; exact application versions and real observations recorded. |

Indicative engineering effort is 8–13 focused working days: U0 0.5–1, U1 1.5–2,
U2 1.5–2.5, U3 2–3, U4 1–2, U5 1.5–2.5. This is a planning range, not a schedule
commitment. It excludes new model/data admission, new cloud schema if later found
necessary, provider recovery work and unavailable human/device prerequisites.

Start with frame and enriched comparison history for an early reviewable slice.
The later hub/progress work should reuse those components and the existing execution
contracts; avoid shipping two competing launchers with different validation rules.

## 10. Validation and operational acceptance

The companion test catalog specifies concrete fixtures/actions/oracles and maps
each case to a phase and layer. Its new cases remain **NOT_RUN** until implemented
and actually exercised. Old passed ledgers are regression references, not evidence
for this proposed UI.

Proposed engineering budgets to freeze in U0, then measure on authored worst-case
fixtures: visible acknowledgement within 100 ms of an activated action; a 20-row
summary page at most 128 KiB uncompressed; at most eight bounded database reads for
an unfiltered activity page; no per-row detail requests and no model/provider-sync
calls on hub/history load. These targets are unmeasured and may be revised before
implementation if evidence requires a justified bound. Keep inference sequential
and preserve existing execution/capacity admission.

Use authored fixtures for fast/slow success, unavailable capabilities, stale meals,
partial results, same-time pagination, disconnect, account changes and timed-out
responses. Verify strict numeric/result validators and compare saved curve hashes
before/after UI work. No scientific model rerun or paid recipe extraction is needed
to validate this presentation/orchestration change.

Maintain request IDs and stage/error codes in privacy-safe diagnostics; do not log
meal names, nutrient payloads, source observations or tokens. Measure time to
acknowledgement, source/preview loading, save, execute, status reconciliation and
navigation separately. A spinner improves feedback; it does not improve inference
latency. Diagnose worker lock waits/model warm-up with measurements if they remain
the actual bottleneck after UI feedback is correct.

Enable the new frame/hub through a reversible UI control, independently of inference
controls. Roll back the UI to existing readers/routes without dropping tables,
altering snapshots, clearing health records or widening compute admission. If a
query migration is necessary, keep it additive and backward-compatible. Verify
ownership policies for any new view/helper; Supabase documents that ordinary views
can bypass RLS unless deliberately configured: [RLS and views](https://supabase.com/docs/guides/database/postgres/row-level-security#views).

## 11. Documentation governance and review evidence

Reviewed: mandatory planning 00/01; relevant sections of 03 (UX), 04 (architecture),
17 (webapp), 19 (workspace boundaries), 22 (theme/meal dialogs), 23 (selected-meal
forecasts), 24 (Dexcom connection), 25 (source-aware forecasting), 26 (comparisons);
responsive UI architecture; ADRs 0023, 0031, 0032 and 0035; relevant source/tests.
Plans 00/01 and the ADR/testing indexes receive links to this **draft**. Existing
approved plans remain unchanged because this review implements no behavior and
does not supersede their decisions. When implementation begins, update affected
03/04/17/19/22–26 and architecture/route documentation in the same cycle. Update
schedule/scope/risk/formal summaries only where an accepted change affects them.
Model/data/scientific hypotheses and earlier results are not revised by this plan.

Graphify 0.9.69 reported ACTIVE; a bounded relationship query connected the review,
comparison, simulation shell and Dexcom components. Important claims were verified
against source. The first status invocation was blocked by PowerShell execution
policy; the read-only wrapper then succeeded with a process-local invocation.
The permitted code-only refresh was invoked after the draft additions; the graph
file was updated and the final status check reported ACTIVE. Semantic documentation
nodes were not refreshed; that extraction requires separate explicit backend
approval and is not part of this review. Relative documentation links, 72 unique
case IDs and Git whitespace checks were validated; no application test pass is
implied by these documentation checks.

The initial analysis's baseline command was blocked by Corepack EPERM. During
implementation, normal filesystem access restored the existing runner: 74 focused
baseline tests passed, followed by the final frontend/backend/browser checks in the
execution report. The installed Next 16.3.7 `useLinkStatus` export was also verified.

No production deployment, database-schema/provider change, scientific model run,
paid API call or push occurred. After reviewing the implementation, the user
authorized a local commit and Graphify refresh. Local application installation and exact
acceptance qualifications are recorded in the implementation report. The rejected
hosted account-lifecycle smoke was replaced by read-only zero-row schema checks;
running that optional account test still needs specific approval.
