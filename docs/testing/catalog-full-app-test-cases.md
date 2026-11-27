# Full catalog application integration test design

Date: November 24, 2026. Status: **DESIGNED — all 48 cases NOT_RUN**.
[Plan 21](../planning/GlycoLens_21_Full_Catalog_App_Integration.md) defines the
proposed implementation and phase gates.
[Execution ledger](catalog-full-app-results.json) is the source of actual results.
These are test designs; no executable test suite or new passing feature is claimed.

## Requirements

| Requirement | Meaning |
|---|---|
| R1 | Every migrated entity is discoverable, searchable and viewable |
| R2 | Independent, evidence-bound action eligibility and truthful missingness/provenance |
| R3 | Authoritative portions, saved totals and frozen meal facts |
| R4 | Customized batch quantities and servings scaled once from ingredient facts |
| R5 | Compatible owner-bound discovery/canonical favorites |
| R6 | Authentication, privacy, owner/workspace and private RPC boundaries |
| R7 | Usable search/detail/scan flows with explicit degradation and accessible navigation |
| R8 | Immutable releases, coherent activation, preservation, retry and rollback |
| R9 | Measured full-size capacity and bounded performance |

## Fixtures and evidence rules

Use synthetic food names/nutrients/owners and independent numerical oracles.
Full frozen source data stays in ignored private storage and supplies aggregate
coverage/capacity evidence only; do not check in row extracts. SQL fixtures use a
disposable plain PostgreSQL process before controlled cloud development acceptance.
Managed Auth/RLS/HTTP cases require the exact approved development target, scoped
disposable owners and inventory-based cleanup. No source writes, new paid model/
provider calls, medical accuracy claim or real health-data fixture is required.

P0 cases block data/security/rollout correctness; P1 cases block complete feature
acceptance. Both priorities remain required. Case rows can contain scenario
variants; every listed variant needs evidence before its row is PASS.
Expected outcomes are requirements, not observations.

Implementation paths below retain original design locations. Executed tests are
now mapped in the actual ledger and execution report; proposed paths are not proof
that every scenario variant exists. Keep numerical rules
at the lowest effective layer; repeat only the specific boundary needed for
database, real cloud or browser proof.

## Test cases

| ID | Requirement | Priority | Layer | Fixture/scenario | Expected evidence | Implementation location |
|---|---|---|---|---|---|---|
| FC01 | R1 | P0 | Data | Frozen approved snapshot; wrong-target negative case | Reconcile 33,194 recipes, 11,397 products and 5,429 ingredients; refuse target/snapshot drift before dispatch | scripts/catalog/ (proposed discovery baseline runner) |
| FC02 | R2 | P0 | Unit/data | Frozen snapshot; profile-only recipe evaluation | Reproduce 16,376 profile-only recipe candidates, including existing admitted recipes; explain any drift | tests/quality/test_catalog_selection.py |
| FC03 | R2 | P0 | Unit/data | Frozen products plus synthetic valid/invalid/colliding GTINs | Reproduce 3,782 nutrition candidates and 412 additional name-only products; no invalid/ambiguous barcode enables lookup | tests/quality/test_catalog_selection.py |
| FC04 | R2 | P0 | Unit/data | Frozen ingredients; missing/negative/conflicting facts | Reproduce 2,098 admitted ingredients without changing underlying fact rules | tests/quality/test_catalog_selection.py |
| FC05 | R2 | P0 | Unit | Synthetic missing/zero nutrients with overlapping flags | Keep unknown distinct from zero and report overlapping reasons without treating missing density inputs as proven physical impossibility | tests/quality/ (proposed eligibility tests) |
| FC06 | R2 | P0 | Unit | Synthetic duplicate/missing/conflicting fact records | Require explicit fact authority and agreement; do not choose an arbitrary duplicate or summary value | tests/quality/ (proposed eligibility tests) |
| FC07 | R3 | P0 | Unit | Synthetic unsupported units/basis, nonfinite values and conflicting yield | Reject unsupported conversions, invalid values and conflicting yields; verify kcal/g and supported normalization once | tests/quality/test_catalog_contracts.py |
| FC08 | R2 | P1 | Unit/UI | Synthetic generated/estimated lineage and valid reported fields | Show source/provenance status; no independent-verification claim or automatic calculation admission | frontend/src/features/catalog/ (proposed discovery tests) |
| FC09 | R1 | P0 | SQL/data | Full frozen source restored in disposable PostgreSQL | All 50,020 typed source identities appear exactly once in discovery; no ghost canonical references | tests/sql/ (proposed discovery coverage acceptance) |
| FC10 | R8 | P0 | SQL | Tagged synthetic partial/interrupted load | Identical retry resumes; changed payload/snapshot fails; partial discovery releases remain hidden | tests/sql/ (proposed discovery import acceptance) |
| FC11 | R8 | P0 | SQL | Synthetic complete/incomplete releases and receipts | Recompute exact count/digest before sealing; sealed discovery/canonical payloads reject mutation | tests/sql/ (proposed discovery release acceptance) |
| FC12 | R8 | P0 | SQL concurrency | Two sealed bundle pairs; concurrent reader/cutover; induced failure | Activation and rollback change both pointers atomically; legacy activation cannot mismatch the active bundle; no mixed-release read/save | tests/sql/ (proposed bundle concurrency acceptance) |
| FC13 | R1 | P1 | SQL/API | Synthetic names, aliases, brands and identical names across kinds | Search and supported filters resolve expected results; stable pages have no duplicates/skips under a fixed release | tests/quality/ (proposed discovery API tests) |
| FC14 | R6 | P0 | API | Malformed/oversized query and cursor; wildcard/SQL-like strings | Enforce bounds, query/filter/release-bound cursors and parameterized reads; reject stale/tampered cursors without data leakage | tests/quality/ (proposed discovery API tests) |
| FC15 | R1/R6 | P1 | API | Synthetic long instructions, many components and unsafe source links | Return allowlisted fields and explicit bounded component pages; sanitize links, render text, omit internal review/evidence and credentials | tests/quality/ (proposed discovery API tests) |
| FC16 | R9 | P1 | SQL performance | Full-size restored index; fixed representative query set | Record query plans and warm SQL p95 <=250 ms across >=100 probes; index correctness verified separately from wall-time noise | scripts/catalog/ (proposed discovery rehearsal) |
| FC17 | R6 | P0 | Cloud HTTP/SQL | Anonymous requests to every new read/write/admin RPC | Anonymous access denied; importer/seal/activation privileges remain operator-only | tests/cloud/ or guarded scripts/catalog/ acceptance |
| FC18 | R6 | P0 | Cloud HTTP/UI | Authenticated direct raw-schema calls; inspected browser responses | Browser cannot read archive/discovery tables or obtain server credentials; only intended authenticated API responses succeed | tests/cloud/ or guarded scripts/catalog/ acceptance |
| FC19 | R6 | P0 | API | Signed-in user submits arbitrary RPC name, owner ID or capabilities | Session derives owner; allowlist blocks operator dispatch; supplied capabilities never authorize meals | tests/quality/ (proposed discovery API tests) |
| FC20 | R5/R6 | P0 | Cloud SQL/API | Two disposable owners with separate favorites | Owner A cannot read/change owner B favorites through any endpoint or direct table path | tests/cloud/ or guarded scripts/catalog/ acceptance |
| FC21 | R5 | P1 | SQL/API | Duplicate favorites, 1,000-limit boundary and same UUID across kinds | Idempotent upsert, bounded total and complete composite-cursor paging; no duplicate user/kind/source references | tests/sql/ (proposed favorite compatibility acceptance) |
| FC22 | R5/R8 | P0 | SQL/UI | Legacy canonical favorite; browsing-only favorite; bundle rollback | Original reference remains unchanged; browse/log availability explicit; old UI tolerates new target shapes and data survives rollback | tests/sql/ and frontend/src/features/catalog/ |
| FC23 | R5/R6 | P0 | Cloud API | Run-owned disposable account with both favorite target types | Account deletion cascades owned favorites and test cleanup removes only recorded run-owned fixtures | tests/cloud/ or guarded scripts/catalog/ acceptance |
| FC24 | R6 | P0 | Cloud/UI | Revoked session plus account switch/logout with drafts | Stale sessions denied; private draft/favorite state does not cross identities or workspaces | frontend/e2e/ (proposed full catalog journey) |
| FC25 | R1/R2 | P0 | UI | Complete, missing and conflicting discovery nutrients | Every fixture can be viewed; missing stays Unknown; unsupported meal/customize actions disabled with useful explanations | frontend/src/features/catalog/ (proposed discovery tests) |
| FC26 | R2/R6 | P0 | API/SQL | Browsing-only source submitted as canonical or customized meal | Server rejects forged reference, false capability and source-snapshot-as-serving-release attempts | backend/tests/test_catalog_meals.py and tests/sql/ |
| FC27 | R3 | P0 | Unit/SQL | Recipe: 800 kcal whole recipe, yield 4, consumed 1.5 servings | Independent oracle yields 300 kcal; saved portion and provenance match; no second division | tests/quality/test_catalog_contracts.py and tests/sql/ |
| FC28 | R3 | P0 | Unit/API | Whole/per-serving recipes with grams/cups and unknown mass | Reject incompatible units and guessed mass; preserve supported serving fractions | tests/quality/test_catalog_contracts.py |
| FC29 | R3 | P0 | Unit/SQL | Product: 200 kcal per 40-g serving; consume 30 g | Normalize to 500 kcal/100 g once and save 150 kcal; nullable barcode does not alter calculation | tests/quality/test_catalog_contracts.py and tests/sql/ |
| FC30 | R3 | P0 | API/UI | Product without positive mass; global approximate measure | Browse remains available; unsupported gram/cup/piece logging blocked; generic conversions do not override missing evidence | tests/quality/ and frontend/src/features/catalog/ |
| FC31 | R4 | P0 | Unit/SQL | Customized batch: 40-g component, yield 4, consume 1.5; ingredient 200 kcal/100 g | Expand to 15 g and 30 kcal; server validates batch state and freezes resolved component facts and parent provenance | backend/tests/test_catalog_meals.py and tests/sql/ |
| FC32 | R4 | P0 | Unit/UI/SQL | Custom recipe optional line removed; altered grams; unresolved/product component | Recalculate only included eligible ingredients; no inherited original-profile nutrients; unsupported composition prevents customization | frontend/src/features/catalog/ and tests/sql/ |
| FC33 | R3/R4 | P0 | SQL | Mixed provider, direct catalog and customized ingredients; fractional decimals | Independent summed oracle matches final three-decimal totals; scale each input exactly once; preserve snapshot types and unknown behavior | tests/sql/ (extend typed meal acceptance) |
| FC34 | R3/R8 | P0 | SQL/API | New draft from inactive release and existing meal frozen snapshot | Reject new stale reference; preserve permitted revisions from that meal's prior server snapshot; no historical re-resolution | tests/sql/ and backend/tests/test_catalog_meals.py |
| FC35 | R3/R8 | P0 | API/UI concurrency | Draft changes or bundle switches after preview | Invalidate review on quantity/yield/input changes; stale preview/save returns review-required conflict; never silently save new facts | frontend/e2e/ and tests/sql/ |
| FC36 | R3/R6 | P0 | SQL/API | Run-owned meal retries, stale revisions, cancel/copy, planned/eaten states | Preserve idempotency, revision ownership and workspace; copies/plans/cancellations do not add duplicate eaten nutrition | backend/tests/test_catalog_meals.py and tests/sql/ |
| FC37 | R7 | P1 | Browser/manual | 320/390/1280-pixel layouts and keyboard-only interaction | No overflow/hiding quantities; clear units/status/actions; labeled inputs, focus recovery and accessible navigation | frontend/e2e/ and recorded manual browser protocol |
| FC38 | R7 | P1 | UI | Slow/out-of-order search, no match, RPC error and retry | No stale result replaces current query; distinct loading/empty/error states; retries retain context without duplicate actions | frontend/src/features/catalog/ (proposed discovery tests) |
| FC39 | R7 | P0 | API/UI | Valid catalog barcode with usable/browsing-only product; invalid code; genuine no match | Catalog first; found product status retained; invalid code rejected; only genuine absence offers labeled provider fallback | frontend/src/features/meal/MealComposer.test.tsx and API tests |
| FC40 | R7 | P1 | API/UI | Catalog/provider outages, unsupported barcode and bounded provider fixtures | Do not disguise outage as 404 or overwrite source facts; explicit recoverable fallback; no new paid live calls required | frontend/e2e/ and provider adapter fixtures |
| FC41 | R7/R6 | P0 | Browser | Personal and /demo search/favorite/detail/deep-link paths | Open matching workspace composer and draft; no source borrowing, personal/synthetic crossover or accidental timestamp rewriting | frontend/e2e/ (proposed full catalog journey) |
| FC42 | R1/R7 | P1 | Browser | Kind/cuisine/category changes and stale pagination cursor | Reset invalid filter/page state; preserve supported query context; prevent cross-kind or cross-release result mixing | frontend/e2e/ (proposed full catalog journey) |
| FC43 | R8 | P0 | Cloud readback | Pre-existing users/meals/forecasts identities and snapshot digests | After scoped tests/cleanup, original records and relevant digests unchanged; archive sealed/hash identity unchanged | guarded scripts/catalog/ acceptance and sanitized report |
| FC44 | R3/R6 | P0 | Cloud API/model transport | Run-owned simulated catalog/custom meal; personal meal without connector | Persist exact nutrients and run bounded existing model transport in simulation; personal connector restriction remains; no accuracy/retraining claim | guarded scripts/catalog/ acceptance |
| FC45 | R8 | P0 | SQL/cloud/UI | Interrupted load, failed post-cutover check and feature flag off | Restore prior bundle/serving pointer and prior UI; preserve archive, saved meals and owned new favorites; no destructive rollback | tests/sql/ and guarded scripts/catalog/ acceptance |
| FC46 | R2/R7 | P1 | UI/manual | Generated/incomplete source, unsupported actions and forecast context | Explain source and missingness in plain language; no medical-safe label or independent-verification claim; retain model limitations | frontend/e2e/ and recorded manual browser protocol |
| FC47 | R6 | P0 | Static/privacy | Public candidate file list, generated contracts and container exclusions | No source food rows, health data or credentials in public artifacts; private fixtures stay ignored; server key never enters frontend bundle | existing scripts/quality/ public-file checks |
| FC48 | R9/R8 | P0 | Rehearsal/cloud observation | Exact full layout with retained prior release; >=100 controlled API probes | Logical DB plus 100 MB reserve <=400 MB; measure old/new indexes/metadata, API p95 <=1.5 s and provider physical/WAL headroom; record limitations | scripts/catalog/ rehearsal and guarded acceptance |

## Execution order and completion

- Phase 0/1: FC01–FC08; baseline observations do not replace future reproducible cases.
- Phase 2: FC09–FC22 using synthetic SQL/API fixtures; real cloud variants remain pending.
- Phase 3/4: FC25–FC42 plus scoped regressions, security and failure/recovery variants.
- Phase 5/6: FC17–FC24 real cloud variants and FC43–FC48; rerun changed boundaries only.
- Record partial variants as incomplete with explicit evidence, never mark the whole
  row PASS from a smaller fixture-only path.
- All 48 rows require actual expected/observed values, timestamp, runner/environment,
  revision/migration/bundle identity and redacted evidence for final acceptance.
- Historical migration/Chronos results remain separate. Headless browser tests do
  not establish manual Chrome/accessibility, camera, independent nutrition or
  clinical acceptance. Provider disaster recovery is outside this feature plan.
