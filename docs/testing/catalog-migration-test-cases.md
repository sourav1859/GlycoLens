# Catalog migration test traceability

## Completed continuation

The user confirmed current-source readiness. The active validated subset and
current [completion report](../reports/catalog-migration-completion-2026-11-23.md) /
[ledger](catalog-migration-completion-results.json) supersede the earlier foundation
statuses below. Totals: 138 relevant Python passes (133 integration/regression plus
5 selection boundary cases), 45 Vitest passes, 12 desktop/mobile headless Chromium
passes, 30 real Auth/API checks and hosted typed-meal SQL acceptance. Canonical
restore/count/digest and three-decimal displayed/saved totals pass. These are not
independent nutrition, clinical or human Chrome acceptance results.

| Acceptance case | Completion outcome |
|---|---|
| CM-A01 | Owner confirmed latest source and authorized project use; exact source facts/bases/lineage screened. Independent external nutrition/license certification is not claimed. |
| CM-A02 | PASS for 78 admitted recipes: quantified lines and admitted ingredient closure; optional lines explicit in customized drafts. |
| CM-A03 | Indexed canonical restore/cloud budget PASS. Physical provider WAL peak NOT_RUN; only one real release retained. |
| CM-A04 | PASS: 5,546 entries, exact digest/shapes/counts, 15 full real cloud payload samples; unit audit all kcal/g. |
| CM-A05 | Owned favorite/meal isolation, barcode and HTTP/UI states PASS. Per-kind pagination implemented; admitted source UUIDs all distinct. |
| CM-A06 | PASS: typed and mixed snapshot SQL, independent live fractional oracle, displayed/saved totals and unknown legacy nutrients. |
| CM-A07 | Review invalidation and freeze-after-disable/rollback PASS in browser and local/hosted SQL; actual meal revision/cancel PASS. |
| CM-A08 | Real API personal/simulation partition and catalog-to-Chronos transport PASS; original record counts unchanged. |
| CM-A09 | Real backend/Chronos transport PASS and fixture desktop/mobile journeys PASS. System Chrome denied EACCES; no human/device sign-off. |
| CM-A10 | Hosted/local synthetic first-release disable/re-enable and rollback PASS. Frozen canonical/source payloads retained privately. |
| CM-A11 | Separate ignored local backup and checksums PASS. Off-device/provider restore and unrestricted redistribution assurance not claimed. |
| CM-A12 | 45 Vitest, lint/typecheck/production build, 12 responsive headless browser cases PASS. Human Chrome/zoom/device review remains separate. |

Additional runners: `backend/tests/test_catalog_meals.py`,
`tests/quality/test_catalog_selection.py`, `tests/sql/catalog_typed_meal_acceptance.sql`,
`frontend/src/lib/catalog.test.ts`, `frontend/src/features/catalog/CatalogBrowser.test.tsx`,
`frontend/e2e/catalog.spec.ts`, and `scripts.catalog.rehearse_serving` /
`scripts.catalog.acceptance`. The earlier cases/results below remain historical.

Actual November 23 outcomes are in [the result ledger](catalog-migration-results.json)
and [validation report](../reports/catalog-migration-validation-2026-11-23.md).
Planned acceptance below is not counted in passing tests.

| Cases / runner | Independent expected result | Observed |
|---|---|---|
| `test_catalog_contracts.py`: invalid numeric inputs, precision and zero (8 cases) | Reject null/bool/negative/nonfinite; preserve exact decimal and actual zero | PASS |
| GTIN canonical identity (1) | UPC/GTIN-14 equivalents canonicalize; wrong checksum rejected | PASS |
| Three basis/portion cases | Whole recipe 800 kcal / 4 * 1.5 = 300; per serving 800 * 1.5 = 1200; per 100g 800 * 25/100 = 200; incompatible cups rejected | PASS |
| Unknown nutrients and readiness/review binding (3) | Missing remains unknown; ready alone insufficient; changed source/rejected rights cannot compile | PASS |
| `test_catalog_package.py` (9) | Empty review cannot import; tamper/traversal/orphan/schema drift fail; both unit/measure ingredient dependencies checked; identical reviewed content stable; changed canonical facts new release; exact decimal/null/array round trip | PASS |
| `test_catalog_api.py` (16) | Authentication required; bounded queries; empty state; independent 300-kcal preview; six invalid amounts rejected; stale hash 409; recipe grams 422; client nutrients forbidden; removed entry 404 | PASS |
| Existing food/meal/cloud guards (35) | Existing provider behavior, meal lifecycle and approved-target boundaries preserved | PASS |
| `catalog_frontend_checks.mjs` (12) | Actual helper rejects missing/nonfinite/zero/negative basis; correct fraction, unknown/zero handling and invalid quantities | PASS, native Node only |
| `scripts.catalog.rehearse` (24) | Empty/conflicting/incomplete releases rejected; draft hidden; invalid facts rejected; identical retry no duplicates; seal checks exact count/digest; sealed rows immutable; atomic activation/rollback; anon/auth/server direct access denied; only server RPC permitted | PASS, plain PostgreSQL 17.12 |
| Entire real package | All hashes/counts/projections and checked dependencies agree; all 14 restored dataset counts equal manifest | PASS |
| `tests/sql/catalog_release_acceptance.sql` | Real hosted functions reconcile, retry, activate, read and reject mutation; entire synthetic test rolls back, leaving no rows | PASS, cloud PG17.11 |
| `scripts.catalog.cloud_check` | Hosted REST server read permitted; anonymous denied; zero writes | PASS |
| Empty source review, importer CLI | Reject before cloud begin/import; zero admitted records | PASS (correct block) |

## Remaining acceptance cases

| ID | Required expected result | Current status |
|---|---|---|
| CM-A01 | Each admitted source identity/preparation, rights, basis, yield and five nutrients supported by independent evidence | BLOCKED: no reviewed set |
| CM-A02 | Recipe required ingredient closure and quantities validated; optional lines handled explicitly; no unsupported composition reconstruction | BLOCKED: per-record review |
| CM-A03 | Exact canonical restore and indexed size meet operating budget; disk/WAL/staging peak and old/new-release coexistence measured | NOT_RUN |
| CM-A04 | Hosted real subset counts/hash/value samples match frozen review/package; invalid GTIN/collision/deleted records absent | BLOCKED: no admitted records |
| CM-A05 | Real user owner/isolation, pagination, barcode lookup, loading/empty/error and favorites behavior | NOT_RUN; product integration unfinished |
| CM-A06 | Typed catalog portion saved atomically; displayed and persisted totals match independent oracle; unknowns remain unknown | NOT_RUN; typed saving unfinished |
| CM-A07 | Recipe edits invalidate review; new yield applied once; old meals retain release and nutrient snapshots after refresh/deletion/rollback | NOT_RUN |
| CM-A08 | Personal and virtual workspace drafts/history/totals remain separate; existing forecast inputs immutable | NOT_RUN for catalog path |
| CM-A09 | Full catalog meal-to-forecast journey, failures and model limitations visible in desktop/mobile Chrome | NOT_RUN |
| CM-A10 | First-release disable/fallback, refresh interruption and rollback verified with retained package under capacity budget | PARTIAL: synthetic retained-release rollback passes; real/first-release procedure open |
| CM-A11 | Controlled private backup, access and retention/rights sign-off available | NOT_RUN |
| CM-A12 | Full frontend Vitest/typecheck/build plus human keyboard/zoom/mobile acceptance | NOT_RUN |
