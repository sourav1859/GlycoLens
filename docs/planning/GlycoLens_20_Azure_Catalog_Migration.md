# Azure gold catalog migration implementation

## November 27: source preserved, product quality guard added

The source export and cloud archive remain unchanged. Follow-up paneer review
found missing fiber evidence and contradictory serving fields already present
in the export. A versioned server guard now blocks 44 previously admitted
products with explicit gram conflicts, leaving 3,738 effective logging products.
It does not fabricate source corrections or waive nutrient evidence. See
[ADR 0027](../decisions/0027-product-serving-quality-guard.md) and the
[quality report](../reports/catalog-serving-quality-2026-11-27.md).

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

## Completed continuation: November 23 local / November 24 UTC

The user confirmed that the current database is the latest and no corrections are
pending, and authorized completion. The validated serving migration is now loaded,
sealed and active: **78 recipes, 2,098 ingredients and 3,370 products**. Source
authority is owner confirmation plus explicit automated exclusions; independent
external nutrition/clinical certification and unrestricted redistribution are not
claimed. [Completion evidence](../reports/catalog-migration-completion-2026-11-23.md)
and [current ledger](../testing/catalog-migration-completion-results.json) supersede
the earlier foundation-only status below. The full private candidate package is
retained; excluded records are not published. Local app: http://127.0.0.1:3000.

Approved execution began November 23, 2026. This supersedes the earlier read-only
hold for migration engineering. Azure remains another project's production system;
all its access is read-only. Publication still requires corrected, reviewed data.
See [actual results](../reports/catalog-migration-validation-2026-11-23.md),
[test ledger](../testing/catalog-migration-results.json),
[ADR 0024](../decisions/0024-reviewed-catalog-release-boundary.md) and
[operator commands](../../scripts/catalog/README.md).

## Acceptance and boundaries

The complete archive must reproduce an exact exported gold snapshot and resolve its dependencies. The serving migration must
preserve nulls/decimal values/bases and attribution evidence, fit the target with
headroom, reject unreviewed records, hide incomplete releases, support retry and
rollback, and leave historical user meals and research datasets intact. An export,
a successful SQL load and an activated usable application catalog are distinct
acceptance steps. No migration count is a nutrition or medical-safety certification.

The source selector is `display_status = 'user_ready'`, not a `user_ready` column.
Select unowned recipes and non-deleted products. Use the explicit 14 gold projections
in `scripts/catalog/specs.py`; no customer/health/pricing tables or bronze/silver
data. Preserve five core nutrient facts, plural lineage identities, recipe profiles,
composition, cuisines/categories and unit/measure dictionaries in the private
package. Do not copy production roles, freeform transformation histories, image
prompts or image binaries. Source write credentials are never persisted by tooling.

## Phase status and exit criteria

| Phase | Implementation / evidence | Current exit status |
|---|---|---|
| 0. Baseline and identity | Source/target identity, TLS/read-only checks, exact cloud guard | Complete; current source approved by user, source still read-only. Azure 16.15; cloud 17.11. SELECT-only replacement remains preferable. |
| 1. Consistent candidate export | One repeatable snapshot, explicit projections, lossless JSONL gzip/checksums | Complete; 774,899 rows / 14 datasets; fresh snapshot 2026-11-24 01:38:37 UTC; all dataset hashes match earlier snapshot. |
| 2. Quality and admission | Owner-confirmed source authority, strict structural/fact/basis/lineage/closure exclusions | Complete for admitted subset: 78 recipes / 2,098 ingredients / 3,370 products. Remaining candidates private/excluded; no external clinical/nutrition certification claimed. |
| 3. Restore and sizing | Full application SQL replay, exact canonical restore, digest/access/typed-meal/freeze/disable/rollback tests | Complete. Local indexed serving relations 8,806,400 bytes; cloud 8,839,168 bytes. Physical provider WAL/disk peak was not directly instrumented. |
| 4. Cloud load | Two versioned migrations, private RLS, service-only RPCs, idempotent batches/sealing | Complete. `20261123215145` and `20261124021019` applied. 5,546 entries in 23 batches; counts/digest/shapes match; hosted synthetic SQL passes and rolls back. |
| 5. Backend serving | Authenticated search/detail/barcode/portion/favorites; authoritative mixed meal preview/save | Complete. Typed servings/grams, immutable provenance, three-decimal final totals, stale/revision/owner checks; real API acceptance passes. |
| 6. Product integration | Search/details, draft/customization, favorites, typed meal persistence, review invalidation and forecast journey | Complete for implemented development scope. 45 frontend tests; 12 desktop/mobile headless Chromium cases; lint/typecheck/build pass. Human/system Chrome acceptance remains separate. |
| 7. Controlled cutover | Activate validated release, real Auth, exact payload samples, totals/ownership/forecast, scoped cleanup | Complete. Active release `e3832799-16e1-522e-98c1-470aded6ba31`; 30 live checks pass; two disposable accounts deleted; existing 1/4/4 account/meal/forecast counts preserved. |
| 8. Complete private cloud archive | User-authorized all-candidate continuation; compact relational restore, all 14 full-download hashes, database/role/immutability checks | Complete: 774,899 rows, including 33,194 recipes / 5,429 ingredients / 11,397 products; serving pointer and original app records unchanged. |

## Implemented release design

Private package format is `glycolens-catalog-jsonl-v1`. JSONL replaces the earlier
proposed CSV package to preserve arrays, null versus empty text, and exact decimal
strings explicitly. The measured JSONL package replaces previous CSV/gzip estimates;
the formats are not interchangeable. Streaming cursors replace proposed source
`COPY TO`; the same repeatable snapshot is used for every dataset. PostgreSQL's
[repeatable-read semantics](https://www.postgresql.org/docs/17/transaction-iso.html)
support this consistency boundary. Interrupted exports have no completed manifest;
restart into a new directory, never mix snapshots.

At the initial serving cutover, the full raw package stayed only in ignored local
storage because the measured generic JSONB archive failed the capacity budget.
The subsequent user-authorized complete cloud archive uses a compact relational
layout in `catalog_source`: all 774,899 exported rows and columns are now in cloud
SQL, including candidates excluded from serving. The validated `catalog` serving
release remains separate. The complete package and manifest also remain local.
This is a complete copy of the 14 selected projections, not a source-schema/role
clone. See ADR 0025 for exact numeric, timestamp, privacy and verification rules.

`catalog.releases`, `catalog.entries` and `catalog.active_release` are outside the
direct app table API. RLS has no browser policies; even service_role lacks direct
schema/table access. Six service-only public RPCs implement begin/import/seal/
activate/search/detail with fixed `pg_catalog` search paths. Server read code
allowlists only search/detail; end users cannot dispatch importer RPCs. This follows
Supabase's guidance to keep privileged keys private and deliberately manage grants
alongside [RLS](https://supabase.com/docs/guides/database/postgres/row-level-security).

Each review binds the exact snapshot, record and recipe profile fingerprint. Four
explicit evidence flags cover identity, reuse rights, nutrient basis and nutrition.
They start false. The completion selector uses the user's current-release and
project-use authorization plus agreeing source facts and explicit automated
exclusions; its manifest identifies this authority and explicitly disclaims
independent external verification. A reviewer must supply canonical values and a nonempty evidence
reference; tooling cannot determine truth or invent approval. Recipe source profiles
and generic facts may disagree. Resolve identity/preparation, calorie units and
authoritative yield from evidence; never blindly divide values or apply 4.184.
Ingredient/product canonical facts require a 100-g basis. Recipes may retain verified
whole-recipe or per-serving facts; per-100-g recipe facts require verified mass.

Canonical source UUIDs and product GTIN-14 identities are preserved. Bad checksums
and canonical GTIN collisions reject admission. No fuzzy entity merge or automatic
GTIN repair occurs. Meal facts may never silently substitute zero for unknown.
Canonical entries require all five finite nonnegative core values; source missing
values remain missing in quarantine. No artificial grams are created for recipes.

Approved release identity is a deterministic UUID5 of the candidate snapshot UUID
and the sorted canonical entry-fingerprint digest. Another reviewed subset or
correction creates another release; retrying identical data reuses the release.
Beginning with conflicting metadata fails, changed rows fail, a duplicate retry
does not duplicate records, and a sealed release is immutable. Sealing independently
recomputes count, per-kind counts and sorted SHA-256 digest inside PostgreSQL.
Activation changes a single release pointer atomically. Rollback selects the prior
retained sealed release; it does not update old meal snapshots. A first release
without a prior pointer must have an explicitly tested disable/fallback procedure
before cutover. No broad catalog deletion or cloud reset is provided.

For selected reviewed batches we use bounded RPCs because private server REST
credentials already exist and native destination database credentials do not.
This is a small-release compatibility path, not a bulk-load throughput claim.
Supabase recommends [COPY for substantial imports](https://supabase.com/docs/guides/database/import-data).
If an approved subset outgrows tested RPC latency, add a guarded native COPY
adapter and rehearse it before using it; do not place native credentials in chat.

## Data findings and first-release scope

The snapshot contains 33,194 recipes, 5,429 ingredients and 11,397 active products.
Its 264,631 recipe lines, 105,862 product lines, 238,988 core fact rows and 70,541
lineage rows are retained privately. Every exported relationship checked by the
validator resolves. Recipe/product ingredient closure is 3,374 ingredients;
all ready ingredients are retained as additional discovery candidates.

The implemented heuristic screen finds 16,399 recipes, 2,820 ingredients and
6,922 products without its structural flags. It checks complete/nonnegative core
facts, fiber versus carbs and a broad energy rule (difference from 4C+4P+9F above
max(50 kcal,35%)), with source-label/yield checks for recipes and GTIN/serving-mass
checks for products. Reason counts overlap. This differs from earlier audit
screens, which used different thresholds and package/composition conditions.
Neither result is a count of verified foods or complete validated recipe closures.

Critical source facts remain: 19,111 profiles are whole-recipe and 14,083 are
per-serving; none has a positive serving mass. There are 1,343 recipes missing core
facts and 299 yield conflicts. 1,706 product GTINs fail validation; 1,625 products
lack a positive serving mass. Most product ingredient lines have no grams, so do
not reconstruct package nutrition from their composition automatically. Prior
audit identified generated/estimated lineage and energy-unit ambiguity. Retaining
the source provenance is mandatory. Source-ready does not close these issues.

Recommended operational pilot: **up to 50 independently reviewed recipes and 100
products, plus their reviewed ingredient closure**. This is a bounded validation
batch, not an assertion that those records are already usable. Select preparation,
cuisine and barcode diversity and include fractional portions. Review quantities,
optional-line treatment and each required ingredient before allowing recipe edits.
After the pilot succeeds, expand toward roughly 1,000 recipes and 3,000 products
if reviewed coverage supports it. The full source population is an upper candidate
pool, not a launch requirement or a promised nutrition-quality yield.

## Size and operational gates

Actual private package: **299,798,835 bytes uncompressed JSONL, 56,639,754 bytes
gzip** (285.91 MiB / 54.02 MiB). This omits image binaries. The restored raw relation
is 510,443,520 bytes including 108,806,144 bytes of indexes; whole isolated database
is 518,461,107 bytes on PostgreSQL 17.12. This is major-compatible rehearsal,
not an exact cloud patch-version replay or full application restore.

Cloud baseline before foundation was 15,455,923 bytes; after foundation it was
15,586,995 bytes. Re-measure before every load. Enforce project operating gate:

```
existing database + measured new canonical serving increment + 100,000,000 growth
<= 400,000,000 bytes
```

SQL also rejects begin/import/seal operations when observed whole database plus
growth exceeds the gate. These checks are an additional brake, not an exact disk
quota reservation; concurrent app growth and an individual batch can consume
physical space. Verify dashboard disk/WAL/index-build peak separately. Do not use
gzip size as a database-size estimate. The raw layout fails this gate by over
225 MB when combined with current cloud baseline and growth. Canonical serving
increment was unmeasured at the foundation checkpoint. The completed continuation
measured the exact cloud indexed serving relations at 8,839,168 bytes; final observed
whole database is 24,565,427 bytes. Budget both old and new releases before retaining
a second real rollback copy. Physical provider WAL/disk peak remains uninstrumented.

## Phase 6 tasks (implemented in the completion continuation)

1. Extend the meal contract to typed catalog references: release/kind/source UUID,
   entry fingerprint, amount and compatible unit. Keep legacy provider-food grams
   supported. Reject stale/unavailable releases; never coerce servings to grams.
2. Implement a server-owned immutable catalog portion snapshot in the same meal
   transaction, preserving workspace/source, revisions, idempotency and account
   deletion. Independent expected versus saved totals must match. Old meals remain
   unchanged after catalog refresh or rollback.
3. Build authenticated search/detail UI over the bounded per-kind cursor API. Add
   empty/error/loading states, basis/yield disclosures and explicit user review.
   Recipe edits must re-resolve valid ingredients/quantities and invalidate previous
   review and forecast; never relabel a saved source recipe after editing.
4. Add favorites as owned release-aware references with stale/deleted handling,
   no write path to canonical catalog. Validate owner isolation and account deletion.
5. Test ingredient and product portions, fractional recipe servings, unknown
   nutrients, ambiguous quantities, concurrent version switch, search pagination,
   barcode leading zeros/collisions and missing/inactive records.
6. Test the full personal and simulation meal-to-forecast journeys, with independent
   displayed/saved totals, immutable provenance, no personal/synthetic crossover,
   keyboard/mobile/Chrome review and existing model capability disclosures.

## Cutover and recovery procedure

Prepare source-bound review forms with `scripts.catalog.review`; collect independent
evidence, compile the review and rehearse the exact subset. Preserve package plus
review and receipts privately with restricted access and a separate controlled
backup; local `.cache` alone is not durable retention. Retention/rights sign-off is
still required before cloud publication.

Run dry-run importer first, confirm exact target/project, expected counts/digest,
canonical size and physical capacity. Then import/seal without `--activate`. Recheck
cloud counts/digest/grants and complete Phase 6 acceptance on a controlled pilot
path. `--activate` is an explicit operator action after those exits, not a default.
Measure query latency, imported sizes and write growth; monitor errors and portion
disagreements. On failure use prior sealed release or tested unavailable/fallback
behavior, preserve evidence and investigate; never patch a sealed release in place.

The earlier foundation checkpoint stopped before publication. The subsequent owner
confirmation, strict source-fact/closure selection, exact restore, UI integration,
hosted/live checks and controlled activation are recorded in the completion report.
Source writes, broad cleanup, public deployment, independent clinical validation and
human system-Chrome acceptance remain unclaimed. Excluded rows require usable
evidence before expansion; overall approval never turns missing nutrients into zero.
