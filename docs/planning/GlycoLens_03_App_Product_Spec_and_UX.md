# GlycoLens App Product Specification and UX

## December 6: meal-log tab label fix

Meal-log Daily, Weekly and Monthly tabs now retain single-line labels without shrinking. The date controls can wrap below on narrow screens. This is a CSS-only layout correction; selection and date behavior are unchanged.


## December 6: dynamic Profile macro references

Profile exposes calories/carbohydrate/protein/fat/fibre in the shared target editor. Missing gram fields preview adult example values live; editing and saving a gram value creates a custom override. Daily progress labels calculated versus custom sources. [Behavior, references and checks](../reports/profile-macro-targets-2026-12-06.md).


## December 6: Profile calorie targets

Profile includes a Daily calorie target card with effective local date, a user-entered value, explicit Save and an optional 2,000 kcal reference button. Empty personal rings link to Profile. Existing Nutrition editing is shared; history is read-only and unsaved edits survive external invalidation until reload. [Behavior and checks](../reports/profile-calorie-targets-2026-12-06.md).


## December 6: meal log Edit and Delete from log

Active meal-log rows offer Edit, Forecast when available and Delete from log. Edit returns to the selected date/view; named deletion confirmation explains retained history and focuses Keep meal. Cancelled/unclassified entries remain read-only. [Implementation and validation](../reports/meal-log-edit-delete-2026-12-06.md).

## December 6: meal forecast time consistency correction

Simulation meal detail shows the account-local forecast event time and one shared review action when available. Model choice remains inside review; an unavailable review cannot silently fall back to a different eaten time. [Actual correction and validation](../reports/meal-forecast-time-consistency-2026-12-06.md).

## December 6: unified Forecasts workspace implemented

The approved Plan 27 shared frame and Forecasts source/task/meal workflow are implemented, with frozen recipe/model/source history, progress and local-time dialogs. Personal food, virtual glucose and Dexcom CGM-only meanings stay explicit. [Implementation and actual validation](../reports/unified-forecast-workspace-implementation-2026-12-06.md); [72-case ledger](../testing/unified-forecast-workspace-results.json).

## December 4: Dexcom source readiness implemented

Connections and Dexcom meal review now show Additional input readiness (C1–C3), with expandable source requirements and a visible read-only refresh. Source/check times use the saved account timezone. Counts and blocked reasons are separated from existing CGM-only capability; owner/source changes discard stale responses and refresh failures clear previous evidence. [Implementation, validation and remaining gates](../reports/dexcom-context-readiness-2026-12-04.md).


## December 4: local engineering hardening delivered

No UI/runtime changes accompany local validation hardening. Existing saved comparisons and research viewers remain unchanged. The future-source contract is assessment-only and not exposed as a user capability. Chrome remains blocked at launch; four confirmed human checks stay passed. [Evidence and remaining work](../reports/context-local-hardening-2026-12-04.md).

## December 4: quarantined context-profile packages verified

Packaging work is offline only: the existing separately trained application-profile option remains unavailable and no new UI flow is added. The available UOM artifacts are held-out-fold research models, not final serving models. Their aggregate engineering receipt/report is separate from the existing per-meal result and research evaluation viewers; no user-visible accuracy/admission badge is added. [Packaging evidence and remaining gates](../reports/context-profile-packaging-2026-12-04.md).

## December 4: expanded missing-input study delivered

The Manchester research page now links to **View missing-input evaluation**. A separate read-only page offers model/context selectors, eight-condition MAE bars, compact errors/coverage/failure and matched-delta tables, and expandable horizon/family intervals. C0 explains invariant predictions. Loading and selection make no inference requests. Missingness evidence is cohort-level retrospective research, not personal snack accuracy or enabled serving profiles. [Methods/results](../reports/uom-missing-input-study-2026-12-04.md).

## December 4: retrospective Manchester study completed

A read-only `/demo/research-results/retrospective` page is linked by the visible **View retrospective Manchester evaluation** button on historical research results. It presents context-colored MAE bars, compact errors/coverage/failure tables, participant roles and six paired contrasts, with reused-data and source limitations. Loading the page starts no inference and changes no saved comparison or meal result. Newly trained serving profiles stay unavailable; these are offline fold results. [Retrospective methods/results](../reports/uom-retrospective-context-study-2026-12-04.md).

## December 3: sign-in readiness and wider browser evidence

The sign-in form now waits for account initialization before enabling credentials/submit, preventing the reproduced early-input loss in mobile WebKit. No forecast calculation, source authority or result layout changed. The rebuilt local web passes 248 frontend tests and 27 additional Edge/Firefox/mobile-WebKit comparison/visualization journeys. The study remains a report, not a per-meal accuracy badge. Installed Chrome launch and physical-mobile observations remain incomplete; the four previously user-confirmed human checks remain closed. [Device evidence](../reports/context-device-readiness-2026-12-03.md).

## December 3: engineering acceptance closure

All 20 visual cases and P5 UI cases pass, including every meal slot, New York DST, pagination/errors, resume and logout/Back/tab clearing across Curves/Differences/Matrix/Values. **View historical research evaluation** opens `/demo/research-results`, showing labelled October cohort aggregates separately from current unmatched meal scenarios. The four named human checks stay user-verified PASS; no new per-meal accuracy badge is introduced. [Completion evidence](../reports/context-comparison-completion-2026-12-03.md). This latest checkpoint supersedes earlier dated open engineering lists below.

## December 3: four human checks confirmed complete

The user confirmed that keyboard navigation, 200% browser zoom, screen-reader use and color differentiation all passed. These four items are recorded as user-verified and removed from the remaining-work list. Current comparison acceptance is 29 PASS / 46 PARTIAL / 7 BLOCKED / 0 NOT_RUN; the visual supplement is 19 PASS / 1 PARTIAL (the separate logout/Back matrix remains open). Broader device/journey coverage, scientific evaluation and operational recovery remain separate. [User-reported acceptance evidence](../reports/context-comparison-human-acceptance-2026-12-03.md). Earlier checkpoints below retain their historical status.

## December 3: saved comparison visualizations installed

Band-recognition follow-up: C0/Teal, C1/Orange, C2/Blue and C3/Purple now have an explicit Band color key with matching texture swatches, colored isolation cards and stronger interval outlines. Context hues stay pinned across model/order/visibility changes. Overlaps still blend; Isolate shows one original interval clearly.

Saved comparisons now offer Curves/Differences/Matrix/Values, bounded x/y zoom and pan, exact limits, forecast/overview focus and a shared selected horizon. Matrices use four exact checkpoints or all 24 readings, with six-reading windows on small screens. Bands match their context hues and line patterns; Hide/One curve/Compare modes and isolation manage overlap. Darker blended shading does not mean greater confidence. The 24-row side-by-side Values view replaces the context-major table; human accessibility remains pending. [Delivery evidence](../reports/context-comparison-visualizations-2026-12-03.md).

## December 3: forecast task and result navigation clarity

The virtual review now has an explicit **Single forecast / Compare C0–C3 inputs** task choice; only the chosen workflow's controls are shown. **Save and open comparison** closes the modal and opens the validated saved comparison page, where **Run or resume comparison** generates the curves and announces saved-result progress. Saving/reading never starts inference. A completed single forecast opens its result, while multiple/unfinished groups open their saved request status; closing or changing scope prevents late redirects. The local web update passed 225 frontend tests and 16 authored desktop/mobile browser checks. API/model contracts, scoped admission, account-local time, scientific acceptance and pending human/recovery checks are preserved. [Observed UI checks](../reports/context-comparison-implementation-2026-12-03.md#december-3-ui-follow-up-separated-tasks-and-saved-page-navigation).

## December 3: research comparison implementation

Shared saved-meal review now offers **Compare C0–C3 inputs**, explicit model/context review, 48-hour source preparation, save/run/resume and owner-scoped closing. Simulation navigation and forecast history link to **Input comparisons**, with visible per-result buttons at `/demo/context-comparisons`. Account-local times, toggles, genuine overlaps, interval meaning and accessible tables are preserved. Closing the modal stops scheduling future contexts; an in-flight computation may finish. [Plan 26](GlycoLens_26_Context_Ablation_Comparison_Implementation.md) core engineering is implemented: owned saved C0–C3 virtual research comparisons, frozen LightGBM C0–C2 diagnostics, sequential recovery and persistent result views. [Actual evidence](../reports/context-comparison-implementation-2026-12-03.md) and the [82-case ledger](../testing/context-comparison-results.json) separate complete/partial/blocked/unrun variants. The separately approved local comparison pilot is enabled for the existing single disposable account; the shipped template stays default-off. Chronos C0–C3 and frozen LightGBM C0–C2 are offered only for virtual research. Human accessibility and off-device recovery remain pending under the explicit exception; newly trained profiles stay unavailable. Qualified new-profile data, independent calibration/accuracy, human accessibility and off-device recovery remain pending.

## December 3: account-local forecast times and truthful readiness

December 3 history-button follow-up: the Connections page presents **Saved sandbox trends** as a filled teal button. Each entry in the saved history now has its own **View result** button beside the account-local date and status; unfinished/failed entries offer **View status**. The responsive rows preserve the existing owned detail route and load saved data without rerunning inference. This is a visual discoverability change; saved results and model behavior are unchanged.

December 3 sync follow-up: all current saved accounts now use `America/New_York` after the user-authorized update of the sole UTC disposable test preference. Stored meal/glucose instants are preserved. A repeat-sync bug omitted the UTC suffix on `lastSyncTime`; this is repaired and installed locally with backend/UI regressions passing. During diagnosis, changes exceeding the 48-hour window required same-sandbox-user consent/reconnect and a fresh bounded import. The user subsequently completed that flow; a read-only aggregate check confirmed one succeeded request and one stored prediction. The source-age rule, model capability, pilot scope and formal gates are unchanged. See [sync repair and recovery evidence](../reports/dexcom-meal-forecast-implementation-2026-12-01.md#december-3-repeat-sync-repair-and-test-account-timezone-update).

The user chose the saved account timezone for forecast UI, matching meal-day grouping across devices. Review, source choices, simulation starts, Dexcom charts/tables and saved trend/request history now use that timezone consistently. Virtual starts are prefilled from the source and edited as local date/time; conversion to UTC rejects missing/repeated clock-change times instead of guessing. Stored/API timestamps, original meals and glucose, source-time policy and server history/five-minute checks are unchanged.

Complete-but-stale Dexcom history is distinguished from missing/invalid samples, with a link to manual sync and an explanation that availability refresh does not import readings. The existing one-account Chronos pilot remains enabled under the December 1 exception. Selected food does not influence its CGM-only curve: 24 five-minute future points cover two hours after the latest eligible source reading. The 48-hour age rule, conditional LightGBM/meal-response work and partial formal/human/recovery gates remain unchanged. See [UI validation evidence](../reports/dexcom-meal-forecast-implementation-2026-12-01.md#december-3-account-time-and-readiness-clarity).

## December 1: scoped local Dexcom CGM-only pilot enabled

[Plan 25](GlycoLens_25_Dexcom_Meal_Forecasting_Implementation.md) core engineering now includes versioned alignment, separate source-aware requests/results, meal review, explicit model blockers and owned history. The managed-dev additive schema/forward fix is installed; the shipped template remains default-off, with the approved one-account local exception below. [Actual implementation evidence](../reports/dexcom-meal-forecast-implementation-2026-12-01.md) and the [72-case ledger](../testing/dexcom-meal-forecast-results.json) separate automated checks from partial/unrun acceptance. This is a CGM-only trend with meals as associated context; LightGBM C1 and meaningful meal effects remain conditional. Prior dated checkpoints below retain their original meaning.

December 1 approved local activation: the user explicitly approved enabling Chronos CGM-only trends for the existing single disposable account while human accessibility and off-device/full recovery remain pending. At 16:58 UTC, only the API worker was recreated; both execution controls are enabled and the allowlist remains exactly one account. Deployed checks report Chronos available with 24/24 aligned samples; a separate transient tagged Auth owner outside the allowlist receives 403 for capabilities and execution, then is deleted. LightGBM stays blocked. Meals are associated context and do not change the curve. The ledger is **57 PASS / 3 PARTIAL / 12 NOT_RUN**: normal runtime readiness is OBS, and the formal authored rollout case is partial. This local exception does not waive formal acceptance or authorize public/personal-CGM release. See [activation evidence](../reports/dexcom-meal-forecast-implementation-2026-12-01.md#approved-single-account-local-pilot).

## November 30: proposed Dexcom meal-to-forecast follow-up

[Plan 25](GlycoLens_25_Dexcom_Meal_Forecasting_Implementation.md) specifies proposed neutral after-save review, source/model/time selection, jitter-aware raw charts and source-labelled trend results/history. C1 declares that dinner nutrients are context rather than model inputs. No new Run action is implemented yet.

## November 30: Dexcom sandbox implementation checkpoint

Settings → Connections now contains the gated Dexcom sandbox panel with connect,
handoff, manual 24/48-hour sync, lag, quality-aware chart/table and disconnect.
The existing row/day/slot meal selection offers an explicit Glucose context choice
for allowed owners. Dynamic server totals, original dates, hypothetical confirmation,
stale-review recovery and immutable research snapshots are implemented. No sandbox
Run forecast action is enabled. Desktop/mobile fixture flows pass; human review
remains open. See [Plan 24](GlycoLens_24_Dexcom_Sandbox_Integration.md).

Dinner-readiness audit: the current chart connects only exact 300,000 ms
intervals, so timestamp jitter hides nearly all segments of the observed provider
timeline. Treat display tolerance/point markers separately from reviewed model
preprocessing; preserve real gaps. The after-save action still says virtual-patient
forecast even though shared review also offers the sandbox context. These are
identified follow-up UX changes, not implemented fixes or model enablement.

## November 30: saved meal forecasting implemented in development

Implemented [Plan 23](GlycoLens_23_Meal_Log_Forecast_Integration.md): per-entry/detail Forecast actions, complete day/slot resolution, selection checkboxes separate from Copy, a persistent review bar, dynamic frozen portions, explicit combined/independent interpretation and save-then-review handoff. Request history resumes partial batches. Personal food reuse is labeled as virtual-patient research; day selection does not imply a daily trajectory. [Actual tests and remaining human review](../reports/meal-log-forecast-implementation-2026-11-30.md) qualify acceptance.

## November 30: Figma UI refresh implemented in development

Delivered follow-up: [Plan 22 section 11](GlycoLens_22_Figma_UI_Refresh_Implementation.md#11-november-30-follow-up-meal-logging-and-calories-per-serving)
adds compact Home/Search logging, a single-row picker, automatic authoritative
nutrition preview and qualified source calories per serving. [Follow-up evidence](../reports/figma-ui-followup-2026-11-30.md)
records validation separately from the original partial acceptance.

[Plan 22](GlycoLens_22_Figma_UI_Refresh_Implementation.md) now has implemented Home, three-kind Search, dedicated source details, calendar/quick add, optional targets and nutrition charts. The teal/plain-CSS shell, authoritative meal review, immutable source guard and personal/simulation boundaries remain.
[Execution report](../reports/figma-ui-refresh-2026-11-30.md) and [78-case ledger](../testing/figma-ui-refresh-results.json) distinguish executed checks from partial/manual variants. Controlled development migration and local rollout are included; public release, clinical validation, paid calls and model changes are not. Earlier dated checkpoints below remain historical.

## November 27: explicit nutrition review messages

Browse-only search results now say "meal logging needs review." Detail views
identify missing/ambiguous supporting nutrient entries, unsupported basis/units
and conflicting values. An unsupported summary value stays visible with an
"unconfirmed" marker. A known serving is stated in grams; conflicting label and
numeric serving weights are shown without selecting either for calculation.
Both paneer products remain viewable with disabled logging and specific reasons.
Effective product logging is 3,738. [Validation](../reports/catalog-serving-quality-2026-11-27.md).

## November 27: password recovery available locally

At `http://127.0.0.1:3001`, choose **Forgot password?**, enter the account email,
and request a link. The response stays generic to avoid revealing account
existence. Open the email on the same computer/browser used for the request;
the PKCE callback routes a recovery session to the new-password form. That form
requires an active recovery session; successful updates sign out and return to
sign-in. Signup verification remains deferred. Real inbox delivery is not yet
verified at the initial checkpoint; see [evidence and limits](../reports/password-recovery-enablement-2026-11-27.md).

Follow-up: the user confirmed inbox delivery from the Supabase dashboard. Such
links carry an implicit recovery session, unlike app-requested PKCE links. The
app now accepts complete recovery fragments at `/`, `/auth/callback` and
`/auth/reset-password`; the SDK validates the token with Auth and removes the
fragment before the verified recovery state routes to password entry. Merely
visiting the route or adding `type=recovery` does not enable password changes.
`http://localhost:3001` is supported alongside the existing loopback origin.
The dashboard's default Site URL must be corrected from port 3000 separately.

## November 24: full catalog integration active

[Plan 21](GlycoLens_21_Full_Catalog_App_Integration.md) is implemented and active
in the dedicated development project. All **33,194 recipes, 11,397 products and
5,429 ingredients** are browsable; **16,376 recipes, 3,782 products and 2,098
ingredients** support meal logging. Discovery, logging, barcode and customization
availability remain separate. Missing nutrition stays unknown.

The local app runs at **http://127.0.0.1:3001** with managed cloud Supabase.
[Execution evidence](../reports/catalog-full-app-integration-2026-11-24.md) records
220 applicable Python tests, 58 frontend tests, 60 database checks, 30 headless
journeys, 46 distinct expanded live API checks across scoped runs and six real
production-browser checks. Original users/meals/forecasts and their hashes match
the baseline. The [48-case ledger](../testing/catalog-full-app-results.json) records
**45 PASS / 3 PARTIAL**: human browser/accessibility and wording reviews, plus
provider physical/WAL headroom, remain open. Logical cloud size plus the 100 MB
reserve is 393,975,731 bytes against the 400 MB operating limit. Public deployment
and clinical certification remain separate. Earlier dated checkpoints are historical.

## November 23 completion: catalog flows and authoritative meal review

Search, versioned recipe/product details, barcode lookup, owned favorites and typed
catalog meal entry are implemented against the active validated release. Recipe
servings retain their verified yield; products/ingredients use normalized gram facts.
Customization copies all admitted ingredient lines (including optional ones) into
an editable meal draft, recalculating from ingredients instead of keeping the old
recipe profile. Edits clear review. Calculate authoritative totals, review them and
save; the database compares displayed/saved totals atomically and freezes source
release/basis/amount provenance. Existing provider and personal/simulation flows
remain. [Completion tests](../reports/catalog-migration-completion-2026-11-23.md)
include 12 desktop/mobile headless Chromium cases and real saved-total/forecast
transport checks. Human/system-Chrome acceptance is separate; older unfinished
status below is historical.

## November 23: reviewed catalog preview boundary

[Plan 20](GlycoLens_20_Azure_Catalog_Migration.md) adds authenticated backend
search/detail/portion preview over an active reviewed release. Decimal calculations
respect recipe yield, per-serving values and verified gram bases; stale facts and
incompatible units are rejected. Frontend food validation now rejects missing or
nonfinite bases. No catalog is active. Search UI, favorites, recipe editing and
typed catalog meal saving remain unfinished and require displayed/saved totals,
snapshot, workspace and Chrome acceptance before activation. Existing gram-only
saving must not receive recipes with invented gram weights.

## November 14: catalog candidates and recipe bases

The [Azure reassessment](../reports/azure-nutrition-catalog-assessment-2026-11-06.md)
identifies 33,194 source-ready recipe candidates, 5,429 ingredient candidates and
11,397 product candidates. Keep candidate discovery separate from validated
calculation/publication. Recipe profiles mix whole-recipe and per-serving values;
none has a positive serving mass. Portion UX must preserve the admitted basis and
authoritative yield, unknown nutrients and estimated/generated provenance. Do not
invent grams, silently divide per-serving facts again or infer allergy/medical
safety from catalog labels. Source-ready tags do not close corrected-catalog UX or
P07 acceptance; no provider, app flow or runtime change is made by this audit.

## November 14: personal and simulation workspaces implemented

Personal Home/Meal log/Nutrition show current dates and personal consumption. Virtual run/replay/advance, session history and research model selection live under `/demo`, with an explicit exit. Old simulated detail links resolve their true workspace; drafts and stale requests are isolated. Profile/settings no longer present a global active-source selector. [Actual validation](../reports/workspace-separation-validation-2026-11-14.md) and [44-case ledger](../testing/workspace-separation-results.json): **28 PASS, 16 PARTIAL**. Changes remain local; human Chrome and other qualified gates are not claimed complete.

## November 14: local LightGBM selection enabled for user review

At the user's request, the existing local development runtime now exposes **LightGBM · research option** alongside default Chronos. The ignored local enablement flag is true; the running API's native bundle/digest/read-only mount were verified and real synthetic inference returned 24 ordered points. The shipped environment template remains disabled by default. This is a user-authorized local research exposure for manual testing, not completed L0–L4 acceptance, production enablement or a model default change. All existing history/artifact/owner checks remain enforced.

An existing meal attached to the short one-day source remains ineligible for native inference. Explicitly prepare the 48-hour research source and save a new reviewed meal at that source's clock; existing meal/source snapshots are unchanged. Current carbohydrates are the native meal predictor; matching-outcome accuracy and transferred interval coverage remain unvalidated. [Enablement and verification](../reports/local-lightgbm-enablement-2026-11-14.md). November 12 off-state descriptions below are historical checkpoints; their outstanding acceptance results remain valid.

## November 12 implementation outcome — current status

Demo and saved-meal screens now expose an explicit research model selector, keeping Chronos selected initially. LightGBM requests require the separate 48h research source; short-history errors offer that explicit action. Model/input versions, current-carbohydrate-only limitations, interval kind and accessible signed-value table are visible. Unknown food facts remain unknown; recipe name/quantity/unit edits clear review and saved forecast eligibility. The Chronos result/help disclose the failed synthetic meal-response capability. [Actual UI/API evidence](../reports/lightgbm-app-validation-2026-11-12.md); Chromium fixtures are not Chrome/manual or device acceptance. The human Chrome/keyboard/zoom gate remains pending; physical camera stays deferred.

The dated planning/checkpoint entries below remain historical where they describe unexecuted work.

## November 12: planned opt-in model and Chrome scope

[Plan 18](GlycoLens_18_M2_Closure_and_LightGBM_Integration.md) adds a future explicit research-model selector: Chronos remains
default, and LightGBM is offered only with verified 24h source history and full
model/feature/calibration identity. Explain its current-carbohydrate-only meal
input and symmetric marginal intervals; do not imply protein/fat/fiber predict
the frozen candidate. Keep the short demo usable and start the longer protocol
only by explicit choice. Chrome/manual-barcode journeys are in current acceptance;
physical-camera testing is deferred by user and remains unpassed future scope.
This is a UI plan, not an implemented selector or new acceptance result.

## November 12: demo controls and discoverable logout

The demo uses **Run new simulation** and **Replay saved simulation**. Both keep
the fixed virtual-patient clock; replay requires a simulation saved on this server.
Neither label implies a live CGM connection or a new user-meal simulator protocol.
Sign out is available in the responsive app header and demo account bar, reusing
Supabase Auth logout. Anonymous users must confirm losing identity access. Private
routes and demo drafts clear on identity changes, including another tab signing out.
Meal inputs reaching the model are distinct from validated meal-response quality;
see the [P09 protocol](../testing/meal-response-validation-protocol.md).

## Implementation checkpoint - November 11, 2026

Cloud schema, trusted writes, permanent-account development Auth/onboarding and
the responsive application shell are implemented. Common meal capture/history/
edit/cancel, immutable Chronos forecasts, Home/daily/seven-day consumed nutrition,
owned notifications/export, portion comparisons and genuinely later virtual
observations now have code and scoped test evidence. The original demo moved to
`/demo`; `/` is a public entry and private routes require account/onboarding.

This is a **partial validation checkpoint**, not full phase/release acceptance.
Corrected catalog/search/details/favorites, real email verification/recovery,
verified anonymous upgrade, provider retention/restore, physical-device/manual accessibility,
scratch replay/restore and hosted acceptance remain open. Keep these changes local
for review; scratch replay is explicitly deferred. See the
[implementation report](../reports/webapp-implementation-checkpoint-2026-11-11.md),
[ADR 0019](../decisions/0019-trusted-cloud-writes-and-frozen-source-context.md) and
[actual case ledger](../testing/webapp-validation-results.json). Earlier dated
prototype/preparation evidence below remains historical.

The user confirmed **immediate account deletion after explicit confirmation,
with no recovery window**. Password reauthentication, hard Auth deletion, owned
row cascades and retryable private-file cleanup are implemented and validated with
synthetic accounts. See [ADR 0020](../decisions/0020-immediate-account-deletion.md)
and [deletion evidence](../reports/account-deletion-validation-2026-11-11.md).
Provider backup/log retention, restore reconciliation and a support contact remain
public-release gates; there is no application undo snapshot.

Implementation follows [plan 17](GlycoLens_17_Webapp_Implementation_Plan.md): one
repo, dedicated cloud Supabase development, verified email/password accounts and
the full feature set in staged releases. All routes/flows below map to its phase
and test-case gates. This is the current target; the embedded anonymous/local
prototype remains historical baseline evidence until cloud implementation passes.

November 10 responsive UI design: authenticated Figma inspection covered all 44 unique supplied nodes. The [reference review](../reports/figma-reference-review-2026-11-10.md) records observations and exclusions. The [responsive UI architecture](../architecture/responsive-webapp-ui.md) defines the planned routes, shared components, onboarding, data contracts and acceptance; [ADR 0017](../decisions/0017-responsive-webapp-and-figma-reference-boundary.md) records the decision. This updates the design, not application code or completed milestone evidence.

## 1. Product principle

The app should make the model output **easier, concrete, and useful**.

The primary user should not need to understand:
- foundation models
- covariates
- embeddings
- MAE
- model adapters

The user should see:

1. **What is in my meal?**
2. **What happened after similar meals before?**
3. **What does the model forecast today?**
4. **How uncertain is the forecast?**
5. **How does a portion change affect the model prediction?**

## 2. App form factor decision

### Recommended: mobile-first Progressive Web App (PWA)

Why:

- a T1D meal workflow happens on a phone
- one codebase works on iOS, Android and desktop
- no app-store approval
- installable to home screen
- browser camera access can support barcode scanning
- faster to implement and debug during a three-month capstone
- advisor/panel can open the same URL on a laptop

A native React Native/Expo app is a reasonable alternative only if:
- native device integration becomes a core requirement, or
- the advisor specifically wants a native mobile deliverable

## 3. Personas

October 14 implementation approval prioritizes Persona A with live py-mgipsim.
Dexcom remains later work. Recipe extraction is API-backed; user confirmation and
deterministic nutrition grounding remain mandatory. No M2 screens are claimed
complete by this approval alone.

### Persona A - Demo / virtual patient
Used for capstone development and presentation.

Data source:
- py-mgipsim scenario
- imported historical timeline
- fake demographic profile

### Persona B - Sandbox CGM user
Used to demonstrate Dexcom OAuth and EGV retrieval.

### Persona C - Future real T1D user
Product vision only. Real-user healthcare deployment is not required for the capstone.

## 4. MVP feature set

### October 14 implemented prototype

The default browser page now selects an authenticated virtual-patient session,
runs live py-mgipsim or labeled replay, shows only glucose available by the simulation
clock, captures search/barcode/recipe inputs, confirms grams/servings and food sources,
saves a meal, runs the selected Chronos C3 model, and shows earlier same-session
numeric matches. Two real browser flows and four fixture input contracts pass.
Recipe output remains editable and never supplies nutrition. All required nutrients
must be resolved before saving. Live USDA/recipe-provider validation and physical
camera exercise are still pending; the fixture path is not proof of those integrations.
Forecast summaries round for readability, and mobile chart scrolling stays inside
its card. Under-covered model intervals are not clinical confidence labels.

### F1. Home / glucose context

Display:
- latest glucose
- recent trend chart
- source: historical / virtual / Dexcom sandbox
- recent insulin events when available
- recent meal marker

Do not create clinical alarm logic.

### F2. Add a meal

Three paths:

1. **Scan barcode**
2. **Search food**
3. **Enter recipe**

Stretch:
- meal photo / OCR

### F3. Nutrition resolution

November 6 source proposal: a corrected Azure catalog could support existing recipe
selection, ingredient search and packaged-food lookup. Recipe use is deferred while
upstream corrections continue. The [migration strategy](../reports/azure-to-supabase-catalog-migration-strategy-2026-11-06.md)
preserves explicit serving bases, editable confirmation and provenance; it does not
implement these paths or replace arbitrary recipe-text extraction.

Packaged food:
- search USDA FoodData Central
- fallback to Open Food Facts

Home recipe:
- LLM parses ingredient + quantity
- user confirms
- ingredients resolved to food database
- deterministic math calculates totals

Show:
- serving
- calories
- carbs
- protein
- fat
- fiber
- source/provenance
- source/verification and missing-data state; no medical confidence score

### F4. Forecast

Input:
- structured meal
- recent CGM
- recent insulin
- optional activity/time context

Output:
- 2-hour glucose trajectory
- median prediction
- uncertainty band
- 30/60/120-minute values
- model/version shown in research mode

### F5. Similar Meals / Meal Passport

The current implementation uses same-owner, available-past-outcome filtering and fixed-scale numeric macro distance. Semantic/vector and additional contextual ranking remain planned. The target can consider:

- meal/ingredient semantics
- macros
- pre-meal glucose context
- optional insulin/time context

For each:
- actual post-meal trajectory
- date/time
- portion/nutrition
- outcome summary

### F6. What-if portions

Quick options:
- 50%
- 75%
- 100%
- custom portion

Recalculate nutrition and rerun inference.

Language:
- "model-predicted scenario"
- never "recommended dose" or "safe amount"

### F7. Actual-vs-predicted follow-up

When the two-hour post-meal CGM becomes available:

- overlay predicted trajectory
- overlay actual trajectory
- calculate simple absolute error
- save meal instance/outcome to Meal Passport

This creates a satisfying user feedback loop.

### F8. Research mode

Separate from patient-facing UI.

Functions:
- switch model
- switch context configuration
- run an event
- inspect raw quantiles
- compare model latency
- export results

## 5. End-to-end user experience

### Implementation status and scope

The executable app now has a public entry, permanent-account development Auth, resumable onboarding and an authenticated responsive route shell. The earlier integrated workflow remains at `/demo`. Cloud-backed meals, immutable forecasts, consumed nutrition and account activity have scoped evidence; real email delivery, corrected catalog, physical camera and full release acceptance remain open.

The target page inventory and delivery order are defined in [architecture section 2](../architecture/responsive-webapp-ui.md#2-navigation-and-route-contract). New product pages are planned until their code and acceptance evidence exist.

| Area | Target experience | Current implementation boundary |
|---|---|---|
| Account/onboarding | Registration, confirmation/recovery, resumable preferences/source/review | Dev email/password + resumable cloud onboarding implemented; real email/verified upgrade pending |
| Home | Source/clock, latest glucose, graph/forecast, eaten nutrition, daily meals and recipe discovery | Cloud source/clock, glucose, eligible forecast and eaten aggregates implemented; discovery waits for catalog |
| Search and details | Database recipe/product tabs, filters, details and source facts | Provider composer implemented; database catalog/detail activation pending |
| Meal log | Daily slots/history, reviewed entry, edit/cancel, source snapshots | Owned list/detail/revision-safe edit/cancel and frozen ingredient facts implemented; broader pagination/date acceptance ongoing |
| Scan / analyze | Barcode plus manual fallback; editable recipe text resolved to food facts | Dedicated scan/analyzer routes and common composer implemented; physical camera/live-provider acceptance pending |
| Forecasts | History/detail, uncertainty, summaries, similar outcomes and scenario comparison | Owned list/detail, frozen context, scenario/follow-up implementation; complete UX/timeout matrix pending |
| Nutrition | Shared daily totals, seven-day trend and optional goal display | Shared consumed-day and seven-day aggregate/table implemented; optional-goal editing pending |
| Profile/settings | Account, units/timezone, source, privacy, logout and preferences | Profile/preferences, source/unit/timezone, logout and bounded export implemented; immediate password-confirmed deletion implemented; provider backup/log/restore gates remain |
| Favorites/notifications | Typed saved catalog items and owned nonclinical in-app events | Owned trusted notifications implemented; catalog favorites pending |
| Help/privacy/errors | Accurate research/data explanations and recoverable route states | Public notices and route recovery implemented; support contact and provider backup/log retention detail pending |

### Flow 1 - account and minimal onboarding

`Welcome -> choose demo or permanent-account path -> authenticate -> resume required setup -> review -> Home`.

Adapt the reference's progressive steps and editable review. Confirm timezone, glucose display unit, available data source and research/privacy acknowledgement. Nickname and food preferences/nutrition goals are optional. Do not require DOB, sex, height, weight, diagnosis, medication or family/child records. Complete onboarding server-side with versioned state; optional steps can be skipped. Keep identity separate from the virtual patient. The field and account migration contracts are in [architecture section 3](../architecture/responsive-webapp-ui.md#3-onboarding-and-account-state).

### Flow 2 - home and navigation

Use **Home, Search, Meal log, Forecasts, Nutrition** consistently: bottom navigation on mobile, compact rail on tablet, labeled sidebar on desktop. Favorites, profile/settings, notifications and help are accessible account destinations. Add meal opens the common composer; scan and analyze are methods within that journey.

Read Home in this order: source and simulated/real clock -> glucose history/latest eligible forecast -> meal action -> consumed nutrition and daily meal list -> catalog discovery. Never fabricate a forecast for a source without eligible inputs. Unknown nutrition is distinct from zero; a goal ring appears only with an explicitly configured goal. The reference's household, grocery, budget and AI-planning modules are excluded.

### Flow 3 - search, scan or recipe capture

`Search catalog / Scan barcode / Enter recipe / Favorites -> select source item -> confirm ingredients, grams/servings and provenance -> review meal`.

Recipe and product details have their own routes and lead to the same composer. Search the validated published catalog first; any external fallback is an explicit labeled source. Support filter reset, genuine empty results, unsupported barcode, permission denial, provider outage and partial extraction. Text extraction remains editable; it never supplies nutritional truth. Do not add URL/photo nutrient inference from the reference.

### Flow 4 - review, log or plan

Review meal name, slot, quantity/basis, nutrition, timestamp, source and missing values. Keep **log as eaten**, **save planned meal** and **forecast scenario** distinct. Success follows a durable server acknowledgement, with idempotent retry after failure. Copying creates a new draft/planned instance without copying outcomes or claiming consumption. Editing/removing uses owner/version checks and preserves previous forecast inputs. Weekly/monthly calendar views and guided cooking are deferred.

### Flow 5 - forecast and personal evidence

`Confirmed meal -> available pre-origin context -> selected adapter -> persisted forecast -> chart/summaries -> earlier same-owner outcomes`.

Show history versus prediction, origin/source/freshness, units, q10-q90 interval, 30/60/120-minute estimates and a chart table/summary. The current app uses Chronos C3 and bounded inference; UI work does not promote a research model or manufacture a confidence rating. Under-covered intervals and forecasts remain research estimates. Similar-meal evidence uses only outcomes available at the forecast origin.

### Flow 6 - portions and later feedback

A future portion comparison recalculates grounded nutrition and requests scenarios at the same origin/context, labeled "model-predicted scenario". It never logs a second eaten meal or recommends a safe amount/dose. Later actual-versus-predicted feedback attaches only when genuine post-meal data is available, remains separate from inference inputs and records outcome availability. No future outcome enters retrieval before that time.

### Flow 7 - daily nutrition, saved items and account

Home, Meal log and Nutrition read one timezone/source-scoped server aggregate of confirmed eaten meal revisions. Planned/cancelled entries, copied drafts and scenarios are excluded. Show per-nutrient coverage and optional goal history without inventing clinical targets. Favorites reference catalog items, not meal events. Notifications are private nonclinical application events, with read/unread and safe links; delivery reminders require their own opt-in implementation.

### Responsive acceptance

Use fluid single-column mobile, adaptive one/two-column tablet and sidebar/grid desktop layouts. Reference widths are examples, not fixed canvases. Preserve every datum, unit and primary action at 320px; expose readable chart summaries/tables, handle virtual keyboards and safe areas, and verify focus/zoom/touch behavior. See [responsive rules](../architecture/responsive-webapp-ui.md#5-responsive-and-accessible-layout-contract) and [test strategy](../testing/test-strategy.md). Existing 390/1280 tests are baseline evidence, not proof of the expanded page inventory.

## 6. Personalization design

### Level 1 - current context
Automatically individualized through:
- user's CGM
- user's insulin history
- user's meal

### Level 2 - historical retrieval
Use same user's previous meal instances.

### Level 3 - optional calibration
If enough history exists, learn a small correction to the foundation-model forecast.

Do not build a patient-specific deep model.

## 7. Similar-meal retrieval without GraphRAG

Recommended score:

```text
score =
  w1 * semantic_food_similarity
+ w2 * macro_similarity
+ w3 * premeal_glucose_similarity
+ w4 * recent_insulin_similarity
+ w5 * time_of_day_similarity
```

Current implementation: Postgres owner/chronology filters and fixed-scale numeric macro distance. The score above is a future design, not the shipped ranking.

Potential extensions:

- pgvector for meal text/ingredient embeddings after model/dimension selection
- validated numeric context features with available-at-origin controls

This is more transparent and cheaper than GraphRAG.

## 8. Competitive context

Existing products already provide parts of this experience:

- **Undermyfork** combines meal photos with glucose/insulin and lets users compare responses.
- **Tidepool** combines diabetes-device data with meal/exercise notes.
- **Glooko** aggregates glucose, insulin, food and activity with trends.
- **mySugr** provides logging, meal photos, statistics and reports.

GlycoLens should therefore avoid being only a "diabetes logbook."

Differentiating prototype loop:

> **verified meal composition -> pretrained meal-aware inference -> uncertainty -> personal historical evidence -> portion scenario -> later actual-vs-predicted feedback**

## 9. Explicitly out of scope

- insulin dose calculation
- pump control
- clinical alerts
- diagnostic claims
- medical "safe/unsafe" meal classification
- complex social/community functions
- native app-store release
- GraphRAG as a core dependency
- meal-photo nutrition estimation as a required feature

## References

- Next.js PWA guide: https://nextjs.org/docs/app/guides/progressive-web-apps
- USDA FoodData Central: https://fdc.nal.usda.gov/api-guide/
- Open Food Facts API: https://openfoodfacts.github.io/documentation/docs/Product-Opener/api/
- Undermyfork: https://www.undermyfork.com/
- Tidepool: https://www.tidepool.org/how-it-works
- Glooko: https://glooko.com/patients/
- mySugr: https://www.mysugr.com/diabetes-app
