# GlycoLens Capstone Planning Pack

## December 6: meal-log tab label fix

Meal-log Daily, Weekly and Monthly tabs now retain single-line labels without shrinking. The date controls can wrap below on narrow screens. This is a CSS-only layout correction; selection and date behavior are unchanged.


## December 6: dynamic Profile macro references

Profile now includes dynamic adult macro reference values and editable custom grams. Missing personal gram goals follow the applicable calorie target; saved custom goals keep priority. [ADR 0037](../decisions/0037-adult-macro-reference-overlay.md) and [actual implementation](../reports/profile-macro-targets-2026-12-06.md).


## December 6: Profile calorie targets

Profile now offers an explicit 2,000 kcal reference preset and user-chosen daily calorie targets using existing effective-dated goals. No automatic goal is assigned. [Implementation and validation](../reports/profile-calorie-targets-2026-12-06.md).


## December 6: meal log Edit and Delete from log

Personal and simulation meal logs now expose per-entry Edit and Delete from log, using saved revisions and existing cancellation. Source facts and forecast history remain immutable. [Implementation and validation](../reports/meal-log-edit-delete-2026-12-06.md).

## December 6: meal forecast time consistency correction

Simulation meal detail now enters one shared forecast review when available. Planned uses meal time; Eaten uses consumed time. Unsafe direct fallback is blocked, and saved results retain their original inputs. [Actual correction and validation](../reports/meal-forecast-time-consistency-2026-12-06.md).

## December 6: unified Forecasts and simulation redesign implemented

[Plan 27](GlycoLens_27_Unified_Forecast_Workspace_Implementation.md) is approved and implemented: shared frame, Forecasts source/task/meal entry, immutable recipe/model/source history, progress and scoped navigation/recovery. [ADR 0036](../decisions/0036-unified-forecast-workspace.md), [execution evidence](../reports/unified-forecast-workspace-implementation-2026-12-06.md) and the [72-case ledger](../testing/unified-forecast-workspace-results.json) record actual checks and qualifications. No schema, model/source admission, execution controls or earlier acceptance results changed.

## December 4: Dexcom source readiness implemented

The approved Dexcom observation/timing adapter and owner-scoped read-only readiness API/UI are implemented. Connections and meal review explain C1–C3 history, insulin and source-nutrition blockers in account time. Every context remains non-executable; existing C0, independent scientific gates and the scoped pilot are unchanged. [Implementation, validation and remaining gates](../reports/dexcom-context-readiness-2026-12-04.md).


## December 4: provider audit and recovery preparation

Read-only provider audit and whole-project recovery preparation are complete. Provider /data available space is measured (1,452,068,864 bytes), WAL agrees across SQL/metrics, and the stricter app additional budget is 9,749,248 bytes at capture. An eleven-component manifest/runbook identifies remaining access, capture, off-device, target and deletion-reconciliation dependencies. No export/restore/provider change; Chrome is deferred by the user. [Evidence and next prerequisites](../reports/provider-recovery-readiness-2026-12-04.md).

## December 4: local engineering hardening delivered

The user-approved work independent of new data is delivered: acceptance observations reconciled, two offline resource runs (114 authored predictions), externally anchored backup verification and fresh-container restore/application-reader checks, and a strict assessment-only source-context contract. Installed Chrome still fails before app launch with OS EACCES. No runtime/pilot/model admission changes. Core 61 PASS / 15 PARTIAL / 6 BLOCKED and visual 20 PASS remain; human checks stay closed. [Evidence and remaining work](../reports/context-local-hardening-2026-12-04.md).

## December 4: quarantined context-profile packages verified

Quarantine packaging engineering is complete for twelve UOM C0-C3 fold models: strict native manifests, feature/unit/missing-value contracts, retained calibration, 24 cold loads and exact parity across 7,456 requests / 536,832 endpoint values. All source weights remain unchanged and all twelve legacy app loads are rejected. A separate dataset-free recheck verifies completed packages. This does not admit application serving profiles; original core 61 PASS / 15 PARTIAL / 6 BLOCKED and visual 20 PASS remain unchanged. [Packaging evidence and remaining gates](../reports/context-profile-packaging-2026-12-04.md).

## December 4: expanded missing-input study delivered

The approved missing-input continuation is complete: eight frozen availability regimes, both models and C0-C3, 14,912 scored rows / 233 meals / 15 reused participants, zero failures. Recorded-context medians replay exactly and all 12 LightGBM weight hashes are unchanged. Every retained interval is independently recomputed. The read-only viewer is `/demo/research-results/retrospective/missing-inputs`. This extends retrospective P6 evidence without independent confirmation or model admission; original 61 PASS / 15 PARTIAL / 6 BLOCKED and visual 20 PASS stay unchanged. [Methods/results](../reports/uom-missing-input-study-2026-12-04.md).

## December 4: retrospective Manchester study completed

The user-approved retrospective Manchester increment is completed: 2,097 forecasts / 233 sampled meals / 15 previously used participants, frozen Chronos C0-C3 and four separately fitted LightGBM profiles plus persistence. All forecasts succeed. LightGBM C0 has the lowest descriptive MAE; additional context does not consistently help and native Chronos intervals substantially undercover. The read-only research viewer is at `/demo/research-results/retrospective`. This is a separate reused-data protocol; core acceptance remains 61 PASS / 15 PARTIAL / 6 BLOCKED and visualization 20 PASS. Independent confirmation, serving-profile admission and conditional Dexcom remain gated. [Retrospective methods/results](../reports/uom-retrospective-context-study-2026-12-04.md).

## December 3: candidate access history and local documents qualified

The ordered qualification investigation is complete: retained October source-wide numeric profiles include all 649 later-unselected MetaboNet candidates, so none meets the current literal unopened-data gate. This is aggregate access, not proof that every candidate trained our models. The user-specified Manchester archive confirms CC BY 4.0 and full-nutrition documentation but matches the already-consumed UOM V1.0.4 release. The authorized Downloads document/metadata search found no relevant permission, identity mapping or access log. A pinned metadata-only audit and 41 focused tests pass; fresh evaluation/new profiles/Dexcom expansion remain gated. Counts stay **61 PASS / 15 PARTIAL / 6 BLOCKED**, visualization **20 PASS**. [Qualification decision and exact next requirements](../reports/context-data-qualification-2026-12-03.md).

## December 3: exploratory withholding and browser readiness follow-up

The authorized bounded development study completed **324 predictions / 36 meals / 18 previously used subjects**, with descriptive errors and interval coverage reported separately from independent confirmation. No added-input benefit was established. Metadata audit leaves 649 candidate IDs unqualified; Dexcom C1–C3 remains blocked on verified source context. A reproduced WebKit sign-in readiness defect is fixed locally; 248 frontend tests and 27 additional Edge/Firefox/mobile-WebKit journeys pass. Installed Chrome launch and physical-mobile evidence remain incomplete. Formal totals are **61 PASS / 15 PARTIAL / 6 BLOCKED**, visualization **20 PASS**; the bounded P6 study is now partial. [Research findings](../reports/context-withholding-exploratory-2026-12-03.md), [device evidence](../reports/context-device-readiness-2026-12-03.md), [remaining work](GlycoLens_26_Context_Ablation_Comparison_Implementation.md#13-remaining-work-after-engineering-closure).

## December 3: comparison preferences and chart-scale clarity

Preparing a new 48-hour virtual source now preserves chosen comparison models/input levels while clearing the old source review and acknowledgement. Saved charts explain automatic axis fitting and offer **Keep glucose scale fixed**; manual glucose limits survive Overview/Forecast switches. The latest approved test comparison's C0–C2 LightGBM variants were verified by read-only aggregate checks. This confirms saved execution structure, not accuracy. [Follow-up evidence](../reports/context-comparison-selection-scale-followup-2026-12-03.md).

## December 3: engineering acceptance closure

Plan 26 now records **61 PASS / 14 PARTIAL / 7 BLOCKED**, with all **20 visualization cases PASS**. P1–P5 engineering, real timeout/restart recovery, reader-compatible rollback, local new-schema restore and the historical study viewer are completed. The user has no additional dataset; new trained profiles/independent accuracy and external operational prerequisites remain open. [Completion evidence](../reports/context-comparison-completion-2026-12-03.md). This latest checkpoint supersedes earlier dated open engineering lists below.

## December 3: four human checks confirmed complete

The user confirmed that keyboard navigation, 200% browser zoom, screen-reader use and color differentiation all passed. These four items are recorded as user-verified and removed from the remaining-work list. Current comparison acceptance is 29 PASS / 46 PARTIAL / 7 BLOCKED / 0 NOT_RUN; the visual supplement is 19 PASS / 1 PARTIAL (the separate logout/Back matrix remains open). Broader device/journey coverage, scientific evaluation and operational recovery remain separate. [User-reported acceptance evidence](../reports/context-comparison-human-acceptance-2026-12-03.md). Earlier checkpoints below retain their historical status.

## December 3: saved comparison visualizations installed

December 3 delivery review: the user accepted the revised band presentation and requested GitHub publication. VIS-ZOOM, VIS-COMPARE and VIS-BANDS engineering is complete. This is ordinary visual approval, not a keyboard, 200%-zoom, screen-reader or color-perception acceptance result. Final commit review passed 240 frontend tests and 75 focused offline backend/research tests. Formal counts remain 28 PASS / 46 PARTIAL / 7 BLOCKED / 1 NOT_RUN for the core plan and 15 PASS / 5 PARTIAL for visualization. [Remaining work register](GlycoLens_26_Context_Ablation_Comparison_Implementation.md#13-remaining-work-after-engineering-closure).

Band-recognition follow-up: C0/Teal, C1/Orange, C2/Blue and C3/Purple now have an explicit Band color key with matching texture swatches, colored isolation cards and stronger interval outlines. Context hues stay pinned across model/order/visibility changes. Overlaps still blend; Isolate shows one original interval clearly.

VIS-ZOOM, VIS-COMPARE and VIS-BANDS are implemented in the local web app on port 3001. Saved comparison pages offer bounded axis controls, Curves/Differences/Matrix/Values, a shared point inspector and matching translucent bands with isolation. The 20-case visual supplement records 15 PASS / 5 PARTIAL; human accessibility/color-perception and additional logout/Back variants remain pending. Original core acceptance and scientific/data gates are unchanged. [Delivery evidence](../reports/context-comparison-visualizations-2026-12-03.md).

## December 3: forecast task and result navigation clarity

The virtual review now has an explicit **Single forecast / Compare C0–C3 inputs** task choice; only the chosen workflow's controls are shown. **Save and open comparison** closes the modal and opens the validated saved comparison page, where **Run or resume comparison** generates the curves and announces saved-result progress. Saving/reading never starts inference. A completed single forecast opens its result, while multiple/unfinished groups open their saved request status; closing or changing scope prevents late redirects. The local web update passed 225 frontend tests and 16 authored desktop/mobile browser checks. API/model contracts, scoped admission, account-local time, scientific acceptance and pending human/recovery checks are preserved. [Observed UI checks](../reports/context-comparison-implementation-2026-12-03.md#december-3-ui-follow-up-separated-tasks-and-saved-page-navigation).

## December 3: research comparison implementation

[Plan 26](GlycoLens_26_Context_Ablation_Comparison_Implementation.md) core engineering is implemented: owned saved C0–C3 virtual research comparisons, frozen LightGBM C0–C2 diagnostics, sequential recovery and persistent result views. [Actual evidence](../reports/context-comparison-implementation-2026-12-03.md) and the [82-case ledger](../testing/context-comparison-results.json) separate complete/partial/blocked/unrun variants. The separately approved local comparison pilot is enabled for the existing single disposable account; the shipped template stays default-off. Chronos C0–C3 and frozen LightGBM C0–C2 are offered only for virtual research. Human accessibility and off-device recovery remain pending under the explicit exception; newly trained profiles stay unavailable. Qualified new-profile data, independent calibration/accuracy, human accessibility and off-device recovery remain pending.

## December 3: account-local forecast times and truthful readiness

December 3 history-button follow-up: the Connections page presents **Saved sandbox trends** as a filled teal button. Each entry in the saved history now has its own **View result** button beside the account-local date and status; unfinished/failed entries offer **View status**. The responsive rows preserve the existing owned detail route and load saved data without rerunning inference. This is a visual discoverability change; saved results and model behavior are unchanged.

December 3 sync follow-up: all current saved accounts now use `America/New_York` after the user-authorized update of the sole UTC disposable test preference. Stored meal/glucose instants are preserved. A repeat-sync bug omitted the UTC suffix on `lastSyncTime`; this is repaired and installed locally with backend/UI regressions passing. During diagnosis, changes exceeding the 48-hour window required same-sandbox-user consent/reconnect and a fresh bounded import. The user subsequently completed that flow; a read-only aggregate check confirmed one succeeded request and one stored prediction. The source-age rule, model capability, pilot scope and formal gates are unchanged. See [sync repair and recovery evidence](../reports/dexcom-meal-forecast-implementation-2026-12-01.md#december-3-repeat-sync-repair-and-test-account-timezone-update).

The user chose the saved account timezone for forecast UI, matching meal-day grouping across devices. Review, source choices, simulation starts, Dexcom charts/tables and saved trend/request history now use that timezone consistently. Virtual starts are prefilled from the source and edited as local date/time; conversion to UTC rejects missing/repeated clock-change times instead of guessing. Stored/API timestamps, original meals and glucose, source-time policy and server history/five-minute checks are unchanged.

Complete-but-stale Dexcom history is distinguished from missing/invalid samples, with a link to manual sync and an explanation that availability refresh does not import readings. The existing one-account Chronos pilot remains enabled under the December 1 exception. Selected food does not influence its CGM-only curve: 24 five-minute future points cover two hours after the latest eligible source reading. The 48-hour age rule, conditional LightGBM/meal-response work and partial formal/human/recovery gates remain unchanged. See [UI validation evidence](../reports/dexcom-meal-forecast-implementation-2026-12-01.md#december-3-account-time-and-readiness-clarity).

## December 1: scoped local Dexcom CGM-only pilot enabled

[Plan 25](GlycoLens_25_Dexcom_Meal_Forecasting_Implementation.md) core engineering now includes versioned alignment, separate source-aware requests/results, meal review, explicit model blockers and owned history. The managed-dev additive schema/forward fix is installed; the shipped template remains default-off, with the approved one-account local exception below. [Actual implementation evidence](../reports/dexcom-meal-forecast-implementation-2026-12-01.md) and the [72-case ledger](../testing/dexcom-meal-forecast-results.json) separate automated checks from partial/unrun acceptance. This is a CGM-only trend with meals as associated context; LightGBM C1 and meaningful meal effects remain conditional. Prior dated checkpoints below retain their original meaning.

December 1 approved local activation: the user explicitly approved enabling Chronos CGM-only trends for the existing single disposable account while human accessibility and off-device/full recovery remain pending. At 16:58 UTC, only the API worker was recreated; both execution controls are enabled and the allowlist remains exactly one account. Deployed checks report Chronos available with 24/24 aligned samples; a separate transient tagged Auth owner outside the allowlist receives 403 for capabilities and execution, then is deleted. LightGBM stays blocked. Meals are associated context and do not change the curve. The ledger is **57 PASS / 3 PARTIAL / 12 NOT_RUN**: normal runtime readiness is OBS, and the formal authored rollout case is partial. This local exception does not waive formal acceptance or authorize public/personal-CGM release. See [activation evidence](../reports/dexcom-meal-forecast-implementation-2026-12-01.md#approved-single-account-local-pilot).

## November 30: proposed Dexcom meal-to-forecast follow-up

New [Plan 25](GlycoLens_25_Dexcom_Meal_Forecasting_Implementation.md) proposes source-aware forecasting after meal logging: Chronos CGM-only trends first, conditional CGM-only LightGBM and separate meal-response research. Its 72 new tests are NOT_RUN; no new execution is enabled.

## November 30: Dexcom sandbox connector implemented; acceptance partial

The Dexcom sandbox connector is implemented for tagged development test accounts:
owner/session-bound OAuth, private encrypted tokens, bounded atomic sync, labelled
charts and authoritative saved-meal research reviews. New-source forecasting stays
unavailable; personal glucose is not supplied by the sandbox. The cloud migration
is applied. After explicit user approval, the private local pilot is enabled for
one prepared disposable account; the shipped template stays off. Local key backup
and restore pass. Authored fixture validation covers selected variants; full
acceptance, off-device recovery and human review remain open. The user completed
Dexcom consent; the first 24h sync imported 264 glucose readings and two events.
This provider observation does not pass formal fixture cases or enable a model.
See [implementation evidence](../reports/dexcom-sandbox-implementation-2026-11-30.md)
and the [actual ledger](../testing/dexcom-sandbox-results.json).

## November 30: saved meal forecasting implemented in development

Saved meal forecasting is implemented in controlled development through [Plan 23](GlycoLens_23_Meal_Log_Forecast_Integration.md): row/detail shortcuts, complete day/slot selection, dynamic shared review, durable combined/independent virtual research results and retries. [Actual results](../reports/meal-log-forecast-implementation-2026-11-30.md) and the [100-case ledger](../testing/meal-log-forecast-results.json) distinguish automated evidence from partial/manual gates. Personal glucose connectors and continuous meal schedules remain gated. ADR 0029 is accepted for this bounded implementation.

## November 30: Figma UI refresh implemented in development

Delivered follow-up: [Plan 22 section 11](GlycoLens_22_Figma_UI_Refresh_Implementation.md#11-november-30-follow-up-meal-logging-and-calories-per-serving)
adds compact Home/Search logging, a single-row picker, automatic authoritative
nutrition preview and qualified source calories per serving. [Follow-up evidence](../reports/figma-ui-followup-2026-11-30.md)
records validation separately from the original partial acceptance.

[Plan 22](GlycoLens_22_Figma_UI_Refresh_Implementation.md) now has implemented Home, three-kind Search, dedicated source details, calendar/quick add, optional targets and nutrition charts. The teal/plain-CSS shell, authoritative meal review, immutable source guard and personal/simulation boundaries remain.
[Execution report](../reports/figma-ui-refresh-2026-11-30.md) and [78-case ledger](../testing/figma-ui-refresh-results.json) distinguish executed checks from partial/manual variants. Controlled development migration and local rollout are included; public release, clinical validation, paid calls and model changes are not. Earlier dated checkpoints below remain historical.

## November 27: product quality guard active

All 50,020 entities remain browsable. A serving-label conflict guard reduces
effective product logging from 3,782 to **3,738**; recipe and ingredient counts
remain 16,376 and 2,098. Source data, sealed releases and saved meal facts are
preserved. See [ADR 0027](../decisions/0027-product-serving-quality-guard.md) and
[actual checks](../reports/catalog-serving-quality-2026-11-27.md). Earlier counts
below are historical checkpoints.

## November 27: local password recovery enabled

The local reset request flow at port 3001 is enabled independently of signup
email verification. [Implementation and checks](../reports/password-recovery-enablement-2026-11-27.md)
cover the separate build flag, recovery-session guard and accepted cloud callback.
Follow-up: the user confirmed inbox delivery and a dashboard link targeting the
wrong port. Dashboard fragment recovery is now supported and real synthetic
browser checks pass on port 3001; hosted default Site URL correction remains
manual. Public-release Auth acceptance and the user's password change remain open.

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

## November 23 completion: serving catalog active

The user confirmed that the current database is latest with no corrections pending.
[Plan 20](GlycoLens_20_Azure_Catalog_Migration.md) is implemented through controlled
development cutover: 78 recipes, 2,098 ingredients and 3,370 products admitted by
source-owner authority plus strict exclusions. Raw candidates stay private.
[Completion evidence](../reports/catalog-migration-completion-2026-11-23.md) and
[current ledger](../testing/catalog-migration-completion-results.json) record 138
Python, 45 Vitest, 12 headless browser and 30 real Auth/API checks. Typed saving,
search/details/barcode/favorites/customization and Chronos transport pass; original
account/meal/forecast counts are preserved. Local app is healthy on port 3000.
Human Chrome/public deployment, off-device restore and independent nutrition/
clinical certification remain separate. Foundation-only status below is historical.

## November 23: approved catalog migration foundation

[Plan 20](GlycoLens_20_Azure_Catalog_Migration.md) tracks authorized execution through
explicit phase exits. Private export/integrity/raw-restore work is complete; the
empty cloud foundation and authenticated preview APIs are implemented.
[Actual results](../reports/catalog-migration-validation-2026-11-23.md): 774,899 rows,
75 Python tests, 24 database checks and 12 native TypeScript checks. Zero source
entries are admitted/active. Source/rights review, exact canonical capacity, typed
meal saving and UI/forecast acceptance remain gates. The measured raw archive
exceeds the operating budget and stays private. Earlier CSV estimates and
no-export/no-schema statements below describe historical checkpoints.

## November 16: Milestone 3 presentation package prepared

The [November 17 presentation](../presentations/GlycoLens_Milestone_3_Presentation_2026-11-17.pptx), [timed speaker notes](../reports/GlycoLens_Milestone_3_Presentation_Notes.md) and [advisor report](../reports/GlycoLens_Milestone_3_Advisor_Report_2026-11-16.md) consolidate the core implementation and analysis since the November 3 deck. The script targets 7:30 across ten main slides, with four hidden backups. Kaggle recipe ingestion is ongoing author-reported work. Document preparation changes no model default, research result or acceptance status; rehearsal and remaining core checks stay open.

## November 14: Azure gold catalog reassessed

The external production source remains separate from GlycoLens. A read-only
[assessment](../reports/azure-nutrition-catalog-assessment-2026-11-06.md) verified
`display_status = 'user_ready'`: 33,194 recipes, 5,429 ingredients and 11,397 active
products. The recipe/product closure needs 3,374 ingredients; all ready ingredients
can additionally support search. Readiness tags do not establish nutrition approval:
mixed recipe bases, incomplete/estimated nutrients, yield conflicts and invalid
GTINs remain. The [updated strategy](../reports/azure-to-supabase-catalog-migration-strategy-2026-11-06.md)
estimates 151.90 MiB CSV / 50.61 MiB gzip including core fact evidence, lineage and
lookups. Cloud baseline is measured; restored indexed size and publication approval
remain gates. No full export, cloud data/schema import or app activation occurred.

## November 14: GitHub checkpoint authorization

The user authorized committing and pushing the current implementation checkpoint on `main`, superseding the local-review hold for these changes. [Delivery scope and checks](../reports/github-checkpoint-delivery-2026-11-14.md) cover Plans 18 and 19. Publishing source does not close partial acceptance gates or deploy a hosted application. Earlier local-only notes below describe their dated checkpoints.

## November 14: personal and simulation workspaces implemented

[Plan 19](GlycoLens_19_Personal_and_Simulation_Workspaces.md) engineering is implemented: ordinary app dates/meals are personal and current; `/demo` retains isolated virtual clocks and discoverable history. The guarded cloud migration is applied; local Compose is updated. [Actual validation](../reports/workspace-separation-validation-2026-11-14.md) and [44-case ledger](../testing/workspace-separation-results.json): **28 PASS, 16 PARTIAL**. Changes remain local; human Chrome and other qualified gates are not claimed complete.

## November 14: local LightGBM selection enabled for user review

At the user's request, the existing local development runtime now exposes **LightGBM · research option** alongside default Chronos. The ignored local enablement flag is true; the running API's native bundle/digest/read-only mount were verified and real synthetic inference returned 24 ordered points. The shipped environment template remains disabled by default. This is a user-authorized local research exposure for manual testing, not completed L0–L4 acceptance, production enablement or a model default change. All existing history/artifact/owner checks remain enforced.

An existing meal attached to the short one-day source remains ineligible for native inference. Explicitly prepare the 48-hour research source and save a new reviewed meal at that source's clock; existing meal/source snapshots are unchanged. Current carbohydrates are the native meal predictor; matching-outcome accuracy and transferred interval coverage remain unvalidated. [Enablement and verification](../reports/local-lightgbm-enablement-2026-11-14.md). November 12 off-state descriptions below are historical checkpoints; their outstanding acceptance results remain valid.

## November 12 implementation outcome — current status

The approved [Plan 18](GlycoLens_18_M2_Closure_and_LightGBM_Integration.md) is now implemented through real provider/API/cloud and CPU Compose paths. Chronos remains default; frozen native LightGBM, a separate 48h scenario, model-specific history/features, v2 calibrated bands and research UI are implemented. Ordinary native enablement stays off; the isolated review stack enables it. [Actual evidence](../reports/m2-closure-validation-2026-11-12.md) and the [58-case ledger](../testing/m2-closure-lightgbm-results.json) supersede the planning-only status below. **Chronos failed the synthetic meal-response capability gate**; matching-outcome accuracy remains untested. Chrome/manual review, presenter rehearsal/sign-off and normal enablement remain open. Current changes stay local; no push or hosted release.

The dated planning/checkpoint entries below remain historical where they describe unexecuted work.

## November 12: M2 closure and optional model integration plan

[Plan 18](GlycoLens_18_M2_Closure_and_LightGBM_Integration.md) separates original M2 provider/Chrome/presentation closure
from additional opt-in LightGBM integration. The user confirmed **Chronos default,
LightGBM opt-in, a separate longer synthetic scenario and Chrome acceptance**;
physical-camera testing is deferred to future scope. The approved OFF application
contact is now configured privately; no new provider key is needed. The plan has
[58 designed tests](../testing/m2-closure-lightgbm-test-cases.md), initially NOT_RUN at planning time in a
separate ledger. No model switch, training, migration or new live acceptance is
claimed; planned changes remain local for review. Historical dated status below
does not override these newer scope/configuration decisions.

## November 12 development update

Demo actions are now **Run new simulation** / **Replay saved simulation**. Existing
Supabase logout is exposed in the app header and demo, with anonymous confirmation
and identity-bound draft cleanup. Root Compose provides a local web/API runtime
with CPU forecasting, isolated simulator and external managed cloud Supabase;
see [ADR 0021](../decisions/0021-local-compose-runtime.md). The explicit
[meal-response protocol](../testing/meal-response-validation-protocol.md) adds
GL-P09-011/012 to the current 146-case plan. Sensitivity and observed accuracy
remain unexecuted; no clinical claim or model/research-test change follows.
See the [review and actual validation](../reports/demo-logout-compose-review-2026-11-12.md).
[GitHub delivery authorization](../reports/github-checkpoint-delivery-2026-11-12.md) supersedes the earlier local-review hold for this checkpoint. No hosted deployment or phase acceptance is implied.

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

November 11 environment preparation: cloud MCP access and private environment
configuration are verified. The backend now supports modern secret-key headers
with a legacy fallback; eight focused offline nutrition/key tests passed. The user
selected `gpt-6-luna` for recipe extraction, replacing the earlier `gpt-5-mini`
selection. The user approved USD 5 total live testing; a bounded 16-call comparison
verified inference access and passed eight synthetic recipes per model after a
documented offline scoring correction. See [recipe validation](../reports/recipe-model-validation-2026-11-11.md).
Representative accuracy, SMTP provider/domain setup, hosted schema
and live application acceptance remain pending. See the
[setup evidence](../reports/cloud-env-and-email-setup-2026-11-11.md). This does not
close P00/P01 or any full-feature acceptance gate.

Current delivery plan: the user confirmed **one repo, dedicated cloud Supabase
development, email/password with verification/reset, and full features in stages**.
[Plan 17](GlycoLens_17_Webapp_Implementation_Plan.md) contains prerequisites,
11 implementation phases, test/evidence gates and the linked 146-case catalog.
[ADR 0018](../decisions/0018-cloud-supabase-and-staged-webapp-delivery.md) supersedes
local Supabase as the target for new app/integration work; historical results remain
intact. AGENTS.md records this preference for future sessions. No cloud setup,
schema application, live tests or milestone closure is claimed by this plan.

November 10 UI planning: authenticated Figma MCP inspection covered 45 references
(44 unique nodes). The [reference audit](../reports/figma-reference-review-2026-11-10.md)
and [ADR 0017](../decisions/0017-responsive-webapp-and-figma-reference-boundary.md)
support an incremental responsive shell. [Product UX](GlycoLens_03_App_Product_Spec_and_UX.md)
and the [detailed UI architecture](../architecture/responsive-webapp-ui.md) define
minimal onboarding, consistent routes/components, consumed-meal totals and
mobile/tablet/desktop rules. New screens/schema/APIs are planned; existing code,
model choice, corrected-catalog gates and course deadlines are unchanged.

The [repository/readiness assessment](../reports/repository-strategy-and-development-readiness-2026-11-10.md)
reaffirms the existing monorepo and modular-monolith boundaries. It distinguishes
Git layout from runtime/deployment isolation and orders baseline/CI, contract,
Auth/onboarding, workflow and hosted-readiness work. This is supporting analysis,
not a new repository split, feature commitment or deployment decision.

November 7 deployment decision: the user selected **Hostinger KVM 2 with managed
Supabase** as the initial target. [ADR 0016](../decisions/0016-initial-hostinger-kvm2-managed-supabase.md)
and [architecture section 13](GlycoLens_04_Tech_Stack_and_System_Architecture.md#13-deployment)
define the topology; the [M3 deployment checklist](GlycoLens_06_Milestones_and_Schedule.md#initial-hostinger-kvm-2-deployment)
tracks implementation and hosted acceptance. Provider selection is complete;
provisioning and deployment are pending. Model selection, catalog correction gates
and course deadlines are unchanged.

November 6 catalog update: the user confirmed that Azure recipe corrections are ongoing
and the data will be used after correction. The [migration strategy](../reports/azure-to-supabase-catalog-migration-strategy-2026-11-06.md)
measures a proposed compact Supabase copy; [ADR 0015](../decisions/0015-corrected-nutrition-catalog-migration.md)
records the design. No current recipe activation, full export, cloud import or M2 closure is claimed.
The [milestone schedule](GlycoLens_06_Milestones_and_Schedule.md#corrected-nutrition-catalog-migration-from-milestone-2)
tracks execution under M3, with the completed audit/strategy retained as M2 evidence.


## Current model-refinement status - Phase 6 complete

**The broader-data model-refinement sequence, Phases 1-6, is complete.** Separate calibration used 48 participant representatives from 1,488 eligible meals. Frozen LightGBM scored 29.91 mg/dL macro trajectory MAE / 28.20% within +/-10 on 3,533 primary-test meals (102 IDs), and 40.92 / 19.57% on 2,177 PEDAP meals (64 IDs). Both predeclared point-improvement gates passed, with zero failed forecasts; tight precision remains poor. Nominal 80% marginal coverage was 79.05% primary and 63.94% PEDAP. Both test cohorts are now consumed; no test-based reselection, point refit, app promotion or full-M2 closure.

Current research evidence and the remaining M2 live-nutrition/presentation work must be tracked separately.

The [Milestone 2 PowerPoint draft](../presentations/GlycoLens_Milestone_2_Presentation_2026-11-03_v4.pptx)
and [timed speaking notes](../reports/GlycoLens_Milestone_2_Presentation_Notes.md) were
prepared November 2 and revised November 3. At the user’s request, the current
plain-language speech targets 7:30 within 7–8 minutes, replacing the earlier shorter
script. Ten main slides and four hidden backup slides remain. Remaining live checks and final
acceptance still prevent full milestone closure.

The October 26 [advisor report in Markdown](../reports/GlycoLens_Milestone_2_Advisor_Report_2026-10-26.md)
and [Word](../reports/GlycoLens_Milestone_2_Advisor_Report_2026-10-26.docx) consolidate this
evidence with proposed next steps and advisor questions. The accompanying
[email draft](../reports/GlycoLens_Milestone_2_Advisor_Email_Draft_2026-10-26.md) is prepared for review.

See [protocol 16](GlycoLens_16_MetaboNet_Independent_Evaluation.md), [independent results](../reports/metabonet-phase6-independent-2026-10-16.md) and [verification handoff](../tooling/metabonet-phase6-handoff-2026-10-16.md).

**Project:** GlycoLens: AI-Assisted Meal Understanding and Personalized Glucose Response Prediction for Type 1 Diabetes  
**Prepared:** September 7, 2026  
**Status:** Revised after advisor feedback

## What changed after the advisor meeting

The project is now **inference-first and application-first**.

The previous direction emphasized training LightGBM/LSTM models on the available T1D datasets. The revised direction treats large custom model training as unnecessary and potentially risky because the richest multimodal dataset (T1D-UOM) contains dense records but only 17 participants.

The revised plan is:

1. Reuse **pretrained time-series / CGM models**.
2. Benchmark which model best fits meal-centered T1D forecasting.
3. Focus experimentation on **inference context**:
   - CGM only
   - CGM + insulin
   - CGM + meal/carbohydrates
   - CGM + full meal nutrition
   - optional activity/context
4. Fine-tune only if zero-shot/frozen inference is insufficient; prefer a **small adapter, LoRA, linear head, or residual calibration model** over full-model training.
5. Make the main capstone deliverable a **mobile-first PWA** with concrete user outputs:
   - meal understanding
   - verified nutrition
   - personal historical meal evidence
   - 2-hour glucose forecast with uncertainty
   - portion/scenario comparison
6. Keep insulin dosing and pump control out of scope.

## Recommended implementation decisions

| Decision | Recommendation |
|---|---|
| App form factor | **Mobile-first Progressive Web App (PWA)** |
| Frontend | Next.js + TypeScript |
| Backend | FastAPI + Python |
| App database | Supabase PostgreSQL |
| Initial deployment | **Hostinger KVM 2** for PWA/API/CPU inference/simulator; **managed Supabase**, initially Free subject to measured capacity |
| Similar-meal personalization | SQL + pgvector; **not GraphRAG for MVP** |
| Primary model candidates | Chronos-2 and TimesFM-3 |
| Domain-specific exploratory model | CGMformer |
| Literature/reference model | GlucoFM |
| Small learned baseline | Persistence + optional LightGBM |
| Main rich dataset | T1D-UOM V1.0.4, pinned to Zenodo DOI `10.5281/zenodo.17361905` |
| External validation | AZT1D, HUPA-UCM |
| Simulation | py-mgipsim |
| CGM integration | Dexcom Developer Sandbox |
| Nutrition | USDA FoodData Central + Open Food Facts |

## Files in this pack

The user approved full Milestone 2 implementation on October 14, 2026, with
py-mgipsim first, Dexcom deferred, and API-backed recipe extraction followed by
ingredient editing/confirmation. The phase gates and live evidence ledger are in
[Milestone 2 Implementation](GlycoLens_10_Milestone_2_Implementation.md).

1. `GlycoLens_01_Updated_Project_Summary.md` - revised project specification.
2. `GlycoLens_02_Model_Inference_and_Dataset_Strategy.md` - model shortlist, dataset fit, experiment plan.
3. `GlycoLens_03_App_Product_Spec_and_UX.md` - features and end-to-end user experience.
4. `GlycoLens_04_Tech_Stack_and_System_Architecture.md` - final recommended stack, schema, services, architecture.
5. `GlycoLens_05_Scientific_Method_and_Evaluation.md` - scientific framing, hypotheses, experiments and metrics.
6. `GlycoLens_06_Milestones_and_Schedule.md` - course-aligned work plan through the December defense.
7. `GlycoLens_07_Literature_and_Market_Survey.md` - categorized literature and competing-app review.
8. `GlycoLens_08_Risks_Safety_and_Scope.md` - risks, safety boundaries, fallback plan and scope controls.
9. `GlycoLens_09_Project_Specification_Draft.md` - concise project-spec draft matching the course guidance.
10. `GlycoLens_10_Milestone_2_Implementation.md` - approved implementation and closure evidence.
11. `GlycoLens_11_Model_Refinement.md` - approved October 16 refinement protocol, phases and results.
12. `GlycoLens_12_MetaboNet_Experiment.md` - frozen broader-data preparation and reserved-test protocol.
13. `GlycoLens_13_MetaboNet_Frozen_Inference.md` - validation-only frozen history/context comparison.
14. `GlycoLens_14_MetaboNet_Direct_Models.md` - train-only small-model CV, paired validation and completion evidence.
15. `GlycoLens_15_MetaboNet_Chronos_Correction.md` - frozen C2 correction, matched direct controls and incremental gate.

The user approved local model refinement after the original pretrained comparison failed
to beat persistence. This includes small trained direct/residual models, separate calibration,
and an independent common-feature AZT1D test; foundation weights remain frozen. +/-10 mg/dL
is an aspirational tolerance. Original M2 results remain intact; no research winner is
automatically promoted into the app. See the [refinement report](../reports/model-refinement-results-2026-10-16.md).

Subsequent October 16 intake: the user supplied MetaboNet train/test Parquet files
and v1.2 release-note evidence. A metadata/training-quality audit is complete;
No fitting or test-outcome reading occurred during that intake audit. See
[the intake audit and next steps](../reports/metabonet-intake-audit-2026-10-16.md).

Phase 2 preparation is now executed and verified: the Loop/ReplaceBG pilot has
8,973 training, 2,000 validation and 1,948 calibration six-hour windows. Source-qualified
subjects are split before target inspection. Primary test (104 identities) and PEDAP
source test (65 identities) remain metadata-only reservations. See the
[preparation report](../reports/metabonet-phase2-preparation-2026-10-16.md) and document 12.

**Phase 3 is complete.** Seven frozen comparisons
on 1,509 matched validation events found no eligible Chronos winner over persistence
(macro MAE 37.12 mg/dL versus 37.61 for six-hour C2). The improvement gate failed.
The two-hour C0 history is the only failure-free C0, not the point-accuracy optimum;
longer histories have lower conditional errors but native-output failures. No weights
were fitted in Phase 3 and its reserved tests were untouched then. Phase 6 below
now records independent testing. See
[the results](../reports/metabonet-phase3-inference-2026-10-16.md) and document 13.

**Phase 4 is complete.** Thirty-two training-only
CV candidates selected 24-hour event features for both small models. LightGBM reached
31.17 mg/dL macro MAE versus persistence 37.12 on the same 1,509 validation meals:
16.03% lower, passing the research gate. Tight-tolerance accuracy is still poor:
within +/-10 is 26.84% (Ridge 28.85%), not an 80% result or maximum-error guarantee.
No calibration/reserved-test outcomes or app model switch. See
[Phase 4 results](../reports/metabonet-phase4-training-2026-10-16.md) and document 14.



**Phase 5 was complete before the Phase 6 evaluation recorded below.** Frozen C2
generated 6,756 training forecasts; 6,756 usable meals / 196 identities supported six CV
configurations / 18 fold fits and four final refits, with exactly matched direct
controls. Neither correction passed the predeclared incremental gate; retain Phase 4
LightGBM. Lowest-MAE eligible option: `ridge_residual_1000`; advancement candidate:
`lightgbm_direct` (macro MAE 31.17 mg/dL, within +/-10 26.84%). These are
reused-validation findings, not independent confirmation. At Phase 5 completion, calibration/reserved outcomes were untouched.
Phase 6 below supersedes that access status; app inference remains unchanged.
See [protocol 15](GlycoLens_15_MetaboNet_Chronos_Correction.md) and [results](../reports/metabonet-phase5-correction-2026-10-16.md).

## Three decisions to confirm with the advisor/user

1. **PWA vs native mobile:** this pack recommends PWA because it maximizes delivery speed and still supports a mobile-first experience and barcode scanning. If app-store delivery is a requirement, switch the frontend to React Native/Expo.
2. **Model count:** recommend two required candidates (Chronos-2 + TimesFM-3) and one exploratory candidate (CGMformer). Do not benchmark many models at the expense of the app.
3. **Real-user data:** recommend public/de-identified datasets + Dexcom Sandbox + virtual patients only for the capstone unless the advisor explicitly wants a real-user study and the required approvals are available.
