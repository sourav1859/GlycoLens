# Full catalog application integration: November 24, 2026

The implementation and controlled development cutover are active. All **50,020
migrated food entities** are discoverable through authenticated GlycoLens screens.
Meal logging remains limited to supported nutrition and portions. The detailed
48-case acceptance matrix is **partial**: passing engineering checks do not establish
human browser review or provider physical storage observation. The ledger records
**45 PASS / 3 PARTIAL**, with no unexpected final failures.

| Entity | Browse and source details | Meal logging | Additional logging entries |
|---|---:|---:|---:|
| Recipes | 33,194 | 16,376 | 16,298 |
| Products | 11,397 | 3,782 | 412 |
| Ingredients | 5,429 | 2,098 | 0 |
| Total | 50,020 | 22,256 | 16,710 |

Recipes with sufficient whole-recipe nutrition no longer need editable ingredient
composition to support serving-based logging. All admitted recipes in this snapshot
use `per_recipe` facts; portions divide by their supported yield once. The original
78 recipes retain editable ingredient closure. Another 412 products support name
selection and measured grams without a usable barcode. Invalid or ambiguous
identifiers are never repaired. The other 27,764 entities remain useful for source
discovery and favorites, with unavailable calculation actions explained.

## Delivered phases

| Phase | Engineering outcome | Evidence and limit |
|---|---|---|
| 0: Baseline | Exact cloud target, frozen package, counts, storage and existing-user hashes recorded | Private baseline and compiler receipts; no additional Azure access |
| 1: Contracts | Separate discovery, canonical, favorite and customized-batch contracts; versioned reasons and signed cursors | Applicable Python/contract checks; generated OpenAPI |
| 2: Database | Private indexed search, paged archive details, immutable sealing, atomic paired activation and owned favorites | Full-size PostgreSQL replay and 60 database checks |
| 3: Application | Search/details/favorites, action controls, catalog-first scan, explicit provider fallback and customized batches in both workspaces | 58 frontend unit tests; 30 desktop/mobile journeys across the final scoped runs |
| 4: Rehearsal | Full source restore, both retained serving releases, shared discovery index, concurrency, retry and rollback exercised | SQL p95 228.21 ms over 120 probes; exact capacity measurement; fixture Auth is not managed Auth |
| 5: Cloud development | Additive migration applied; browse-only bundle checked first, expanded logging bundle then activated | 28 browse-stage and 46 distinct expanded-stage real Auth/API checks passed across scoped runs; each API run created/deleted only two disposable users; six real production-browser checks used one additional run-owned account |
| 6: Handoff | Runtime rebuilt, evidence reconciled, recovery commands and documentation updated | Engineering handoff delivered; complete 48-case acceptance remains open as recorded in the ledger |

## Cloud identity and integrity

Dedicated development project: `ecynkzptuslkuhjikzfc`.

- Source snapshot: `7572632e-aac2-4647-8588-cd7dd878e5a3`.
- Source package fingerprint: `acedbc9ff3312ab3de51f1b55be68789502bcb4048169c4aedabd1ead8e0bdf9`.
- Shared discovery index: `d426ecd9-20a2-576d-8990-ae6efc50020e`.
- Discovery digest: `94558509a1db64d33c59f20b969d3b81b6e804326b04c24adea933cbf16aa595`.
- Active serving release: `a0d66e1e-5ac6-5a14-a3d4-66d77d312795`.
- Active bundle: `1639d148-c0c5-50bb-ac9c-5a205bcdb917`.
- Retained browse-only rollback bundle: `b686b361-5c60-595d-830e-4adb28fde8cd`,
  paired with original serving release `e3832799-16e1-522e-98c1-470aded6ba31`.
- Applied migration: `20261124235828_full_catalog_discovery.sql`, SHA-256
  `38616f3d5683d59d4c0099d1428ddf5c34bb682da8f4b830342cf9433fed4d16`.

The archive remains complete and immutable: 774,899 rows across the same 14 selected
gold projections. This implementation uses that archive; it does not clone other
Azure schemas or establish replication. New canonical entries omit duplicated display
instructions; full source instructions remain available through discovery. All original
5,546 canonical payloads are retained without changing their facts or fingerprints.

Post-cutover readback matched the baseline: **1 original user, 4 meals, 4 forecasts**.
The user-ID digest and full meal/forecast row digests were identical. Disposable
acceptance users and their owned data were removed; both live receipts report zero
cleanup errors. No existing health record was used as a test fixture.

## What the application now does

The local production build runs at **http://127.0.0.1:3001**, with its API on port
8000 and managed Supabase for database/Auth. The unrelated application on port 3000
was left running. Sign in and open Search to browse recipes, products or ingredients;
the empty query supports browsing. Cuisine/category filters and bounded next pages
are available. Source details include available facts, instructions, ingredient lines,
metadata, attribution and reasons for unsupported actions. Missing facts remain unknown.

Favorites support source-discovery and legacy canonical targets with owner isolation.
Personal and `/demo` links retain the correct workspace. A valid product scan checks
the catalog first; genuine absence or a visible outage can offer a separately labeled,
explicit provider request. No paid provider/model extraction call was needed here.

Customized recipes record whole-batch ingredient grams, inclusion decisions, batch
yield and consumed servings. The server validates the parent and ingredient identities,
recalculates from ingredients and freezes provenance. For example, 40 g in a batch
yielding four servings, with 1.5 servings consumed, becomes 15 g once. At 200 kcal
per 100 g this is 30 kcal. Editing quantities or yield invalidates the review before save.
Save/revision/cancel/export and a real simulation-to-Chronos transport were exercised.

## Measurements and validation

| Measurement/check | Observed result |
|---|---|
| Logical cloud database after cleanup | 293,975,731 bytes, approximately 294 decimal MB |
| Cloud plus 100,000,000-byte growth reserve | 393,975,731 bytes; below the 400,000,000-byte operating limit |
| Exact full-size rehearsal increment | 58,892,288 bytes |
| Rehearsal catalog/discovery relation sizes | 35,504,128 / 31,760,384 bytes |
| SQL search probe p95 | 228.21 ms; 120 warm probe sets, 12 filtered reads, 18 details and 60 subsequent-page reads; budget 250 ms |
| Real ordinary catalog API p95 | 1,352.10 ms; 100 probes; budget 1,500 ms |
| Applicable Python regression set | 220 passed; two unchanged native LightGBM modules excluded because the lightweight test environment lacks NumPy |
| Frontend | 58 Vitest tests passed; typecheck, lint and production container build passed |
| Headless catalog browser cases | 30 distinct desktop/mobile cases passed across scoped runs, including original catalog/logout regressions; test-selector/fixture errors were corrected before final passes |
| Full-size database adversarial checks | 60 passed, plus existing typed meal SQL acceptance replay; four ANALYZE/BUFFERS query plans captured |
| Real managed Auth/API | 28 browse-stage and 46 distinct expanded-stage checks across runs passed; six real production-browser checks passed; scoped cleanup succeeded |

Added checks prove customized meals contribute zero while planned, exact totals
once when eaten and zero after cancellation. A second account cannot inherit the
first account's structured draft. The source has no ingredient common-name values;
synthetic compiler tests cover aliases, while actual product brands are searchable.

The earlier parallel typecheck saw a partially written Next.js generated type file
while the browser dev server was running. Rechecking after that server stopped passed;
the production container build independently passed TypeScript. No application type
error was suppressed. No model accuracy, training or clinical claim follows from the
transport smoke or any of these engineering tests.

Private reproducible receipts are under `.cache/catalog-full-app/`: `baseline.json`,
`compiled.json`, `rehearsal.json`, `cloud-browse.json`, `live-browse.json`,
`cloud-expanded.json`, `live-expanded.json`, `live-nutrition-states.json`,
`live-browser.json`, `rehearsal-final.json` and `post-cutover-final.json`. An induced
acceptance failure restored the prior bundle; `recovery-failure.json` is an expected
failure receipt and `restored-expanded.json` proves return to expanded logging.
Food rows, credentials and authentication traces stay out of public documentation.
Use the [actual case ledger](../testing/catalog-full-app-results.json) for per-case
coverage and unexecuted variants; aggregate test counts are not 48 complete case passes.

## Recovery and remaining acceptance

Use the guarded commands in [the catalog operator guide](../../scripts/catalog/README.md).
Rollback switches the active bundle to the retained first pair atomically; it does
not delete source data, new meals or favorites. Set the full-catalog feature flag off
and recreate the API only if the previous UI/API mode is needed. Do not invoke the
legacy serving-only activation path while a discovery bundle is active. Both releases
and private artifacts remain available for review and idempotent re-import.

The following limits remain explicit:

- The ledger retains FC37/FC46 human review and FC48 provider physical-headroom
  observations as partial until their specific evidence exists. This report does not close full Plan 21
  acceptance or the original webapp/course milestone ledgers.
- Automated Chromium and agent screenshot inspection do not establish human system
  Chrome, complete keyboard/screen-reader, camera or manual UX acceptance. System
  Chrome launch returned EACCES; the required Windows computer-use runtime was
  unavailable. That restriction was not bypassed.
- Logical size and completed index builds are observed. Managed provider physical
  disk/WAL peak headroom was not observable through the available tools. The remaining
  reserve-adjusted logical margin is about 6 MB; remeasure before retaining another
  full index/release or running large simulations. No paid upgrade was made.
- The pre-existing Auth leaked-password-protection advisory remains. The 27
  policy-free RLS tables are deliberately private, with browser privileges denied;
  four are new discovery tables. See [Supabase password protection guidance](https://supabase.com/docs/guides/auth/password-security#password-strength-and-leaked-password-protection).
- Owner confirmation of the latest source remains the authority. Source reuse and
  automatic plausibility checks are not independent nutrition, allergy or clinical
  certification. Coarse exclusion reasons describe failed or unassessable checks,
  not proof that missing facts are physically impossible.
- No public deployment, Git push, off-device disaster-recovery proof, model change,
  Azure write or real-user data migration was performed in this integration step.

Plans 00/01/03/04/06/08/17/20/21, ADR 0026, README, the test catalog/ledger and
operator documentation are synchronized. Plan 09 was reviewed with no formal scope
change. Research/model Plans 02/05/10–18 remain unchanged; Plan 19 workspace isolation
is retained as a regression boundary rather than a new model or clock decision.

A second ignored local copy of compiled artifacts and actual receipts, with a
SHA-256 manifest, is retained under `artifacts/catalog/2026-11-24-full-app`. It is
not off-device backup or provider disaster-recovery proof. The final code graph
refresh is local AST extraction; document semantic extraction is not authorized.
