# ADR 0024: Reviewed catalog releases and private candidate archive

Follow-up [ADR 0025](0025-complete-private-cloud-catalog-archive.md) moves the
complete exported snapshot into private cloud `catalog_source` tables using a
measured compact layout. The previous local-only raw retention tradeoff below is
historical; serving admission, immutable snapshots and app behavior are unchanged.

Date: 2026-11-23. Status: implemented; validated serving subset active.

The continuation user confirmed that the current database is latest with no
corrections pending and authorized completing the migration. Source-owner authority
plus explicit source-fact/basis/lineage/closure exclusions is the admitted evidence
model; independent external nutrition or unrestricted redistribution certification
is not claimed. [Completion evidence](../reports/catalog-migration-completion-2026-11-23.md)
records 78 recipes, 2,098 ingredients and 3,370 products active in cloud.

The user authorized migration implementation after the read-only investigation.
The source-ready gold population still contains incomplete nutrition, generated
profiles, yield conflicts and invalid barcodes. Existing app foods and meals assume
grams, while source recipes mix whole-recipe and per-serving facts without mass.

Keep the consistent 14-dataset evidence snapshot in a private checksummed JSONL
package. Preserve nulls, decimal strings and arrays. A full raw JSONB archive
rehearsal measured 510,443,520 bytes with indexes and fails the project cloud budget.
Do not copy that raw archive into the serving database. This result is specific
to the measured layout, not every possible normalized design.

Store source-approved and explicitly validated canonical entries under immutable private `catalog`
releases. Bind identity/rights/basis/nutrition evidence to exact source fingerprints;
derive serving-release UUID from snapshot UUID plus canonical digest. Count/digest
reconciliation, idempotent bounded imports and atomic activation/rollback are
service-only operations. Browser roles get no direct table or RPC access. The
backend exposes authenticated read, barcode/favorite and authoritative typed meal
preview/save operations. Mixed provider grams and catalog servings persist separate
immutable snapshots. Browser roles cannot write canonical catalog records.

Source-ready flags, LLM labels and aggregate heuristics do not establish authoritative
facts or reuse rights. Owner confirmation resolved the correction hold; the strict
serving subset passed exact restore, hosted checks and real Auth/API acceptance.
Cloud indexed serving relations measure 8,839,168 bytes. Physical provider WAL peak
and independent external nutrition certification remain unclaimed.

Tradeoff: this adds an explicit review step and keeps the source mirror outside
cloud SQL. RPC batches reuse available private credentials for small releases;
native COPY remains a future tested adapter if required. Editing/favorites and typed
catalog meal persistence are implemented and tested. The complete raw evidence
package and frozen canonical payloads are retained privately with a separate local
backup. No source write, automatic replication or public-hosting deployment.

See [Plan 20](../planning/GlycoLens_20_Azure_Catalog_Migration.md) and
[actual validation](../reports/catalog-migration-validation-2026-11-23.md).
