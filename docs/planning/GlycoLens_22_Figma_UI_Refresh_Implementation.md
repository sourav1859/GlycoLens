# Figma-informed GlycoLens UI refresh implementation plan

## December 6: meal-log tab label fix

Meal-log Daily, Weekly and Monthly tabs now retain single-line labels without shrinking. The date controls can wrap below on narrow screens. This is a CSS-only layout correction; selection and date behavior are unchanged.

Validation: production web image built and installed at localhost:3001; four existing desktop/mobile responsive browser checks passed with 320/390/768/1280 geometry coverage. The mobile meal-log capture confirms unbroken labels. No data/API behavior changed.


## December 6: dynamic Profile macro references

The later explicit macro request extends the earlier calorie-only/no-computed-macro UI: missing gram goals now use labelled adult references from saved calories. Custom grams remain fixed and are never overwritten; no automatic calorie target is assigned. Profile and Nutrition share live preview, dated save and source labels. [ADR 0037](../decisions/0037-adult-macro-reference-overlay.md) and [validation](../reports/profile-macro-targets-2026-12-06.md).


## December 6: Profile calorie targets

Shared optional target editing now appears as a calories-only Profile card as well as the Nutrition editor. Use 2,000 kcal reference is an explicit unsaved preset; the no-automatic-target rule remains. Active inherited goals are distinct from exact-date write baselines; only changed nonblank values are posted. [Implementation and validation](../reports/profile-calorie-targets-2026-12-06.md).


## December 6: meal log Edit and Delete from log

Shared meal-log rows now expose responsive Edit/Delete from log controls outside the meal link, preserving Forecast. The existing editor waits for saved data, supports conflict reload and returns to list filters. Confirmation is shared with detail and preserves retained history. [Implementation and validation](../reports/meal-log-edit-delete-2026-12-06.md).

## December 6: meal forecast time consistency correction

Meal detail now shows the relevant forecast time in the account timezone and removes the duplicate direct action while shared review is available. The authoritative preview labels its start time explicitly; the incompatible fallback is disabled with an explanation. [Actual correction and validation](../reports/meal-forecast-time-consistency-2026-12-06.md).

## December 6: unified Forecasts workspace implemented

Plan 27 extends the existing teal/plain-CSS frame to simulation and improves Quick Add scrolling and account-local time inputs. Invalid eaten time blocks saving; food serving, preview, catalog admission and immutable nutrition rules are unchanged. No new Figma assets or writes were needed. [Implementation and actual validation](../reports/unified-forecast-workspace-implementation-2026-12-06.md); [72-case ledger](../testing/unified-forecast-workspace-results.json).

Date: November 30, 2026 (America/New_York).
Status: **IMPLEMENTED IN DEVELOPMENT; EXPANDED ACCEPTANCE PARTIAL**.

The user requested a detailed local implementation plan after a read-only review.
The user subsequently authorized complete implementation, including the described
development database changes and scoped disposable test accounts. No Figma write,
Git push or public deployment is included. The companion
[test catalog](../testing/figma-ui-refresh-test-cases.md) defines 78 cases; actual
observations belong in the [result ledger](../testing/figma-ui-refresh-results.json).
Prior investigation observations remain separate from implementation acceptance.

## November 30: shared dialog accessibility follow-up

Plan 24 browser checks exposed a missing dialog name in the actual accessibility
tree. AdaptiveDialog now uses its visible title as a direct accessible name;
nested-dialog close/focus behavior is retained. Frontend unit tests and existing
desktop/mobile meal-selection regressions pass. Human screen-reader/zoom review
remains open. See the [Dexcom implementation report](../reports/dexcom-sandbox-implementation-2026-11-30.md).

## 1. Outcome, scope, and non-goals

Redesign Home, Search, recipe details, product details, Meal Log, and Nutrition
using the supplied Nutri-App Figma frames and screenshots while retaining
GlycoLens branding, teal tokens, current source facts, and reviewed meal workflow.
Retain Next.js/React/TypeScript, plain CSS, FastAPI, managed development Supabase,
the modular monolith, current forecast adapters, and explicit personal/simulation
partitioning. No framework, chart library, or component library migration is needed.

Acceptance outcomes:

1. Home has a daily consumption summary, barcode scanner and Forecast entry,
   and up to 50 distinct matching recipes. Search still reaches the full catalog.
2. Search has Recipes, Products, and Ingredients tabs; database-supported filters,
   truthful counts, stable pagination, useful empty/error states, and restorable URLs.
3. Recipe detail has an optional image, at-a-glance values, nutrition, ordered
   ingredients, and preparation steps. Product detail has Nutrition/Ingredients tabs.
4. Meal Log supports daily/weekly/monthly views and search-based quick add with
   explicit portion, date, slot, status, authoritative preview, and confirmation.
5. Nutrition has daily totals/progress, estimated macro energy share, seven-day
   charts/metrics, and accessible text/table alternatives. Targets are optional.
6. Home, Meal Log, and Nutrition agree on consumption, missingness, timezone, and
   revisions. New controls never bypass source admission or workspace ownership.
7. Required automated and manual cases have expected/observed evidence; failures,
   blocked prerequisites, and untested variants remain visible in the ledger.

Excluded: household logging, allergen/condition-safe assertions, dietary
classification inferred from ingredients, shopping/store/price/stock features,
reviews/ratings, AI meal planning, photo inference, hydration tracking, streaks,
automatic nutrition prescriptions, automatic cooking timers, and personal CGM
integration. No new model training, paid extraction calls, cohort access, source
correction, catalog activation, or public deployment follows from this plan.
Physical-camera acceptance and scratch restore remain under the existing deferrals.
Daily/seven-day Nutrition is in scope; monthly/custom Nutrition analytics is deferred.
Weekly/monthly **Meal Log** views are in scope and must not be confused with that deferral.

## 2. Reference access and adaptation evidence

Prior-turn authenticated Figma MCP `get_design_context` calls returned design
context and screenshots for all ten unique supplied nodes. No Figma writes occurred.
Re-fetch affected nodes during implementation if the reference has changed; do not
use expired temporary asset URLs in runtime code. Sample names, numbers, medical
copy, and food photographs are not GlycoLens source facts.

| Reference | Observed content | Planned adaptation |
|---|---|---|
| [476-5493](https://www.figma.com/design/SOnmoasSGvCmu7ri0z129N/Nutri-App?node-id=476-5493) | Home summary, scanner, planner, recipes | Teal summary/quick-action cards; Forecast replaces planner; 50-card feed |
| [505-7821](https://www.figma.com/design/SOnmoasSGvCmu7ri0z129N/Nutri-App?node-id=505-7821) | Recipe overview, tabs, ingredients, preparation | Data-driven overview and text steps; optional imagery |
| [500-6878](https://www.figma.com/design/SOnmoasSGvCmu7ri0z129N/Nutri-App?node-id=500-6878) | Daily log and meal slots | Actual date, personal consumption, slot groups; omit planner/water/family |
| [505-7717](https://www.figma.com/design/SOnmoasSGvCmu7ri0z129N/Nutri-App?node-id=505-7717) | Portion/slot confirmation | Reviewed portions and explicit planned/eaten status; no family section |
| [518-3663](https://www.figma.com/design/SOnmoasSGvCmu7ri0z129N/Nutri-App?node-id=518-3663) | Monthly calendar and day preview | Complete range markers and paginated selected-day meals |
| [527-4365](https://www.figma.com/design/SOnmoasSGvCmu7ri0z129N/Nutri-App?node-id=527-4365) | Weekly log | Group actual saved meals by local day and slot |
| [536-5064](https://www.figma.com/design/SOnmoasSGvCmu7ri0z129N/Nutri-App?node-id=536-5064) | Day action menu | Copy selected meals and per-meal cancellation; omit household/bulk deletion |
| [535-4981](https://www.figma.com/design/SOnmoasSGvCmu7ri0z129N/Nutri-App?node-id=535-4981) | Copy date dialog | New planned drafts, chosen date, review before individual save |
| [527-4364](https://www.figma.com/design/SOnmoasSGvCmu7ri0z129N/Nutri-App?node-id=527-4364) | View selection | Daily/weekly/monthly chooser with persistent selected date |
| [612-7299](https://www.figma.com/design/SOnmoasSGvCmu7ri0z129N/Nutri-App?node-id=612-7299) | Nutrition progress and weekly graph | Actual totals, optional targets, completeness messages and seven-day charts |

User-attached screenshots additionally define recipe search/grid/filter drawer,
product search/detail tabs, quick-add search/suggestions, recipe checklist/steps,
and macro split. Search/product screenshots have no additional supplied Figma
node. Compare implementations against the corresponding screenshot and Figma
region, documenting omitted unsupported sections and the retained GlycoLens palette.

## 3. Critical analysis of the current application and data

### 3.1 Verified investigation baseline (not implementation acceptance)

Managed project `ecynkzptuslkuhjikzfc` matched the repository's approved development
target. The preceding read-only investigation queried schema/catalog aggregates,
active status, and existing read RPCs; it did not query private patient data or
write application rows. Recheck these identities/counts before future cloud work.

| Concern | Observed baseline | Consequence |
|---|---|---|
| Discovery / effective logging | Recipes 33,194 / 16,376; products 11,397 / 3,738; ingredients 5,429 / 2,098 | Browsing and logging remain independent capabilities |
| Active bundle | `1639d148-c0c5-50bb-ac9c-5a205bcdb917` | Signed search cursors and links must use coherent bundle identity |
| Discovery index / serving release | `d426ecd9-20a2-576d-8990-ae6efc50020e` / `a0d66e1e-5ac6-5a14-a3d4-66d77d312795` | Do not use a discovery bundle UUID as a canonical serving UUID |
| Source snapshot / policy | `7572632e-aac2-4647-8588-cd7dd878e5a3` / `serving-label-grams-v1` | Preserve sealed archive and serving conflict guard |
| Recipe image URLs | 157; first alphabetical 50 contain 5 | Text-first cards/details must be intentional; no blank image slabs |
| Product image URLs | 11,396 of 11,397; mostly Walmart/Kroger hosts | URLs exist, but reachability/rights/hotlink behavior remain unverified |
| Recipe metadata | All 33,194 have cuisine, meal type, difficulty, times, servings, instruction arrays and component relationships | Metadata filters/overview are feasible; presence is not independent accuracy certification |
| Recipe meal types | Breakfast 1,976; lunch 2,927; dinner 12,561; snack 7,352; dessert 7,505; beverage 873 | Six catalog facets; only four saved meal slots; require explicit slot selection |
| Recipe difficulty | Easy 21,036; medium 11,248; hard 910 | Useful supported facet |
| Recipe times | Positive totals throughout; prep + cook agrees with total in this snapshot | Inclusive <=15/<=30 minute controls are feasible |
| Recipe nutrition bases | 19,111 per_recipe / 14,083 per_serving | Never filter/label whole-recipe facts as per-serving without valid yield |
| Effective eligible recipe basis | Existing admitted recipes use per_recipe | Use canonical yield/portion functions for derived per-serving values |
| Populated nutrient fact types | Calories, carbohydrate, protein, fat, fiber only | Omit sugar, sodium, saturated fat, cholesterol and micronutrient/DV panels |
| Composition | All recipes and products have lines; many product lines lack usable mass | Display ingredient names/order; never sum product composition to invent package nutrition |
| Current search probe | 25 + 25 rows; 50 distinct recipe source IDs | Home can compose two bounded pages; no need to raise all search page limits |
| Logical DB size | 294,082,227 bytes at observation; 5,917,773 bytes remain after 100,000,000 reserve under 400,000,000 limit | Avoid duplicated release data; remeasure before any migration/index |

The image figures measure nonempty URLs, not usable binary assets. Some recipe
URLs may resolve to pages; validate type/load behavior before displaying them.
The source contains 134,425 instruction elements, all strings; no structured timer
field was observed. Source step text must be rendered as text, not HTML.

### 3.2 Current code gaps and risks

- Home is a wrapper around `NutritionDashboard`; its catalog-awaiting-validation
  message is stale. Separate Home orchestration from reusable consumption widgets.
- `DiscoverySummary` has name/capabilities but no image/nutrients/times. Fetching
  one detail per card would add 50 requests; enrich bounded server projections.
- `CatalogBrowser` falls back to the canonical browser while status is pending or
  fails. Use explicit loading/degradation and preserve the legacy path without
  briefly presenting a misleading full-catalog state.
- Recipe/product routes instantiate a generic browser with canonical-target links.
  Dedicated discovery-aware routes must handle browse-only and stale links as well
  as existing canonical URLs. Ingredient search already exists behind the select.
- Current search has cuisine/category facets only; no filtered count or selectable
  sort. New filters/sorts require server implementation and cursor-context changes.
- Meal history supports a day/slot filter and pagination, not period views. It also
  defaults to all dates while its summary is daily; share one selected-date contract.
- Header quick add is a navigation launcher. Recipe/component/provider logic is
  embedded in `MealComposer`; extract common draft/review logic before adding a
  second saving surface. Avoid two implementations of authoritative saving.
- Nutrition serves seven days and reads targets; settings has no target editor.
  Daily progress is meaningful only with explicit user targets. Historical charts
  must not apply today's target retrospectively to every day.
- Ordinary personal forecasts currently have no real connector. A new Forecast
  card is navigation with an honest unavailable state, not a new inference source.
- Existing Playwright fixture config owns port 3001; live config defaults to 3000.
  Isolate runner ports/configuration before tests to avoid an unrelated application.
- Draft-time toolchain checks found Node 22.14 available, but Python/uv were not
  on this shell's PATH and the repository virtualenv launcher points to a missing
  base Python interpreter. U0 must establish working normal-shell Python/uv and
  existing dependencies before executable acceptance; no install is attempted here.
- Existing Plan 17/19/21/27 test passes are regression evidence only. They cannot
  mark any new UI22 case PASS or waive pending human/provider acceptance.

### 3.3 Supported filters and rendering rules

| Control | Implementation rule |
|---|---|
| Recipe cuisine | Existing IDs from catalog status; show supported values, not a fixed screenshot subset |
| Recipe meal type / difficulty | Validated enums derived from source vocabulary; multiple selections OR within a facet, AND across facets |
| Cooking time | <=15 / <=30 / Any; never treat missing/invalid time as zero |
| Nutrition | Protein >=25 g, carbohydrate <30 g, calories <400 kcal, fat <15 g, fiber >=8 g; eligible canonical per-serving facts only |
| Logging availability | Optional can_log filter; default browsing still includes all source identities |
| Product category | Existing category IDs; no location/price/store/stock controls |
| Sort | Best match (existing exact/prefix priority), name A-Z/Z-A, and recipe total-time ascending; null time last, UUID tie-breaker |
| Ingredients | Name/common-name search; source basis/eligibility; no unsupported dietary filters |

Prior aggregate probes found 3,053 eligible recipes with protein >=25 g; 6,030 with
carbohydrate <30 g; 10,566 below 400 kcal; 8,438 below 15 g fat; and 1,598 with fiber
>=8 g, calculated per canonical serving. Counts overlap. All facet predicates
apply before LIMIT; never filter only the already-loaded Home/search cards.

## 4. Proposed contracts and bounded architecture

The following contracts guided implementation. Adopted endpoint names and actual
validation are recorded in the execution record below; proposed names in the
original file-impact table are not a claim that every named file was created.

### Catalog reads and links

- Add a versioned service-only `catalog_discovery_search_v2` read RPC and allowlist
  entry; expose it through the authenticated existing `/api/v1/catalog/browse`
  boundary with additive validated parameters. Keep the old RPC/clients working.
- Keep 25 results/page. Home requests page one and its next cursor, then stops at
  50 matches. A partial second-page failure keeps the first page and exposes retry.
- Summary fields: typed source/bundle identity, name/brand, category/cuisine labels,
  optional sanitized image URL, recipe time/difficulty/meal type, display nutrition
  plus basis/evidence status, and independent capabilities. Never return full
  instructions/components, internal evidence, or canonical payloads for every card.
- Response includes exact filtered match count for the first page and opaque next
  cursor. Later pages may reuse that count for the same immutable query. Facet
  option labels come from existing status; dynamic facet counts are not required.
- Cursor binds version, normalized query, kind, all filters, sort, bundle and full
  ordering tuple. A changed query/filter/sort resets pagination; stale bundle is
  409 with restart/review behavior. Validate bounds and reject unsupported combos.
- Extend detail projection with optional image and typed metadata; retain old fields.
  Preserve both reported and canonical nutrition without silently substituting one.
- Link format: recipe/product/ingredient source route plus explicit `release` and
  `target=discovery|canonical`. Legacy canonical links remain supported; absent or
  stale references offer an explicit current-catalog search, not guessed facts.
- Search URL state includes kind/query/facets/sort; Back, reload and shared links
  restore it. Cancel/ignore late requests on query, identity or workspace change.
- Query existing compact index/source tables using current keys; do not duplicate
  sealed catalog data or rebuild releases. Add an index only after plans, timings,
  migration rehearsal, reserve and physical-headroom checks justify it.

### Meal range, quick add, and copies

- Extend authenticated meal reads with inclusive local `start_day` / exclusive
  `end_day`, bounded to 42 days (month grid), with owner/workspace scope and bounded
  event pagination. Reject mixed `day` and range, invalid bounds, and reversed ranges.
- Return day/slot counts and consumption/missingness summaries over the **entire**
  matching range, separately from paginated visible events. Reuse current day-bound
  and workspace aggregate logic; do not create client totals from the first 100 meals.
- Daily default is profile-local today; explicit history selections remain selected.
  Group logged meals by consumed_at, others by recorded_at. An Unspecified group
  keeps old meals visible. Cancelled records have an explicit history toggle and
  never contribute to eaten totals. Week starts Monday, visibly labeled; persist
  view/date in the URL. Month grid includes adjacent-month dates with their real labels.
- Reuse a single owner/workspace-scoped draft/review service in full composer and
  quick add. Selecting an item stages it; a plus icon never immediately saves/eats it.
  Recipe portions use servings; products/ingredients use only supported canonical
  units. All food/amount/yield/time/status changes invalidate preview/confirmation.
- Quick add offers catalog search, eligible favorites, recent personal foods,
  barcode entry and recipe-text entry. Suggestions are labeled recent/favorites,
  not AI recommendations. Existing provider fallback remains explicit.
- Copy one meal or selected meals from a day into separate planned drafts, maximum
  50 explicitly selected meals per operation; allow source pagination/selection.
  New draft IDs/request keys and chosen local dates; no copied consumed_at, glucose,
  forecast, outcome or old confirmation. Resolve/review current facts for new meals;
  a newly blocked food requires replacement, not reuse of historical admission.
- Save copied drafts individually through the reviewed meal API. Show per-meal
  success/failure and retry with the same key. This is **not an atomic batch save**;
  a failed item does not silently remove successful copies. Do not add whole-day
  deletion; keep the existing confirmed per-meal cancellation/revision model.

### Optional targets and nutrition visualization

- Proposed small target editor for calories/carbohydrate/protein/fat/fiber, explicitly
  user-entered, optional, no computed defaults or mandatory onboarding step.
- Existing goal rows are unique by owner/nutrient/effective_date with target >0
  and <=10,000 and paired kcal/g units. Reuse that storage and own-row read policy.
  Add an authenticated narrow write RPC/API; owner comes only from verified identity.
- Batch save at most five goal values atomically. Request carries effective date,
  idempotency key and expected existing values/IDs. Concurrent same-key same-body
  retries converge; changed-body reuse conflicts; stale same-date edits return 409.
  Serialize/check same-owner writes in the RPC. Reuse existing receipt facilities
  only if their namespace supports this safely; otherwise rehearse a small scoped
  receipt addition. No broad browser writes or new catalog copies.
- Editor is future-effective from profile-local today; show existing historical
  values read-only. No deletion/disable control in this slice: clearing an input
  means leave that nutrient unchanged, stated in the form. This avoids inventing
  zero targets or implicit fallback to an older target. A later disable contract
  requires explicit effective-dated semantics.
- Choose the latest applicable target **for each displayed day**. Weekly charts
  initially show consumed values without a target line; optional historical target
  comparisons require per-day goal resolution. Never rewrite stored consumption.
- If target absent, show absolute totals and 'No target set'. If nutrient total is
  unknown, suppress a definitive progress percentage; show known subtotal and number
  of incomplete meals explicitly. A known zero is zero, not missing.
- Progress text may exceed 100%; cap the drawing at a full track while retaining
  actual value/percentage. No division by zero, negative targets or default 2,000 kcal.
- Estimated macro energy: protein*4, carbohydrate*4, fat*9; divide by their sum.
  Fiber is not a fourth slice; no claim the approximation equals reported calories.
  Missing any macro or all-zero energy suppresses the pie with a readable state.
- Seven-day totals/averages state their denominators. Complete no-meal days count
  as zero; incomplete days are excluded from a 'complete days' mean and separately
  counted. Calendar-day average of all seven is shown only when all seven are complete.
  Use logged intake/completeness wording rather than a health/performance grade.

### Images, accessibility, and privacy

Use optional HTTPS URLs from allowlisted reviewed image hosts, without embedded
credentials. Do not implement an arbitrary server image proxy/fetcher. Validate
host/type/load behavior; omit invalid URLs or failed images. Keep binary migration
and remote page scraping out of scope. Lazy load product/recipe imagery with
bounded dimensions. No stock/AI food-photo replacement for missing source images.
Use existing icons where suitable; any retained Figma static asset must be acquired
and verified under the Figma skill rather than referenced by temporary URLs.

Compose tokens and components in the existing plain-CSS system. Keep readable
headings/quantities, 44px primary targets, visible focus, dialog trapping/return,
Escape, active tab semantics, live status messages, reduced motion, and chart
tables/descriptions. Test 320/390/768/1024/1440px, plus repository zoom/landscape
and short-height protocols. No food/user/source data in URL parameters beyond
catalog reference IDs and non-private search state; never put tokens in URLs/logs.

## 5. Phase sequence, deliverables, and exit gates

Phases are implementation slices, not calendar promises. Every listed case and
variant is required for that phase; no phase closes with a P0/P1 failure or a
missing required observation. Each slice includes relevant tests and doc updates.

| Phase | Dependencies | Deliverables | Case IDs / exit evidence |
|---|---|---|---|
| U0 - Freeze baseline/contracts | None | Refresh exact target/source/design identities, capture redacted invariants, synthetic fixture oracles, API schemas, route/URL state, excluded controls, working toolchain, test port and evidence setup | U0-01..06; baseline manifest and reproducible fixture specification, proposed contract review complete |
| U1 - Catalog read contracts | U0 | Versioned read RPC, bounded summaries, metadata/nutrient filters, match counts, sort/cursors, image/metadata detail fields, allowlist and compatibility | U1-01..08; SQL/API contracts, filter oracles, two-owner/anonymous denials, representative query plans |
| U2 - Shared UI foundation | U0 | Card variants, accessible tabs/filter drawer/dialog, nutrient summary/progress primitives, image fallback, URL state helpers | U2-01..06; component tests and responsive shell evidence; retain teal tokens |
| U3 - Search and ingredient tab | U1,U2 | Three-tab search, server facets/count/sort, recipe grid/product rows/ingredient rows, URL restoration, pagination and recovery | U3-01..08; browser/API evidence including filtered pages and late responses |
| U4 - Recipe/product detail | U1,U2,U3 | Dedicated routes, discovery/legacy links, optional images, at-a-glance, five nutrients, components/preparation, favorites and reviewed add entry | U4-01..09; source-basis/evidence/guard and route/browser evidence |
| U5 - Home | U1,U2,U4 | Dedicated Home, daily summary, scanner/Forecast cards, filtered first 50, favorite/add actions, stale copy removed | U5-01..06; 50-unique-row, failure recovery and personal-no-source checks |
| U6 - Meal Log and quick add | U0,U2,U3,U4 | Shared draft/review logic, range aggregates/events, daily/weekly/monthly views, contextual quick add, copy drafts, cancellation and refresh coordination | U6-01..12; range/DST, numerical, retry/concurrency, copy and cross-page totals evidence |
| U7 - Optional target management | U0,U2 | Small target editor, narrow owner-bound atomic write/idempotency contract, effective dates, conflict/retry behavior, read-only history | U7-01..06; SQL/API/RLS and component checks; migration capacity/replay evidence |
| U8 - Nutrition charts | U2,U6,U7 | Daily progress, macro energy doughnut, seven-day metrics/charts, completeness states and accessible tables | U8-01..09; independent numerical oracles, goals/date/missingness and browser evidence |
| U9 - Integrated acceptance/handoff | U1..U8 | Focused regression, production build, full-size performance/capacity, real Auth/API acceptance, manual visual/accessibility review, rollback rehearsal, actual result report | U9-01..08; 78-case ledger complete or explicit incomplete delivery status |

API-first sequencing avoids building unsupported controls. Shared UI precedes all
pages; common meal review precedes quick-add persistence. Targets precede target-
dependent charts. Home and detail slices can be reviewed before the larger calendar
slice, but this plan does not authorize parallel agents or external publication.

## 6. File impact and documentation governance

Names marked proposed do not exist merely because they appear here.

| Area | Existing files / proposed additions |
|---|---|
| Home | `frontend/src/app/(app)/home/page.tsx`; proposed `features/home/HomeDashboard.tsx`; shared nutrition summary |
| Search/details | `features/catalog/CatalogSearchPage.tsx`, `CatalogBrowser.tsx`, `DiscoveryCatalogBrowser.tsx`, `DiscoveryFavorites.tsx`; recipe/product routes; proposed ingredient route and dedicated card/detail/filter components |
| Typed clients | `frontend/src/lib/discovery.ts`, `catalog.ts`, `nutrition.ts`, `navigation.ts`, `application-api.ts`; proposed URL-state and display-only transformation helpers |
| Shell/theme | `components/layout/AppShell.tsx`, `components/ui/AdaptiveDialog.tsx`, `Icon.tsx`, `AsyncState.tsx`, `app/responsive.css`; page-scoped styles/tokens rather than broad legacy CSS overrides |
| Meal flow | `features/meal/MealHistory.tsx`, `MealComposer.tsx`, `MealDetail.tsx`, `MealDrafts.tsx`; proposed QuickAddMeal/dialog and shared review controller |
| Nutrition/settings | `features/nutrition/NutritionDashboard.tsx`, `features/profile/AccountSettings.tsx`; proposed accessible chart/target editor components |
| API/services | `backend/app/api/catalog.py`, `meals.py`, `nutrition.py`, `account.py`; `services/catalog/discovery.py`, `reader.py`, `services/nutrition/windows.py`, `db/trusted.py` |
| SQL | Future CLI-created versioned migration under `supabase/migrations/` for new reads/range/target RPCs and justified receipt support; no generated migration in this drafting task |
| Tests | Existing feature/unit suites, `backend/tests/`, `tests/quality/`, `tests/sql/`, `frontend/e2e/`, scoped cloud scripts, existing live runner and configurable ports |

Living docs: this plan/test catalog/ledger, plans 00/01/03/04/06/08/09/17/19/21,
responsive UI architecture, testing README/strategy, and root README get concise
planning pointers now. Plans 19/21 retain their implemented checkpoints; proposed
UI work must not relabel historical passes or supersede catalog policy. Plan 20
and ADR 0027 are reviewed invariants, not source migration changes. Model/scientific
plans 02/05/07/10-16/18 remain unchanged: no inference/dataset/research decision is
introduced. Revisit this impact assessment if implementation scope changes.
Create an ADR for any consequential deviation from these boundaries during execution.

## 7. Test execution and evidence protocol

The [78-case catalog](../testing/figma-ui-refresh-test-cases.md) maps requirements,
fixtures, reproducible actions, exact expectations, layers, and implementation
locations. U0 baseline probes are rerun during implementation; their current
NOT_RUN status is deliberate. Required variants need individual observations.

Execution ladder:

1. Unit/API/component checks for changed calculations/contracts first. Use existing
   local dependencies; do not install/upgrade packages merely to draft this plan.
2. Disposable PostgreSQL synthetic migration/grant/atomicity checks where SQL changes.
   A plain PostgreSQL result is not managed Supabase Auth/RLS HTTP acceptance.
3. Fixture Playwright on an isolated owned port, followed by opt-in real Auth/API
   against the exact development target with run-scoped disposable identities.
4. Production frontend lint/test/typecheck/build and affected Python regressions;
   do not repeatedly rerun unrelated scientific/model suites.
5. Actual rendered comparisons against all applicable Figma/screenshot sections,
   manual keyboard/zoom/screen-reader review, performance/capacity and rollback.

Existing command families, to run only when implementation exists:

```powershell
pnpm --dir frontend test -- <affected-test-files>
uv run pytest -q <affected-python-test-files>
pnpm frontend:check
pnpm --dir frontend e2e -- <affected-spec-files>
```

Angle-bracket arguments are placeholders, not literal runnable paths. Inspect
runner help/config before selecting exact specs and ports; the fixture server
must not contend with the user's running port 3001. Configure the live runner's
actual base URL instead of accepting its current port-3000 default. New cloud
runner/SQL commands must be implemented with target/run guards before claiming
they can run. No hosted reset, broad cleanup or production writes.

Record for each case: status, variants, fixture/version, independent expected
values, actual values, UTC run time, code revision, configuration/bundle/policy,
cloud target alias, evidence paths, defect IDs, retests and cleanup inventory.
Store private artifacts under ignored `.cache/ui-refresh/<run-id>/`; commit only
sanitized summaries. Append attempts; never erase failed runs with the retest.
PASS requires all variants and real evidence for the declared layer. PARTIAL,
BLOCKED, WAIVED, and NOT_RUN never count as PASS; waivers require explicit owner
scope decisions and cannot silently waive privacy or data-integrity invariants.

Numerical oracles: whole recipe 800 kcal/yield 4/consume 1.5 =>300 kcal;
per-serving 200 kcal/40 g/consume 30 g =>150 kcal; P=10 g/C=20 g/F=10 g gives
40/80/90 kcal and shares 19.0476/38.0952/42.8571 percent. Compare unrounded values
to 1e-6 for display transformations, database nutrient totals to their existing
three-decimal contract, and displayed rounded strings separately. Never derive
the expected result by invoking the production helper under test.

## 8. Performance, capacity, rollout, and recovery

Performance targets (proposed acceptance budgets, not measured results here):

- Retain existing warm SQL p95 <=250 ms and ordinary catalog API p95 <=1.5 s over
  at least 100 representative probes, including kinds/facets/no-match and >=10%
  subsequent pages. Measure count-query cost and cold behavior separately.
- Initial Home uses <=2 browse calls plus existing summary/status calls; no per-card
  detail fan-out. Measure first-25 and complete-50 latency separately. Proposed
  complete-50 data-ready p95 <=3 s on the documented local/API/cloud path.
- Calendar query covers <=42 local days; compare whole-range aggregates against
  an independent full-row oracle with >100 meals. No silent truncation.
- Document response byte sizes, image transfer separately, p50/p95/error counts,
  query plans, machine/network, sample/concurrency and fixture sizes. No unsupported
  performance claim from a single developer-machine request.
- Before/after every schema/index addition: logical DB + retained additions +
  100,000,000-byte reserve <=400,000,000 bytes. Observe physical disk/WAL/index
  peak separately. If capacity cannot be established, stop schema rollout and keep
  that public-release gate incomplete; do not delete archive/history or change billing implicitly.
  Controlled development apply of this small additive migration may proceed after
  a full-size replay, clean health advisory, and the measured logical reserve gate.
  No retained catalog/index copy is added. Record provider free-disk/WAL headroom
  as unverified separately; do not turn this bounded development check into a
  provider-capacity or public-release claim. See ADR 0028 for this execution decision.

Implement additive contracts behind a proposed `GLYCOLENS_UI_REFRESH_ENABLED`
server capability and corresponding frontend gate; both are new deliverables,
not current settings. Default off until their slice's checks pass. U0 freezes gate
propagation and stale-client behavior. Off restores compatible existing UI/reads;
source guards remain on. Production/public enabling is outside current scope.

Rehearse migration forward/compatibility before controlled development apply;
capture original archive/release and existing user/meal/forecast digests privately.
No active bundle change is required. Target writes and new meals are retained if
UI rollout is reversed. Do not roll back by deleting user data, dropping new goals,
rewriting old snapshots, resetting cloud, or disabling serving-quality checks.
On failed acceptance disable the affected UI slice, preserve new owned data and
read compatibility, report the defect, correct forward, and retest affected cases.

## 9. Decisions for review, risks, and completion record

Recommended decisions are explicit so implementation is reviewable:

| Decision | Recommendation / rationale | Revisit condition |
|---|---|---|
| Rebuild vs incremental | Extend existing shell/contracts; a full Figma-code replacement would discard reviewed save/workspace behavior | Existing primitives cannot express the requested layout after measured review |
| Catalog data strategy | Existing source/index joins plus bounded summaries; avoid duplicate projection/release | Explain/timings fail budgets and capacity safely supports a measured index |
| Chart strategy | Local CSS/SVG with text/table alternatives; reuse current chart conventions | Interaction needs exceed simple summary charts and a dependency is justified |
| Images | Optional reviewed source URLs, text-first fallback, no generic proxy | Rights/type/load evidence supports a separate image pipeline |
| Goals | Include small optional editor so progress has real user targets; empty state remains fully usable | User excludes target editing from the implementation scope |
| Copies | Reviewed independent drafts with per-meal outcomes, not silent bulk logging | Explicit requirement for atomic day-copy warrants a separate transactional contract |
| Scope cuts | Defer monthly/custom Nutrition, automatic timers and unsupported reference sections | Relevant data/service and acceptance criteria are separately established |

Largest risks are misleading serving displays, filtering after pagination, bypassing
can_log, treating missing facts as zero, duplicated saves, incomplete calendar
totals, effective-date target mistakes, simulation leakage, and unbounded image/query
work. Cases prioritize those boundaries over screenshot-only assertions.

Drafting completion means local documents are saved, links/IDs/counts/ledger state
are validated, and application/database/Figma source remains untouched. Execution
completion requires the U9 evidence package and no unreported required gaps. This
plan is not a clinical certification, milestone closure, implementation approval,
Git push, or deployment record.

Graphify: the prior status-script attempt was blocked by PowerShell execution policy;
source was inspected directly. A documentation graph refresh is attempted/reported
separately under the repository's exclusions; no semantic backend may transmit
documents without explicit approval. Graph freshness is not application acceptance.

## 10. November 30 execution record

Application engineering across U0-U8 is implemented and the controlled U9 automated
checks/local rollout have run. Home, Search, details, Meal Log/quick add, optional
targets and Nutrition charts are available at http://127.0.0.1:3001. Adopted APIs
include `/api/v1/catalog/browse`, `/api/v1/meal-calendar`, range parameters on
`/api/v1/meals`, and GET/POST `/api/v1/nutrition/targets`. The API capability drives
frontend gating; private local configuration enables it while templates default off.
Migration `20261130085407_figma_ui_refresh.sql` is applied to the approved development
project. No source/bundle/model change or public deployment occurred.

The [execution report](../reports/figma-ui-refresh-2026-11-30.md) records passing
component/API/browser/database/production checks, fixes, original-data preservation,
capacity and pooled API p95 of 881.21 ms over 100 probes. Original one user/four
meals/four forecasts and their digests, plus archive and bundle, match the baseline;
disposable target receipts are cleaned by scoped account deletion.

The [78-case ledger](../testing/figma-ui-refresh-results.json) is deliberately
qualified: 12 narrow cases PASS and 66 PARTIAL because not every expanded fixture,
manual accessibility, physical-provider-headroom, Home latency-distribution and
deployment-interruption variant has been observed. No phase is represented as
fully accepted under the original all-variants exit rule. Engineering delivery is
distinct from complete U9/public-release acceptance. See ADR 0028 for the bounded
development capacity decision and explicit credential-isolated HTTP pooling.

## 11. November 30 follow-up: meal logging and calories per serving

Status: **IMPLEMENTED IN LOCAL DEVELOPMENT; FOLLOW-UP VALIDATION RECORDED SEPARATELY**. The user requested investigation
of three meal-log issues and then asked to add a fourth recipe-card issue to this
plan. The user subsequently authorized implementation of all four phases. This
section records the correction without changing the U0-U9 execution record. The
initial investigation changed no runtime or database records; execution rebuilt
only the local web service and used scoped disposable test owners. Follow-up cases UI22F-01 through
UI22F-12 are defined separately in the [test catalog](../testing/figma-ui-refresh-test-cases.md#november-30-follow-up-regressions).
Their actual outcomes are in the [follow-up ledger](../testing/figma-ui-followup-results.json)
and [execution report](../reports/figma-ui-followup-2026-11-30.md); they are not
included in the existing 78-case result totals.

### 11.1 Findings and confirmed evidence

1. Home and Search render `FoodCard` without `onChoose`; its Add to log action
   therefore links to `/meals/new`. `QuickAddMeal` already accepts a selection but
   embeds the complete two-column `MealComposer` and requires a second Add to
   meal draft click. A smaller selected-food view is needed, sharing the existing
   preview/save rules rather than implementing another independent saving path.
2. `MealComposer.changed()` clears reviewed totals. Catalog drafts consequently
   display Unknown until Calculate totals for review calls `/meals/preview`.
   This confuses an uncalculated draft with genuinely absent source evidence.
   Read-only managed-development checks confirmed that `"Pantry Raid" Chicken
   Enchilada Casserole` is admitted, has a four-serving yield, and the actual
   `catalog_portion_facts` function returns complete facts for 1, 1.5 and 2 servings.
   This verifies catalog calculation, not an authenticated end-to-end save.
3. `AdaptiveDialog` is capped at 540px but `.recipe-grid` selects up to four
   columns from viewport width. The embedded picker has no separate layout,
   explaining the narrow cards and character-by-character title wrapping.
   The full composer also applies a viewport-based two-column layout inside it.
4. `RefreshDetail` derives At a glance calories only from `value.canonical` via
   `servingFacts`. A browse-only recipe can therefore show Servings 1 and Calories
   / serving Unknown even when source-reported per-serving calories exist. The
   exact screenshot recipe, `"Antipasto" Pasta With Sausage, Artichoke Hearts, and
   Sun-Dried Tomatoes`, has source ID `d4cc3514-6690-422b-a9c9-5fa94887b462`:
   reported basis `per_serving`, servings `1`, calories `620.0`, canonical `null`,
   and `can_log=false`. The UI flags source estimates/generated lineage requiring
   review. Its source number may be shown with that qualification; displaying it
   must not grant logging or forecasting eligibility.

### 11.2 Phase F1: one-row picker and modal layout

- Give embedded catalog results an explicit picker presentation with exactly one
  recipe per row at every viewport size. Preserve the normal Home/Search grid.
- Use compact rows with readable long titles, optional source images, a clearly
  labelled per-serving summary when supported, and one selection action.
- Make search controls, tabs and filters fit the dialog width. Keep scroll and
  close controls usable without horizontal overflow or clipped actions.
- Exit: UI22F-01 and UI22F-02 pass at 320, 390, 768 and 1440px viewport widths,
  including a 540px dialog inside a wide desktop viewport.

### 11.3 Phase F2: shared selected-food logging modal

- Connect Home/Search Add to log callbacks to a shared modal while retaining the
  current page URL, filters and scroll. Resolve the selected current catalog
  reference and stage it once; remove the second Add to meal draft step.
- Extract reusable draft/review/save control from `MealComposer` as needed. The
  compact catalog view includes recipe name, portion and unit, calculated facts,
  meal slot, date/time, explicit planned/eaten status, confirmation and save/cancel.
  Hide provider batch-yield fields for an unchanged catalog recipe; its canonical
  yield is read-only and the portion scales it exactly once.
- Retain the complete composer for manual/provider/customized multi-item flows.
  Omit household selection; images remain optional. Carry Meal Log's selected
  local date/slot into review; do not silently change planned/eaten defaults.
- Preserve personal/simulation boundaries, owner checks, source fingerprints,
  revisions, idempotent retries, focus return and no-save-on-cancel behavior.
  Refresh affected consumption views after successful saves using existing events.
- Exit: UI22F-03 through UI22F-05 and UI22F-09 pass.

### 11.4 Phase F3: automatic authoritative nutrition preview

- Automatically request `/meals/preview` after staging and valid portion changes;
  debounce edits and reject responses belonging to an older draft generation.
- Distinguish calculating, calculation failed/retry, and source nutrient unknown.
  Never render pending calculations as missing source facts or replace null with 0.
- Require a fresh successful preview and explicit current review confirmation
  before save. Edits invalidate confirmation; preview never creates a meal.
- Keep the existing backend source/portion/save contracts; no schema migration
  or source repair is indicated by this investigation.
- Exact database oracle for the Pantry Raid recipe (order: calories, carbs_g,
  protein_g, fat_g, fiber_g): 1 serving = (483.375, 49.0375, 36.9475, 11.9775,
  15.155); 1.5 = (725.0625, 73.55625, 55.42125, 17.96625, 22.7325);
  2 = (966.75, 98.075, 73.895, 23.955, 30.31). Test exact calculation separately
  from display rounding and the save contract's precision.
- Exit: UI22F-06 through UI22F-09 pass; a scoped synthetic authenticated save
  establishes saved facts/consumption behavior beyond the read-only SQL checks.

### 11.5 Phase F4: truthful calories per serving on recipe cards/details

- Use one basis-aware calorie display resolver for recipe details, listing cards
  and picker summaries where the response contains enough evidence. Prefer
  canonical per-serving calories for admitted recipes.
- For browse-only details, show a finite nonnegative source calorie value only
  when its basis is explicitly `per_serving`, or divide an explicit `per_recipe`
  value by a finite positive recipe yield exactly once. A servings value of 1
  alone does not establish a nutrition basis. Do not infer a per-serving value
  from per-100g facts without an explicit compatible serving mass.
- For the screenshot fixture, show `620 kcal per serving` with a visible
  `Source-reported; requires review` qualifier. Preserve its logging-disabled
  state and existing source warnings. Do not relabel it as reviewed nutrition.
- Resolve calories independently of missing unrelated macro facts. Preserve an
  explicitly supported numeric zero. Null, blank, nonnumeric, nonfinite, negative
  calorie values and ambiguous basis/yield remain unavailable with an explanation.
  Do not make the existing all-macro helper silently coerce null/blank to zero.
- Keep source whole-recipe facts distinct from per-serving presentation. Label
  At a glance Servings as Recipe yield when it describes the source batch, and
  label calorie values explicitly `kcal per serving` so yield and portion cannot
  be confused. Preserve precision until final UI formatting.
- Search summaries currently omit browse-only nutrition; do not guess from flags
  or add per-card detail fetches. Inspect a bounded additive browse field only if
  needed to expose already available source calories with basis/qualification.
  No admission change, retained projection or migration is assumed.
- Exit: UI22F-10 through UI22F-12 pass, with consistency between detail nutrition
  and At a glance, and no change to meal/forecast eligibility.

### 11.6 Validation and handoff

Run focused unit tests for basis/calorie resolution and preview state transitions,
browser tests for picker/modal navigation and responsive geometry, and applicable
existing catalog/meal regressions plus frontend type/lint/build checks. Use
sanitized fixtures for unusual evidence cases. Live validation must be scoped to
synthetic accounts and preserve original source/releases/user meals. Record actual
expected/observed values, failures/retests and screenshot evidence before claiming
these follow-ups complete. Existing partial acceptance remains partial.

Planning review: Plans 00 and 01 retain development-delivered status and link to
this pending follow-up; Plan 03 links the UX correction. Plan 22 and its companion
test catalog contain the actionable changes. Architecture, database contracts,
scientific scope and safety boundaries are unchanged. Documentation graph nodes
are not refreshed without an explicitly approved semantic backend; direct source
inspection is the evidence for this bounded update.
The code-only graph update attempt was blocked by this shell's PowerShell
execution policy; no graph freshness is claimed. Draft-time document validation confirmed
four follow-up phases, twelve unique then-NOT_RUN case IDs, valid relative file links,
and unchanged original ledger counts (78 total, 12 PASS, 66 PARTIAL).

### 11.7 Follow-up execution record

F1-F4 are implemented in the local working tree and rebuilt web service at
http://127.0.0.1:3001. One compact catalog mode of the existing composer shares
automatic preview and saving with full-page flows; no second save implementation
or database migration was added. The shared preview hook rejects stale responses,
and source-only calorie display remains separate from logging admission.
See the follow-up report/ledger for actual test outcomes, corrected attempts and
remaining broader acceptance limits. The original 78-case results are unchanged.

### 11.8 Commit and Graphify checkpoint

The user subsequently authorized committing/pushing all pending UI work to GitHub
and refreshing Graphify. A local code-only refresh completed (4,645 nodes,
10,558 edges, 364 communities); the earlier wrapper execution-policy blocker was
resolved with a process-only override. SQL AST coverage still omits 28 files
without the optional parser, and no external semantic backend was selected.
See [Graphify status notes](../tooling/graphify.md#november-30-ui-refresh-checkpoint).
Generated graphs, private receipts and credentials remain excluded from Git.

## 12. Saved meal forecast integration implemented

[Plan 23](GlycoLens_23_Meal_Log_Forecast_Integration.md) now supplies Meal Log
selection, one shared review after durable saving, and resumable grouped research
results. It reuses the compact composer and authoritative portion/save rules.
[Its validation](../reports/meal-log-forecast-implementation-2026-11-30.md) and
100-case ledger are separate from Plan 22/follow-up acceptance. The additive
development migration and local rollout do not enable personal glucose forecasts.
