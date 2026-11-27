# Catalog migration operators

## Complete private cloud archive

The user separately authorized **all** exported candidates in cloud SQL. This
archive operation is independent of serving admission and does not activate foods.
Read [ADR 0025](../../docs/decisions/0025-complete-private-cloud-catalog-archive.md)
and the [full-cloud report](../../docs/reports/catalog-full-cloud-archive-2026-11-23.md).
The exact snapshot contains 774,899 rows across 14 selected gold projections.

```powershell
python -m scripts.catalog.rehearse_archive PACKAGE --output .cache/full-archive-rehearsal.json
python -m scripts.catalog.archive PACKAGE --output .cache/full-cloud-archive.json
python -m scripts.catalog.archive PACKAGE --allow-cloud --output .cache/full-cloud-archive.json
python -m scripts.catalog.archive_check
```

The first command restores all tables in disposable plain PostgreSQL, tests retry,
immutability and role denials, verifies all row bytes and measures indexed size.
The second command is a dry run and verifies package/relationships/cloud identity
without dispatch. Confirm measured capacity before the explicit hosted command.
The importer uses persistent private HTTP, bounded batches and durable per-dataset
progress. It downloads every row and matches all original JSONL hashes/byte counts
before marking the snapshot complete. A timeout can resume the exact same command;
conflicting manifests/rows and gaps fail. Errors redact response bodies and secrets.
`--verify-only --allow-cloud` reads an existing archive and repeats verification;
it does not load missing rows. An already complete snapshot accepts identical
verification receipts but rejects data changes. There is no destructive reset.

Tables are under private `catalog_source`, available to the administrative SQL
editor; browser roles cannot query them or invoke archive RPCs. No archive RPC
is added to the backend's user-callable trusted-operation allowlist. Product
ingredient `quantity` and `quantity_normalized_g` remain source strings to preserve
exponent notation; cast to NUMERIC for analysis. Source timestamp strings retain
their naive/offset representation. The other decimal facts use exact NUMERIC.
The archive includes candidates rejected from serving; its existence is not
nutrition approval. It is a point-in-time catalog export, not an Azure DB clone.

## Validated application serving release

Current release is active after the user's current-source confirmation and the
[completion checks](../../docs/reports/catalog-migration-completion-2026-11-23.md):
78 recipes / 2,098 ingredients / 3,370 products. Source-owner authority and automatic
exclusions are recorded separately from independent external nutrition validation.
The earlier empty-review workflow below remains the default for unapproved snapshots.

Read [Plan 20](../../docs/planning/GlycoLens_20_Azure_Catalog_Migration.md) first.
Commands run from repository root. Keep all packages/review forms under ignored
`.cache/catalog-releases`; never commit food rows, private evidence or credentials.
Install optional tooling in an isolated Python environment:

```powershell
python -m pip install -r requirements/catalog.txt
```

Configure `CATALOG_SOURCE_HOST`, `CATALOG_SOURCE_DATABASE`, `CATALOG_SOURCE_USER`,
`CATALOG_SOURCE_PASSWORD` and optional `CATALOG_SOURCE_PORT` in the process environment
through approved private configuration. Host/database are guarded to the external
production source. Use a SELECT-only account. Source TLS/read-only mode is checked
before any export. A write-capable account requires the explicit documented
`--allow-write-capable-readonly-session` exception; it never enables source writes.

```powershell
python -m scripts.catalog.export .cache/catalog-releases/NEW_SNAPSHOT
python -m scripts.catalog.validate .cache/catalog-releases/NEW_SNAPSHOT
python -m scripts.catalog.rehearse .cache/catalog-releases/NEW_SNAPSHOT --output .cache/catalog-releases/NEW_SNAPSHOT/rehearsal.json
```

The rehearsal requires Docker and `postgres:17-alpine`. It starts a disposable
plain PostgreSQL bound to loopback on a random port; no local Supabase is started.
It tests only tagged synthetic releases, restores raw evidence, and removes its
own labeled container. It never connects to source/cloud. Do not interpret the raw
archive size as a compact canonical catalog measurement.

Prepare a review form for an actual candidate UUID without granting approval:

```powershell
python -m scripts.catalog.review .cache/catalog-releases/NEW_SNAPSHOT recipe SOURCE_UUID --output .cache/catalog-releases/NEW_SNAPSHOT/pending-review.json
```

Review flags start false and canonical values are empty. Fill them only after
independent field and rights review; use authoritative evidence references. Combine
review objects under the same snapshot/package identity. Do not use synthetic test
evidence for real foods. Recipe quantities/ingredient closure, preparation and
energy/serving ambiguities also need resolution before editing or logging support.

```powershell
python -m scripts.catalog.validate .cache/catalog-releases/NEW_SNAPSHOT --review .cache/catalog-releases/NEW_SNAPSHOT/review.json
python -m scripts.catalog.import_release .cache/catalog-releases/NEW_SNAPSHOT .cache/catalog-releases/NEW_SNAPSHOT/review.json
```

The second command defaults to dry-run; an empty review fails before cloud access.
Private cloud values come from existing ignored `.env` or environment. Both URL
and project reference must match the approved development project. Only after size,
disk, privacy and review exits:

```powershell
python -m scripts.catalog.import_release PACKAGE REVIEW --allow-cloud
python -m scripts.catalog.cloud_check
```

Importing seals but does not activate. Identical retries resume safely. Corrected
facts or a changed subset produce another immutable release UUID. The package and
review are revalidated on every invocation. Only after the application acceptance
exits in Plan 20 may the operator repeat with `--allow-cloud --activate`. **Those
exits were open at the earlier foundation checkpoint; the current validated release
passed the completion checks linked above.** Rollback uses the service-only
`catalog_activate_release` RPC with the previously retained sealed release. Check
capacity before retaining multiple releases. No automatic destructive pruning.

Regression commands (ordinary project dev dependencies also required):

```powershell
python -m pytest -q tests/quality/test_catalog_contracts.py tests/quality/test_catalog_package.py tests/quality/test_catalog_api.py
node tests/quality/catalog_frontend_checks.mjs
```

The Node runner executes the actual TypeScript helper after native type stripping;
it does not replace Vitest/typecheck/build or browser acceptance. Hosted synthetic
acceptance SQL is in `tests/sql/catalog_release_acceptance.sql`; guard the exact
development target before use. Its internal subtransaction rolls back all writes.

Preserve a controlled private backup of the final snapshot/review/receipts before
using a release. `.cache` is working storage and may be deleted by ordinary tooling.

## Completed release commands and recovery artifacts

For the specific owner-confirmed latest source, `select_release` requires explicit
operator intent. Do not use this switch for a future unapproved snapshot:

```powershell
python -m scripts.catalog.select_release PACKAGE --owner-confirmed-current-release --revision=-final
python -m scripts.catalog.rehearse_serving PACKAGE REVIEW --output .cache/serving-rehearsal.json
python -m scripts.catalog.import_release PACKAGE REVIEW --allow-cloud
python -m scripts.catalog.acceptance PACKAGE REVIEW --allow-cloud --activate --forecast-smoke --output .cache/live-acceptance.json
python -m scripts.catalog.freeze PACKAGE REVIEW
```

`rehearse_serving` replays all application SQL in one disposable PostgreSQL process
with the cached vector extension and fixture Auth claim/session tables. The live
acceptance command requires loopback API plus the exact cloud target, creates only
tagged disposable Auth users, checks real portions/ownership/favorites/barcode and
optional Chronos transport, and deletes only the users it created. On failure it
deactivates only its expected newly activated release. It makes no paid provider
calls. Do not run `--activate` without the preceding source/size/test exits.

The completed source package is `.cache/catalog-releases/2026-11-23-final`; its
review is `approved-review-final.json`. A second ignored local copy exists under
`artifacts/catalog/2026-11-23-final`. `canonical-manifest.json` records the exact
canonical file checksum, begin/seal receipt, review fingerprint and compiler hashes;
`canonical-entries.jsonl.gz` freezes payloads independently of future code changes.
Verify package/canonical hashes before recovery. Re-import identical data idempotently
with the reviewed compiler version, seal, verify counts/digest and only then activate.
Do not reset the cloud database or overwrite user meals. A local duplicate is not
an off-device backup or a full managed Auth/application restore guarantee.

## Full discovery and expanded serving release (November 24)

Read [Plan 21](../../docs/planning/GlycoLens_21_Full_Catalog_App_Integration.md)
and [actual execution evidence](../../docs/reports/catalog-full-app-integration-2026-11-24.md)
before operating the new paired releases. The current source package is reused;
Azure is not contacted by these commands. All food artifacts/receipts stay private.

```powershell
python -m scripts.catalog.discovery .cache/catalog-releases/2026-11-23-final --output .cache/catalog-full-app
python -m scripts.catalog.rehearse_discovery .cache/catalog-releases/2026-11-23-final .cache/catalog-full-app --output .cache/catalog-full-app/rehearsal.json
python -m scripts.catalog.import_discovery .cache/catalog-full-app --output .cache/catalog-full-app/dry-run.json
```

The rehearsal additionally requires the original baseline receipt in the compiled
directory and the retained package's `canonical-manifest.json` and canonical JSONL.
It uses a run-labeled disposable PostgreSQL container and removes only that container.
Compilation does not grant new source approval: it is bound to this owner-confirmed
package and retains its existing reviewed entries. A future source needs fresh review.
Do not regenerate over frozen recovery evidence merely to exercise a command.

Only after inspecting the target, exact migration, artifacts and measured capacity:

```powershell
python -m scripts.catalog.import_discovery .cache/catalog-full-app --allow-cloud --browse-only --activate --output .cache/catalog-full-app/cloud-browse.json
python -m scripts.catalog.accept_discovery .cache/catalog-full-app --allow-cloud --browse-only --output .cache/catalog-full-app/live-browse.json
python -m scripts.catalog.import_discovery .cache/catalog-full-app --allow-cloud --activate --output .cache/catalog-full-app/cloud-expanded.json
python -m scripts.catalog.accept_discovery .cache/catalog-full-app --allow-cloud --forecast-smoke --performance --output .cache/catalog-full-app/live-expanded.json
```

The import is dry-run by default; without `--activate`, cloud imports seal but do not
switch pointers. Artifact content/fingerprints/counts/digests are recomputed before
dispatch. The client restricts the cloud identity and operator RPC names; retries use
the same immutable entries. Do not load another complete index without a new capacity
measurement: the present reserve-adjusted margin is approximately 6 MB.

The live runner requires a loopback API and the configured dedicated development
target. It creates two synthetic run-owned Auth accounts and deletes only recorded
IDs. It makes no paid food-provider or extraction call. Expanded acceptance failure
restores the retained browse-only pair in `finally`; inspect cleanup errors and the
active status rather than assuming recovery succeeded. Do not use these commands as
a hosted production load test.

For this release, recovery to full browsing with the original 5,546 logging entries
uses the already-sealed browse-only bundle:

```powershell
python -m scripts.catalog.import_discovery .cache/catalog-full-app --allow-cloud --browse-only --activate --output .cache/catalog-full-app/rollback.json
```

This calls `catalog_activate_bundle` for
`b686b361-5c60-595d-830e-4adb28fde8cd`; verify status and paired serving identity
`e3832799-16e1-522e-98c1-470aded6ba31`. Return to expanded logging with the same
importer without `--browse-only`. Both pointer changes are atomic; no source rows,
saved meals or favorites are deleted. Never use legacy `catalog_activate_release`
or `catalog_deactivate_release` while discovery is active; those paths now guard
against mismatched pairs.

If the previous UI/API mode is required, set `GLYCOLENS_FULL_CATALOG_ENABLED=false`
in private server configuration and recreate the GlycoLens API. The template defaults
to false; the approved local development runtime enables it. Keep service keys only
on the server and preserve unrelated environment values. Current web/API ports are
3001/8000. Rollback is additive recovery, not a database reset or a schema down-migration.
