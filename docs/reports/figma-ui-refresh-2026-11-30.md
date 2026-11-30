# Figma-informed UI refresh: implementation and validation

Date: November 30, 2026. Development target: `ecynkzptuslkuhjikzfc`.
Status: application engineering implemented; expanded acceptance remains qualified
by the case ledger. Local rollout is at http://127.0.0.1:3001.

## Delivered behavior

- Home: consumption ring and nutrient summary, optional targets, barcode scanner,
  honest Forecast navigation, and up to 50 filtered recipes from two bounded pages.
  Concurrent duplicate reads are coalesced without retaining settled/private data.
  A failed second page keeps the first 25 recipes and offers retry.
- Search: recipe/product/ingredient tabs with keyboard support, recipe grids and
  product/ingredient rows, exact counts, server filtering/sorting, signed pagination,
  URL restoration and errors. Recipe facets cover cuisine, meal type, difficulty,
  time and five supported nutrient thresholds. Product category and logging
  availability remain relevant; no unsupported dietary or medical classification.
- Details: discovery-aware recipe/product/ingredient routes plus canonical links.
  Recipe overview, reviewed per-serving facts, original reported facts, ordered
  ingredient checklist and literal preparation steps. Product Nutrition/Ingredients
  tabs preserve unconfirmed facts and both conflicting serving values. Images are
  optional reviewed source URLs, with failed-image removal and intentional text cards.
- Meal Log: daily/Monday-week/42-cell-month views, complete counts/nutrition across
  the range, separate paginated event rows, four meal slots plus unspecified,
  cancelled-history toggle, contextual quick add, and up to 50 selected meal copies.
  Quick add reuses `MealComposer`, authoritative preview, confirmation and idempotent
  save. Copies refresh current catalog admission and become independent planned drafts.
- Nutrition: daily progress, approximate 4/4/9 macro energy chart, complete-day weekly
  averages, known subtotals, incomplete-day labeling and accessible tables. Targets
  are optional, user-entered and effective-dated; no prescription/default target.

The existing teal theme, plain CSS, modular monolith, source guard, personal clock
and simulation partition remain. No model training, paid extraction, bundle switch,
source rewrite, Figma write, Git push or public deployment occurred.

## Contracts and controlled migration

Applied migration: `20261130085407_figma_ui_refresh.sql`. Its CLI-created local
filename was aligned with the hosted migration version returned after apply.

- Service-only `catalog_discovery_search_v2`: 25 rows, predicates before LIMIT,
  compact display projection, exact match count, stable ordering tuple and
  API-signed query/filter/sort/bundle-bound cursor. Legacy reads remain available.
- Authenticated/RLS `meal_calendar`: inclusive start/exclusive end, maximum 42 local
  dates, owner-derived personal records. Logged meals use consumed time; planned
  and cancelled events use recorded time. Totals never depend on the visible page.
- Service-only `app_set_nutrition_goals`: verified server owner, at most five values,
  atomic validation, expected-state comparison, advisory lock and idempotent receipt.
  Browser writes and owner forgery are denied. Receipts are RLS-denied and cascade
  with disposable Auth deletion.
- `GLYCOLENS_UI_REFRESH_ENABLED`: defaults off in source/template; enabled in the
  private local development configuration. The API capability drives frontend UI.

The API originally opened fresh HTTP connections for every Auth/database request.
The performance investigation introduced bounded socket pooling with explicitly
constructed per-call headers, no merged authentication/cookies, denied response
cookies and no followed redirects. Session revocation is still checked on every
API request. Isolation and redirect tests and the broader backend suite passed.
See [ADR 0028](../decisions/0028-figma-ui-refresh-additive-contracts.md).

## Executed evidence

Private artifacts are under ignored `.cache/ui-refresh/nov30/`; synthetic fixtures
contain no real patient data. Credentials are not committed. The live-browser
runner removes its transient credential fixture and deletes only its created owner.

| Check | Observation |
|---|---|
| Frontend Vitest | 88 passed across 21 files, including the fixed seven-day completeness oracle |
| Backend + affected quality tests | 186 passed; existing HTTPX/Starlette deprecation warning only |
| New fixture Playwright | 14 desktop/mobile journeys passed; all six surfaces checked at 320/390/768/1024/1440 px |
| Existing browser regression | Final clean run 46/46 passed. Initially two old copy fixtures needed the newly required current-catalog read; the corrected combined catalog/UI retest also passed 34/34 |
| Full-size SQL replay | All migrations, full archive/catalog restoration, 60 existing catalog checks and 43 new UI database checks passed |
| SQL v2 performance | 107 samples, p50 23.06 ms / p95 169.56 ms on disposable PostgreSQL; no new catalog index |
| Real cloud Auth/API | 33 checks passed with 100 performance samples; own targets/meals, conflict/retry, foreign-owner denials, direct RPC denials, date filters and cross-page consumed totals |
| API performance | Pooled container path p95 881.21 ms, below 1,500 ms. Earlier Windows unpooled run p95 1,927.92 ms failed; an unpooled container run timed out after 20 probes. Failed runs remain separate evidence |
| Production build | Host and Docker production builds passed; local web/API images rebuilt |
| Real production browser | PASS: real login, Home with 50 recipes, search/detail, monthly calendar, Nutrition and logout. First attempt exceeded the 5-second logout wait; 30-second Auth-wait retest passed and cleanup succeeded |
| Static checks | TypeScript, frontend lint and changed Python Ruff checks passed; final diff/document checks recorded in ledger |

The 43 new database checks include 50/100 distinct sorted recipes, full-catalog
facet and normalized nutrient counts, stale bundle rejection, privileged role
denials, 42 local days across DST, more than 100 meals, unknown subtotal versus
total, consumed/recorded date separation, other-owner exclusion, and concurrent
target edits permitting one save and rejecting the stale contender.

Early migration parsing errors, incomplete synthetic session fixtures, missing
browser tooling, ambiguous test locators, dialog focus restoration and integer
query parsing were corrected before final acceptance. None are silently converted
into historical passes. Browser focus/escape/return and roving tab keys are tested.

## Preservation and capacity

Original baseline: one user, four meals, four forecasts; bundle
`1639d148-c0c5-50bb-ac9c-5a205bcdb917`, same source/index/serving pairing and
`serving-label-grams-v1`. Private before/after manifests retain original meal,
forecast and archive digests without exposing rows. Reconcile the final readback
after all disposable accounts were removed: one user, four meals and four forecasts,
matching all original meal/forecast/archive digests and bundle. Goal receipts are zero.
Final measured database size is 294,221,491 bytes; with reserve 394,221,491 bytes,
leaving 5,778,509 bytes below the operating limit.

Before apply: 294,082,227 database bytes. Immediately after: 294,131,379 bytes,
an increase of 49,152 bytes; the empty receipt relation was 16,384 bytes. This plus
the 100,000,000-byte reserve remains below 400,000,000 bytes. Observed WAL counter
increase around apply was 154,559 bytes, including any concurrent background work;
it is not a migration-only attribution or a peak/free-disk measurement.

Health advisories were empty. Security advisories retained existing intentional
deny-all private tables and the pre-existing leaked-password-protection warning.
Provider free-disk/WAL peak headroom is unverified; logical-size and clean-health
checks permit this bounded development change, not public release capacity approval.

## Remaining acceptance boundaries

The ledger has **12 PASS / 66 PARTIAL** across 78 expanded cases. The rows expand
into many variants. Representative automation is not a pass
for every listed variant. The ledger marks partial/unrun observations explicitly,
including manual screen-reader/zoom/virtual-keyboard protocols, exhaustive synthetic
threshold edges and delayed/failure permutations, provider physical headroom,
full Home latency distribution and complete rollback/deployment-interruption rehearsal.
Physical camera acceptance retains its earlier deferral. No public-release or
clinical-certification claim follows from this implementation.

## Rollback and operation

Set the private local `GLYCOLENS_UI_REFRESH_ENABLED=false` and recreate the API to
restore compatible old UI/reads; keep new tables and all user data. Restore prior
local images only if needed; their identifiers are retained privately. Never reset
cloud, drop goals, change bundles, disable admission guards or rewrite saved facts.
Fix forward for schema problems. No push/merge/public deployment was performed.

The user can refresh the local app at http://127.0.0.1:3001. The plan, test catalog,
case ledger and this report remain the implementation handoff.

Graphify code-only AST refresh completed (4,606 nodes/10,447 edges). SQL extraction
was skipped because `tree_sitter_sql` is not installed; SQL source and executable
rehearsal remain authoritative. Semantic document extraction and LLM relabeling
were not run. The handoff is [saved separately](figma-ui-refresh-handoff-2026-11-30.md).
