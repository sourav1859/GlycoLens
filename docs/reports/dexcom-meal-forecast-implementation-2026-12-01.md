# Dexcom meal-to-trend delivery evidence

Date: December 1, 2026 (America/New_York).
Status: **Approved one-account local pilot enabled; formal acceptance remains partial.**

The latest [validation continuation](#validation-continuation-after-user-authorization) closes the previously unfinished automated work and fixes a frontend validation gap. Current ledger: **57 PASS / 3 PARTIAL / 12 NOT_RUN**. The later [approved activation](#approved-single-account-local-pilot) records the local exception and deployed observations. Earlier implementation measurements below are dated checkpoints, not the current list of remaining work.

The user authorized Plan 25's core implementation. This delivers saved-food association with a Chronos **CGM-only glucose trend**, not a model of dinner's effect. The existing native events model remains unavailable for Dexcom. A separately verified native-CGM artifact and meaningful meal-response research are conditional work, not completed deliverables.

## Implemented behavior

- Existing per-entry, meal-slot/day and after-save selection feeds the source-aware review. After-save wording is neutral: “Review forecast options after saving.” Saved IDs/revisions are resolved on the server; unknown nutrients remain unknown and do not block C1.
- Explicit Dexcom sandbox context, model options and blockers, source/capture/age, hypothetical acknowledgement and CGM-only limitations precede execution. Portion/removal changes reset review. Combined/separate groups share one prediction within a request.
- `dexcom_cgm_alignment_v1` preserves raw timestamps and availability facts. It matches 24 five-minute slots at the actual latest exact origin with inclusive +/-30s tolerance. Missing, ambiguous, censored, invalid-unit and future/unavailable observations are not filled. The operational source-age ceiling is 48h; this is not medical freshness.
- Raw charts use point markers and connect only positive intervals <=330s; censored/missing markers and tables preserve gaps and quality. Forecast tables scroll within their container on mobile. V3 results retain raw/model time, signed offsets, model/policy identity and limitations.
- Typed capabilities, preview/create/read/list/execute endpoints live under `/api/v1/integrations/dexcom/sandbox`. Browser submissions cannot supply CGM arrays, food totals, owner IDs, artifact paths or alignment parameters. The old untyped `/execute` remains denied.
- Separate owned context/request/group/prediction tables, SELECT RLS, service-only RPCs and exact active Auth-session checks preserve legacy simulator tables/contracts. Input/result triggers protect frozen snapshots. Exports include the four new tables; account deletion cascades them.
- Epoch-bound durable claims, attempts, leases, shared model lock and commit-time meal/source checks protect retries and late results. One request computes one C1 curve. Pinned Chronos weights share the existing adapter cache and load offline; no training or fallback model is invoked.
- A 180s soft compute/commit ceiling, 300s durable lease and 2 GiB sampled process-RSS ceiling are frozen for the single-worker pilot. They reject admission/success; they do not kill synchronous computation or guarantee physical host capacity. A client timeout requires saved-status reconciliation.
- Five contexts, five requests and 20 groups per owner; 50 meal references/10 groups per request; context/input/output caps and the existing shared 100 MB reserve/400 MB logical operating limit are enforced. Oversized combined food reviews reject before retaining a context. Complete exact-byte/group-boundary acceptance remains partial.

Source-labelled history is at `/research/dexcom/forecast-requests` and its request detail route. It remains readable after compute-pilot removal/disconnect and does not populate personal glucose or legacy simulator history.

## Applied schema and local state

Dedicated managed development project: `ecynkzptuslkuhjikzfc`.

| Migration | Result |
|---|---|
| `20261201050156_dexcom_source_forecasting.sql` | Applied after transaction/rollback rehearsal; default-off control, tables, constraints, RLS/RPC and shared reservations |
| `20261201051334_sandbox_trend_origin_instant.sql` | Applied forward fix; compare UTC instants across `Z`/`+00:00` serializers |

The serializer mismatch was reproduced as a failing real database test before the forward fix. The same fixture then passed in a rolled-back transaction. No applied migration body was edited. Local filenames match managed migration history.

Local API/web images were built and the existing services restarted on ports 8000/3001. Both are healthy; the unrelated application on port 3000 was untouched. The application execution flag remains absent/default false in private configuration; the shipped template is false and the durable control is false. The base connector, OAuth authorization, existing native flag, weights and calibration remain unchanged.

Aggregate preservation after schema/fixture checks:

| Item | Observed |
|---|---|
| Original meals | 5; checksum `698f924569bbd504876dd82903f63e46` unchanged |
| Original forecasts | 4; checksum `fc620691b94fd6f72dd24253eab1ee30` unchanged |
| Imported integration records | 266 retained |
| New retained sandbox requests | 0 |
| Retained authored DB fixture owners | 0 |
| Logical retained relations | 284,360,704 bytes at the recorded post-migration checkpoint |

The approximately 15.6 MB remaining below the logical operating limit after the reserve is a dated aggregate, not evidence of provider physical/WAL free space. Remeasure before activation or significant new retained data.

## Executed validation

Commands use the existing pinned environment; Windows `.venv` launcher repair was not required. Private log paths below are ignored and contain no login credentials.

| Check | Actual outcome |
|---|---|
| `pytest backend/tests -q` | 346 passed at the full-regression checkpoint. Final affected new suites: 84 passed, including subsequent size/capability/purpose checks. Earlier model-ID rejection failure was fixed and rerun. |
| `vitest run` | 145 passed / 27 files; affected integration/selection suite rerun: 28 passed |
| Playwright: new Dexcom + existing sandbox + meal selection | 22 passed across desktop/mobile; final new-result/provenance/layout subset: 6 passed |
| `tests/sql/dexcom_forecasting.sql` | Selected real managed service-role/RLS/epoch/lease/cap/cascade variants passed, all inside BEGIN/ROLLBACK |
| OpenAPI snapshot | Reviewed snapshot matches typed routes; v1/v2 contracts preserved |
| Python lint, frontend lint/typecheck and builds | Passed at recorded checkpoints; final artifact verification accompanies this report |
| Authored offline Chronos smoke | Three final repeated C1 predictions, all 24 finite ordered endpoints; max difference 0.0 mg/dL against 0.001 predeclared tolerance |
| Prepared pilot readiness | Connected; 266 retained records; **24/24 aligned readings ready**. Chronos blocker is `FORECAST_EXECUTION_DISABLED`; native options retain compatibility blockers. |

The read-only pilot observation used a temporary verifier Auth session, signed it out, read no meals, wrote no application records and made no Dexcom/model calls. It is observational readiness evidence, not a formal model-accuracy or meal-effect result.

Final fresh-process offline profile: cold process 11.245s; warm predictions 0.0653/0.0654s; sampled peak process RSS 979,099,648 bytes at 20ms intervals. An earlier three-call profile measured 17.283s cold and approximately 979 MB RSS. Total real model calls in this implementation cycle: six, all on independently authored inputs; no new provider calls, training or calibration. These are software/resource measurements, not glucose accuracy, clinical coverage or useful dinner response.

Named evidence: `.cache/gl25-backend-final.log`, `.cache/gl25-backend-last-focused.log`, `.cache/gl25-frontend-regression.log`, `.cache/gl25-playwright-regression.log`, `.cache/gl25-playwright-final.log`, `.cache/gl25-model-profile-final.log`, `.cache/gl25-pilot-readiness.json`. Desktop/mobile authored screenshots were visually inspected; no real account data was captured.

Final targeted backend receipt is `.cache/gl25-delivery-backend-focused.log` (84 passes). Final copy-only meal-screen changes pass lint; attempted standalone MealComposer/MealDetail test filters found no such files and are not counted as test passes. Existing functional/browser evidence is listed separately above.

## Formal acceptance and remaining work

At the initial implementation checkpoint, the [72-case ledger](../testing/dexcom-meal-forecast-results.json) recorded **18 PASS, 41 PARTIAL, 13 NOT_RUN**. Current results are in the continuation below. Test-run counts do not automatically pass catalog variants. Plan 23/24 ledgers remain unchanged. No clinical, personal-source or meal-effect capability is accepted.

Those originally unrun automated variants are now covered by the continuation. Human screen-reader/keyboard/200% zoom and off-device/full restore remain pending. The subsequent one-account local activation uses a separate explicit user exception, recorded below; it does not close those checks.

Automatic approval review initially rejected the committed contention setup because it exceeded the earlier execution-off authorization. That first setup did not run. The user subsequently authorized completing the unfinished validation; the [fixture setup](../../tests/sql/dexcom_forecast_claim_fixture.sql), [claim/admission checker](../../scripts/validation/check_dexcom_forecast_claims.py), and [exact cleanup](../../tests/sql/dexcom_forecast_claim_cleanup.sql) have now run successfully. No approval rejection remains outstanding for those completed tests. Normal live execution stayed off.

## Rollback and next gate

To roll back the approved scoped local pilot, disable durable control and rotate its epoch **before** setting the environment flag false and recreating the single worker. The reviewed helper is `scripts/dev/set_dexcom_forecast_control.py --state disabled`. Do not drop schema, erase meals/history, disconnect OAuth or reset the hosted database to roll back inference. If storage cannot be reached, stop workers and reconcile durable state before claiming invalidation.

Before broader rollout, complete the remaining human/recovery and formal authored rollout checks; the local exception below permits only the existing account. Conditional LightGBM C1 needs a compatible verified artifact and transfer evidence; meal-conditioned forecasting needs independently permitted untouched matching outcomes and a separately frozen research protocol.

Final public-artifact audit scanned 823 public files and 42 deployed browser files against private credential bytes with zero matches; 960 relative documentation links resolved. Earlier Plan 23/24 acceptance counts remain unchanged. Whitespace, Python lint, frontend lint/type checking and the API snapshot pass. An expected private-control “RLS without browser policy” informational advisory is present; its browser privileges are revoked. The existing Auth leaked-password warning is unchanged.

Documentation reviewed/updated: planning 00/01/02/03/04/05/06/08/09/10/17/18/19/23/24/25, root README and ADR 0031/index. Plan 07 remains unchanged because no literature ranking or scientific result changed. Graphify was ACTIVE for the initial relationship query; important paths and SQL were verified directly. Final graph status is recorded in the ignored refresh receipt and delivery response. Optional SQL AST coverage is unavailable; direct SQL evidence is authoritative.

Primary implementation references checked: [Supabase RLS](https://supabase.com/docs/guides/database/postgres/row-level-security), [database functions](https://supabase.com/docs/guides/database/functions), [current changelog](https://supabase.com/changelog). No dependency upgrade was made. Existing Auth leaked-password-protection advisory remains a separate project setting; this work did not change Auth configuration.

## Validation continuation after user authorization

The user authorized completing the unfinished validation, including the temporary disposable-fixture controls previously rejected by automatic approval review. Tests kept the normal Docker execution flag off. Only isolated test processes allowed their two run-tagged owners; durable control was disabled/rotated and exact fixtures deleted afterward. There is no outstanding rejection for these completed tests.

At the end of validation, before the later scoped activation, the 72-case ledger was **57 PASS / 2 PARTIAL / 13 NOT_RUN**. The two partial core cases are human accessibility (`DF-E4-010`) and operational recovery/preflight (`DF-E7-001`). Normal activation (`DF-E7-002`) remains unrun; the other 12 NOT_RUN cases are conditional LightGBM/meal-response research. Native-manifest repetition in E1 is conditionally inapplicable until an artifact is admitted; no native case was passed or history length fabricated. Prior Plan 23/24 ledgers are unchanged.

Completed acceptance evidence:

| Area | Actual result |
|---|---|
| Authenticated meal journey | Two real managed Auth owners; actual reviewed dinner saves, selection, preview/create/execute, reload/history/export and fresh-password hard deletion. Planned dinner review excludes it from eaten totals; forecast execution preserves exact original dates and daily nutrition. |
| Concurrency/admission | 24 requests/eight workers yield one claim and 23 reconciliations. A separate 24-create race admits four alongside one existing request and rejects 20 at the five-request cap. A real second API process reconciles a running job without recomputing. |
| Timeout/restart | Real loopback HTTP timeout leaves computation running, blocks duplicate execution and allows status recovery. A deliberately hung worker is killed; retry before the actual 300s lease cannot claim, and retry after expiry succeeds. SQL rejects the superseded attempt and bounds retries. |
| Commit/status failures | Injected managed commit failure stores retryable state and recovers. A response lost after a real commit retains SUCCEEDED and does not recompute. Simultaneous finish/status failure leaves RUNNING with no partial result; lease recovery is demonstrated separately. |
| Source/meal lifecycle | READY and RUNNING cancellation, disconnect, revision/generation and off-on epoch changes invalidate work. Actual later authored correction changes a new preview while old meal/context/result/export stays frozen. Two browser tabs exercise BroadcastChannel invalidation, revision refresh and cancellation blocking. |
| Exact limits | 50/51 meals, 10/11 groups, five/six requests and contexts, 20/21 total groups. Managed SQL admits exact 131,072/262,144/65,536-byte context/request/result JSON and rejects +1 byte without partial retention. A one-row visible page still resolves all 50 eligible day entries and 48 dinner entries; 51 is rejected without truncation. |
| Privacy/ownership | A/B RLS on all four tables, no anon reads/browser writes/private-control access, cross-owner foreign keys, expired exact sessions, owned export after compute removal/disconnect and deletion cascades. Exact cleanup also succeeds when repeated. |
| Actual models | Two additional real Chronos C1 executions on independently authored managed contexts; exact original-versus-selection parity for real virtual Chronos and LightGBM. Across implementation plus continuation: 12 real calls (eight C1 smoke/journey calls, four virtual parity calls). No new provider calls, training or calibration. |
| Frontend correctness | Eight authored guard cases initially failed, reproducing acceptance of contradictory model/source/policy and malformed history. The guard now checks Chronos C1 identity, feature/policy, synthetic source, aware time grid, offsets, quality and finite values. Valid v3 remains accepted; legacy v1/v2 contracts are unchanged. The fix was built and installed in local web only. |
| UI/recovery | Planned/logged after-save dinner journeys require fresh Dexcom confirmation. Slow double-click creates once; a lost create response reuses its key. Owned history renders all unfinished/terminal states using GET only and discards late responses from an earlier owner. |
| Rollback | An injected operator storage failure cannot falsely report successful disable. An isolated idle worker is actually stopped, then real durable disable rotates the epoch and reconciles storage. No shared database outage or normal API-worker stop was induced. |

Final focused backend suites: **115 passed**. The earlier full backend checkpoint was 346 passed; no new full-backend count is inferred. Final frontend regression: **174 passed / 28 files**. Final new desktop/mobile journeys: **12 passed**, including two-tab and planned/logged after-save flows; earlier combined legacy/sandbox browser regression remains 22 passed. Ruff, frontend lint/type checks, Docker web build and local health checks pass. The initial fixture-format/unique-ID errors and an incorrect HTTP-error assertion were corrected; every failed fixture was cleaned. A service-role test correctly denied direct mutation of Auth sessions; the expired-session fixture was instead prepared by the authorized test setup, with no grants broadened.

Reproducible runners: [managed journey/failure matrix](../../scripts/validation/validate_dexcom_forecast_journey.py), [claims/admission](../../scripts/validation/check_dexcom_forecast_claims.py), [SQL lifecycle/boundaries](../../tests/sql/dexcom_forecasting.sql), [complete meal selection](../../scripts/validation/check_dexcom_meal_selection_limits.py), [rollback rehearsal](../../scripts/validation/rehearse_dexcom_forecast_rollback.py), [key recovery](../../scripts/validation/check_dexcom_key_recovery.py), [physical telemetry](../../scripts/validation/check_dexcom_forecast_capacity.py), and [readiness/evidence validator](../../scripts/validation/validate_dexcom_forecasting.py). Runners are opt-in and target the dedicated managed development project; scripts that create fixtures verify run tags before cleanup. Isolated model substitution is explicit and never accuracy evidence.

Private sanitized receipts: `.cache/gl25-managed-recovery.json`, `gl25-managed-final-matrix.json`, `gl25-meal-lifecycle.json`, `gl25-admission-race.log`, `gl25-selection-boundaries.json`, `gl25-legacy-parity.json`, `gl25-rollback-rehearsal.json`, `gl25-local-key-recovery.json`, `gl25-physical-capacity.json`, `gl25-closure-backend.log`, `gl25-final-all-frontend.log`, `gl25-closure-playwright.log`, `gl25-final-pilot-readiness.json` and `gl25-closure-audit.json`. No login credential file was created; passwords/tokens remained in memory. Provider observations remain separate from formal fixtures.

The [official Supabase Metrics API](https://supabase.com/docs/guides/observability/metrics) closed the prior physical-visibility gap: at 15:59 UTC the `/data` filesystem had 1,454,133,248 available bytes out of 2,077,073,408, and reported WAL was approximately 128 MiB. SQL also observed zero WAL retained by replication slots. These are dated measurements, not a capacity guarantee. Retained logical relations remain around 284.6 MB; the 100 MB reserve/400 MB limit still governs admission. No paid upgrade, quota change or database reset occurred.

The existing backup in the user's chosen `Capstone/vault/GlycoLens-Dexcom-Sandbox` directory matches the active keyring and restores independently authored ciphertext. It is on the same computer; off-device/full recovery remains pending. The user explicitly requested human keyboard/200%-zoom/screen-reader checks remain pending. At that pre-activation checkpoint, the normal app and durable execution switches were restored to false, with no retained fixture users or sandbox requests. Original five meals/four forecasts and 266 integration records are preserved; before/after row-JSON aggregate hashes in this continuation match (`a2d32376a5d30d9fac1542715d9feb07` / `dd162f31e78f86b4383e3852d5650ce4`). The earlier report's checksum representation is a separate dated checkpoint.

Normal activation was separate from the validation. Plan 25's E7 exit originally required all core gates before activation. The user subsequently approved the concrete one-account local exception below with human/off-device checks pending. No Dexcom credential or new consent is missing, and this authorization must not be requested again for the same scope.


## Approved single-account local pilot

On December 1 the user explicitly answered **“Enable the scoped local test pilot”** to the proposal to record an exception for pending human accessibility and off-device recovery. At **16:58 UTC**, the ignored local configuration was changed to enable execution, only the existing API worker was recreated, and the reviewed service-only helper enabled durable execution with a new epoch. The connector allowlist still contains exactly the original disposable account; the shipped `.env.example` stays false. No public release or personal-CGM activation is authorized.

The deployed API verifies the signed disposable-account tag and reports **Chronos available, 24/24 usable samples, 266 imported records**, and private/no-store responses. The two LightGBM options remain unavailable for their existing compatibility/artifact reasons. Untrusted Origin and unsupported schema probes are rejected; a nonexistent request returns owned-resource 404. A fresh transient tagged Auth-only account outside the allowlist receives **403 TEST_ACCOUNT_ONLY** for both capabilities and execution and is deleted exactly afterward. No login credential file was created. Temporary verifier sessions are closed without signing out the user's browser.

Activation called neither Dexcom nor a forecasting model and read no meal contents. Aggregate checks still show five meals, four legacy forecasts, 266 integration records and zero new sandbox requests/contexts. Meal/forecast row-JSON checksums match the preflight. The unrelated service on port 3000 was untouched; web/API remain on 3001/8000.

Current acceptance is **57 PASS / 3 PARTIAL / 12 NOT_RUN**. `DF-E7-002` is PARTIAL: independently authored positive-control journeys/model execution and deployed scope checks exist, but the formal authored rollout repeat through the normal enabled runtime is not claimed complete. The existing provider-backed readiness is **OBS only** and cannot pass that formal case. The other partial cases remain human accessibility and off-device/full recovery; all 12 conditional native/meal-response cases remain unrun. The user accepted these limitations for this local pilot, not as formal passes or broader release permission.

To try it: refresh localhost:3001, save a dinner in the personal workspace, choose the saved meal(s) for forecasting, select **Dexcom sandbox CGM-only trend**, review the source-time scenario and choose Chronos, then run. If source history becomes too old or incomplete, sync a bounded history window and refresh the review. This is a retrospective glucose trend at the imported source time: dinner composition, portions and profile do not affect its curve. It is not a prediction of the user's actual dinner response.

Sanitized local receipts: `.cache/gl25-approved-activation.json`, `.cache/gl25-approved-pilot-readiness.json`, `.cache/gl25-approved-scope-isolation.json`; exact credentials stay in existing ignored configuration only. The read-only availability checker now accepts `--expect-execution-enabled` for this already approved state; it never activates execution itself. The full authored managed journey still refuses to run while normal execution is enabled, so it cannot silently rotate this pilot's control. Its full-matrix fixture cleanup was bounded to retire one verified completed authored request before exceeding the five-request cap; this maintenance branch was linted, not rerun against the now active pilot. Existing separate recovery/model/failure receipts remain the evidence.

Documentation updated: planning 00/01/03/04/06/08/17/25, README, ADR 0031/index, test catalog/ledger and handoff. Plans 02/05/07/09/10/18/19/23/24 were reviewed and retain unchanged scientific, model, legacy workspace, connector and privacy boundaries. The activation exception changes local operating permission only. Rollback remains durable disable/epoch rotation first, then environment false and API recreation; retained meals, OAuth and history must be preserved.

Final activation checks: API/web return HTTP 200 and both containers are healthy; focused Python lint, ledger structure and diff whitespace pass. The artifact review scans 829 public files and 42 deployed browser files with zero credential matches, checks 976 relative documentation links, and finds no credential/sensitive-body markers in the activation runtime logs. Earlier Plan 23/24 counts remain unchanged. Sanitized receipts: `.cache/gl25-activation-final-audit.json` and `.cache/gl25-approved-final-ledger.json`. The final code-only graph refresh is recorded in `.cache/gl25-activation-graph-refresh.log`; no semantic extraction is requested.


## December 3 account-time and readiness clarity

The user confirmed that UI time follows the **saved account timezone**, matching meal-day grouping across devices. UTC remains the stored/API representation. No profile preference, stored meal/CGM timestamp, model input, source-age policy, integration connection, allowlist or durable control was changed.

Previously, meal rows used the account timezone while Dexcom source/capture/history used the device timezone, and virtual source/start/status exposed raw ISO timestamps. The shared account-time formatter now covers selected meals, source choices, virtual start/preview/status, Dexcom connection chart/tooltips/table, saved trend lists/details, associated meals and frozen alignment history. The explicit IANA zone is shown so a UTC account preference cannot be mistaken for an automatic device setting. If the preference is UTC, the UI consistently shows UTC; the application does not silently change that preference.

The virtual start is prefilled from its chosen source and displayed in a local date/time control. Editing converts the account-local value to the equivalent UTC instant. Missing and repeated DST/clock-change times are rejected with an accessible error; they are not silently shifted or guessed. Invalid input blocks preview/confirmation instead of falling back to the source clock. Clearing selection clears the error/draft, and saved-source history/five-minute admission remains server enforced. Dexcom still chooses its origin automatically from the latest eligible imported reading; it does not display virtual controls.

The misleading “24/24 … history incomplete” state now distinguishes a complete but too-old series from missing/conflicting/unusable samples. Age is shown in hours/minutes, and a manual-sync link explains that refreshing availability only rechecks saved readings. No sync was automatically triggered and no stale timestamp was changed or guard relaxed. Dinner-specific review text now refers to meal effects. The UI explicitly states that C1 produces the two hours after the source reading, not after the selected meal or the current time, and selected food does not change the curve.

| Verification | Observed result |
|---|---|
| Reproduction | Six focused UI assertions failed before the implementation, exposing the time/readiness/copy issues. |
| Frontend regression | 196 tests across 29 files passed, including 16 new account-time helper cases and component coverage. No summed duplicate case counts. |
| Date/time boundaries | UTC date crossover, winter/summer New York offsets, half/quarter-hour account zones, malformed dates, and New York/Lord Howe missing/repeated clock-change times pass. UTC request conversion preserves the instant and original meal dates. |
| Final reset guard | All 12 selection tests pass after the small invalid-draft reset fix; clearing/reopening restores a clean start and invalid local input never falls back into inference. |
| Browser regression | 22 desktop/mobile authored journeys passed with browser America/Los_Angeles deliberately different from the UTC account; source/result/start displays follow the account. Four final clear/geometry journeys repeat the affected subset after the reset fix. |
| Static/build | Focused ESLint, TypeScript and production web image build pass. Local web installation and health receipts are recorded separately below. |

Receipts: `.cache/gl26-timezone-red.log`, `.cache/gl26-timezone-frontend.log`, `.cache/gl26-timezone-final-selection.log`, `.cache/gl26-timezone-playwright.log`, `.cache/gl26-timezone-final-browser-selection.log`, `.cache/gl26-timezone-final-eslint.log`, `.cache/gl26-timezone-typecheck.log`, `.cache/gl26-timezone-web-build-final.log`. Tests use authored data; zero live provider/model calls, training or calibration were performed. Existing model tests remain valid because backend inference/schema were not changed. Human accessibility and off-device/full restore are still pending; these automated checks do not promote formal gates. Plan 25 counts stay **57 PASS / 3 PARTIAL / 12 NOT_RUN** and prior Plan 23/24 acceptance counts stay unchanged.

Planning 00/01/03/08/17/19/23/24/25 is synchronized for the time display and input UX. Plan 04's architecture/UTC contract, model/evaluation plans 02/05 and milestone 06 remain unchanged because no backend topology, model behavior, scientific claim or milestone closure changed. This work does not predict dinner effects; that requires separately validated meal-aware model work.

The final web image is installed at localhost:3001 and its Docker health check passes (`.cache/gl26-timezone-web-up.log`). Only the web service was recreated; the existing API, OAuth, allowlist and inference switches were preserved. Final artifact/health and code-only Graphify receipts are `.cache/gl26-timezone-artifact-audit.json`, `.cache/gl26-timezone-health.json` and `.cache/gl26-timezone-graph-refresh.log`. The refresh preserves exclusions and requests no semantic model backend. No GitHub push is included in this UI change.

## December 3: repeat-sync repair and test-account timezone update

The user requested EST for all test accounts and investigation of unavailable forecasts. A managed-development aggregate preflight found two saved accounts: one already used `America/New_York`; the signed disposable Dexcom test owner still used UTC. The existing owner-bound preference API changed only that verified test owner's timezone and incremented its preference revision. Both saved accounts now use `America/New_York` (EST in winter, EDT in summer). This is a requested account-data update, not a changed signup default or rewritten meal timestamp. Reload the app to discard cached preferences.

The source had 24/24 aligned samples but was approximately 53 hours old. Two earlier failed sync receipts explained why refreshing availability could not restore readiness. A fresh bounded 24-hour sync returned `PROVIDER_UNAVAILABLE`. Four read-only range probes isolated the cause: the existing offset-free `lastSyncTime` request returned HTTP 400; an unfiltered range and both UTC-`Z` encodings returned HTTP 200 with newer data available. This is a scoped provider observation, not formal validation of its changing sandbox dataset. [Dexcom's dataRange reference](https://developer.dexcom.com/docs/swaggerv3/other/getdatarangev3) describes the incremental-discovery endpoint; response range clocks and outgoing cursor parameters have different parsing contracts.

The connector now sends an explicit UTC `Z` on the incremental request watermark. Its regression failed before the fix and passes afterward. Source clocks, atomic checkpointing, bounded windows, model inputs and the 48-hour forecast-age limit are unchanged. The connection screen now explains provider failures and recovery when changes extend beyond the largest selectable window; it does not silently reconnect or clear the chart.

After local API/web installation, a second bounded 24-hour sync reached Dexcom successfully and returned `BACKFILL_OUTSIDE_SELECTED_WINDOW`. The roughly 52-hour unsynchronized interval exceeds even the 48-hour option. The current connection remains intact and Chronos remains unavailable until fresh history is imported. The test-account recovery is to reconnect **the same** sandbox user, complete provider consent and the same-account app handoff, then sync a fresh 24-hour window. Previous connection copies remain saved; this fresh connection does not claim to import older missing changes. Comprehensive backfill recovery is a separate bounded follow-up. No consent was bypassed, checkpoint advanced, timestamp relabelled, age rule relaxed or forecast automatically executed.

| Verification | Observed result |
|---|---|
| Offline backend | 189 connector/context/alignment/forecast tests pass, including atomic failure, subject, identity, stale-source and watermark guards. |
| Connection UI | 13 tests pass, including readable provider/backfill recovery, chart preservation and no automatic reconnect. |
| Browser | Two authored desktop/mobile settings recovery journeys pass. |
| Static/build | Focused Ruff/ESLint, TypeScript and production API/web builds pass; both local containers are installed. |
| Preservation | Before/after aggregate row counts and checksums match for all six saved meals, four legacy forecasts and 266 integration records. Both saved account preferences use New York time; only the one UTC test preference changed. |

Private receipts: `.cache/gl26-provider-range-diagnostic.json`, `.cache/gl26-provider-range-format-diagnostic.json`, `.cache/gl26-test-account-sync-check.json`, `.cache/gl26-sync-regression-before.log`, `.cache/gl26-sync-backend.log`, `.cache/gl26-sync-frontend.log`, `.cache/gl26-sync-browser.log`, `.cache/gl26-sync-eslint.log`, `.cache/gl26-sync-ruff.log`, `.cache/gl26-sync-typecheck.log`, `.cache/gl26-sync-docker-build.log` and `.cache/gl26-sync-docker-up.log`. Two bounded manual sync attempts and four read-only range probes used the existing consented test connection; zero model calls were made. Credentials remained in memory and temporary verifier sessions were signed out locally. Formal Plan 25 counts remain **57 PASS / 3 PARTIAL / 12 NOT_RUN**; manual accessibility, off-device recovery and conditional models are unchanged. No GitHub push or public deployment is included.

## December 3: visible saved-trends button

December 3 history-button follow-up: the Connections page now presents **Saved sandbox trends** as a filled teal button with separate spacing below glucose-trend availability, using the existing saved-history route. This is a visual discoverability change; saved results and model behavior are unchanged. The existing anchor retains keyboard and navigation semantics. The focused existing frontend suites pass (45 tests across two files), and the production web image builds and is installed locally. No new implementation-mirroring tests, data/API changes, provider/model calls or formal gate promotions are included. Private receipts: `.cache/gl26-saved-trends-button-unit.log`, `.cache/gl26-saved-trends-button-build.log` and `.cache/gl26-saved-trends-button-up.log`.

## December 3: per-entry result buttons

December 3 history-button follow-up: the Connections page presents **Saved sandbox trends** as a filled teal button. Each entry in the saved history now has its own **View result** button beside the account-local date and status; unfinished/failed entries offer **View status**. The responsive rows preserve the existing owned detail route and load saved data without rerunning inference. This is a visual discoverability change; saved results and model behavior are unchanged. Each navigation button is described by its own date/status for assistive technology. The adapted existing history assertion failed before implementation; all eight focused history tests pass afterward. The existing saved-result journey now also reopens the history list and uses View result to return to the completed forecast, with no additional inference call; desktop and mobile pass. Focused ESLint and the production web build pass. Private receipts: `.cache/gl26-view-result-before.log`, `.cache/gl26-view-result-unit.log`, `.cache/gl26-view-result-browser.log`, `.cache/gl26-view-result-eslint.log` and `.cache/gl26-view-result-build.log`. No provider/model calls or formal gate changes are included.

## December 3: completed owner recovery and saved-result observation

After the diagnosed sync repair, the user completed the same-sandbox-user reconnect/consent, fresh import and trend execution. A read-only aggregate check confirmed **one SUCCEEDED request, one stored prediction, and one completed request linked to that prediction**. This verifies persistence of the observed owner flow; it does not validate model accuracy or promote formal acceptance. The history list and detail page read stored results without starting another model call. Earlier pending-reconnect statements in the diagnostic section are historical checkpoints; the current planning summaries and handoff reflect completion. No further provider, model or database mutation was needed for this commit review.

Pre-commit verification of the assembled December 3 changes: the full current frontend suite passes **198 tests across 29 files** (`.cache/gl26-commit-frontend.log`). The unchanged backend sync diff retains its 189-test pass; the final saved-history navigation diff retains its two desktop/mobile passes, focused lint and production web build. Human accessibility, off-device recovery, conditional model work and formal acceptance counts remain unchanged.
