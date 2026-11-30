# Plan 22 UI refresh test catalog

Date: November 30, 2026 (America/New_York).
Status: **78 original cases with actual results in the ledger; 12 follow-up cases with recorded results**.

[Implementation plan](../planning/GlycoLens_22_Figma_UI_Refresh_Implementation.md)
defines U0-U9 contracts and phase gates. The [result ledger](figma-ui-refresh-results.json)
is the sole source of actual UI22 execution status. Prior catalog/workspace suites
remain regression evidence; observations from the preceding read-only investigation
are not executions of these cases. Every listed scenario variant must be observed.

## 1. Requirements and priorities

| Requirement | Meaning |
|---|---|
| R1 | Reference-informed responsive layout retaining GlycoLens tokens and meaningful interactions |
| R2 | Full-catalog search, supported facets/counts/sorts, stable URL and pagination |
| R3 | Truthful source nutrition/basis/images/details and independent logging/customization capabilities |
| R4 | Home daily summary, scanner/Forecast entry, and up to 50 matching recipes |
| R5 | Authoritative reviewed quick add, valid portions, revisions, idempotency and recoverable copies |
| R6 | Complete local-day/week/month Meal Log and consistent consumption across pages |
| R7 | Optional owner-bound targets with valid units, effective dates, retries and concurrency |
| R8 | Correct daily/weekly nutrition, estimated macro shares, missingness and accessible charts |
| R9 | Authentication, ownership, private RPCs, draft/source partitioning and immutable historical facts |
| R10 | Accessibility, degradation, bounded performance/capacity and recoverable rollout |

P0 blocks data integrity, privacy or safe rollout. P1 blocks full requested feature
acceptance. Both priorities are required; neither permits silent waiver. Manual,
fixture, local SQL and real managed-cloud variants are tracked separately.

## 2. Deterministic fixtures and procedures

Use synthetic owners A/B, source sessions S1/S2 and identifier-free food records.
Never use personal meals, real glucose, passwords, recovery tokens, or private
provider records as convenient fixtures. Fixed clock: 2026-11-30T17:00:00Z with
America/New_York; also test UTC and Asia/Kolkata. Seed fixtures with stable UUIDs,
including equal names/times so pagination tie-breakers are exercised.

| Fixture | Contents and independent oracle |
|---|---|
| F-CATALOG | >75 recipes across all six meal types, easy/medium/hard, two+ cuisines; products/categories and ingredients/common names; browse-only/eligible records; equal names and times; records beyond the first 50 satisfying a facet |
| F-BASIS | Whole recipe: 800 kcal, C120/P40/F20/fiber8 g, yield 4; 1.5 servings =>300 kcal/C45/P15/F7.5/fiber3. Per-serving recipe: 200 kcal, same per-serving facts as whole/4. Product: 200 kcal per 40 g; 30 g =>150 kcal. No recipe gram mass |
| F-BOUNDARY | Eligible per-serving P=24.999/25/25.001 g; C=29.999/30/30.001; kcal=399.999/400/400.001; F=14.999/15/15.001; fiber=7.999/8/8.001; time=14/15/16/29/30/31 min. Missing values remain separate |
| F-QUALITY | Source summary zero with missing supporting fiber; explicit serving-label/mass conflict; null nutrient; known zero; generated/review-needed flags; conflicting yield; malformed/stale IDs; old saved canonical snapshot |
| F-IMAGES | Valid reviewed HTTPS image, absent URL, 404, page/MIME mismatch, disallowed host, embedded credentials, long URL; >25 ingredient lines; long instruction text containing literal HTML/script-like strings |
| F-MEALS | >100 personal meals in a <=42-day range; logged/planned/cancelled; all four slots plus null; recorded_at differs from consumed_at; known/missing/zero nutrients; A/B ownership; S1/S2 simulation meals; original meal revisions and forecasts |
| F-DATES | NY 2026-03-08 (23h), 2026-11-01 (25h), adjacent local midnights, month/year/leap-day changes, profile timezone change, selected history date, future planned copy |
| F-GOALS | No goals; partial goal set; exact/over-target intake; two effective dates per nutrient; future target; five-value batch; stale expected values and concurrent sessions; zero/negative/nonfinite/wrong-unit/>10000 inputs |
| F-MACRO | P10/C20/F10 g =>40/80/90 kcal, sum210; shares19.047619/38.095238/42.857143%. All-zero and missing-macro variants. Seven days: six complete 200-kcal days plus one incomplete day =>known subtotal1200, complete-day mean200, one incomplete day; no all-days complete mean |
| F-FAILURE | Delayed/out-of-order responses, 401/403/409/422/429/503, one failed second Home page, failed image, lost save response followed by retry, partial copied-draft save, expired Auth, feature gate off |

Run actions in the order listed in each row and assert expected values against
fixture declarations, not the production helper. For API/SQL variants, inspect
persisted rows and denied operations as well as HTTP output. For browser variants,
record URL, visible values, focus and request count. For live variants, start with
target/bundle guards, inventory every created identity/row, then prove scoped cleanup
and unchanged original digests. Full-size catalog is used only for bounded read
performance/coverage checks, not copied into public fixture files.

## 3. Case matrix

Implementation locations marked proposed are deliverables; their presence here
does not imply executable tests already exist. Paths are relative to repo root.

| ID | Requirement | Priority | Layer | Fixture and reproducible actions | Expected observations | Implementation location |
|---|---|---|---|---|---|---|
| U0-01 | R9 | P0 | Read-only/cloud guard | Read approved target, active bundle/index/serving/snapshot/policy; repeat with wrong target | Exact identities/counts reconciled; wrong target stops before dispatch; sanitized manifest | scripts/catalog/ or scripts/dev/ guarded baseline runner (proposed) |
| U0-02 | R1 | P1 | Figma/read/manual | Fetch ten Plan 22 nodes through MCP; map screenshot-only sections and excluded content | Each requested node has context/render; changed/missing references recorded; no writes | docs/reports/ UI22 reference evidence (proposed) |
| U0-03 | R3/R5/R8 | P0 | Fixture/unit | Independently calculate F-BASIS/F-BOUNDARY/F-MACRO expected values | Oracle values fixed before implementation tests; unknown not coerced to zero | backend/tests/ and frontend/src/lib/ fixture tests (proposed) |
| U0-04 | R2/R6/R7 | P1 | Contract | Freeze v2 summary/cursor, range/day, target and route schemas; exercise malformed examples | Bounds, inclusive/exclusive semantics and conflict errors documented with valid/invalid examples | backend/tests/ API contract tests (proposed) |
| U0-05 | R10 | P0 | Runner/setup | Verify working Python/uv/Node/package runners; inspect occupied ports; configure isolated fixture port and real live base URL; disable cloud opt-in | Real toolchain/dependencies usable; tests cannot hit unrelated port3000 or contend with user app; live mutation job refuses missing guard | frontend/playwright.config.ts; playwright.live.config.ts; scripts/dev/ |
| U0-06 | R9/R10 | P0 | Read-only/invariants | Capture logical size, archive/pointers and original record digests without public row dumps | Capacity baseline and private preservation manifest exist; existing partial gates retained | scripts/catalog/ guarded manifest (proposed) |
| U1-01 | R2/R3 | P1 | SQL/API | F-CATALOG: request v2 summaries and detail; compare legacy responses | <=25 compact rows; typed display fields/basis/capabilities; no per-card full detail; old contract still works | backend/tests/test_catalog_ui_reads.py; tests/sql/ (proposed) |
| U1-02 | R2 | P1 | SQL/API | Query names/brands/common names, each metadata facet, multiple selections, combined facets; match beyond first50 | OR within facet/AND across facets; predicates before LIMIT; correct full filtered count | backend/tests/test_catalog_ui_reads.py; tests/sql/ (proposed) |
| U1-03 | R2/R3 | P0 | Unit/SQL | F-BASIS/F-BOUNDARY: run all five nutrient predicates on whole/per-serving and review-only records | Per-serving normalization once; exact thresholds; missing/browse-only evidence excluded only when nutrient filter requires it | tests/quality/test_catalog_contracts.py; tests/sql/ |
| U1-04 | R2 | P0 | API/SQL | Equal names/times; paginate each sort; tamper cursor/change kind/query/facet/sort/bundle | No skips/duplicates; full tuple binding; invalid422/stale409; never mix bundles | backend/tests/test_catalog_ui_reads.py (proposed) |
| U1-05 | R2/R9 | P0 | API | Empty/1char/2char/100char/101char query; oversized/enumeration errors, SQL-like and wildcard strings | Empty browsing allowed; current 1char bound respected; invalid input422; no SQL interpolation or broad RPC dispatch | backend/tests/test_catalog_ui_reads.py (proposed) |
| U1-06 | R3/R9 | P0 | API/component | F-IMAGES: sanitize URLs, inspect detail response and literal malicious instructions | Only reviewed HTTPS URLs; no credentials/internal fields; text stays inert; invalid images omitted | backend/tests/test_catalog_ui_reads.py; frontend detail tests (proposed) |
| U1-07 | R3/R9 | P0 | API/SQL | F-QUALITY: try guarded product portion/add and stale canonical references through v2/legacy paths | Shared can_log/guard enforced server-side; source UUID/bundle cannot masquerade as canonical release | backend/tests/test_catalog_meals.py; tests/sql/ |
| U1-08 | R9 | P0 | Cloud HTTP/RLS | Anonymous, expired user, A/B and direct browser table/RPC attempts | Auth required; private source/index/admin RPCs denied; no frontend service credential or owner forgery | guarded scripts/dev/ UI22 cloud checks (proposed) |
| U2-01 | R1 | P1 | Component/browser | Render cards, buttons, fields and text with existing theme at representative widths | Teal tokens/type/spacing consistent; no Tailwind/library migration; compact and long titles readable | frontend/src/components/ UI22 tests (proposed) |
| U2-02 | R1/R10 | P1 | Component/browser | Open filter/quick-add dialogs via keyboard; Tab/ShiftTab, Escape, close and reopen | Accessible title; contained focus; trigger focus restored; no background interaction or nested-dialog trap | frontend/src/components/ui/AdaptiveDialog tests; frontend/e2e/ |
| U2-03 | R1/R10 | P1 | Component | Navigate all three tabs with arrows/Home/End and activation | Correct tablist/tab/panel associations and selected state; keyboard and pointer agree | frontend/src/components/ui/ tab tests (proposed) |
| U2-04 | R3/R10 | P1 | Component/browser | F-IMAGES absent/failed/disallowed/image variants in grid/detail/list | No broken image or empty hero slab; valid image aspect/layout bounded; lazy loading and alt behavior correct | frontend/src/features/catalog/ image tests (proposed) |
| U2-05 | R3/R8 | P0 | Unit/component | F-QUALITY/F-GOALS: render known0, missing, unconfirmed, no target and over-target values | Distinct states/units; no false percentage; drawing capped/text actual; no NaN/Infinity | frontend/src/lib/ nutrition display tests (proposed) |
| U2-06 | R10 | P1 | Component | Loading/error/empty/429/retry, reduced-motion and status announcements | States distinguish absence/failure; labeled retry; usable focus/live messages; no motion dependency | frontend/src/components/ui/ tests (proposed) |
| U3-01 | R2 | P1 | Browser | Search same term under Recipes/Products/Ingredients; clear and browse blank | All catalog kinds reachable; relevant layouts and available actions; no unsupported product controls | frontend/e2e/ui-refresh-search.spec.ts (proposed) |
| U3-02 | R2 | P1 | Browser/API | Apply cuisine/meal type/difficulty/time combinations, remove chip, reset drawer | Query and chips match server; page reset; reset removes every applied facet | frontend/e2e/ui-refresh-search.spec.ts (proposed) |
| U3-03 | R2/R3 | P0 | Browser/API | Apply nutrient and logging-availability filters using F-BOUNDARY | Correct per-serving results; browse-only visible by default; no dietary/medical/sugar/sodium controls | frontend/e2e/ui-refresh-search.spec.ts (proposed) |
| U3-04 | R2 | P1 | Browser | Change tab/query/filter/sort; reload; Back/Forward; open shared URL | State and results restored; unsupported cross-kind facets cleared; no stale cursor | frontend/e2e/ui-refresh-search.spec.ts (proposed) |
| U3-05 | R2 | P1 | Browser/API | Inspect exact match count then traverse all sorted pages including ties | Count is filtered total, not25/global; complete order; stable keys; no duplicates | frontend/e2e/ui-refresh-search.spec.ts (proposed) |
| U3-06 | R2/R10 | P1 | Component/browser | Delay termA, request termB then resolveA; no match/status failure/retry | LateA ignored; blank/empty/failure distinguishable; no misleading canonical flash | frontend/src/features/catalog/ search tests (proposed) |
| U3-07 | R2/R3 | P1 | Browser | Product categories, ingredient aliases, absent brand/serving and browse-only ingredient | Only supported fields/filters; Unknown basis explicit; category and aliases work | frontend/e2e/ui-refresh-search.spec.ts (proposed) |
| U3-08 | R2/R9 | P0 | Browser/API | Catalog changes between pages; current/stale links and simulation navigation | Restart/review prompt; no mixed source/version; workspace remains explicit | frontend/e2e/catalog-full.spec.ts; UI22 search spec |
| U4-01 | R1/R3 | P1 | Component/browser | Open eligible recipe with/without image and complete metadata | At-a-glance matches source; supported calories/serving only; no artificial hero | frontend/src/features/catalog/RecipeDetail.test.tsx (proposed) |
| U4-02 | R3 | P0 | Unit/component | F-BASIS: whole800/yield4 and per-serving200 detail; invalid/mismatched yield | Both valid displays200/serving without double scaling; conflict shown with actual source basis | RecipeDetail tests; frontend/src/lib/ basis tests (proposed) |
| U4-03 | R3/R5 | P0 | Component | Browse-only missing nutrient/known0/estimated source; click disabled Add; inspect backend | Unknown/unconfirmed distinct; no verified/medical-safe claim; no save bypass | RecipeDetail/ProductDetail tests; backend/tests/test_catalog_meals.py |
| U4-04 | R1/R3 | P1 | Browser/API | Open >25 recipe ingredient lines, load remaining pages, check/uncheck/select-all/reset | All ordered quantities/notes accessible; checklist does not edit facts or auto-save | frontend/e2e/ui-refresh-details.spec.ts (proposed) |
| U4-05 | R1/R3 | P1 | Component/browser | Open long text preparation steps containing HTML-like strings | Ordered readable text; no script execution, invented duration or automatic timer | frontend/src/features/catalog/RecipeDetail.test.tsx (proposed) |
| U4-06 | R1/R3 | P1 | Component/browser | Open product; switch Nutrition/Ingredients; missing serving/package variants | Five supported nutrients/basis; ordered source ingredients; unavailable fields omitted; no DV/review/allergen sections | frontend/src/features/catalog/ProductDetail.test.tsx (proposed) |
| U4-07 | R3/R5 | P0 | API/browser | F-QUALITY serving conflict and unsupported-fiber0 product; try all Add paths | Both gram values/reason visible; logging remains blocked; old snapshot unchanged | DiscoveryCatalogBrowser.test.tsx; UI22 details spec; SQL guard checks |
| U4-08 | R2/R3/R9 | P0 | Browser/API | Open recipe/product/ingredient discovery URLs, legacy canonical URL, absent/malformed/stale refs | Correct detail target; legacy compatible; useful restart/not-found; no guessed release or wrong workspace | frontend/e2e/ui-refresh-details.spec.ts (proposed) |
| U4-09 | R3/R5/R9 | P0 | Browser/API | Favorite eligible/browse-only item; Add eligible detail to personal/simulation draft; revoke eligibility | Favorites do not log; correct draft scope; current availability checked; review required | frontend/e2e/catalog-full.spec.ts; UI22 details spec |
| U5-01 | R4/R2 | P1 | API/browser | F-CATALOG >=75; load Home and inspect requests/cards | Exactly50 distinct recipes via <=2 browse calls; no50 detail requests; Browse all reaches remainder | frontend/e2e/ui-refresh-home.spec.ts (proposed) |
| U5-02 | R4/R2 | P1 | Browser/API | Filter matching records beyond initial50; repeat with fewer than50/no matches | Full-catalog filtering; up to50 actual matches; honest count/no-match state | frontend/e2e/ui-refresh-home.spec.ts (proposed) |
| U5-03 | R4/R10 | P1 | Component/browser | Fail first page, then only second page; retry twice; change filter midflight | First failure recoverable; first25 retained after page2 failure; no duplicate append/stale content | frontend/src/features/home/HomeDashboard.test.tsx (proposed) |
| U5-04 | R4/R6 | P0 | Integration/browser | F-MEALS known/unknown/logged/planned/cancelled; compare Home selected day to API | Consumed-only matching totals/completeness; timezone correct; stale catalog-awaiting-validation copy removed | HomeDashboard tests; frontend/e2e/meal-pages.spec.ts |
| U5-05 | R4/R9 | P0 | Browser | Click Scanner and Forecast with no personal connector; enter/exit simulation | Barcode/manual flow works; Forecast explains availability; no borrowed glucose or auto-inference | frontend/e2e/ui-refresh-home.spec.ts (proposed) |
| U5-06 | R1/R4/R5 | P1 | Browser | Text-first/image cards, favorite and Add, long recipe names at320/1440 | Complete readable grid; correct detail/ref/draft; Save favorite changes no consumption; unsupported Not-for-me omitted | frontend/e2e/ui-refresh-home.spec.ts (proposed) |
| U6-01 | R6 | P0 | API/SQL | F-MEALS range <=42days with >100 events; page visible rows and compare independent all-row aggregate | Calendar counts/totals complete despite event pagination; consumed/recorded date rules correct | backend/tests/test_meal_ranges.py; tests/sql/ (proposed) |
| U6-02 | R6/R9 | P0 | API | Range0/negative/>42days, mixed day/range, invalid date/year, wrong owner/workspace/source | Invalid422; no leak; personal cannot use virtual source; no full-history fallback | backend/tests/test_meal_ranges.py (proposed) |
| U6-03 | R1/R6 | P1 | Browser | Open Daily; change day; inspect four slots plus null slot and cancelled toggle | Selected day shared with totals; all applicable meals visible; cancelled excluded from totals | frontend/e2e/ui-refresh-meals.spec.ts (proposed) |
| U6-04 | R1/R6 | P1 | Unit/browser | F-DATES: Weekly/Monthly, prev/next, year/leap edges, adjacent-month grid dates | Monday week and actual labels; complete markers/day preview; URL view/date restored | frontend/src/lib/ calendar tests; UI22 meals spec (proposed) |
| U6-05 | R5/R6 | P0 | Browser | Open quick add from Breakfast on selected history date; search/favorites/recent; choose item | Date/slot carried into review; plus stages item only; dessert/beverage require supported slot selection | frontend/e2e/ui-refresh-meals.spec.ts (proposed) |
| U6-06 | R5 | P0 | Unit/API/browser | F-BASIS: recipe1/2/3/1.5 servings, product30g, ingredient grams; invalid unit/quantity | Exact oracle portions; no guessed recipe grams/cups; invalid values blocked; server preview authoritative | backend/tests/test_catalog_meals.py; MealComposer tests; UI22 meals spec |
| U6-07 | R5 | P0 | Component/API | Preview then change amount/yield/name/time/status; change draft during pending preview | Review/confirmation invalidated; late totals ignored; save disabled until fresh review | frontend/src/features/meal/ shared review tests (proposed) |
| U6-08 | R5/R9 | P0 | API/SQL | Lose successful save response, retry same key; reuse key changed body; concurrent stale edit | One meal/revision; changed key-body409; stale revision409; recoverable draft, no duplicate totals | backend/tests/test_meal_lifecycle.py; tests/sql/ |
| U6-09 | R5/R6 | P0 | Browser/API | Copy yesterday, tomorrow, custom date and selected<=50 day meals; paginate source selection | New planned drafts/keys; no consumed_at/forecast/outcome/confirmation inheritance; unsupported facts require replacement | frontend/e2e/ui-refresh-meals.spec.ts (proposed) |
| U6-10 | R5/R10 | P0 | API/browser | Save copied draftA successfully, failB then retryB; attempt51 selections and double click | Per-item outcome explicit; A preserved, B saved once; cap enforced visibly; no atomic-batch claim | frontend/src/features/meal/ copy tests; UI22 meals spec (proposed) |
| U6-11 | R5/R6/R9 | P0 | SQL/browser | Edit/eat/cancel existing meal; stale cancel revision; original forecast snapshot | Existing cancellation/revision semantics; all three pages refresh; stale conflict; forecast facts immutable | backend/tests/test_meal_lifecycle.py; UI22 meals spec; SQL checks |
| U6-12 | R6/R9 | P0 | Unit/integration/browser | F-DATES DST/UTC/Kolkata, midnight/focus/timezone change; explicit history date; simulation source switch | 23/25h local bounds; no lost/doubled meals; history retained; synthetic records never personal | test_nutrition_windows.py; test_workspace_separation.py; workspace browser spec |
| U7-01 | R7 | P1 | Component/browser | No targets; open editor and cancel; leave one field blank; save explicit values | Optional/useful totals-only state; no defaults; blank means unchanged; cancel makes no write | frontend/src/features/profile/NutritionTargets.test.tsx (proposed) |
| U7-02 | R7 | P0 | API/SQL | F-GOALS: correct values plus0/negative/NaN/Infinity/>10000/wrong-unit/duplicate nutrient/>5/date-past inputs | Valid paired kcal/g persisted; invalid request rejected atomically; no partial goal batch | backend/tests/test_nutrition_goals.py; tests/sql/ (proposed) |
| U7-03 | R7/R8 | P0 | Unit/API | Multiple per-nutrient effective dates including future; select each historical day | Newest applicable value per nutrient; future goals ignored before date; past values read-only; no retroactive totals change | backend/tests/test_nutrition_goals.py (proposed) |
| U7-04 | R7/R9 | P0 | Cloud API/RLS | A reads/writes B IDs/owner fields; anonymous/expired/direct browser mutation; correct A batch | Owner derived from verified session; own read only; write allowlist; every foreign/direct mutation denied | scoped cloud UI22 runner; tests/sql/ (proposed) |
| U7-05 | R7 | P0 | SQL concurrency/API | Same idempotency key/same body retry, changed-body reuse; two edits with same expected state | Convergent retry; changed-body409; serialized compare/update permits one edit and rejects stale one | tests/sql/ goal concurrency; backend goal API tests (proposed) |
| U7-06 | R7/R10 | P0 | API/browser | Goal save503/lost response; retry; rollback UI gate off after successful save | No false success; inputs retained; retry receipt stable; persisted goal remains own-readable under compatible old UI | frontend target tests; UI22 acceptance spec (proposed) |
| U8-01 | R6/R8 | P0 | Integration | F-MEALS: compare day calories/macros/fiber/count/missingness across all three pages after edit/cancel | Same authoritative aggregate and selected local day; no summing visible page as source of truth | frontend/e2e/ui-refresh-nutrition.spec.ts (proposed) |
| U8-02 | R7/R8 | P0 | Unit/component | No/partial targets; known0, incomplete totals, exact/over target; absent/invalid denominator | No fabricated target/percentage; actual over100 text; bounded drawing; no NaN/Infinity | frontend/src/lib/nutrition-display.test.ts (proposed) |
| U8-03 | R8 | P0 | Unit | F-MACRO normal values; compare independent4/4/9 oracle and rounded legend | Energy shares19.047619/38.095238/42.857143%; fiber excluded as slice; approximation label | frontend/src/lib/nutrition-display.test.ts (proposed) |
| U8-04 | R3/R8 | P0 | Component | One missing macro, allzero, source kcal differs from macro estimate | Pie suppressed for missing/zero denominator; source calories retained; no forced equality | frontend/src/features/nutrition/ chart tests (proposed) |
| U8-05 | R8 | P0 | Unit/component | F-MACRO week with incomplete day, complete no-meal0 day, then all7 complete | Known subtotal/completeness labeled; complete-day mean denominator explicit; unknown not zero | frontend/src/lib/nutrition-display.test.ts (proposed) |
| U8-06 | R6/R7/R8 | P0 | API/browser | Historical selected day with changed target and timezone; navigate back to today | Per-day goals correct; no today's-goal historical line; selected day/local labels retained | backend goal/summary tests; UI22 nutrition spec (proposed) |
| U8-07 | R1/R8/R10 | P1 | Browser/manual | Inspect chart focus/legend, keyboard, table alternative,320/1440 and screen reader | All values/units/date/missingness available without color/pointer; no cropped labels | frontend/e2e/ui-refresh-nutrition.spec.ts; manual protocol (proposed) |
| U8-08 | R3/R8 | P1 | Component/manual | Empty daily/weekly log; incomplete facts; inspect focus cards and period tabs | Factual completeness copy; no deficiency/allergy/hydration/medical score; only working Daily/7-day controls | NutritionDashboard tests; wording review (proposed) |
| U8-09 | R8/R9/R10 | P0 | Component/browser | Delayed old-day summary/goal response, new-day selection, API failure/retry and account switch | Late/private response ignored; retry retains chosen day; no old user goals/consumption flash | frontend/src/features/nutrition/NutritionDashboard.test.tsx (proposed) |
| U9-01 | R1/R10 | P1 | Manual/production browser | Compare every in-scope Figma/screenshot region at320/390/768/1024/1440, landscape/short height | Layout/action/value fidelity with explicit teal/omission adaptations; no overflow/hidden quantities | frontend/e2e/ui-refresh-acceptance.spec.ts; visual review report (proposed) |
| U9-02 | R10 | P1 | Manual/browser | Keyboard-only all new flows, screen reader,200% text/400% zoom, safe areas, virtual keyboard/reduced motion | Labels/order/focus/escape/return readable; no blocked primary action; manual observations recorded | UI22 acceptance spec; manual accessibility report (proposed) |
| U9-03 | R5/R9 | P0 | Real Auth/API/browser | Disposable A/B; catalog detail->review->personal eat->three-page totals; simulation regression; logout/expiry | Actual cloud identity/save/read; owner/workspace isolation; draft cleanup; no synthetic glucose fallback | opt-in scoped scripts/dev/ and frontend live specs (proposed) |
| U9-04 | R2/R4/R10 | P1 | Full-size performance | >=100 warm SQL/API probes with facets/counts/no-match and>=10% pages; record cold separately | SQLp95<=250ms/APIp95<=1.5s; Home50 data-readyp95<=3s; <=2 browse calls/no N+1; metrics/bytes/plans recorded | scripts/catalog/ UI22 performance runner (proposed) |
| U9-05 | R9/R10 | P0 | Rehearsal/cloud observation | Measure exact migration/index/receipt layout+retained rows; observe physical/WAL peak separately | Logical+100MB reserve<=400MB; no archive/history deletion; unmeasured physical headroom stays incomplete | guarded scripts/catalog/ rehearsal (proposed) |
| U9-06 | R9/R10 | P0 | SQL/browser recovery | Feature off/on, old client, interrupted deployment, failed check; persisted new goals/meals/favorites | Compatible old reads; disable UI safely; preserve all data/guards/pointers; forward repair documented | tests/sql/ compatibility; UI22 acceptance spec (proposed) |
| U9-07 | R3/R5/R9/R10 | P0 | Regression/build/privacy | Run affected Python/Vitest/Playwright and lint/type/build; inspect public artifacts and canonical legacy paths | Required suites pass; no secret/private rows, guard regression, forecast-contract change or new paid call | existing runners; scripts/quality/; sanitized UI22 report |
| U9-08 | R9/R10 | P0 | Evidence/governance | Reconcile78 IDs/variants/attempts, cleanup inventory/original digests, links and docs/handoff | Complete ledger or explicit incomplete status; no fixture/manual conflation; originals preserved; no unauthorized push/deploy | docs/testing/figma-ui-refresh-results.json; docs/reports/ execution report (proposed) |

## 4. Execution gates and evidence fields

- U0 establishes baseline/contracts; U1/U2 unblock Search/details; Home follows;
  common review/range contracts precede calendar/quick-add writes; targets precede
  target-dependent charts; U9 closes integration. See dependency table in Plan 22.
- Prefer unit tests for numerical boundaries, SQL for constraints/atomicity,
  API for transport/ownership, and browser tests for cross-surface interaction.
  Repeat an invariant only when a different boundary must be demonstrated.
- Every case starts NOT_RUN. Update actual values, variant status, attempt IDs,
  run time/revision/environment, evidence paths and defects after execution.
- A row containing fixture/API/manual/cloud variants requires all applicable
  observations. Record PARTIAL if some are missing; do not upgrade it from a
  previous project's checkpoint or a static screenshot comparison.
- Physical camera capture is deferred under existing scope. Manual barcode and
  simulated permission-denied recovery remain in regression; no physical pass is
  inferred from those. No paid provider/model execution is required by this plan.
- Required P0/P1 failures or unobserved variants keep their phase incomplete.
  A public release, source change, paid infrastructure change, or true CGM connector
  has separate authorization/acceptance beyond this local UI plan.

Artifact layout: ignored `.cache/ui-refresh/<run-id>/` for raw private evidence;
sanitized report under `docs/reports/` and summary in the ledger. Capture failure
and retest separately. The drafting validation report in the ledger validates the
documents only; it must never change an implementation case to PASS.

## November 30 follow-up regressions

These cases cover Plan 22 section 11 and are all **PASS** in the
[separate execution ledger](figma-ui-followup-results.json). They are additional
to the original 78 cases; the existing result ledger counts remain unchanged.
Read-only catalog observations are investigation evidence, not execution of these
future UI/save cases. Capture expected/observed results per applicable variant.

| ID | Phase / priority | Scenario and required expected result | Status |
|---|---|---|---|
| UI22F-01 | F1 / P1 | Meal Log Breakfast picker at 320/390/768/1440px, including 540px dialog on desktop: one recipe per row; long titles and actions readable; no horizontal overflow. Home/Search retain normal grids. | PASS |
| UI22F-02 | F1 / P1 | Search, three tabs, sort/filter controls and empty/error/loading picker states fit the modal; keyboard and touch can reach all controls and close without clipped content. | PASS |
| UI22F-03 | F2 / P1 | Home and filtered/paginated Search Add to log open selected-food modal without URL/navigation changes; selection stages once; close retains filters and scroll; repeated reopen has no duplicate item. | PASS |
| UI22F-04 | F2 / P1 | Meal Log Breakfast and another selected day/slot carry correct local date/timezone and slot; canonical recipe has one portion control and read-only yield; planned/eaten behavior remains explicit. | PASS |
| UI22F-05 | F2 / P1 | Keyboard focus enters modal, Escape/Cancel/close return focus, and cancelling creates no meal; errors permit retry without losing current valid inputs. Personal/simulation drafts remain separate. | PASS |
| UI22F-06 | F3 / P0 | Pantry Raid 1/1.5/2 servings automatically preview all five nutrients against section 11.4 exact database oracles; batch yield divides once; display rounding does not alter preview/save facts. | PASS |
| UI22F-07 | F3 / P0 | Slow/out-of-order previews, rapid portion edits and invalid/empty portions: latest generation wins, invalid portion cannot save, edits clear confirmation, old responses never authorize a save. | PASS |
| UI22F-08 | F3 / P1 | Pending preview displays calculating; API failure displays retry; actual missing nutrient remains unknown; numeric zero remains zero; no pending/error state is represented as absent source evidence. | PASS |
| UI22F-09 | F2/F3 / P0 | Synthetic authenticated preview/review/save yields one meal under double submit/retry; saved portion/facts/date/slot/status match current review. Planned excludes eaten totals; explicit Eaten updates appropriate Home/Meal Log/Nutrition day. Existing owner/revision/source/workspace guards regressions pass. | PASS |
| UI22F-10 | F4 / P1 | Exact Antipasto screenshot fixture (reported basis per_serving, yield 1, 620 kcal, canonical null) shows 620 kcal per serving with source-reported/requires-review qualifier; detail nutrition agrees; logging remains disabled. | PASS |
| UI22F-11 | F4 / P0 | Canonical and source-only basis matrix: per_recipe positive yield divides once, per_serving does not divide, 1 serving alone establishes no basis, unsupported per_100g conversion remains unavailable. Missing unrelated macros do not hide usable calories. Null/blank/NaN/infinite/negative calories or invalid yield never become zero; explicit supported zero remains visible. | PASS |
| UI22F-12 | F4 / P1 | Details/cards/picker label supported calories per serving consistently with provenance, recipe yield and source whole-recipe facts remain distinct; narrow layouts fit; browse-only listing data stays qualified or unavailable without per-row detail request fanout; logging/forecast admission stays unchanged. | PASS |
