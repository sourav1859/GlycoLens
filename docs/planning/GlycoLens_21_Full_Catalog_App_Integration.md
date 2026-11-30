# Full migrated catalog integration implementation plan

## November 30: Figma UI refresh implemented in development

[Plan 22](GlycoLens_22_Figma_UI_Refresh_Implementation.md) now has implemented Home, three-kind Search, dedicated source details, calendar/quick add, optional targets and nutrition charts. The teal/plain-CSS shell, authoritative meal review, immutable source guard and personal/simulation boundaries remain.
[Execution report](../reports/figma-ui-refresh-2026-11-30.md) and [78-case ledger](../testing/figma-ui-refresh-results.json) distinguish executed checks from partial/manual variants. Controlled development migration and local rollout are included; public release, clinical validation, paid calls and model changes are not. Earlier dated checkpoints below remain historical.

## November 27 follow-up: serving quality guard active

Discovery remains **33,194 recipes / 11,397 products / 5,429 ingredients**.
Effective logging is now **16,376 / 3,738 / 2,098**, excluding 44 products whose
explicit gram labels disagree with numeric serving mass. The sealed canonical
release still contains 3,782 products; effective eligibility is now additionally
filtered by versioned guard `serving-label-grams-v1`. Bundle/index identities and
all stored payloads remain unchanged. Migration 20261127195155 applies the guard
to discovery, legacy entry/search/barcode, favorite capabilities and new portion
calculations, with historical snapshot reuse preserved. Future compilation uses
`full_catalog_v2` and an appended reason bit. Details expose nutrient-evidence
issues and serving grams. See [ADR 0027](../decisions/0027-product-serving-quality-guard.md)
and [actual results](../reports/catalog-serving-quality-2026-11-27.md). The dated
November 24 counts below describe the earlier cutover.

Date: November 24, 2026 (America/New_York).
Status: **IMPLEMENTED AND ACTIVE IN DEVELOPMENT; FULL ACCEPTANCE PARTIAL**.
The user authorized all implementation phases and controlled development cutover on
November 24. Phases 0–5 engineering work and Phase 6 engineering handoff are delivered.
The detailed 48-case matrix records 45 PASS and 3 PARTIAL manual/provider cases;
this is not a declaration that every planned acceptance scenario passed.

All 50,020 source entities are browsable. Active logging covers 16,376 recipes,
3,782 products and 2,098 ingredients (22,256). The compact layout shares one index
between bundles, keeps full instructions in the source archive and preserves the
original 5,546 canonical payloads. Rehearsal increment: 58,892,288 bytes; projected
cloud plus reserve: 394,139,571 bytes. Actual cloud plus reserve after cleanup:
393,975,731 bytes. SQL p95 228.21 ms; real API p95 1,352.10 ms. Existing user/meal/
forecast digests match the baseline. No new Azure access or public deployment.

See the [execution report](../reports/catalog-full-app-integration-2026-11-24.md)
and [actual case ledger](../testing/catalog-full-app-results.json) for evidence,
remaining scenarios and recovery. Design/effort estimates below describe the
approved implementation specification; the execution checkpoint takes precedence
over future-tense design wording.

## 1. Outcome and acceptance criteria

Make every entity in the completed source snapshot discoverable in the authenticated
GlycoLens app: **33,194 recipes, 11,397 products and 5,429 ingredients — 50,020
entities**. Show recipe instructions/composition, product composition, available
nutrition and source attribution through bounded detail endpoints.

Evaluate browsing, meal logging, barcode lookup and customization separately.
An item may be useful for discovery even when a particular calculation is unavailable.
Acceptance means full discovery coverage AND correct action eligibility, not making
all source rows pass the existing nutrition contract.

- Full discovery identities reconcile with the three source tables, with no missing,
  duplicate or invented entities.
- Logging uses server-calculated, supported portions from an active canonical release.
- Missing values remain unknown. Source discrepancies remain visible and cannot
  silently become usable nutrients, zeroes or guessed gram conversions.
- Customization recalculates from eligible ingredients and scales consumed servings
  exactly once. It does not inherit the unmodified recipe profile.
- Old meals, revisions, forecasts, source archive and existing account data retain
  their original facts and ownership.
- Exact capacity, search/access checks, real development API acceptance and rollback
  pass before the feature is considered implemented.
- Public hosting, model training and independent clinical/nutrition certification
  are outside this plan.

## 2. Observed baseline and findings

Fresh read-only cloud baseline: November 24, 2026, 17:55:12 EST
(`2026-11-24T22:55:12.483772+00:00`), dedicated project
`ecynkzptuslkuhjikzfc`.

| Entity | Complete private archive | Pre-implementation application release | Now active logging |
|---|---:|---:|---:|
| Recipes | 33,194 | 78 | 16,376 |
| Products | 11,397 | 3,370 | 3,782 |
| Ingredients | 5,429 | 2,098 | 2,098 |
| Total | 50,020 | 5,546 | 22,256 |

The right column was reproduced by compilation and is now active in the expanded
cloud serving release. It is not independent nutrition approval. It retains the applicable current
fact, yield, lineage and plausibility rules while separating recipe composition
eligibility and product barcode validity. Reproduce it in Phase 0; explain any
difference rather than weakening checks to reach a count.

Archive: `catalog_source`, complete snapshot
`7572632e-aac2-4647-8588-cd7dd878e5a3`, package fingerprint
`acedbc9ff3312ab3de51f1b55be68789502bcb4048169c4aedabd1ead8e0bdf9`.
All 774,899 rows across the 14 selected gold projections were previously verified
by complete readback hashes. This is a frozen catalog projection, not an entire
Azure database clone or ongoing replication.

Baseline serving release: `e3832799-16e1-522e-98c1-470aded6ba31`.
Current serving release: `a0d66e1e-5ac6-5a14-a3d4-66d77d312795`; active discovery
bundle: `1639d148-c0c5-50bb-ac9c-5a205bcdb917`.
Its 78/3,370/2,098 counts are unchanged in the fresh baseline.

### Why the application originally exposed a smaller subset

1. `catalog_search`, detail and barcode RPCs read only `catalog.entries` joined
   to `catalog.active_release`; the archive is intentionally private.
2. Frontend `CatalogEntry` assumes complete usable nutrition. Its browser offers
   a meal action for every returned item, so raw incomplete records cannot safely
   be substituted into that contract.
3. Recipe selection requires all component ingredients to be admitted. This flags
   33,064 recipes for composition; the restriction is broader than whole-recipe
   logging requires.
4. Product contracts require a valid GTIN even for selection by name.
5. Favorites require an active canonical release and cannot represent browsing-only
   records. The cursor uses only source UUID despite sorting by UUID and kind.
6. The meal composer's camera/manual product scan uses the provider path; catalog
   barcode lookup is a separate flow.
7. Source tables have relationship indexes but no name-search indexes. Large
   instructions/composition should not travel in every search response.
8. Catalog component amounts are currently direct meal amounts; the composer's
   global yield multiplier applies to provider items. Customization must explicitly
   handle batch yield and consumed servings to avoid logging a whole batch by accident.

### Data limitations to preserve, not hide

- The 16,376 recipe candidates all use `per_recipe` nutrition. All passed the current
  canonical compiler in memory with zero compile failures; component editing was
  deliberately not required for this check.
- Source profiles overall are 19,111 whole-recipe and 14,083 per-serving. None has
  positive serving mass. Do not offer recipe grams, cups or piece conversions.
- Recipes: 1,343 incomplete core profiles; 299 yield conflicts; 14,341 generated/
  estimated lineage flags. A provenance or plausibility flag is a reason for review,
  not proof that every flagged record is false.
- Products: 657 incomplete core summaries; 1,625 lack positive serving mass;
  1,706 fail GTIN checks. The additional 412 logging candidates have usable nutrition
  under the retained rules but do not qualify for barcode lookup.
- Ingredients: 2,567 miss a core nutrient; fact ambiguity/conflicts and lineage
  exclude additional records. Only 2,098 currently pass the retained checks.
- 84,814 product ingredient lines lack usable normalized mass. Do not derive package
  nutrition by summing that composition.
- All 77 exported ingredient-measure rules are global and approximate, not
  ingredient-specific verified conversions.
- Exclusion counts overlap. The selector's density failure can also result from
  missing values; do not describe every such flag as a physically impossible food.
- The owner's latest-source confirmation remains accepted. This plan does not
  request another corrected release or invent independent verification.

Sources: [Plan 20](GlycoLens_20_Azure_Catalog_Migration.md),
[complete archive report](../reports/catalog-full-cloud-archive-2026-11-23.md),
[selector](../../scripts/catalog/select_release.py),
[canonical contracts](../../backend/app/services/catalog/contracts.py),
[frontend catalog contract](../../frontend/src/lib/catalog.ts) and
[meal integration SQL](../../supabase/migrations/20261124021019_catalog_meal_integration.sql).

## 3. Proposed architecture and contracts

Retain the existing modular monolith, cloud Supabase and immutable source archive.
Add a small private discovery layer beside the canonical serving catalog; do not
insert unqualified source records into `catalog.entries` or legacy `public.foods`.
See [accepted ADR 0026](../decisions/0026-full-catalog-discovery-and-action-eligibility.md).

### Discovery records and release bundles

Implemented schema `catalog_discovery`:

| Object | Implemented responsibility |
|---|---|
| `indexes` | Source snapshot, policy/compiler version, expected counts, content digest and draft/sealed status; shared by bundles |
| `releases` | Index identity, paired serving release and draft/sealed status |
| `entries` | Index/kind/source UUID identity, searchable name/keywords, cuisine/category keys, reason bits, optional valid unique GTIN and source-field fingerprint; capabilities joined to the paired serving release |
| `active_release` | One pointer to a sealed discovery release whose serving release agrees with `catalog.active_release` |

Keep names/search fields compact. Join the immutable archive for allowlisted detail
fields on demand; do not duplicate the 774,899-row evidence archive or copy full
instructions into search results. Include the complete ordered source component list
in detail through bounded pages; do not truncate it invisibly or confuse the
100-component customization limit with a display limit.

Source identity is `(snapshot_id, kind, source_id)`. Canonical meal identity remains
`(release_id, kind, source_id, entry_fingerprint)`. Never substitute a source
snapshot UUID for a serving release UUID.

Prepare discovery and serving releases without changing active pointers. A new
service-only bundle-activation function validates both sealed releases and changes
both pointers in one transaction. Reads use one bundle identity; preview/save and
cutover share a consistent lock order. A failed update rolls back both pointers.
The original serving-only activation path must reject a switch that would mismatch
an active discovery bundle; callers must use bundle activation once discovery is on.

The first browsing bundle can reference the current 5,546-entry serving release.
The later bundle can reference the expanded candidate release. Both contain all
50,020 discovery entities. Retain the prior bundle and canonical release for rollback.

### Action eligibility

| Capability | Rule |
|---|---|
| `can_browse` | Source entity belongs to the completed approved snapshot; all 50,020 are the target |
| `can_log` | Exact entity resolves to an admitted entry in the bundle's active serving release |
| `can_lookup_barcode` | Product GTIN passes checksum/canonicalization and identifies one source product; nutrition eligibility is separate |
| `can_customize_draft` | Recipe has complete supported composition, positive bounded grams and admitted ingredient facts |
| `can_favorite` | Valid discovery or canonical reference owned by the signed-in user |

Keep source `can_edit=false` semantics: canonical entries stay immutable.
`can_customize_draft` means creating a new editable meal draft, never editing
the catalog recipe itself. Eligibility is calculated by versioned server tooling
and validated on the server; client-supplied booleans cannot authorize logging.

Split the selector into independent profile, ingredient, product and composition
evaluations. Keep finite/nonnegative values, nutrient units, explicit basis,
fact agreement, yield, density and lineage checks. A profile-only recipe can be
admitted without components. Preserve the editable closure of qualifying recipes;
do not discard the existing 78 recipes' supported component information.

Permit `gtin=null` for otherwise admitted name-only products. Update both Python
canonical validation and database entry validation; validate uniqueness/checksums
for every non-null canonical barcode. Do not repair source GTINs or merge similar
names. Products with missing gram mass stay browsing-only under this first
implementation; label-serving-only product logging is a separately evaluated future
extension, not a way to reach all 11,397.

### APIs and security boundary

Proposed new versioned responses/endpoints; final OpenAPI names are fixed in Phase 1:

| Endpoint | Behavior |
|---|---|
| `GET /api/v1/catalog/browse` | Kind, query and supported filters; 25 compact rows plus opaque next cursor |
| `GET /api/v1/catalog/discovery/{release}/{kind}/{source}` | Display fields, source nutrition/basis/missingness, capabilities and optional canonical reference |
| `GET /api/v1/catalog/discovery/{release}/{kind}/{source}/components` | Stable bounded pages of ordered recipe/product composition |
| `GET /api/v1/catalog/lookup/{barcode}` | Validated catalog product discovery result; may be browsing-only |
| Versioned favorites endpoints | Discriminated discovery/canonical targets and explicit browse/log availability |

Keep existing canonical search/detail/portion and meal contracts backward compatible.
New responses distinguish reported nutrition from usable canonical facts. Use decimal
strings/nulls, declared units/basis, source status and neutral reason text; no invented
food confidence grade or verified badge for generated values.

All requests require verified user sessions. Private read RPCs have an explicit
allowlist, bounded arguments and selected response fields. Browser roles receive
neither archive/discovery schema access nor service/import/activation privileges.
Keep credentials server-side. Use invoker rights where feasible; any necessary
privileged function has a fixed safe search path and explicit execute revocations.
Do not expose the archive operator RPC as a general application read proxy.

Source links permit reviewed HTTP(S) destinations without embedded credentials;
strip unnecessary query data. Render instructions as text, not executable HTML.
Use image placeholders initially; arbitrary image fetching/proxying and image
binary migration are outside this work item.

### Search, pagination and favorites

Start with PostgreSQL full-text search over weighted name, brand and alias fields,
a GIN index and a measured exact/prefix match path. Use a `simple` text configuration
for the first multilingual food-name index; document any coverage limitation.
Support kind, recipe cuisine and product category filters. Do not add semantic
embeddings, fuzzy identity merging or GraphRAG.

Use deterministic match priority, normalized name, kind and source UUID ordering.
Opaque cursors bind query, filters and discovery release; validate them on the
server and return a review/reset response for stale releases. Search responses
carry only bounded display fields, capability summaries and references.

Extend `catalog_favorites` additively with an explicit target discriminator and
nullable discovery-release reference. A constraint requires exactly one valid
target shape. Existing rows retain canonical targets and their original release;
new discovery favorites retain source identity without pretending it is canonical.
Keep the owner/kind/source uniqueness and owner-delete cascade. Resolve availability
against the active bundle without silently replacing saved facts. V2 pagination uses
the full source UUID/kind tie-breaker; retain legacy endpoint compatibility.
The V1 list returns canonical targets only and V1 writes keep their existing shape;
it must not send null release IDs to the old frontend. V2 lists both target types
with typed browse/log actions. This makes a frontend rollback usable without
deleting discovery favorites or rewriting legacy references.

### Portions, customization and providers

Keep direct canonical portions as explicit amounts in the meal: recipe servings,
ingredient/product grams. Whole-recipe nutrition scales by consumed servings divided
by source yield. Normalize product serving facts to 100 g once, using positive mass.

For customization, introduce explicit batch yield and consumed-servings state.
Component grams represent the whole batch; authoritative preview resolves ingredient
facts and scales each included line by consumed servings / batch yield exactly once.
For example, a 40-g component in a four-serving batch contributes 15 g when eating
1.5 servings. Include all optional lines initially but identify them and allow explicit
removal. A changed line/yield/portion clears review and prior forecast selection.
The saved meal identifies itself as customized and freezes ingredient-derived facts
plus source-parent provenance; it never keeps the original recipe-profile totals.
Keep this distinct from direct catalog amounts and the existing provider recipe
yield controls.

Phase 1 must explicitly extend the meal preview/save union for a structured
customized-recipe item: parent canonical reference, positive bounded batch yield,
positive consumed servings and included component references/whole-batch grams.
The backend/database resolves component facts, validates the parent's customization
capability, expands the included lines and applies the portion factor. Freeze a
versioned customization snapshot alongside the resolved component catalog snapshots
in the same transaction. Enforce the existing 100-item limit after expansion across
provider, direct catalog and customized components; reject excess rather than
silently dropping lines. Extend edit/copy/export readers and prior-snapshot handling
for this new provenance shape. Client-side scaling alone is insufficient proof.

Try catalog barcode lookup first for valid codes, then offer the existing labeled
provider fallback after a genuine no-match. A found browsing-only product shows its
limitations instead of silently selecting provider facts. Catalog outages remain
errors with an explicit provider option, not false no-match results. No new paid
provider/model calls are needed for implementation tests.

## 4. Phases, estimates and exit evidence

Estimates are engineering effort for one developer, not elapsed dates or a change
to course deadlines. Expected total: approximately **8–12 engineering days**.
Capacity issues, unexpected source disagreement or unavailable manual/cloud test
access can extend this range. The table retains original estimates. Phases 0–5 engineering work is complete;
Phase 6 handoff is delivered with acceptance partial. The execution report records
actual outcomes; estimates are not measured elapsed effort.

| Phase | Effort | Work and dependencies | Exit evidence |
|---|---|---|---|
| 0. Reproduce baseline | 0.5–1 day | Record exact target, snapshot/hash, current release, source counts, candidate evaluations, app-data baseline and storage; fix acceptance budgets before evaluation | Redacted reproducible aggregate report; no source/cloud writes |
| 1. Contracts and eligibility | 1–1.5 days | Define discovery/canonical/favorite/customization types, reason text, policy version and new OpenAPI; split selector checks; optional GTIN contract; preserve current anchors | Focused unit/contract cases and exact candidate differences explained |
| 2. Private search/database | 1.5–2 days | Versioned migrations, compact compiler/importer, indexed search, paged details, service-only RPCs, bundle sealing/activation, favorite compatibility | Disposable PostgreSQL rehearsal, exact digests/counts, role denials and measured query plans |
| 3. Application integration | 2–3 days | Backend read validation; search/details/favorites; action controls; barcode order; explicit customized batch portions; workspace-aware routes | Frontend/API checks, independent portion oracles and fixture browser journeys |
| 4. Full rehearsal and regression | 1.5–2 days | Rehearse exact 50,020 discovery rows plus candidate serving release, old/new retention, migration replay, failure/retry/rollback and targeted regressions | Capacity report; required case groups pass offline; no unexpected data/release changes |
| 5. Controlled cloud cutover | 0.5–1 day | Exact development-target check; additive migrations; load/seal; staged browse then expanded logging activation; real Auth/API checks | Real counts/digests, source-role denial, saved/displayed totals, cleanup and rollback readiness |
| 6. Final acceptance/handoff | 0.5–1 day | Manual browser/accessibility review, capacity/performance observations, actual ledger, docs and operator recovery instructions | Completed required evidence, explicit remaining limits, implementation completion report |

Phases 2 and 3 follow Phase 1 and can overlap only where contracts are stable.
Phases 4–6 remain dependent gates. During execution, report at each phase exit:
delivered behavior, observed counts/results, failures or limits, and the next phase.
Do not report a phase complete merely because its files exist.

## 5. Capacity and performance gates

Fresh logical cloud database size: **235,247,283 bytes**. Existing operating rule:

```text
existing database + incremental discovery/index/serving/metadata storage
+ 100,000,000 growth reserve <= 400,000,000 bytes
```

This leaves **64,752,717 bytes** for additional storage at the measured baseline.
The 16,376 candidate recipe payloads serialized to **25,194,427 bytes** in memory,
before PostgreSQL tuple/TOAST/index storage. This is not an indexed size prediction.

Rehearse the exact proposed schema and full source package. Measure compact search
rows, GIN/B-tree indexes, expanded canonical payloads, old retained rollback release,
metadata and bounded synthetic test growth together. Re-measure immediately before
cloud changes and after loading. Observe provider physical disk/WAL/index-build
headroom separately; logical database size does not measure peak physical usage.

If the gate fails: first remove duplicated display/evidence payloads or unnecessary
indexes and rehearse again. Do not delete the source archive, drop rollback evidence
or reduce discovery coverage to conceal the failure. If storage still does not fit,
report the measured requirement and resolve infrastructure capacity before loading;
a paid project change is outside this plan.

Proposed acceptance budgets, fixed before performance evaluation:
- SQL search/detail p95 <=250 ms on a documented warm query set of at least
  100 representative requests across kinds, including common/rare/no-match and filters.
- End-to-end ordinary catalog API p95 <=1.5 seconds over the controlled development
  path; measure cold behavior separately.
- At most 25 results per search page; bounded detail/composition pages and maximum
  response sizes set in Phase 1, with explicit pagination rather than hidden truncation.
- At least 10% of performance probes exercise subsequent pages; confirm no skip/
  duplicate results. Capture query plans and sample/concurrency/environment details.
Measured results are recorded in the execution report. The original targets remain
unchanged; filtered/detail query measurements and four query plans are recorded. Provider
physical/WAL observations remain incomplete.

## 6. Tests and execution evidence

[48 designed cases](../testing/catalog-full-app-test-cases.md) map requirements to
expected evidence and implementation locations.
[Result ledger](../testing/catalog-full-app-results.json) records actual PASS/PARTIAL
results and the missing variants; it no longer represents the initial NOT_RUN design. The earlier migration's passing tests do not automatically pass these.

Use pure calculations and deterministic synthetic foods for unit/contract/UI cases;
aggregate-only checks over the frozen source for coverage; disposable plain PostgreSQL
for SQL replay/capacity; and guarded dedicated cloud development for actual Auth/API/
RLS acceptance. Plain PostgreSQL fixtures are not managed Auth acceptance.

Before cloud cutover, all P0/P1 offline cases applicable to implemented phases must
pass. Real cloud/API/manual rows stay NOT_RUN until executed at the controlled
cutover. Create only run-tagged disposable accounts/records, inventory their IDs and
delete only those fixtures. Compare pre-existing users/meals/forecasts by IDs and
relevant snapshot digests, not just counts.

Record expected versus actual, code/migration/bundle identities, timestamps, runner,
environment and redacted artifacts. A skip or unavailable prerequisite is not PASS.
All 48 required case rows need evidence before full plan acceptance; an unfinished
manual check is reported as such. No account/provider backup restore, physical
camera acceptance or clinical accuracy is inferred from browser or transport tests.

## 7. Cutover, recovery and stop conditions

Implementation starts only after the user approves proceeding with this plan.
That approval covers the described dedicated development project and local runtime
work; public deployment, paid upgrades and destructive operations remain separate.

1. Establish read-only baseline, preserve the current serving release and capture
   the exact private package/review/bundle/compiler receipts.
2. Rehearse additive migrations and full load; validate role denial and both release
   digests. Migration names must be created by the installed CLI after checking help/
   version. Do not invent a timestamp in this planning document.
3. Apply reviewed additive migrations to the exact development project. Load and seal
   the first discovery bundle, pairing it with the unchanged existing serving release.
   Partially loaded releases remain invisible.
4. Activate full browsing behind a server feature flag. Verify all three per-kind
   counts, authenticated detail/favorites, browser access denial and no meal-path
   changes. Turning the flag off restores the existing UI.
5. Import/seal the expanded canonical release and its paired discovery bundle.
   Activate both pointers atomically after offline exits. Run scoped real Auth/API
   portion, favorites, workspace and synthetic forecast-transport checks.
6. If any critical result fails, restore the prior bundle and serving pointer together,
   turn off the new feature when necessary, preserve receipts and investigate.
   Do not patch sealed payloads or rewrite existing meal/forecast snapshots.
7. Compare original app record identities/digests; clean only run-owned fixtures;
   measure final size/latency; document actual results.

Existing saved meals may reuse their frozen catalog snapshots on revision as current
behavior permits. New drafts cannot use an inactive release merely by copying its
fingerprint. Old favorites remain displayable/removable with explicit unavailable
state; adding a currently usable item requires resolving and reviewing its active
canonical reference. New discovery favorites may be hidden by old UI after rollback,
but must remain intact and owned, and return when the feature is restored.

Stop cloud progression for target mismatch, changed source fingerprint, unexplained
candidate drift, missing/duplicate discovery identities, invalid nutrient basis,
capacity failure, role leak, inconsistent bundle activation or saved-total mismatch.
Keep the current app available while investigating. Azure remains read-only and
requires no additional access for this implementation.

## 8. File impact and documentation delivery

| Area | Expected implementation locations |
|---|---|
| Canonical/discovery contracts and calculation | `backend/app/services/catalog/contracts.py`; proposed discovery/eligibility modules; `backend/app/api/meals.py` |
| Read APIs and user/trusted boundary | `backend/app/api/catalog.py`, `backend/app/services/catalog/reader.py`, `backend/app/db/trusted.py`, generated `backend/contracts/openapi.json` |
| Compilation/import/recovery | `scripts/catalog/select_release.py`, `validate.py`, `import_release.py`, `rehearse_serving.py`; proposed discovery compiler/importer/rehearsal |
| Database | New versioned additive migrations under `supabase/migrations/`; corresponding SQL acceptance under `tests/sql/` |
| Frontend types and UI | `frontend/src/lib/catalog.ts`, `features/catalog/CatalogBrowser.tsx`, `CatalogFavorites.tsx`, `features/meal/MealComposer.tsx`, `MealDrafts.tsx`, meal/detail routes |
| Workspace routes | Personal and `/demo` new-meal/detail/favorite links, preserving workspace-specific draft/context |
| Validation | Existing catalog Python/Vitest/Playwright suites, new focused discovery cases and guarded cloud runner |
| Documentation | Plans 00/01/03/04/06/08/17/20/21, proposed ADR 0026, README, test catalog/ledger and implementation completion report |

Reviewed Plan 09: formal project purpose, research method and safety boundary are
unchanged, so no specification rewrite is needed. Research Plans 02/05/10–16 and
model Plans 18/19 are not changed by this data-access proposal. Workspace behavior
from Plan 19 remains a regression requirement. No model reselection, cohort access,
clinical claim or official course deadline change is introduced.

Implementation adds versioned SQL, compiler/import/rehearsal/acceptance runners,
typed backend/frontend contracts and workspace routes. Migration
`20261124235828_full_catalog_discovery.sql` is applied in the approved development
project. No production Azure writes, public hosting or research/model change occurred.
Read the execution report rather than inferring acceptance from file existence.

References checked for the proposal: [Supabase full-text search](https://supabase.com/docs/guides/database/full-text-search),
[database function privileges](https://supabase.com/docs/guides/database/functions)
and [changelog](https://supabase.com/changelog). Verify relevant versions/docs again
before future changes, especially CLI hosted-target behavior. The changelog/docs
were checked during this implementation; the pinned CLI was not upgraded.
