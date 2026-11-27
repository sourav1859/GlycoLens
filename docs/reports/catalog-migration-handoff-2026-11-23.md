# Catalog migration continuation handoff

Current retention update: the [complete cloud archive](catalog-full-cloud-archive-2026-11-23.md)
contains all 774,899 exported catalog rows, including all 33,194 recipes, 5,429
ingredients and 11,397 products. Older local-only/no-import statements below are
historical. The validated application serving subset remains separate.

## Superseded by completed continuation

The user confirmed the current source is latest with no pending corrections.
Validated serving release `e3832799-16e1-522e-98c1-470aded6ba31` is active with
78 recipes / 2,098 ingredients / 3,370 products. Typed meal persistence, search/
details/barcode/favorites/customization and local runtime are implemented. Current
[completion report](catalog-migration-completion-2026-11-23.md) and
[ledger](../testing/catalog-migration-completion-results.json) supersede the older
handoff below. 138 Python, 45 Vitest, 12 headless desktop/mobile browser cases and
30 real Auth/API checks pass, including catalog-to-Chronos transport; pre-existing
1/4/4 account/meal/forecast counts remain unchanged after cleanup.

Current native/cloud SQL is versioned through `20261124021019`. Frozen canonical
payloads plus checksums/compiler hashes and raw/review evidence are backed up under
ignored `artifacts/catalog/2026-11-23-final`. Local app is healthy on port 3000.
No repeat source export/import is needed without a new release or new failure.
Human system-Chrome review, off-device backup/provider restore, public deployment
and independent external nutrition/clinical validation remain separate boundaries.
The code graph refresh at completion is recorded in the completion report.

## Goal

Implement the approved Azure-gold to GlycoLens-cloud serving migration with
source isolation, verified data, tests, capacity evidence and phase updates.

## Accepted decisions

Execution is authorized; Azure is another project's production source and remains
read-only. Cloud target is `ecynkzptuslkuhjikzfc`. Full private evidence stays outside
cloud SQL. Source-ready flags are candidates, not data/rights approval. Publish
only independently reviewed immutable releases. No source writes, automatic live
replication or fabricated nutrition/mass/approval. No commit/push/deploy performed.

## Current repository state and files changed

Local uncommitted changes: `scripts/catalog/`, optional `requirements/catalog.txt`,
catalog contracts/reader/API, main router and OpenAPI snapshot, frontend basis guard
and tests, versioned foundation SQL, tests, Plan 20/ADR 0024 and aligned living docs.
The migration is applied in cloud as `20261123215145_catalog_release_foundation`.
Zero catalog entries/releases/active pointer remain. The paused project was resumed.

## Documentation reviewed/updated

Planning 00/01/03/04/06/08/17, prior Azure reports, README and report/ADR indexes
point to [Plan 20](../planning/GlycoLens_20_Azure_Catalog_Migration.md),
[validation](catalog-migration-validation-2026-11-23.md),
[ledger](../testing/catalog-migration-results.json) and
[operator runbook](../../scripts/catalog/README.md). Follow Plan 20 phase exits.

## Checks completed

75 Python tests (40 catalog plus 35 existing relevant regressions); 24 PostgreSQL
release-control checks; 12 actual TS helper checks; Ruff and OpenAPI check pass.
Cloud synthetic transaction passes and rolls back all records; real REST server
read allowed, anonymous denied. Private-file and ignore checks pass. Final code
Graphify refresh completed; SQL AST and semantic docs were not extracted.
Vitest/full frontend build and browser acceptance are not passes.

Private snapshot `.cache/catalog-releases/2026-11-23`: 774,899 rows / 14 datasets,
56,639,754 bytes gzip; all hashes, counts and checked dependencies valid. The
snapshot UUID/fingerprint and per-dataset receipts are in the aggregate ledger.
Plain PostgreSQL 17.12 restored all row counts. Its indexed raw relation is
510,443,520 bytes, not a serving catalog measurement. Disposable container removed.

## Known blockers and remaining risks

Zero independently reviewed records. Identity/preparation, rights, nutrition and
basis/yield evidence is needed. Three source-bound private pending review forms
are ready, with all flags false. Exact canonical serving size and disk/WAL peak
remain unmeasured. Raw archive exceeds project operating budget. No durable private
backup/retention acceptance yet. Source account remains write-capable, used only
under explicit verified read-only exception; SELECT-only replacement preferred.

Catalog Search UI, favorites, edits and typed meal persistence are unfinished.
Legacy saving is gram-only and cannot accept arbitrary recipe servings. No source
candidate cloud load, user-catalog integration or activation acceptance has passed.
Native target database credentials are absent; small reviewed import uses guarded
server RPCs. COPY would require a separately rehearsed adapter if scale warrants.

## Next action

Obtain independent review evidence for a bounded pilot (up to 50 recipes / 100
products plus reviewed ingredient closure), compile/rehearse the exact subset and
measure its actual serving footprint. Complete Plan 20 Phase 6 typed snapshots/UI
and real personal/simulation/cloud/browser/forecast acceptance before activation.
Do not repeat completed full raw export/rehearsal without a changed snapshot or
new issue. Do not mark the migration complete from foundation test passes.
