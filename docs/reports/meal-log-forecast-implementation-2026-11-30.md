# Saved meal forecasting implementation and validation

Date: November 30, 2026. Scope: approved Plan 23 implementation in the dedicated
cloud development project and existing local app. Status: **engineering implemented;
formal acceptance partial**. No Git push or public deployment occurred.

[Plan 23](../planning/GlycoLens_23_Meal_Log_Forecast_Integration.md),
[ADR 0029](../decisions/0029-meal-log-forecast-selections.md),
[100-case catalog](../testing/meal-log-forecast-test-cases.md),
[case ledger](../testing/meal-log-forecast-results.json) and
[handoff](../tooling/meal-log-forecast-plan-handoff-2026-11-30.md) are the companion records.

## Delivered behavior

The app at http://localhost:3001 now connects saved food logs to the predictor.
Meal rows and details offer Forecast; the calendar offers complete day and meal-slot
selection. Checkboxes maintain a unique selection across pages, independently of
Copy. A persistent Review forecast bar opens the shared dialog. Removing entries
updates membership and triggers a debounced authoritative preview. Unsaved foods
never enter a request. The existing composer can save a planned/eaten meal and then
open this same review using its durable saved ID.

Review shows original times/revisions, frozen source portions, five nutrient totals,
unknown values with known subtotals where applicable, model limitations and the
owned virtual source/origin. One combined event requires explicit confirmation.
Independent mode creates separate comparisons, each with its own result/state.
Changing inputs invalidates confirmation. Refresh saved revisions reconciles edits;
owner-scoped cross-tab notification also invalidates review. Server revision checks
remain authoritative when notifications are unavailable.

Saved requests survive navigation/reload. Retry executes unfinished eligible groups;
successful results are reused. Results expose every contributing frozen meal and
revision, original portion facts, source/model provenance and existing chart/table
semantics. Old clients exclude group rows by default; new history explicitly opts in.
Group actuals/portion comparisons are unavailable. Exports and deletion cascades
include the copied inputs and group results.

Personal food snapshots can be reused in an explicitly labeled virtual-patient
scenario. Their real timestamps and personal nutrition totals remain unchanged.
This is not personal glucose prediction. Original-simulation requests require one
owned source and use consumed_at for logged events or recorded_at for planned events.
A day selector supplies meals; it does not create a continuous daily glucose curve.

## Implementation and phase disposition

| Phase | Engineering delivered | Acceptance disposition |
|---|---|---|
| F0 | Versioned modes/policies, model/limit contract, independent fixtures and preservation baseline | Partial: dedicated named personal-source error equivalence remains open |
| F1 | Row/detail/day/slot entry points, complete server resolution, owner/workspace selection state | Partial: full async/cross-scope/copy/paging interaction matrix remains open |
| F2 | Server saved-portion arithmetic, grouping, explicit origins, model/source eligibility, canonical preview | Partial: exhaustive context/missingness/time/race permutations remain open |
| F3 | Additive schema, immutable membership/context, RLS/trusted RPCs, idempotency and atomic writes | Partial: full-size restore, all forgery permutations and physical retention evidence remain open |
| F4 | Frozen common-adapter execution, shared lock, leases, stale commit checks, retry exhaustion | Partial: kill-during-predict/storage/network and broader concurrency matrix remains open |
| F5 | Optional durable save-to-review, responsive shared dialog, dynamic portions and review invalidation | Partial: full entry-point matrix and human accessibility remain open |
| F6 | Saved progress/history, group provenance/backlinks, compatible typed results, guarded actions/lifecycle | Partial: all bookmark/unit/accessibility/stale-response browser variants remain open |
| F7 | Offline regressions, SQL replay, real two-owner/model flows, 100 preview probes, production builds | Partial: installed Chrome blocked; broader batch resource/load/manual evidence remains open |
| F8 | Default-off capability, schema/API/UI local rollout, actual off/restart/on recovery and preservation | Partial: disable during active prediction and full interrupted deployment matrix remain open |
| P0/S0 | Gated contracts retained | Not implemented/enabled; all ten conditional cases remain NOT_RUN |

The 100-case ledger records **18 PASS, 68 PARTIAL, 1 BLOCKED, 13 NOT_RUN**.
Ten NOT_RUN cases are P0/S0; the other three are specifically unexecuted initial
variants. A high count of passing automated assertions does not turn a multi-variant
acceptance case into PASS. No unresolved failure was erased by a later rerun.

## Architecture, security and bounded storage

New backend selection routes/service resolve saved IDs through caller RLS, derive
owner identity from verified Auth and compute totals from saved snapshots. Preview
does not write, call a provider or invoke inference. Create revalidates the preview
digest and binds every revision before freezing inputs. Input order is canonical.
One request has one workspace, policy, execution source and model identity.

Migration [20261130201341](../../supabase/migrations/20261130201341_meal_log_forecast_selections.sql)
adds forecast_requests, forecast_request_groups and forecast_request_meals, plus a
nullable unique group anchor on forecasts. Composite owner references and active
session RLS protect reads; public/browser writes and privileged RPC execution are
revoked. The existing trusted gateway overwrites p_user with independently verified
identity. The old single-meal route, anchors and saved results are retained.

Migration [20261130203614](../../supabase/migrations/20261130203614_meal_forecast_capacity_reservations.sql)
adds a serialized logical-capacity check that includes pending result-copy
reservations, per-group/participant overhead and the required 100 MB reserve.
It rechecks admission/commit and makes the fifth failed attempt final. This forward
migration corrected a review finding: checking only current relation bytes and the
new request would undercount earlier pending results. Applied migrations were not rewritten.

Adopted limits are 50 meals, 10 independent groups, 1 MB serialized frozen request,
600 source insulin events, five attempts and a five-minute lease. Larger eligible
contexts can hit the byte cap before the cardinality cap. These are bounded
development limits, with no clinical or production-capacity guarantee.

Workers share the existing model lock. SQL claims current attempts and atomically
commits one result with 24 points. Expired/replaced workers cannot commit. A changed
meal during inference becomes STALE_REVIEW_REQUIRED; it cannot overwrite a successful
historical result. Pending work survives process restart. Gate-off stops new claims;
an already accepted attempt can finish its trusted commit, and owned reads remain.

The official [Supabase RLS guidance](https://supabase.com/docs/guides/database/postgres/row-level-security)
and [function privilege guidance](https://supabase.com/docs/guides/database/functions)
inform the explicit grants/revokes. Advisors reported no new selection-table security
warning. Existing private-table no-policy informational findings and the pre-existing
[development leaked-password protection setting](https://supabase.com/docs/guides/auth/password-security#password-strength-and-leaked-password-protection)
were not changed by this task.

The performance advisor also identifies five new foreign keys without a covering
index in its preferred column order. Existing primary/owner indexes support the
bounded request/group reads, but full retention/cascade plans are not accepted yet.
Index additions need measured plans and reserve accounting before a larger pilot;
see [the advisor's remediation guidance](https://supabase.com/docs/guides/database/database-linter?lint=0001_unindexed_foreign_keys).

## Actual validation

All commands used the real installed dependencies. The broken .venv executable
launcher was bypassed using the available runtime and an ignored bootstrap adding
the existing .venv site-packages; user runtimes/dependencies were not installed or altered.
Private logs/JSON/screenshots remain under .cache/meal-forecast and are not committed.
Code state is base f0beadd600efc07d4d0a474a8050e79af2d2f921 plus the dirty Plan 23
manifest; final file hashes are in .cache/meal-forecast/final-manifest.json.

| Check | Observed result | Reproducible entry point |
|---|---|---|
| Backend offline regression | 191 passed; existing TestClient deprecation warning | python -m pytest backend/tests -q -p scripts.quality.offline_pytest -p no:cacheprovider --basetemp=UNIQUE_WORKSPACE_PATH |
| Frontend regression | 123 passed in 25 files | node node_modules/vitest/vitest.mjs run |
| Frontend types/lint | Passed, zero lint warnings | node node_modules/typescript/bin/tsc --noEmit; node node_modules/eslint/bin/eslint.js . --max-warnings=0 |
| OpenAPI | Reviewed additive routes/models/history opt-in/paging; snapshot matches | python -m scripts.quality.check_api_contract |
| Ruff | Changed Python files check/format passed | python -m ruff check CHANGED_PYTHON_FILES |
| Disposable SQL rehearsal | All 24 migrations, 18 invariant checks pass | python -m scripts.testing.forecast_selection_database --output PRIVATE_PATH |
| Browser fixture journeys | 10 desktop/mobile bundled-Chromium checks pass | GLYCOLENS_E2E_PORT=3053; Playwright meal-forecast-selection.spec.ts |
| Real cloud/model journey | Six outcome groups pass; two-owner save/preview/combined Chronos/independent native/read/export/stale edit and cleanup | python -m scripts.testing.forecast_selection_cloud --allow-cloud --output PRIVATE_PATH |
| Real feature-off recovery | Off/API recreation preserves logs/ready requests/successes; on recreates and completes pending native request | Same runner with --recovery-only |
| Real model parity | Chronos and LightGBM legacy/new original-source full response exactly equal, including after capacity migration | Same runner with --parity-only |
| Preview profile | 100 expected-status probes; p50 816.8 ms, p95 1014.8 ms | python -m scripts.testing.forecast_selection_profile --allow-cloud --output PRIVATE_PATH |
| Production local build | API and web CPU images built; local services healthy on 8000/3001 | docker compose build api web; docker compose up -d --wait api web |

The SQL checks cover owner RLS/direct write denial, forged facts/ownership,
idempotency, no fake eaten meal, exact memberships, atomic invalid-output rollback,
24-point persistence, null legacy anchor, stale revision, busy/expired/replaced claims,
capacity admission and fifth-attempt final state. This is full-schema synthetic
replay, not a full-size private cloud-data restore.

Browser coverage includes 45 off-page selections, removal, explicit virtual review,
320/390/768/1024/1440 widths, separate Copy state, date clearing, partial-batch retry
without rerunning successes, saved reload, and planned/eaten save-before-review.
Screenshots were inspected; a UTF-8 separator display issue was corrected and the
ten journeys rerun. Human screen-reader/physical-device acceptance is separate.

The real combined saved-portion oracle was kcal175/C7/P8.75/F12.25/fiber1.75 from
three predeclared synthetic portions. The independent offline oracle remains
kcal410/C50/P37/F6/fiber5. One Chronos execution took 20.5 seconds including its cold
path; this single observation is not a p95 or a batch resource guarantee.

The profile made 20 probes each for single, 50 combined, 10 independent, unknown
unused calories and rejected unknown required fiber. Four independently guarded
runs used 177 actual cloud requests each, below the 250 per-run ceiling including
cleanup. Timing includes host TestClient plus real Auth/PostgREST; it excludes
production HTTP/browser latency, native 10-group inference, EXPLAIN/load and memory
acceptance. Deployed HTTP journey upstream calls were not instrumented by the host
transport; its report states that limitation. There were no paid provider calls or emails.

## Preservation, capacity and failed attempts

The user explicitly approved aggregate preservation checks after automatic review
initially rejected hashing health records without specific authorization. Only
counts and one-way checksums were returned. Normalization excludes the newly added
nullable group column; original meal, forecast and point counts and digests match
before migration and after all scoped fixture cleanup. No original record contents
or health identifiers are published here. All disposable Auth/food/source fixtures
were deleted using exact run-tagged inventory checks.

Final logical relation size was 283,140,096 bytes, leaving 16,859,904 bytes after the
100,000,000-byte reserve against the 400,000,000-byte development limit. The value
includes retained relation/index allocation after cleanup. It is not provider
physical/WAL free space, nor a validated long-term pilot retention projection.

Recorded corrected attempts include initial red unit tests, standalone PG lacking
extensions.digest (corrected to builtin sha256 before apply), inaccessible default
pytest temporary storage (unique workspace basetemp), ambiguous browser selectors
(exact labels), an interrupted Next test cache returning a 404 login (only the
verified task cache moved aside and regenerated), and a stopped forward-migration
generator caught by rehearsal before apply. Installed Chrome launch remains denied
with EACCES; bundled Chromium success does not relabel that Chrome/manual case.

## Recovery and remaining acceptance

To disable new selection execution locally, set
GLYCOLENS_MEAL_FORECAST_SELECTION_ENABLED=false in private configuration and recreate
the API with docker compose up -d --no-build --wait api. Keep both migrations and
all saved rows. To restore the controlled pilot, set true and recreate the API;
resume through the saved request history. Never reset/drop the database, rewrite
old meal timestamps, or delete user records for rollback. The tracked template
continues to default false; the existing local pilot is true.

The main open acceptance work is human installed-Chrome/keyboard/zoom/screen-reader
review, full source/time/missingness/async permutations, 1/5/10-model-batch and
competing-client memory/load distributions, physical/WAL/retention projection,
and the complete lost-response/storage-outage/mid-predict crash matrix. These are
explicit ledger gaps. No formal public-release sign-off is claimed.

P0 genuine personal physiology and S0 continuous timed meal schedules remain gated.
Chronos retains its failed synthetic meal-response sensitivity result; native
LightGBM retains limited carbohydrate sensitivity and unverified transfer/coverage.
Integration, real-model parity and preserved logs establish engineering behavior,
not clinical meal-response accuracy. No research cohorts, weights, calibration,
catalog admission or insulin/treatment behavior changed.

Final documentation review, secret/scope diff checks and one code-only Graphify
refresh are delivery checks. Graphify is developer tooling; no external semantic
extraction is enabled and optional SQL AST coverage remains separately qualified.
