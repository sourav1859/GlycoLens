# Catalog migration foundation: actual validation, November 23, 2026

This is the earlier foundation checkpoint. The user subsequently confirmed the
current source is latest with no corrections pending and authorized completion.
[Completion evidence](catalog-migration-completion-2026-11-23.md) records the
loaded/active validated subset, actual capacity, UI/typed meal integration and
real Auth/API/Chronos acceptance. Zero-entry and blocked statements below remain
historical, not the current cloud state.

The user authorized implementation after the read-only investigation. The private
candidate snapshot and migration foundation are implemented and tested; the
usable catalog migration is **not complete**. Zero actual source candidates have
been loaded into cloud, and no active release exists. Independent source review,
canonical serving-size measurement, typed meal integration and application
acceptance remain gates. See [Plan 20](../planning/GlycoLens_20_Azure_Catalog_Migration.md),
[machine-readable results](../testing/catalog-migration-results.json) and
[test traceability](../testing/catalog-migration-test-cases.md).

## Changes delivered

- Explicit, source-guarded gold export with TLS, default/session read-only mode,
  one repeatable snapshot, streaming cursors, deterministic JSONL gzip, per-file
  hashes, counts and a completed manifest written only on success.
- Private package validator and dependency checks; structural quarantine reasons;
  source-bound review forms with flags initially false; reviewed canonical compiler.
- Content-derived immutable release identities; dry-run importer; exact cloud URL/
  project guard; bounded 250-row idempotent batches; SQL shape/count/digest checks,
  capacity brakes, seal and atomic active-release switch/rollback.
- Private cloud `catalog` schema and service-only RPCs. Existing app tables, foods,
  meals, workspace rules and research model defaults are unchanged.
- Authenticated bounded search, detail and Decimal portion-preview API. Whole-recipe
  values divide once by verified yield; per-serving values multiply once by servings;
  gram portions require verified per-100-g facts. Stale fingerprints and incompatible
  units are rejected. This is preview, not catalog meal-save integration.
- Frontend `isFood` rejects absent/nonfinite/nonpositive nutrient basis. This fixes
  two cases demonstrated failing in the read-only investigation. Existing Vitest
  tests were extended; actual helper checks ran separately through Node type stripping.

## Source snapshot and quality

Snapshot: **2026-11-23 21:44:40.638428 UTC**, release
`df474e00-61a9-44d1-b504-eb56156d82f3`, package fingerprint
`9504bcc3e7c9123ffd4d04e714d7a2008e9f8887c74bd640dc12ecd666ebe5d3`.
Azure PostgreSQL 16.15 over TLS; read-only mode was `on`. The provided account is
write-capable, so the explicit read-only-session exception was used. No source
writes occurred. A future SELECT-only account is preferable. Credentials are not
included in the package, code or tracked results.

| Dataset | Exported / restored rows |
|---|---:|
| Recipes | 33,194 |
| Recipe ingredients | 264,631 |
| Recipe nutrition profiles | 33,194 |
| Ingredients | 5,429 |
| Products | 11,397 |
| Product ingredients | 105,862 |
| Core nutrition facts | 238,988 |
| Data lineage | 70,541 |
| Cuisines | 25 |
| Nutrient definitions | 122 |
| Product categories | 16 |
| Product category mappings | 11,397 |
| Unit conversions | 26 |
| Active ingredient measures | 77 |
| **Total** | **774,899** |

Every compressed/uncompressed checksum, projection and count verified, and the
validator found no duplicate primary identities or orphan references among its
checked composition/profile/cuisine/category/fact/lineage relationships. This is
package integrity, not per-field food correctness or full source-schema validation.
All tables restored with matching counts in a disposable local PostgreSQL database.

| Entity | Candidates | No implemented structural flags | Independently approved |
|---|---:|---:|---:|
| Recipe | 33,194 | 16,399 | 0 |
| Ingredient | 5,429 | 2,820 | 0 |
| Product | 11,397 | 6,922 | 0 |

The screen reports overlapping reasons. Recipes: 14,088 source-label review flags,
1,343 missing nutrients, 299 yield conflicts, 1,203 broad energy flags and 20
fiber/carbohydrate flags. Products: 1,706 invalid GTINs, 1,625 invalid/missing serving
masses, 657 missing-nutrient records, 1,138 broad energy flags and 35 fiber/carbohydrate
flags. Ingredient flags include 2,567 missing nutrients, six invalid nutrients,
34 energy and eight fiber/carbohydrate flags. Definitions/thresholds are in Plan 20.
These results differ from earlier audit screens and must not be combined as if
they measured the same admission rule. Recipe composition closure is not certified
by a good top-level profile.

## Measured sizes and deployment decision

| Measurement | Bytes |
|---|---:|
| Complete private JSONL, uncompressed | 299,798,835 |
| Complete private gzip package | 56,639,754 |
| Restored raw JSONB relation including indexes | 510,443,520 |
| Of that relation, indexes | 108,806,144 |
| Whole isolated rehearsal database | 518,461,107 |
| Cloud baseline before foundation | 15,455,923 |
| Cloud after foundation, before rolled-back synthetic tests | 15,586,995 |

The raw archive exceeds the 400,000,000-byte project operating gate when combined
with cloud baseline and 100,000,000-byte application-growth reserve. Keep it in
private storage. The tested raw JSONB layout is not a compact normalized serving
measurement; this does not invalidate every alternative layout. The exact reviewed
canonical subset still needs restore/index/latency and physical disk/WAL measurement.
Old CSV estimates remain historical. Do not substitute compressed package size
for database occupancy or treat database size as total physical disk usage.

Rehearsal used `postgres:17-alpine`, PostgreSQL 17.12, image digest
`sha256:f9cf3e1f0066f0eb0c48707d864f0ac5941e9ff454a072077d97a4d278d07d73`.
Cloud remains PostgreSQL 17.11. This proves major-version rehearsal, not an exact
patch-version replay or restoration of all Supabase/Auth/application objects.
The disposable container was removed after rehearsal; the private package remains
under ignored `.cache/catalog-releases/2026-11-23`. A controlled durable backup and
retention policy are still required before release.

## Actual checks

| Check | Observed result / limit |
|---|---|
| Catalog Python contracts/package/API | 40 PASS |
| Existing relevant nutrition, meal and cloud-preflight regression cases | 35 PASS |
| Combined pytest invocation | **75 PASS**, zero failures; existing Starlette/httpx TestClient deprecation warning |
| Ruff on new catalog Python code/tests | PASS after correcting one unused import and two multi-statement lines |
| Actual frontend TypeScript helper, native Node runner | **12 PASS**; missing and Infinity basis now rejected, independent 300-kcal fractional-portion oracle passes |
| Vitest, full frontend typecheck/build | NOT_RUN; frontend dependencies unavailable in this checkout |
| Plain PostgreSQL release controls | **24 PASS**, including immutable release, retry, reconciliation, access denial, atomic refresh and rollback |
| Full raw candidate restore | PASS, all 14 dataset counts match |
| Hosted additive migration | PASS, `20261123215145_catalog_release_foundation` |
| Hosted synthetic begin/import/retry/seal/activate/read/immutability test | PASS; internal subtransaction rolled back all test writes |
| Actual hosted REST read | Server allowed; anonymous denied |
| Cloud post-test state | Zero releases, entries and active-release rows; RLS enabled on all three catalog tables; only service_role has RPC execution grants |
| Empty-review importer invocation | Correctly BLOCKED before cloud access: no independently reviewed records |
| OpenAPI contract and private-file check | Reviewed contract updated/matches; 656 Git candidate files checked, zero private-file/credential findings and no missing image exclusions |
| Source mutation | None; read-only transaction enforced |
| Actual reviewed source data, saved catalog meals, UI/forecast and public deployment | NOT_RUN / blocked, not passes |

Reproduce the tests through [operator commands](../../scripts/catalog/README.md).
The hosted migration's generated version was reconciled to the checked-in filename;
the SQL was rehearsed before apply. No hosted reset, broad cleanup, source-schema
change, key rotation, paid model call, commit or push was performed for this work.

## Remaining work

Supply a reviewed release set with authoritative identity/preparation, energy units,
basis/yield/nutrients and reuse-rights evidence. Begin with the proposed bounded
50-recipe/100-product pilot and required reviewed ingredient closure. Source-ready
labels and an overall migration approval are insufficient evidence for these facts.

Complete canonical serving restore/capacity and transient disk validation, typed
meal snapshots, catalog UI/edit/favorite flows, personal/simulation isolation,
barcode and displayed-versus-saved totals, forecast journey and human browser
review before activation. Keep the source package and review available for rollback;
do not retain multiple cloud copies until their combined footprint is measured.

Final code-only Graphify refresh completed: 4,026 nodes, 8,644 edges and 338
communities. SQL AST extraction was unavailable (`tree_sitter_sql` missing); SQL
was inspected directly and exercised in local/cloud PostgreSQL. Documentation
semantic extraction and model-based community relabeling were not run. The
documentation links were reviewed directly.

Final cloud observation: 15,652,531 database bytes, zero releases/entries/active
rows, and no catalog schema usage for anon, authenticated or service_role. The
small physical growth after synthetic rollback does not represent retained test
records. Three private source-bound review forms (recipe/ingredient/product) were
prepared in `.cache/catalog-releases/2026-11-23/pending-*-review.json`; all flags
remain false. [Continuation handoff](catalog-migration-handoff-2026-11-23.md).
