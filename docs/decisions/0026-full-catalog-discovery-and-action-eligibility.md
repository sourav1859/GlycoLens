# ADR 0026: Full catalog discovery with separate action eligibility

Date: November 24, 2026. Status: **ACCEPTED — implemented in development**.

The complete migrated source snapshot contains 50,020 food entities, but the app
previously exposed only 5,546 admitted canonical entries. Whole-recipe logging is coupled to
ingredient-editing eligibility, and product name selection is coupled to barcode
validity. The user requested a plan to connect the complete migrated catalog.

Retaining only the existing subset fails full discovery coverage. Treating raw
source rows as canonical meals fails current nutrition/basis contracts and hides
missing or conflicting facts. The implemented design is a compact private discovery
layer over the immutable archive, linked to separately admitted canonical entries.

Expose all migrated entities through authenticated, bounded, allowlisted reads.
Use independent browse/log/barcode/customize/favorite capabilities and neutral source
status. Keep canonical meal facts complete, server-calculated and immutable.
Recipe profile-only admission must not require editable ingredient closure. Permit
otherwise eligible products without a barcode; never repair source identifiers.

Pair each sealed discovery release with a sealed serving release and activate both
pointers atomically. Source snapshot identity and serving identity remain distinct.
Retain the prior pair and a feature-flag fallback. Add favorite target compatibility
without reinterpreting old meal/favorite references.

Costs: additional search indexes/storage, explicit response types, bundle consistency
checks and favorite/customization changes. Rehearse the exact full layout against
the remaining logical budget before cloud loading. Retain service-only RPC boundaries,
owner/session checks, source missingness and workspace separation.

The source owner's latest-release confirmation remains accepted; generated/ambiguous
data is not relabeled as independently verified. No Azure writes, paid capacity
upgrade, public deployment, model change or historical meal rewrite is proposed.

[Plan 21](../planning/GlycoLens_21_Full_Catalog_App_Integration.md) defines phases,
coverage, capacity, tests and rollback. The user authorized implementation and controlled cutover. Shared discovery index
`d426ecd9-20a2-576d-8990-ae6efc50020e` and bundle
`1639d148-c0c5-50bb-ac9c-5a205bcdb917` are active; 50,020 entities are browsable
and 22,256 support logging. ADRs 0024/0025 retain source/review/archive boundaries.
[Execution evidence](../reports/catalog-full-app-integration-2026-11-24.md) and the
actual ledger distinguish implemented behavior from complete acceptance.
