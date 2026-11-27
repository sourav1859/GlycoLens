# Complete exported catalog in Supabase Cloud

**Status: complete, sealed and verified in Supabase Cloud.** The user authorized the full private cloud archive after
the earlier serving-subset clarification. Source scope and architecture are in
[ADR 0025](../decisions/0025-complete-private-cloud-catalog-archive.md).

Target: dedicated Glycolens project `ecynkzptuslkuhjikzfc`. Source: the separate
Azure `nutripartner` project's approved gold snapshot. Azure remains read-only.
No new source access is needed: the immutable full export and manifest are already
retained privately and checksummed before the hosted operation.

## Required full archive counts

| Dataset | Rows |
|---|---:|
| recipes | 33,194 |
| ingredients | 5,429 |
| products | 11,397 |
| recipe_ingredients | 264,631 |
| recipe_nutrition_profiles | 33,194 |
| product_ingredients | 105,862 |
| nutrition_facts | 238,988 |
| data_lineage | 70,541 |
| cuisines | 25 |
| nutrition_definitions | 122 |
| product_categories | 16 |
| product_category_mapping | 11,397 |
| unit_conversions | 26 |
| ingredient_measures | 77 |
| **Total** | **774,899** |

These include all exported candidates, including those excluded by serving quality
checks. They reside in `catalog_source.*`. The app's separately validated
`catalog.entries` release remains 78 recipes / 2,098 ingredients / 3,370 products.
Importing the archive does not validate nutrition or activate extra source entries.

## Verification and sizing

The exact final schema restored all 774,899 rows in disposable PostgreSQL 17.12;
all 14 reconstructed JSONL hashes matched the source manifest. This was a single
plain PostgreSQL process, not a local managed Auth/Supabase integration claim.
Its indexed archive relations measured **212,107,264 bytes**, and the whole-database
increment including schema metadata measured **212,434,944 bytes**. Added to the
24,565,427-byte cloud baseline and 100,000,000-byte reserve, the projected budget
was 337,000,371 bytes, below the 400,000,000-byte operating gate. The earlier
510,443,520-byte measurement was a different generic JSONB/index layout; the
capacity result is layout-specific. Hosted archive relations measure **210,132,992 bytes**; the entire cloud database measures **235,230,899 bytes**. With the 100 MB reserve, 335,230,899 bytes remain below the operating gate.

Checks already passed: **39 relevant Python cases** (10 new archive cases plus
29 package/selection/contract regressions), **26 isolated database cases** and
**6 real HTTP access checks**. Database cases cover partial completion, ordinal
gaps/duplicates, missing/extra fields, conflicting/idempotent retries, exact decimal/
null/array/Unicode round trips, unbounded/unknown reads, role denial, immutable
completion and replacement rejection. HTTP checks deny anonymous calls to all four
archive RPCs, keep the schema unexposed, and allow bounded server reads. Ruff,
formatting and public-file/credential checks pass. Existing frontend and forecast
test results remain earlier evidence; no UI/model code changed in this continuation.

The post-schema security advisor reports no new WARN/ERROR findings. Its 23 INFO
no-policy notices are intentional private default-deny tables (16 new archive
tables plus 7 existing). The unchanged pre-existing leaked-password-protection
warning remains a separate Auth setting; [Supabase remediation](https://supabase.com/docs/guides/auth/password-security#password-strength-and-leaked-password-protection).

Hosted migration `20261124032443_catalog_complete_source_archive` is applied.
**All 14 cloud datasets were downloaded in full and their reconstructed JSONL
SHA-256, byte counts and row counts matched the original manifest.** PostgreSQL
independently counted each table, checked ordinal continuity and validated foreign
and polymorphic relationships before sealing the snapshot. Completion time:
`2026-11-24T03:36:08.293216+00:00`. The immutable metadata agrees with the private download
receipts and the public [aggregate ledger](../testing/catalog-full-cloud-archive-results.json).

The active serving UUID and sorted entry digest remain unchanged. Existing Auth
users/meals/forecasts remain **1/4/4**, with no test users created. Archive RLS is
enabled on all 16 tables; anon/authenticated lack schema access and execution on
all four archive RPCs. The exact hosted release remains 78 recipes / 2,098
ingredients / 3,370 products. This continuation did not run a new forecast test
or change model behavior. Source writes: **zero**.

Documentation reviewed/updated: Plans 00, 01, 04, 06, 08 and 20, root navigation,
ADR 0024/0025, operator commands and affected historical retention reports. Plans
03 and 17 were reviewed without changes because no product flow, API meal contract
or UI behavior changed. Research plans, hypotheses, splits and model defaults were
not changed. Full cloud copying does not close human Chrome/public deployment or
provider backup restore gates. See the
[test matrix](../testing/catalog-full-archive-test-cases.md).

Final review: 682 Git candidate files scanned, zero private-file/credential findings
and no missing container-image exclusions; whitespace and seven new documentation
links pass. Web/API containers remain healthy, and existing catalog server/anonymous
read-boundary checks pass. The code-only Graphify refresh completed with 4,184 nodes
and 9,169 edges; document semantics were not sent to a model backend. SQL AST support
is unavailable, so the migration was checked directly and by actual PostgreSQL
restore/access/content tests rather than graph extraction.

## Operator access

Use the Supabase SQL editor with administrative access:

```sql
select count(*) from catalog_source.recipes;
select count(*) from catalog_source.ingredients;
select count(*) from catalog_source.products;
select snapshot_id,status,completed_at from catalog_source.snapshot;
select name,expected_rows,loaded_rows from catalog_source.datasets order by name;
```

Private tables are intentionally unavailable through browser Data API access.
All projected columns and relations remain available for administrative SQL joins.
Exact source exponents in the two product ingredient quantity columns are stored
as text; cast to NUMERIC for arithmetic. Timestamp strings retain the original
source timezone/naive representation. No defaults repair unknown source values.

## Scope and limitations

The complete export is 299,798,835 bytes JSONL / 56,639,754 bytes gzip. Its source
snapshot is `7572632e-aac2-4647-8588-cd7dd878e5a3`, observed November 24 at
01:38:37 UTC. This is all 14 selected gold projections and five core fact types;
it does not include unrelated source schemas, customers, health records, pricing,
production roles, image binaries/prompts or freeform lineage transformations.
It is a point-in-time copy, not ongoing Azure replication. Cloud byte verification
does not establish clinical nutrition accuracy, unrestricted redistribution rights,
provider backup recovery or public deployment readiness.
