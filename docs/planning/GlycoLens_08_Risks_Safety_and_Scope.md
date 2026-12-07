# GlycoLens Risks, Safety Boundaries, and Scope Controls

## December 6: dynamic Profile macro references

The user explicitly requested dynamic macro references. The app labels 50/20/30 as an adult example within AMDR ranges, with fibre 14 g/1,000 kcal; this is not a universal split, individual prescription or diabetes meal plan. Custom grams override references. No calorie goal, body metrics, simulation overlay or scientific/model admission is inferred. [Decision and qualifications](../reports/profile-macro-targets-2026-12-06.md).


## December 6: Profile calorie targets

The optional 2,000 kcal reference fills an input only; no goal is persisted until explicit Save. It is labelled general guidance, not a personalised prescription. Custom targets preserve dated history, missing nutrition facts and personal/simulation boundaries. Notifications omit target values; no forecast or medical advice changes. [Safety and checks](../reports/profile-calorie-targets-2026-12-06.md).


## December 6: meal log Edit and Delete from log

Delete from log explicitly means cancellation: nutrition exclusion with retained revisions/forecasts, rather than permanent erasure. Pending actions are locked, conflicts require reload, late responses are scoped and cancelled-history date semantics are disclosed. [Implementation and validation](../reports/meal-log-edit-delete-2026-12-06.md).

## December 6: unified Forecasts workspace implemented

A shared Forecasts entry does not merge personal and synthetic data. Dexcom remains CGM-only, comparisons remain research sensitivity results, and saved GETs never compute. Scope tickets and immutable summaries preserve privacy/time/provenance; the external test-account smoke was rejected before execution. [Implementation and actual validation](../reports/unified-forecast-workspace-implementation-2026-12-06.md); [72-case ledger](../testing/unified-forecast-workspace-results.json).

## December 4: Dexcom source readiness implemented

Readiness is assessment-only with literal-false execution/admission fields. Wrong owner/connection, unavailable revisions, future context events and conflicting identities do not count. No dose/rate conversion, zero filling, patient-meal assumption or privacy-sensitive rows are returned. Existing medical/research limits and pilot scope remain intact. [Implementation, validation and remaining gates](../reports/dexcom-context-readiness-2026-12-04.md).


## December 4: provider audit and recovery preparation

Provider receipts contain aggregate counts/bytes only; credentials and health/token contents are not exported. Filesystem measurements do not relax application reserve limits or guarantee future capacity. Full restore must keep restored data isolated pending session/deletion reconciliation under ADR 0020. No new account tombstones, retention window, root-key retrieval, paid feature or wider pilot is introduced. [Evidence and next prerequisites](../reports/provider-recovery-readiness-2026-12-04.md).

## December 4: local engineering hardening delivered

Hardening checks are authored/offline. Unknown insulin/nutrients remain absent, dose/rate units cannot be interchanged, availability/person/source identity is checked, and every draft context remains non-executable pending admission. Backup integrity is not encryption or whole-project/off-device recovery. The local pilot and four confirmed human checks remain unchanged. [Evidence and remaining work](../reports/context-local-hardening-2026-12-04.md).

## December 4: quarantined context-profile packages verified

Staged artifacts explicitly remain offline-validation-only and reject self-declared app admission even with recomputed digests. Hashes prove byte identity under an external trust anchor, not scientific eligibility. Unknown data is NaN/presence=0; zero, source units and signed intervals are preserved. No clinical claims, source conversion, new cloud state or expanded pilot. Private weights/calibration/records remain excluded from Git, images and Graphify. [Packaging evidence and remaining gates](../reports/context-profile-packaging-2026-12-04.md).

## December 4: expanded missing-input study delivered

Unavailable records are absent/NaN with observation markers, never invented zero doses/nutrients or shifted event times. Sparse removal is value/target independent. The study preserves the same cohort/targets and frozen model/calibration, reports limited/unstable context effects and unvalidated interval transfer, and exports no individual records. No broader pilot, Dexcom C1-C3, clinical claim or reopened human acceptance. [Methods/results](../reports/uom-missing-input-study-2026-12-04.md).

## December 4: retrospective Manchester study completed

User-authorized reuse is isolated under ADR 0033 and cannot satisfy strict unopened-data confirmation. The study reports negative and positive findings, scarce calibration, uncertain basal semantics, resampled references and retrospective input availability. Private clinical rows, event identities and fold weights remain ignored; an allowlisted aggregate export feeds a read-only UI. No app/Dexcom model is promoted, no broader pilot is enabled and no dosing claim is made. Four confirmed human checks remain closed. [Retrospective methods/results](../reports/uom-retrospective-context-study-2026-12-04.md).

## December 3: candidate-access and document audit safeguards

The hash-bound metadata audit now distinguishes no new reads from historical numeric aggregate access. All 649 candidates have prior source QA exposure; no fresh confirmation is admitted under the current gate. Full-nutrition UOM documentation is licensed but belongs to the already-used release. Authorized archive/Downloads inspection left clinical rows unopened and published no unrelated content. Rights acceptance, global aliases and missing C3 context are not inferred from metadata; no raw source, model, app admission or external account was changed. [Decision and limits](../reports/context-data-qualification-2026-12-03.md).

## December 3: exploratory evidence does not waive independent gates

The bounded previously used validation diagnostic found no demonstrated incremental input benefit and measured limited interval coverage; original weights/calibration and uncertainty warnings remain unchanged. Candidate identities are unqualified, not proven fresh. Dexcom's imported entered dose does not establish basal/full insulin or matched meal coverage; the new read-only helper grants no eligibility. Private rows remain ignored; no unused/test outcomes or cloud writes were used in this follow-up. Installed Chrome permission failure and physical-device gaps are documented without bypass or fabricated passes. All four user-reported human checks stay closed; same-computer vault/off-device and provider telemetry limitations remain. [Research limits](../reports/context-withholding-exploratory-2026-12-03.md), [device limits](../reports/context-device-readiness-2026-12-03.md).

## December 3: engineering acceptance closure

Virtual-only source integrity and complete future-result storage reservations now fail closed. Real timeout/crash/reader rollback and isolated authored schema restore pass without existing health-record changes. The same-computer vault does not establish off-device recovery; provider disk/WAL telemetry remains unverified. The user has no additional dataset: new weights/calibration/accuracy stay blocked. All four previously named human checks remain user-verified; no treatment, causal meal-effect or personal accuracy claim is added. [Completion evidence](../reports/context-comparison-completion-2026-12-03.md). This latest checkpoint supersedes earlier dated open engineering lists below.

## December 3: four human checks confirmed complete

The user confirmed that keyboard navigation, 200% browser zoom, screen-reader use and color differentiation all passed. These four items are recorded as user-verified and removed from the remaining-work list. Current comparison acceptance is 29 PASS / 46 PARTIAL / 7 BLOCKED / 0 NOT_RUN; the visual supplement is 19 PASS / 1 PARTIAL (the separate logout/Back matrix remains open). Broader device/journey coverage, scientific evaluation and operational recovery remain separate. [User-reported acceptance evidence](../reports/context-comparison-human-acceptance-2026-12-03.md). Earlier checkpoints below retain their historical status.

## December 3: saved comparison visualizations installed

Band-recognition follow-up: C0/Teal, C1/Orange, C2/Blue and C3/Purple now have an explicit Band color key with matching texture swatches, colored isolation cards and stronger interval outlines. Context hues stay pinned across model/order/visibility changes. Overlaps still blend; Isolate shows one original interval clearly.

Installed visual controls preserve original saved values, label fitted/manual ranges, signal clipping and retain genuine overlaps. Matching low-opacity bands have non-color line patterns, explicit isolation and forced-colors outlines/Values alternatives. Darker overlap is blending, not greater confidence; difference colors mean higher/lower prediction, not safer/better outcomes. No joint difference interval or new accuracy claim is made. Human checks, off-device recovery and physical-capacity acceptance remain open. [Delivery evidence](../reports/context-comparison-visualizations-2026-12-03.md).

## December 3: forecast task and result navigation clarity

The virtual review now has an explicit **Single forecast / Compare C0–C3 inputs** task choice; only the chosen workflow's controls are shown. **Save and open comparison** closes the modal and opens the validated saved comparison page, where **Run or resume comparison** generates the curves and announces saved-result progress. Saving/reading never starts inference. A completed single forecast opens its result, while multiple/unfinished groups open their saved request status; closing or changing scope prevents late redirects. The local web update passed 225 frontend tests and 16 authored desktop/mobile browser checks. API/model contracts, scoped admission, account-local time, scientific acceptance and pending human/recovery checks are preserved. [Observed UI checks](../reports/context-comparison-implementation-2026-12-03.md#december-3-ui-follow-up-separated-tasks-and-saved-page-navigation).

## December 3: research comparison implementation

The new feature requires independent environment/durable controls, signed synthetic/disposable metadata and a bounded operator allowlist. It uses one owned virtual source, no Dexcom insulin substitution, no dose/causal/clinical claims and no unmatched accuracy badge. Retrospective occurrence-time proxies and incomplete insulin coverage are labelled. Old records passed aggregate preservation; human accessibility, off-device recovery and physical-capacity acceptance are still separate. [Plan 26](GlycoLens_26_Context_Ablation_Comparison_Implementation.md) core engineering is implemented: owned saved C0–C3 virtual research comparisons, frozen LightGBM C0–C2 diagnostics, sequential recovery and persistent result views. [Actual evidence](../reports/context-comparison-implementation-2026-12-03.md) and the [82-case ledger](../testing/context-comparison-results.json) separate complete/partial/blocked/unrun variants. The separately approved local comparison pilot is enabled for the existing single disposable account; the shipped template stays default-off. Chronos C0–C3 and frozen LightGBM C0–C2 are offered only for virtual research. Human accessibility and off-device recovery remain pending under the explicit exception; newly trained profiles stay unavailable. Qualified new-profile data, independent calibration/accuracy, human accessibility and off-device recovery remain pending.

## December 3: account-local forecast times and truthful readiness

December 3 sync follow-up: all current saved accounts now use `America/New_York` after the user-authorized update of the sole UTC disposable test preference. Stored meal/glucose instants are preserved. A repeat-sync bug omitted the UTC suffix on `lastSyncTime`; this is repaired and installed locally with backend/UI regressions passing. During diagnosis, changes exceeding the 48-hour window required same-sandbox-user consent/reconnect and a fresh bounded import. The user subsequently completed that flow; a read-only aggregate check confirmed one succeeded request and one stored prediction. The source-age rule, model capability, pilot scope and formal gates are unchanged. See [sync repair and recovery evidence](../reports/dexcom-meal-forecast-implementation-2026-12-01.md#december-3-repeat-sync-repair-and-test-account-timezone-update).

The user chose the saved account timezone for forecast UI, matching meal-day grouping across devices. Review, source choices, simulation starts, Dexcom charts/tables and saved trend/request history now use that timezone consistently. Virtual starts are prefilled from the source and edited as local date/time; conversion to UTC rejects missing/repeated clock-change times instead of guessing. Stored/API timestamps, original meals and glucose, source-time policy and server history/five-minute checks are unchanged.

Complete-but-stale Dexcom history is distinguished from missing/invalid samples, with a link to manual sync and an explanation that availability refresh does not import readings. The existing one-account Chronos pilot remains enabled under the December 1 exception. Selected food does not influence its CGM-only curve: 24 five-minute future points cover two hours after the latest eligible source reading. The 48-hour age rule, conditional LightGBM/meal-response work and partial formal/human/recovery gates remain unchanged. See [UI validation evidence](../reports/dexcom-meal-forecast-implementation-2026-12-01.md#december-3-account-time-and-readiness-clarity).

## December 1: scoped local Dexcom CGM-only pilot enabled

[Plan 25](GlycoLens_25_Dexcom_Meal_Forecasting_Implementation.md) core engineering now includes versioned alignment, separate source-aware requests/results, meal review, explicit model blockers and owned history. The managed-dev additive schema/forward fix is installed; the shipped template remains default-off, with the approved one-account local exception below. [Actual implementation evidence](../reports/dexcom-meal-forecast-implementation-2026-12-01.md) and the [72-case ledger](../testing/dexcom-meal-forecast-results.json) separate automated checks from partial/unrun acceptance. This is a CGM-only trend with meals as associated context; LightGBM C1 and meaningful meal effects remain conditional. Prior dated checkpoints below retain their original meaning.

December 1 approved local activation: the user explicitly approved enabling Chronos CGM-only trends for the existing single disposable account while human accessibility and off-device/full recovery remain pending. At 16:58 UTC, only the API worker was recreated; both execution controls are enabled and the allowlist remains exactly one account. Deployed checks report Chronos available with 24/24 aligned samples; a separate transient tagged Auth owner outside the allowlist receives 403 for capabilities and execution, then is deleted. LightGBM stays blocked. Meals are associated context and do not change the curve. The ledger is **57 PASS / 3 PARTIAL / 12 NOT_RUN**: normal runtime readiness is OBS, and the formal authored rollout case is partial. This local exception does not waive formal acceptance or authorize public/personal-CGM release. See [activation evidence](../reports/dexcom-meal-forecast-implementation-2026-12-01.md#approved-single-account-local-pilot).

## November 30: proposed Dexcom meal-to-forecast follow-up

[Plan 25](GlycoLens_25_Dexcom_Meal_Forecasting_Implementation.md) proposes separate default-off inference, versioned bounded timestamp alignment, explicit source-time scenarios and immutable owner-bound results. Proposed tolerances require E0 freeze/testing. Missing insulin, genuine gaps, personal-source boundaries and meal-effect evidence cannot be bypassed.

## November 30: Dexcom sandbox implementation checkpoint

[Plan 24](GlycoLens_24_Dexcom_Sandbox_Integration.md) implements owner/session
binding, AES-GCM token boxes, single-flight refresh, generation invalidation,
server-only writes, immutable copies, strict source clocks and bounded sync.
Disconnect retains research copies; owned account deletion cascades them and
private tokens. The user-approved private local pilot is enabled for one prepared
disposable owner, with a verified separate local key backup. User consent and
first 24h import are observed. Off-device recovery, complete capacity and human
acceptance remain open; the
shipped template stays off and new-source inference remains denied.
Provider sandbox remains synthetic; neither insulin completeness nor personal
meal-response accuracy is established. No treatment/dosing behavior is added.

## November 30: saved meal forecasting implemented in development

Implemented [Plan 23](GlycoLens_23_Meal_Log_Forecast_Integration.md) reuses personal food snapshots only in explicitly labeled virtual scenarios. Owner, revision, source, grid, history, model, idempotency and attempt checks protect frozen inputs/results; failed inference does not undo logging. Group actuals/portion comparisons fail closed. [Validation](../reports/meal-log-forecast-implementation-2026-11-30.md) confirms original data preservation and scoped cleanup. Logical capacity reserve is retained with a bounded admission guard; physical/WAL/load and human-accessibility acceptance remain qualified. P0/S0 and clinical use remain outside scope.

## November 30: Figma UI refresh implemented in development

The [Plan 22 follow-up](GlycoLens_22_Figma_UI_Refresh_Implementation.md#11-november-30-follow-up-meal-logging-and-calories-per-serving)
distinguishes pending/failed meal calculation from missing nutrition. Source-only
recipe calories may display per serving when the basis/yield are explicit, with
a visible source-reported/requires-review qualification. Display does not grant
logging or forecast admission. Null, blank or invalid values never become zero;
source guards and explicit confirmation of current preview totals remain required.

[Plan 22](GlycoLens_22_Figma_UI_Refresh_Implementation.md) now has implemented Home, three-kind Search, dedicated source details, calendar/quick add, optional targets and nutrition charts. The teal/plain-CSS shell, authoritative meal review, immutable source guard and personal/simulation boundaries remain.
[Execution report](../reports/figma-ui-refresh-2026-11-30.md) and [78-case ledger](../testing/figma-ui-refresh-results.json) distinguish executed checks from partial/manual variants. Controlled development migration and local rollout are included; public release, clinical validation, paid calls and model changes are not. Earlier dated checkpoints below remain historical.

## November 27: serving conflicts and unsupported zeroes

A displayed source zero does not establish supporting nutrient evidence. Missing
fiber evidence remains unconfirmed and cannot be invented to enable a product.
Explicit gram labels differing from numeric serving mass beyond 1% or 0.01 g
(whichever is larger) block new product calculations. Other label formats are
not converted or certified by this check. It quarantines discrepancies without
selecting a supposedly correct weight; 44 previously eligible products are
affected. Existing saved nutrition snapshots are preserved. Source verification
is still needed for Gopi fiber and the Tikka serving conflict. See
[limits and tests](../reports/catalog-serving-quality-2026-11-27.md).

## November 27: recovery delivery boundary

Local password recovery is enabled with generic request responses and an active
recovery-session requirement before password update. Signup verification remains
deferred; reset enablement does not establish email ownership or production Auth
acceptance. Supabase default SMTP restricts recipients to project-team addresses;
general delivery needs custom SMTP. The callback probe passed, but real inbox
delivery remains unverified. Automatic approval review rejected sending a real
recovery email without explicit authorization for that security-sensitive
communication; none was sent. [Evidence](../reports/password-recovery-enablement-2026-11-27.md).

Follow-up: the user later confirmed a dashboard email arrived. Its redirect
targeted a different app on port 3000, and its implicit session format was
incompatible with the PKCE-only client. Both issues must be addressed: hosted
Site URL correction remains manual; local recovery-fragment support is verified
using a disposable account. Tokens are validated by Auth, not trusted from URL
labels; no recovery state is granted without an SDK event and session. Never
retain or reuse user-shared token URLs; invalidate an exposed recovery session
and request a fresh email. Real credentials were not added to repository files.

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

## November 23 full cloud archive completion

The complete exported gold catalog is now in private cloud `catalog_source` tables:
**33,194 recipes, 5,429 ingredients and 11,397 products**, plus all exported
relationships/evidence/lookups: **774,899 rows across 14 datasets**. Every cloud row
was read back and all 14 original JSONL SHA-256/byte counts matched before sealing.
This resolves the earlier local-export-only retention boundary. The app's validated
78/2,098/3,370 serving subset remains separate and unchanged. No additional foods
were activated, no Azure writes occurred, and original users/meals/forecasts remain
1/4/4. Whole cloud database is 235,230,899 bytes; indexed archive is 210,132,992 bytes.
[Full-cloud report](../reports/catalog-full-cloud-archive-2026-11-23.md),
[actual ledger](../testing/catalog-full-cloud-archive-results.json) and
[ADR 0025](../decisions/0025-complete-private-cloud-catalog-archive.md) define the
scope and evidence. Earlier checkpoint-only size/retention statements are historical.

## November 23 completion: source authority, exclusion and frozen facts

The user confirmed current-source readiness and authorized completion. Admission is
source-owner authority plus explicit fact/basis/lineage/closure exclusions, recorded
separately from independent external nutrition or rights certification. Only 5,546
validated entries are active; missing/ambiguous/generated/conflicting candidates
stay private. Source remains read-only. Product facts declared per serving are
normalized once using positive gram mass and physical bounds. Typed catalog facts
are server-calculated/frozen; recipe grams are not inferred; edits require review;
old meals retain their snapshots. Owner/session/RLS, account deletion and workspace
separation passed real checks. [Completion report](../reports/catalog-migration-completion-2026-11-23.md)
records an unchanged pre-existing Auth warning, uninstrumented physical WAL peak,
off-device backup/restore limits and headless-versus-Chrome distinction. Migration
and Chronos transport do not establish clinical or representative model accuracy.

## November 23: implemented quarantine and release controls

[Plan 20](GlycoLens_20_Azure_Catalog_Migration.md) enforces TLS/read-only source
export and private evidence storage. The provided write-capable account required
an explicit verified read-only-session exception; future SELECT-only access is
preferred. Ready tags/heuristics cannot establish identity, rights, nutrition or
serving basis. Review forms start unapproved and bind exact fingerprints; no real
record is admitted. Cloud tables deny browser access; server RPCs import/seal/activate.
Capacity brakes preserve growth reserve, but physical disk/WAL and canonical size
remain gates. Recipe closure/quantities and authoritative facts require review before
saving/activation. Local `.cache` needs controlled backup/retention before release.
Existing owner/workspace, medical and model-safety boundaries remain unchanged.

## November 14: source readiness is not nutrition verification

The [gold-only audit](../reports/azure-nutrition-catalog-assessment-2026-11-06.md)
found 33,194 ready recipes but 299 yield conflicts, 1,343 incomplete profiles and
mixed whole/per-serving bases. Generated-source profiles and estimated ingredient
facts must not become verified nutrition. Six ready ingredients have negative
carbohydrate; 1,706 ready product GTINs fail the check digit. Preserve NULLs,
basis/units, original fact evidence and field-level source precedence. Candidate
counts and plausibility screens are not food-accuracy or clinical approval.

Use source-specific private configuration, read-only gold transactions and a
separate reviewed destination catalog release. Never redirect the application DB
to external production, copy source customers/health/pricing, mix workspace
history, or publish unvalidated candidates. Secrets remain outside tracked
artifacts. The audit made no source or cloud data/schema changes; source rights,
restored capacity, least-privilege access and app acceptance remain gates.

## November 14: personal and simulation workspaces implemented

Virtual rows cannot become personal totals by selecting a source, changing a date or retrying in another workspace. Ambiguous legacy rows remain read-only; old virtual timestamps are preserved. Personal forecasts have no enabled real source and cannot borrow simulator context. Research limitations remain unchanged; no new accuracy or clinical claim. [Actual validation](../reports/workspace-separation-validation-2026-11-14.md) and [44-case ledger](../testing/workspace-separation-results.json): **28 PASS, 16 PARTIAL**. Changes remain local; human Chrome and other qualified gates are not claimed complete.

## November 14: local LightGBM selection enabled for user review

At the user's request, the existing local development runtime now exposes **LightGBM · research option** alongside default Chronos. The ignored local enablement flag is true; the running API's native bundle/digest/read-only mount were verified and real synthetic inference returned 24 ordered points. The shipped environment template remains disabled by default. This is a user-authorized local research exposure for manual testing, not completed L0–L4 acceptance, production enablement or a model default change. All existing history/artifact/owner checks remain enforced.

An existing meal attached to the short one-day source remains ineligible for native inference. Explicitly prepare the 48-hour research source and save a new reviewed meal at that source's clock; existing meal/source snapshots are unchanged. Current carbohydrates are the native meal predictor; matching-outcome accuracy and transferred interval coverage remain unvalidated. [Enablement and verification](../reports/local-lightgbm-enablement-2026-11-14.md). November 12 off-state descriptions below are historical checkpoints; their outstanding acceptance results remain valid.

## November 12 implementation outcome — current status

The synthetic diagnostic found a concrete limitation: default Chronos changes effectively none of its outputs when tested meals/portions change. Result/help disclose failed meal-response capability; no useful meal effect, personal accuracy, causality or treatment claim is allowed. Native LightGBM is opt-in, current-carbohydrate-only, with saved marginal bands whose transfer to the simulator/person is unvalidated. Serving verifies artifacts and owner/source snapshots, excludes future/late events and preserves unknown masks/units. Ordinary enablement is false pending combined Chrome/manual acceptance. [Safety and evidence](../reports/m2-closure-validation-2026-11-12.md). Computer Use stopped on unverifiable browser URL; no bypass was attempted. Physical camera remains user-deferred.

The dated planning/checkpoint entries below remain historical where they describe unexecuted work.

## November 12: opt-in model trust and accepted device deferral

[Plan 18](GlycoLens_18_M2_Closure_and_LightGBM_Integration.md) requires trusted checksum-verified serving artifacts before
deserialization, unit/record-mask/availability parity, owner-bound immutable model
identities and explicit model readiness. Do not load client-supplied pickles, pad
missing 24h history, rename insulin rates as amounts, silently fall back models or
clip calibrated interval endpoints. Saved research calibration is not a synthetic
or personal coverage guarantee. Physical-camera validation is explicitly deferred
by user; no camera acceptance is inferred from Chrome/manual-barcode tests. OFF is
read-only provider grounding with private application contact, attribution and
unknown-nutrient handling; user meals/photos are not uploaded in this scope.

## November 12: meal-response and local runtime boundaries

A forecast changing after a portion change does not establish an accurate or causal
meal response. Use [the separate sensitivity/outcome gates](../testing/meal-response-validation-protocol.md);
the fixed replay is not ground truth for arbitrary user meals. Preserve research
labels, uncertainty and the consumed-cohort boundary. An invariant/unstable model
response must be reported as a limitation, not hidden by successful input wiring.
Local Compose publishes loopback ports only, keeps private credentials in API
runtime configuration and retains source artifacts in the existing shared host directory.
All API deletion workers must see the same complete source store. Liveness
cannot establish model, cloud, provider or restore readiness. Anonymous sign-out
warns about identity loss; account-switch/logout must discard private UI drafts.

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

## Current cloud development and test boundary

[ADR 0018](../decisions/0018-cloud-supabase-and-staged-webapp-delivery.md) and
[plan 17](GlycoLens_17_Webapp_Implementation_Plan.md) set a dedicated cloud Supabase
development project for new app/Auth/schema/integration work. Preserve historical
local evidence without using local reset/key-writing scripts as cloud setup.
Require exact target guards, version-verified migration preview, run-scoped synthetic
owners and cleanup, trusted derived-write checks and separate authorized scratch
restore/replay targets. Never reset production or infer API/RLS safety from admin
SQL access alone. Modern API keys must use compatible headers; private keys remain
server-side. Live email/LLM/provider/load checks need designated test identities and
bounded limits. No real-patient research data is authorized by this cloud choice.
All 144 planned cases start NOT_RUN and require actual evidence before PASS.

## November 10 reference-design and responsive UI risks

The [Figma audit](../reports/figma-reference-review-2026-11-10.md) observed condition-safe,
family/allergen-safe and deficiency-style labels in the source designs. They are
excluded from the [GlycoLens UI architecture](../architecture/responsive-webapp-ui.md).
Use source facts, missingness and model uncertainty; no medical meal grade,
clinical alarm, dosing action or default calorie prescription is introduced.

Minimal onboarding collects account/app preferences and data-source/notice
acknowledgements, with optional food preferences/goals. It does not require body
metrics, diagnosis, medication or family/child records, nor authorize real-patient
research. Optional avoidance preferences are not an allergy-safety guarantee.

Prevent UI-induced data errors: only confirmed eaten meal revisions enter daily
totals; planned/cancelled meals, copies, favorites and scenarios do not. Preserve
unknown nutrients and immutable forecast/context/source snapshots. Respect local
timezone/DST and the explicit simulated clock; source/account switches clear
private caches and cannot mix timelines or expose previous-user content.

Responsive failure can hide quantities, source labels or uncertainty. Require
chart text/tables, keyboard/focus recovery, visible units, safe-area/keyboard
clearance and 320px reflow. A screenshot or limited viewport test is not proof
of accessibility or complete responsive acceptance. New schema/API features need
grants/RLS, server-owned derived writes, idempotency and cross-user tests before use.
Cloud owner/trusted-write, source partition, frozen forecast and eaten-total controls now have scoped runtime evidence. Remaining manual/accessibility/physical-device and complete-case checks are listed in the current ledger.

November 6 catalog boundary: recipe data remains deferred during upstream correction.
The [migration strategy](../reports/azure-to-supabase-catalog-migration-strategy-2026-11-06.md)
requires corrected source mappings, energy/serving semantics, explicit missingness and
provenance before activation. Export/import planning preserves read-only Azure access,
excludes customer/health records, keeps credentials private and requires target capacity
and access checks. These catalog findings do not establish a new nutrition provider,
cloud deployment or clinical claim.

## 1. Core safety boundary

GlycoLens is a research prototype.

It will not:
- calculate a real-user insulin dose
- modify physician settings
- send commands to an insulin pump
- classify a meal as medically safe/unsafe
- diagnose T1D
- claim clinical-grade accuracy
- replace a clinician or regulated diabetes-management system

## 2. Model risk

### Risk
A pretrained general time-series model may not transfer well to T1D postprandial dynamics.

### Mitigation
- persistence baseline
- compare multiple pretrained models
- use real held-out T1D data
- show uncertainty
- keep historical evidence visible
- small calibration fallback rather than large training

## 3. TimesFM-3 maturity risk

### Risk
TimesFM-3 is extremely new as of September 2026.

### Mitigation
- implement Chronos-2 first
- keep TimesFM-2.5 as stable fallback
- do not architect the system around one model

## 4. GlucoFM checkpoint risk

### Risk
GlucoFM is highly relevant, but official weights are not currently public.

### Mitigation
- literature/reference only
- revisit at Milestone 2
- do not use unofficial weights as the main result unless provenance is fully documented

## 5. Dataset size risk

### Risk
T1D-UOM has only 17 participants.

### Mitigation
- no large model training
- inference-first
- subject-aware analysis
- external validation with AZT1D/HUPA-UCM
- make claims about the evaluated dataset, not all people with T1D

## 6. Meal-label quality risk

### Risk
Free-living food logs can be incomplete or inaccurate.

### Mitigation
- data-quality filtering
- sensitivity analysis
- describe source limitations
- do not treat self-reported nutrition as laboratory truth

## 7. Data leakage

### Risk
Future CGM or later events accidentally enter context.

### Mitigation
- strict timestamp boundary at meal time
- event-window tests
- chronological/subject-aware split
- retrieval only from data available prior to the tested event

Implemented Milestone 1 controls:

- CGM history timestamps must be at or before the meal
- target timestamps must be strictly after the meal
- insulin context excludes post-meal events
- another meal inside the two-hour target rejects the window
- deterministic synthetic tests cover each boundary
- model adapters accept `ForecastRequest`, which has no held-out target or participant-ID field
- future truth is stored separately in `ForecastTarget` and paired only for evaluation
- past covariates extending beyond context end fail validation
- non-finite values, irregular grids, and crossing output quantiles fail closed
- Chronos-2 receives only the CGM-only `ForecastRequest`; held-out target data and participant IDs
  are structurally unavailable to the adapter
- Chronos-2 requests containing covariates fail explicitly in Phase 3 instead of silently dropping
  insulin or nutrition
- the package and checkpoint revision are pinned, and downloaded weights/aggregate measurements
  remain in ignored artifact directories
- real-checkpoint execution requires explicit download opt-in; ordinary tests remain offline
- the public Phase 4 demo response is deterministic synthetic data and is labeled
  `synthetic_demo`; it contains relative minutes rather than absolute timestamps and contains no
  participant or user identifiers
- FastAPI CORS is an explicit local-origin allowlist and rejects wildcard configuration
- transport and browser validators reject malformed shapes, non-finite values, unordered time
  grids, and crossing quantiles
- the UI presents uncertainty as a q10-q90 interval and repeats that forecasts are uncertain, are
  not clinical guidance, and must not be used for insulin dosing or treatment decisions
- real-data forecast figures are confined to ignored `artifacts/forecasts/`; held-out future truth
  is excluded by default and requires an explicit local-only flag
- the Phase 5 application schema is reproducible from migrations and stores no research dataset;
  its committed seed is explicitly synthetic and contains no account or health record
- every exposed application table has RLS enabled; anonymous table access is revoked and
  authenticated owner isolation is tested against two synthetic users
- invalid glucose values and crossing forecast quantiles fail database constraints
- generated local Supabase configuration, endpoints, project references, connection strings, and
  credentials remain ignored; Phase 5 does not create or modify a hosted project
- py-mgipsim source and its 68-package environment are isolated under ignored `.cache/` paths and
  verified against exact commit `b985f8c2ea385d1b2b8480957b730866e07772f1`
- the Phase 6 protocol is fixed, synthetic, explicitly opt-in, and reproduced across two runs
- simulator exports use relative minutes and omit real identifiers, absolute timestamps,
  individual insulin values, and dose fields
- simulated glucose is labeled feasibility/demo evidence and is not used as clinical truth or a
  substitute for held-out T1D-UOM evaluation

The implemented persistence q10/q50/q90 trajectories are equal because the baseline is
deterministic. They are not presented as uncertainty estimates or clinical confidence.

## 7A. Dataset timestamp and duplicate risk

### M2 implementation safeguards and observed limitations

The actual app uses verified session identity and owner-token RLS; no client-supplied
owner is trusted. Provider keys and privileged catalog writes stay server-side.
Recipe-model requests contain recipe text only, not CGM/insulin/participant context,
and provider retention is disabled in the prepared Responses request. Structured
extraction requires confirmation and deterministic food-fact calculations.

The public M1 simulator export remains dose-free. M2 adds a separate ignored,
server-internal synthetic context export and privately owned application insulin
history for inference; it is never a dose recommendation. Only pre-origin simulated
CGM is imported. SQL retrieval excludes outcomes unavailable at the query origin.
Future-event leakage, invalid grids, owner isolation, retry behavior and atomicity
have scoped tests. No real-user data, hosted deployment or clinical claims were added.

The observed pretrained errors do not beat persistence, and nominal q10-q90 intervals
are under-covered. These are explicit research limitations, not reasons to change
the frozen test selection or silently clip/repair outputs. Live nutrition credentials,
provider validation and physical camera capture remain unresolved closure evidence.

### Risk
T1D-UOM V1.0.4 uses day-first timestamps despite month-first wording in its README, provides no timezone offsets, and contains repeated timestamps including conflicting CGM values.

### October 16 refinement safeguards

Small Ridge/LightGBM heads may improve average validation errors while still failing
often at +/-10 or producing large errors. The tolerance is aspirational. Original
test results are preserved but reused only diagnostically. Separate calibration
does not ensure conditional/clinical coverage, especially under AZT1D source shift.
Validation selection is optimistic; report independent results before app promotion.
The application model remains unchanged in this research cycle.

AZT1D downloads and row-level forecasts/model states stay ignored. Only canonical
CGM files are ingested; serial-number Visual Statistics exports are excluded. Missing
nutrients are not observed zero predictors. Conflicting CGM timestamps and duplicate
rows have tested rules; ambiguous basal units are not converted. Exact trajectory
checks cannot establish cross-source subject identity. External selection is frozen
before prediction, and the resulting test cannot support subsequent untouched-test
claims. Joblib state is trusted-local only. No patient uploads, paid calls, dosing
or pump control. See ADR 0010 and the refinement report for measured limitations.

### MetaboNet intake safeguards - October 16

The aggregate intake reads test metadata only; no test glucose/insulin/carbohydrate
values, clinical outcomes or forecasts. Raw IDs are reused across sources: namespace
IDs before joins/splitting and check cross-source aliases rather than assuming unique
people. Supplied train/test has 169 overlapping source-qualified IDs, mostly without
a horizon buffer. Freeze a new protocol and purge target boundaries before training.
AZT1D/UOM copies must not return as new development or independent-test evidence.
Preserve event missingness and interval-time semantics; source-local offsets are not
automatically bad cadence. OhioT1DM use rights require current release confirmation;
quarantine that source from training while preparing other documented cohorts.
Parquet/scratch/aggregate JSON remain ignored; only sanitized report aggregates enter
Git. No paid compute, model training, app promotion, patient upload or medical advice.

Saved-dictionary definitions resolve insulin as prior-five-minute IU amounts; avoid
hourly-rate conversion and counting total insulin again with its components. IOBP2
encodes all delivery as bolus, so it cannot silently become a conventional meal-bolus
input. Some timezone/zero-null semantics remain ambiguous. The dictionary is not a
licence grant or proof of unique global IDs. Saved HTML/resources stay under ignored
raw data and are parsed as inert text, never executed, uploaded or included in Graphify.

Phase 2 preparation now enforces metadata-only test reservation, source-qualified
whole-subject roles, capped deterministic candidates, immutable request/target separation
and corruption/replay checks. All subject manifests, projections, windows and source
snapshots stay ignored. The selected pilot uses only Loop/ReplaceBG; 104 unseen test
identities and 65 PEDAP identities are reserved. PEDAP is a separate pediatric shift,
not interchangeable with adult development. There were no partial exact fingerprint
matches among selected development IDs; aliases are still possible. Five-minute
meal availability is an assumption. Missing masks cannot establish complete logging
or undo upstream processing, and retrospective future-meal exclusion narrows the
evaluated population. Retain these limitations with future scores. No accuracy or
clinical guarantee follows from the successful build. See
[the frozen protocol](GlycoLens_12_MetaboNet_Experiment.md).

Phase 3 uses cached weights offline and only validation examples. It preserves every
attempt, including invalid native model outputs, and permits only failure-free options
in full-cohort selection. Resume requires unchanged input/configuration/source hashes
and checksummed records; completed output cannot be replayed. Do not turn a native
quantile-contract failure into an apparently successful median by silently repairing
bands or dropping cases. Raw coverage is not interval calibration, and validation
ranking is not external confirmation. C1/C2 comparisons are predictive, not causal
nutrient/insulin effects. No application promotion or clinical guarantee follows.
See [protocol 13](GlycoLens_13_MetaboNet_Frozen_Inference.md).

Executed evidence reinforces the boundary: persistence beat eligible frozen Chronos
options; Chronos native 80% bands covered only 49.42-64.08%, negative median predictions
occurred, and longer histories had contract failures. Failure-free means a software
contract passed, not physiological plausibility or clinical adequacy. Preserve these
negative outputs for unbiased research metrics; do not present them as acceptable
clinical forecasts. Accuracy remains far from the +/-10 aspiration. Research-only
results authorize neither treatment use nor automatic application promotion.

Phase 4 adds explicit training-only whole-subject CV, train-fold transformations,
participant-balanced weights and origin-only native-unit/mask features. Model bundles
remain ignored and are hash-checked before trusted local deserialization. A numeric
scoring interruption was repaired with a separate archived completion step: original
CV choices/model bytes were verified unchanged, and only the scalar-conversion line
could differ from the frozen runner. No hidden retraining or outcome-based retry.

LightGBM's validation MAE fell 16.03% to 31.17 mg/dL, but within +/-10 is just 26.84%,
whole-curve success 0.52% and maximum error 235.38 mg/dL. Ridge has better within-10;
both learned models have lower whole-curve success than persistence. A passed MAE
gate is not uniform improvement or clinical adequacy. Direct equal quantiles are
deterministic placeholders, not calibrated uncertainty; never report their coverage
as confidence. At Phase 4 completion calibration/reserved tests were untouched; Phase 6 below now records their use. Phase 6 independent evaluation is still required. See
[protocol 14](GlycoLens_14_MetaboNet_Direct_Models.md) and
[results](../reports/metabonet-phase4-training-2026-10-16.md).

### T1D-UOM timestamp mitigation

- pin the exact V1.0.4 DOI and release commit
- parse the observed day-first format before fallback formats
- keep timestamps timezone-naive until a documented DST/cross-source policy exists
- collapse only exact repeated CGM values
- exclude conflicting same-timestamp CGM values rather than silently selecting or averaging them
- report missing and repeated records in aggregate
- keep raw and derived row-level data outside Git

## 8. Counterfactual risk

### Risk
"What-if 50% portion" can sound causal.

### Mitigation
Use wording:
- "model-based scenario"
- "predicted trajectory under changed meal features"

Do not use:
- "this is what would definitely happen"
- "this is safe"
- "you should eat this"

## 9. GraphRAG scope risk

### Risk
GraphRAG consumes time without improving the core goal.

### Decision
Not in MVP.

Use:
- PostgreSQL
- pgvector
- SQL/numeric similarity

Only add graph technology if:
1. all M2 core features work
2. a concrete retrieval question cannot be handled cleanly in Postgres
3. advisor agrees it adds capstone value

Developer note: a local Graphify repository knowledge graph may be used for code and documentation navigation. It is tooling only and must not be presented as the product's GraphRAG architecture or ingest secrets, health datasets, private CGM exports, model weights, or generated artifacts.

## 10. Mobile scope risk

### Risk
Native iOS + Android doubles delivery complexity.

### Decision
Mobile-first PWA.

Native React Native/Expo only if advisor explicitly requests native.

## 11. External API risk

### USDA
API key and rate/access dependence.

Mitigation:
- backend caching
- save resolved foods locally

### Open Food Facts
Community data can be incomplete/inaccurate.

Mitigation:
- display source
- prefer USDA where appropriate
- ask user to verify nutrition label
- do not silently merge conflicting values

### Dexcom
Developer access/sandbox behavior can change.

Mitigation:
- device-agnostic `CGMProvider`
- demo works with historical/simulated providers

## 12. Cloud/inference cost risk

### Accepted initial host and remaining operational risks

The November 7 user decision selects Hostinger KVM 2 with managed Supabase,
initially Free subject to measured capacity. [ADR 0016](../decisions/0016-initial-hostinger-kvm2-managed-supabase.md)
records the prepaid commitment, renewal, separate API/database costs and pending
hosted verification. Resource specifications do not establish smooth concurrent
operation: sustained CPU use can exhaust Hostinger credits, model workers duplicate
memory, and current model/simulator locks return busy responses on overlap.

Keep one backend worker initially, bound simulator work, configure CPU threads,
warm/persist the model and measure the complete deployment. The VPS is self-managed;
patching, HTTPS, firewall, monitoring and recovery need explicit ownership. Supabase
quotas/inactivity and its backup/restore plan remain separate from VPS disk/backups.
Keep research datasets private/off the app host and preserve user-token RLS.
Linux simulator paths and reproducible containers remain deployment prerequisites.
Provider selection does not authorize real-user data or establish clinical readiness.

### Mitigation
- models selected partly for practical inference
- verified local inference/demo fallback for defense
- cache model in process
- do not depend on expensive managed GPU service
- retain the working local app workflow and package a reproducible Docker/Compose fallback

## 13. Privacy risk

For MVP:
- use public de-identified research data
- simulated users
- sandbox data

If real users are ever added:
- advisor/IRB/privacy requirements must be checked
- OAuth tokens and health data require stronger security
- HIPAA/compliance should not be assumed from ordinary cloud configuration

## 14. Schedule risk

### Scope-cut priority

Cut first:
1. image-based meal estimation
2. GraphRAG
3. clinician portal/report
4. native mobile
5. real-user integration
6. CGMformer downstream training
7. learned personalization

Protect:
1. research pipeline
2. pretrained model comparison
3. core context experiment
4. working meal/nutrition flow
5. forecast UI
6. Meal Passport
7. final results

## 15. Go/no-go checkpoints

### By Milestone 1
At least one pretrained model must run on real CGM data.

If not:
- use TimesFM-2.5 / simpler Chronos variant
- keep LightGBM as emergency forecast baseline

### By Milestone 2
End-to-end:
`meal -> context -> forecast -> UI`

If not:
- stop adding integrations
- focus only on core app

### By Milestone 3
No new major features.
Only:
- test
- analyze
- fix
- document
- improve presentation


## MetaboNet Phase 5 completion

The first PowerShell launcher stopped on a retained numerical warning, before
validation or completed CV candidates. Resume preserved the frozen model design;
interruption evidence is retained. Late-loaded numerical libraries were not fully
limited by the requested two-thread context, so runtime claims carry that caveat.

**Phase 5 was complete before the Phase 6 evaluation recorded below.** Frozen C2
generated 6,756 training forecasts; 6,756 usable meals / 196 identities supported six CV
configurations / 18 fold fits and four final refits, with exactly matched direct
controls. Neither correction passed the predeclared incremental gate; retain Phase 4
LightGBM. Lowest-MAE eligible option: `ridge_residual_1000`; advancement candidate:
`lightgbm_direct` (macro MAE 31.17 mg/dL, within +/-10 26.84%). These are
reused-validation findings, not independent confirmation. At Phase 5 completion, calibration/reserved outcomes were untouched.
Phase 6 below supersedes that access status; app inference remains unchanged.
See [protocol 15](GlycoLens_15_MetaboNet_Chronos_Correction.md) and [results](../reports/metabonet-phase5-correction-2026-10-16.md).

Saved heads contain no live foundation model; verify trusted local bytes before deserialization. Frozen baseline outputs are predictions, not future observations. Retain failed attempts and denominator integrity. No calibrated uncertainty or clinical/maximum-error claim; corrections still require backbone computation.

## MetaboNet Phase 6 completion - current status

**The broader-data model-refinement sequence, Phases 1-6, is complete.** Separate calibration used 48 participant representatives from 1,488 eligible meals. Frozen LightGBM scored 29.91 mg/dL macro trajectory MAE / 28.20% within +/-10 on 3,533 primary-test meals (102 IDs), and 40.92 / 19.57% on 2,177 PEDAP meals (64 IDs). Both predeclared point-improvement gates passed, with zero failed forecasts; tight precision remains poor. Nominal 80% marginal coverage was 79.05% primary and 63.94% PEDAP. Both test cohorts are now consumed; no test-based reselection, point refit, app promotion or full-M2 closure.

The +/-10 aspiration is unmet: complete-curve within-10 is 0.94% primary / 0.18% PEDAP, and maximum primary error is 264.87 mg/dL. PEDAP within-10 is essentially unchanged versus persistence (19.57%/19.56%). Primary marginal bands average 96.73 mg/dL wide and under-cover some early horizons; pediatric undercoverage blocks broad reliability claims. No dosing/clinical assurance or automatic app switch.

See [protocol 16](GlycoLens_16_MetaboNet_Independent_Evaluation.md), [independent results](../reports/metabonet-phase6-independent-2026-10-16.md) and [verification handoff](../tooling/metabonet-phase6-handoff-2026-10-16.md).
