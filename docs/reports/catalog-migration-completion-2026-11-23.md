# Catalog migration completed for the validated serving subset

**Follow-up:** the subsequent [complete cloud archive](catalog-full-cloud-archive-2026-11-23.md)
now stores all 33,194 recipes, 5,429 ingredients and 11,397 products plus all 14
exported datasets in private cloud SQL. This report describes the earlier validated
serving cutover; its local-only archive and whole-database size statements are
historical. The validated serving release and its results remain unchanged.

Completed November 23, 2026, America/New_York (November 24 UTC). The user confirmed
that the current Azure database is the latest release and no corrections are pending,
and authorized completing the migration. This resolves the earlier correction hold.
Source authority is **the owner-confirmed release plus explicit automated exclusions**;
independent laboratory nutrition, clinical accuracy and external license certification
are not claimed. Project-use migration authorization is not a claim of unrestricted
public redistribution rights.

The validated catalog is loaded, sealed and active in the dedicated GlycoLens
Supabase project. The updated local app is healthy at **http://127.0.0.1:3000**.
Source Azure remains untouched. This completes the catalog migration engineering
and controlled development cutover, not every broader M3/public-hosting acceptance
gate. [Plan 20](../planning/GlycoLens_20_Azure_Catalog_Migration.md),
[actual results](../testing/catalog-migration-completion-results.json) and
[operator runbook](../../scripts/catalog/README.md) provide implementation details.
The earlier [foundation checkpoint](catalog-migration-validation-2026-11-23.md)
remains historical.

## What is active

| Entity | Source-ready candidates | Active validated records | Excluded from serving |
|---|---:|---:|---:|
| Recipes | 33,194 | **78** | 33,116 |
| Ingredients | 5,429 | **2,098** | 3,331 |
| Products | 11,397 | **3,370** | 8,027 |
| Total entities | 50,020 | **5,546** | 44,474 |

The entire selected 14-dataset candidate/evidence package remains private:
774,899 rows, 299,798,835 bytes JSONL / 56,639,754 bytes gzip. Cloud SQL contains
the compact canonical serving subset and release metadata, not every source table
or excluded record. This distinction is intentional; 33,194 recipes were not all
published. The initial recipe target of up to 50 is exceeded, with all 78 passing
the stricter closure rules. Recipe expansion toward 1,000 is not justified by the
current strict screen; it needs additional usable ingredient/fact coverage, not
copying missing nutrients as zero. Product coverage exceeds the suggested 3,000.

Fresh source snapshot: `7572632e-aac2-4647-8588-cd7dd878e5a3`,
**2026-11-24 01:38:37.033260 UTC**. Every one of the 14 compressed dataset hashes
matches the earlier snapshot. Source PostgreSQL is 16.15, TLS enabled and transaction
read-only `on`. The write-capable provided account was used only under the explicit
read-only-session exception. No source writes, roles, customer/health tables or
non-gold application data were copied or changed.

## Why the usable recipe count is small

Whole-profile completeness alone is insufficient for the agreed editable recipe
scope. Each admitted recipe must have consistent profile/fact values, valid yield,
positive quantified ingredient lines and an entirely admitted ingredient closure.
Generated/estimated lineage is excluded. Many recipe profiles that passed the
earlier broad screen depend on ingredients without usable fiber/core facts or with
ambiguous evidence. They are excluded rather than silently treated as complete.

The selector also excludes missing/negative/nonfinite core values, fiber greater
than carbohydrate, broad energy inconsistencies, conflicting or duplicate/ambiguous
core fact authority, invalid GTIN checksums, missing serving mass, servings exceeding
package mass, and physically implausible normalized densities. Ingredient facts
must explicitly declare per-100-g basis; recipe fact bases must match their profile.
All admitted entities have one retained agreeing fact per core nutrient. The final
unit audit found exactly 5,546 `kcal` energy facts and 5,546 `g` facts for each of
carbohydrate, protein, fat and fiber. Exclusion reason counts overlap and are
recorded in the ledger; they are not disjoint percentages or clinical judgments.

**Product basis correction:** source product core fact rows declare `serving` or
`per_serving`; their summary values must not automatically be treated as per 100 g.
The selected product values are normalized as `source_value * 100 / serving_size_g`.
This happens once during canonical compilation. Later gram portions scale those
per-100-g values once. A broad physical-density screen follows conversion. Ambiguous
fact basis/value conflicts remain excluded. Source labels remain the declared
authority; this is not independent confirmation of every package label.

All original candidate rows, raw profile/fact evidence and lineage remain in the
private package for investigation. No blanket calorie conversion, fuzzy identity
merge, barcode repair, inferred recipe mass or LLM nutrition repair was performed.

## Serving design and application behavior

Active release: `e3832799-16e1-522e-98c1-470aded6ba31`.
Candidate package fingerprint:
`acedbc9ff3312ab3de51f1b55be68789502bcb4048169c4aedabd1ead8e0bdf9`.
Sorted canonical entry digest:
`a925553e598aa0739e6cb65972ec271b50cff7c9782c816cc970193a046dacf3`.
The serving-release UUID is derived from the snapshot and canonical digest; changes
create another immutable release. Imported counts, shape checks and digest agree
with the frozen compiler output. Fifteen real cloud payload samples (five per kind)
also match the full canonical payloads after removal of private evidence fields.

Cloud migrations are versioned as `20261123215145_catalog_release_foundation` and
`20261124021019_catalog_meal_integration`. The latter was created through the CLI,
rehearsed and its filename reconciled to the actual hosted migration version.
Private catalog tables remain inaccessible directly to browser roles. Privileged
RPCs are service-only; owner fields are overwritten from verified sessions.
Favorites add owned RLS/session-gated reads, server writes, bounded pagination,
stale-release handling, export and account-deletion cascade.

Search now supports per-kind prefix lookup, bounded pagination, barcode lookup and
source details/attribution. Recipe/product detail pages support versioned links.
Recipes can enter a meal as servings; ingredients/products use reviewed grams.
Recipe customization creates an ingredient draft using admitted ingredient facts;
all listed lines, including optional ones, are initially included. Users can change
or remove them and must recalculate/review. It does not mutate the source recipe
or continue using the original profile totals after ingredient changes.

The composer obtains authoritative totals from `/meals/preview`; saving compares
those displayed totals inside the same database transaction. Any edit invalidates
review and the request key. Whole-recipe nutrition divides by verified yield once;
per-serving nutrition multiplies once. PostgreSQL computes with numeric values and
rounds final meal totals to three decimals, matching stored columns. Unknown legacy
provider nutrients propagate as unknown. Mixed provider/catalog meals are supported.

Catalog portions save an immutable entry/release/fingerprint/basis/amount/unit snapshot
inside meal provenance, separate from legacy `food_snapshots`. No recipe grams are
invented. Older meals remain readable; revising an owned meal may reuse its frozen
facts after catalog deactivation, while a new meal cannot use an inactive release.
Idempotency, revision checks, personal/simulation boundaries and account cleanup
remain enforced. Existing model selection and research datasets are unchanged.

## Measured capacity and recovery

| Measurement | Bytes |
|---|---:|
| Earlier full raw JSONB evidence archive, indexed | 510,443,520 |
| Exact canonical local catalog relations, indexed | 8,806,400 |
| Whole isolated database increment for canonical load | 9,043,968 |
| Actual cloud catalog relations, indexed | **8,839,168** |
| Cloud whole database after import | 24,491,699 |
| Cloud whole database after live acceptance/cleanup | **24,565,427** |
| Frozen compressed canonical payload file | 944,684 |

The final observed database plus the 100,000,000-byte growth reserve is
124,565,427 bytes, below the 400,000,000-byte project operating target. The raw
510 MB layout still fails that design budget and is not loaded. The canonical
load used 23 bounded batches of at most 250 rows; no second full raw cloud staging
copy was needed. Provider physical-disk/WAL peak was not directly instrumented;
these values measure PostgreSQL database/relation occupancy, not total disk quota.

All application migrations were replayed against one disposable PostgreSQL 17.6
process with the cached vector extension; Auth claims/session tables were fixtures.
This was not a local Supabase stack or an exact cloud 17.11 patch replay. Real
hosted SQL and real Auth/API checks supplement that local rehearsal. The isolated
container was removed. Earlier foundation PostgreSQL 17.12 evidence remains dated.

The source package/review/receipts are under ignored `.cache/catalog-releases/2026-11-23-final`;
a separate local copy is under ignored `artifacts/catalog/2026-11-23-final`.
Exact canonical payloads, compressed-file checksum, release receipt and compiler
hashes are frozen in `canonical-entries.jsonl.gz` / `canonical-manifest.json`.
This protects the working package from routine cache cleanup; it is not an
independently verified off-device backup or a provider restore guarantee.

Rollback/disable was tested in isolated PostgreSQL and in a real hosted synthetic
subtransaction that rolled back all fixtures. A service-only expected-release
deactivation RPC supports first-release fallback to an empty catalog; reactivation
selects a retained sealed release. Historical meal snapshots remain intact. The
live harness also disables only its own newly activated release on failure.

## Actual verification

| Layer | Actual result |
|---|---|
| Relevant Python API/contracts/account/workspace/meal regressions | 133 PASS |
| Additional source-confirmation/density boundary cases | 5 PASS; **138 Python passes total** |
| Frontend Vitest | **45 PASS** across 13 files |
| ESLint, TypeScript, production frontend build, Ruff and API snapshot | PASS |
| Desktop/mobile browser catalog and affected meal journeys | **12 PASS** in pinned headless Chromium; synthetic network fixtures |
| System Chrome | Launch denied with EACCES; not a Chrome/manual acceptance pass |
| Full application migration replay and exact canonical restore/seal | PASS; 5,546 entries and exact digest |
| Hosted typed SQL acceptance | PASS, all synthetic mutations rolled back |
| Real Auth/API acceptance | **30 checks PASS**, including 15 full payload samples |
| Real catalog meal to default Chronos | PASS: 24 ordered forecast points through +120 minutes; transport/persistence smoke only |
| Hosted server read / anonymous RPC denied | PASS after activation |
| Source changes / paid provider calls / public deployment | None |

Live acceptance covered an independent fractional-serving oracle; displayed versus
saved totals; no artificial grams; stale-fingerprint rejection; favorite and meal
owner isolation; idempotent retries; revision/cancel; canonical barcode; personal/
simulation separation; and the selected real pretrained forecast path. Two disposable
Auth accounts were created and deleted. Final counts match the baseline exactly:
**1 existing app account, 4 existing meals, 4 existing forecasts**, zero test favorites,
zero pending source-file cleanup records. No unrelated cleanup or existing health
record rewrite occurred. The Chronos smoke does not establish representative
nutrition/forecast accuracy or close its previously failed meal-response capability
gate; all research/education limitations remain.

One component test initially returned its mock from a `beforeEach` hook, causing
Vitest to call it as teardown; the hook was corrected and all 45 tests pass. Other
rehearsal fixes included explicit fixture session/role prerequisites and a SQL
loop-variable collision; these were fixed before hosted integration apply.

The post-change security advisor reports no new warnings. Seven no-policy INFO
items are intentional private default-deny tables. The existing disabled leaked-
password protection warning remains an Auth/public-release follow-up; settings
were not changed as part of migration. [Supabase remediation guidance](https://supabase.com/docs/guides/auth/password-security#password-strength-and-leaked-password-protection).

Final review: Git diff whitespace and migration documentation links pass; 672 Git
candidates have zero private-file/credential findings and no missing container-image
exclusions. The separate local backup's compressed checksum, all 5,546 record
fingerprints, canonical digest and compiler hashes verify. Code-only Graphify update
completed (4,125 nodes / 8,958 edges / 340 communities). SQL AST support was missing,
so SQL was reviewed directly and executed in isolated/hosted PostgreSQL. No semantic
document extraction or model-based community relabeling was run. The final cloud
check confirms browser schema/portion/privileged-preview access is denied, the
validated release stays active, original app counts remain 1/4/4 and cleanup queue
is empty. Both local containers are healthy. No Git commit or push was performed.

## Remaining boundaries

The validated serving migration and local integration are complete. Excluded source
records remain excluded and preserved privately; they require usable evidence before
a future catalog expansion. Human Chrome/device review, off-device backup/provider
restore assurance, unrestricted redistribution review, VPS/domain/public deployment
and broader M3/clinical/model-accuracy acceptance are not implied by this cutover.
Source-ready tags remain distinct from validated admission. No credentials, private
food rows or test-account identifiers are committed in this report or ledger.
