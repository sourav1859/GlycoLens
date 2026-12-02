# Meal log forecast integration test catalog

Date: November 30, 2026 (America/New_York).
Status: **IMPLEMENTED IN DEVELOPMENT; ACTUAL ACCEPTANCE IS PARTIAL**.

[Plan 23](../planning/GlycoLens_23_Meal_Log_Forecast_Integration.md) defines implementation and phase exits.
[The result ledger](meal-log-forecast-results.json) owns execution evidence. F0-F8 contain 90 initial-delivery cases;
P0/S0 contain 10 conditional cases. Conditional applicability is not a pass or a waiver.
The [implementation report](../reports/meal-log-forecast-implementation-2026-11-30.md) records executed commands and remaining variants.
The earlier 29 offline passes are baseline evidence only. Each row's listed variants are mandatory;
execute the stated actions and compare against independent declared facts, never the production helper under test.

## Requirements and fixture oracles

| Requirement | Behavior/risk |
|---|---|
| R01 | Complete, bounded selection and clear placement |
| R02 | Dynamic state, save handoff, invalidation and async races |
| R03 | Grouping, event time and independent versus scheduled meanings |
| R04 | Saved portion arithmetic and missingness |
| R05 | Source and model-specific context eligibility |
| R06 | Verified ownership, RLS, trusted writes and privacy |
| R07 | Immutable inputs, revisions, atomicity and reproducibility |
| R08 | Idempotency, concurrency, failures and recovery |
| R09 | Model identity/features, leakage, output and evidence validity |
| R10 | Results, history, compatibility and account lifecycle |
| R11 | Accessible responsive interaction and truthful presentation |
| R12 | Bounded latency/resources and retained capacity |
| R13 | Capability rollout, rollback and evidence handoff |
| R14 | Conditional actual personal context integration |
| R15 | Conditional future-meal schedule research |

| Fixture | Independent declaration |
|---|---|
| MEALS | M1 rice: saved consumed portion 200g/two source servings already calculated, kcal190/C40/P4/F1/fiber1; M2 chicken kcal165/C0/P30/F5/fiber0; M3 vegetables kcal55/C10/P3/F0/fiber4. Same-event aggregate kcal410/C50/P37/F6/fiber5. M123 is a single saved multi-item meal with those totals and must not be counted as M1+M2+M3 again. M3-null-fiber produces unknown combined fiber with known subtotal1g. All data synthetic. Include planned/logged/cancelled, revision1/2, customized and catalog/provider snapshot variants. |
| PAGES | 45 eligible lunch entries across three pages plus other-slot/null-slot/cancelled controls. Separate51-match day for50-meal cap. >100 overall meals across42 days. Duplicate names/equal times cannot act as IDs. Group-cap variants1/10/11. |
| DATES | America/New_York2026-03-08 is23h;2026-11-01 is25h. Test midnight boundaries, both fall-back offsets, timezone change, recorded12:00 versus consumed12:30, off-grid12:32, future planned times and events available only after origin. Keep UTC instants explicit. |
| SOURCES | A owns short S1 and48h S2 simulation sources with24/288 regular samples and declared insulin/meal metadata. Include earlier eligible origins, missing/gapped/off-grid/duplicate data, source clock changes and incorrect source protocol. Personal meals have no virtual source. Original simulation cannot mix S1/S2. |
| OWNERS | Disposable synthetic A/B permanent accounts, anonymous/expired/revoked sessions, A/B source/request/group/result IDs and non-existent IDs. No user credential or private row appears in committed evidence. |
| MODELS | Frozen Chronos24-sample default; opt-in native LightGBM288-sample exact bundle/calibration hashes, past masks/units and current-carb-only features. Finite24-point5..120min outputs, q10<=q50<=q90, distinct signed marginal interval contract. Test disabled/corrupt/mismatched bundles and invalid outputs. |
| LEGACY | Existing single-meal source/revision snapshots, valid old bookmarks/exports, inspected legacy null fields and old client contract. Store private before/after value digests; do not hardcode historical account counts as current. |
| FAILURES | Lost save/create/execute responses, out-of-order preview,401/409/422/429/503, timeout, client disconnect, DB failure, process restart, lease expiry/reclaim and late worker commit. |
| CAPACITY | Explicit1/50-meal and1/5/10-group workloads, >=100 preview probes, two competing clients, actual serialized snapshots/points/index bytes and agreed pilot retention projection. Logical+projection+100000000-byte reserve <=400000000; separate physical/WAL observations. |
| PERSONAL | Scope-gated future approved source; never private user data by convenience. Fresh/stale/late/gapped inputs, reliable/unknown event coverage, ingestion cutoffs, deduplicated actual consumed meals and approved independent matching outcomes. Source/rights/protocol must be fixed before execution. |
| SCHEDULE | Scope-gated future feature version with explicit known meal times/macros and new approved source/splits/horizon. Current encoder rejects it. No implied future insulin/observed glucose. |

## Evidence and execution rules

Primary layer identifies where to establish correctness; use linked evidence for other cases instead of rerunning identical assertions.
A row with multiple layers requires evidence for each stated layer. Every variant inside the action/expected columns is required.
For SQL/API cases inspect persisted state and denied mutations, not status codes alone. For UI use recorded rendered/focus behavior.
Mark human/manual evidence separately from intercepted fixtures and headless automation. A screenshot is not full accessibility acceptance.

For each attempt record UTC time, code revision/dirty manifest, fixture/version, case-specific expected/observed values,
actual layers/variants, model/config/source identities, target alias, evidence path, errors/retest linkage and scoped cleanup.
Public reports contain aggregates and synthetic descriptions; raw owner IDs/context rows/screenshots remain ignored and private.
All-variant PASS, partial coverage, failure, blocked prerequisite, waived scope and not-run remain distinct.
Do not automatically rerun paid/provider/model workloads or mutate external services from this design catalog.

## F0 Contracts, baseline and fixtures

Implementation target: backend/tests, backend/contracts, frontend contracts; no feature mutation.

| ID | Requirement and scenario | Fixture and actions/required variants | Expected validation | Primary layer |
|---|---|---|---|---|
| GL23-F0-01 | R03: Freeze supported interpretations | MEALS: Preview single, combined and independent inputs; submit a full-day scheduled mode. | Only declared modes/policies validate; timed schedule gets UNSUPPORTED_SCHEDULE; no inference/write. | Contract |
| GL23-F0-02 | R05: Personal source remains unavailable | SOURCES: Use a personal meal without explicit virtual reuse; attempt the old direct endpoint too. | NO_PERSONAL_SOURCE; old personal rejection preserved; no borrowed simulator source. | API |
| GL23-F0-03 | R07: Capture immutable baseline | LEGACY: Capture scoped synthetic original IDs/revisions/facts/times/forecast hashes and catalog/model identities before implementation. | Value-based manifest is reproducible and private; later tests can compare against it; no secret/health rows in public output. | Inspection |
| GL23-F0-04 | R04: Independent nutrient oracle | MEALS: Hand-calculate M1+M2+M3; test duplicate M1, M3-null-fiber and existing multi-item M123. | Combined kcal410/C50/P37/F6/fiber5; client membership deduplicates M1, explicit duplicate API IDs get422; null fiber remains unknown; M123 is not rescaled. | Unit |
| GL23-F0-05 | R05: Freeze model capabilities | MODELS: Inspect Chronos/default and LightGBM optional identity/history/nutrient/protocol requirements. | 24 versus288 samples and carbohydrate-only native feature use are explicit; unavailable native has no fallback. | Contract |
| GL23-F0-06 | R01: Freeze limits and error mapping | PAGES: Validate selections of0/1/50/51 meals and groups1/10/11; malformed mode, IDs, origin and unknown fields. | Empty/invalid/oversized requests fail with stable reasons; no silent truncation; limits/version recorded. | Contract |
| GL23-F0-07 | R09: Preserve scientific baseline | MODELS: Compare proposal labels against the existing sensitivity report and interval schemas. | Chronos FAIL_INVARIANT and native limitations retained; integration success is not accuracy; no default/weight/calibration change. | Inspection |
| GL23-F0-08 | R07: Record real runner and evidence scope | FAILURES: Resolve available interpreter/dependencies, commit/dirty manifest and current fixture runner; inspect prior29-test evidence. | New cases remain NOT_RUN until executed; real runner recorded without package installation or private-config exposure. | Inspection |

## F1 Selection and buttons

Implementation target: MealCalendar, MealHistory/MealRows, MealDetail and shared selection hook/resolve endpoint.

| ID | Requirement and scenario | Fixture and actions/required variants | Expected validation | Primary layer |
|---|---|---|---|---|
| GL23-F1-01 | R01: Single-entry shortcut | MEALS: Activate Forecast on M1 from row and detail. | One ID/revision enters shared review; click does not navigate unexpectedly, save or run a model. | Component |
| GL23-F1-02 | R01: Complete slot selection | PAGES: Select lunch with matching rows on pages1-3, including null-slot and cancelled controls. | All eligible lunch matches in scope are selected exactly once; other slots/cancelled excluded with accurate count. | API + Browser |
| GL23-F1-03 | R01: Complete day selection and cap | PAGES: Select a day with45 matches across pages; repeat with51 matches and a42-day calendar view. | 45 exact day matches resolve;51 is reported oversized; never select the whole displayed month or just the first page. | API |
| GL23-F1-04 | R02: Dynamic add and remove | MEALS: Select M1/M2/M3, deselect M2, reselect M2; toggle rapidly. | Review count and authoritative membership/totals match final unique IDs; no inference on toggles. | Component |
| GL23-F1-05 | R01: Pagination and copy separation | PAGES: Select on page1, move to page2/back; use Copy selected in copy mode. | Forecast membership survives pagination; copy mode labels/actions remain independent; no unintended copying/forecasting. | Browser |
| GL23-F1-06 | R02: Invalidate scope | DATES: Change date/view/filter/timezone/account/workspace/source while resolution is in flight. | Documented scope reconciliation/reset occurs, review invalidates, old response cannot restore prior-user/source selection. | Component |
| GL23-F1-07 | R02: New entries are explicit | MEALS: Select lunch, save a new lunch meal, then choose Add saved meal; cancel another unsaved draft. | New meal does not silently join; explicit durable-ID addition joins once; unsaved/cancelled draft never joins. | Component |
| GL23-F1-08 | R02: Edit or cancel a selected entry | MEALS: Edit M2 revision1->2; cancel M3 in another tab; refresh selection. | Stale/revoked eligibility is visible and review invalidates; no silent original-revision run against latest UI. | API + Browser |
| GL23-F1-09 | R11: Accessible row interaction | MEALS: Use keyboard/screen-reader names for checkbox, content link and Forecast action. | Distinct accessible names and focus; Space selects without following link; buttons not nested in links; Enter acts once. | Browser + Manual |
| GL23-F1-10 | R01: Resolve failures and ordering | FAILURES: Return delayed older resolve, failed later page,401/429/503, then retry. | No incomplete Select all success; latest generation wins; actionable error/retry; expired session clears private state. | Component |

## F2 Preview, grouping and eligibility

Implementation target: new backend selection service/routes, registry capabilities and shared review contract.

| ID | Requirement and scenario | Fixture and actions/required variants | Expected validation | Primary layer |
|---|---|---|---|---|
| GL23-F2-01 | R04: Use saved portions exactly once | MEALS: Preview M1+M2+M3 and M123; M1 already represents two source servings; alter current catalog facts. | Saved totals410/50/37/6/5 retained; no second serving multiplication and no silent replacement with current catalog. | Unit + API |
| GL23-F2-02 | R04: Unknown, zero and fractional facts | MEALS: Preview zero-carb M2, null-fiber M3, missing carbs,0.1/0.2 decimal nutrients and invalid values. | Known0 preserved; null propagates per nutrient with known subtotal; required unknown blocks; finite deterministic decimal arithmetic before display rounding. | Unit |
| GL23-F2-03 | R03: Confirm one combined event | MEALS: Combine same-time entries; combine different-time personal entries as an explicitly confirmed virtual scenario; omit confirmation. | Same-time aggregate has one origin; different-time reuse discloses originals and requires confirmation; omitted confirmation blocks. | API |
| GL23-F2-04 | R03: Independent groups retain semantics | MEALS: Preview breakfast/lunch original simulation; repeat personal-food independent virtual comparisons. | Separate original origins/context or disclosed common virtual origin respectively; no day curve and no recursive predicted history. | API |
| GL23-F2-05 | R03: Consumption and clock alignment | DATES: Set recorded_at12:00,consumed_at12:30; planned time13:00; test off-grid12:32. | New original group origin12:30/planned13:00; off-grid rejected visibly; original timestamps and old forecast remain unchanged. | Unit + API |
| GL23-F2-06 | R05: Explicit virtual food reuse | SOURCES: Preview personal meals against S1 with virtual_scenario; omit policy or choose personal execution. | Only explicit confirmed reuse can execute in simulation; original real times retained; personal execution has NO_PERSONAL_SOURCE. | API |
| GL23-F2-07 | R05: Reject mixed or inaccessible sources | OWNERS: Mix personal/simulation IDs, S1/S2 original meals; supply B's source/meal and nonexistent IDs. | Mixed owned scope rejected; inaccessible IDs get non-enumerating404; no leak or automatic source switch. | API |
| GL23-F2-08 | R05: Capability-specific nutrition | MODELS: Test full macros, carbs-only, missing carbs and unknown calories for both model options. | Chronos requires four existing channels; native needs current carbs plus native context; unused unknowns not invented; availability and eligibility separate. | Unit |
| GL23-F2-09 | R05: History and coverage boundaries | SOURCES: Test23/24 and287/288 samples, gap/duplicate/off-grid, missing insulin/unit/mask/coverage and wrong native protocol. | Only exact eligible source context passes; stable specific reasons; no rounding/filling/source substitution to pass. | Unit |
| GL23-F2-10 | R07: Preview is read-only and canonical | MEALS: Repeat with permuted membership order; change revision, origin, grouping, model, source or timezone. | Identical semantic inputs share canonical digest; meaningful changes invalidate digest; no writes, model or provider calls. | Contract + API |
| GL23-F2-11 | R02: Stale preview and request races | FAILURES: Change selection while debounce/request runs; deliver replies out of order; fail then retry identical selection. | Only current generation can confirm; pending/failure/unknown are distinct; retry works without inferred confirmation. | Component |
| GL23-F2-12 | R03: Group and time conflicts are visible | MEALS: Submit an entry twice across groups, incompatible original event times, cancelled entry and overlapping IDs. | Exact membership partition required; invalid/cancelled groups shown with reasons; no silent drop or automatic time-window grouping. | API |

## F3 Immutable persistence and trusted writes

Implementation target: supabase additive migration, trusted.py, new preparation/commit RPCs and account lifecycle.

| ID | Requirement and scenario | Fixture and actions/required variants | Expected validation | Primary layer |
|---|---|---|---|---|
| GL23-F3-01 | R07: Compatible additive migration | LEGACY: Replay proposed migration over representative full-size legacy/current schema; inspect constraints and old API reads. | Existing IDs/timestamps/revisions/points/catalog/model data unchanged; group-anchor checks coexist with legacy anchor compatibility. | SQL + Integration |
| GL23-F3-02 | R06: Owner-scoped reads and writes | OWNERS: A creates request; B/anonymous list/read/execute/export IDs; try direct table/result writes and all exposed schemas. | Only A's authorized reads and trusted writes succeed; parent/child tables deny cross-owner and direct derived writes. | SQL/RLS + API |
| GL23-F3-03 | R06: Reject forged derived inputs | OWNERS: Call preparation/commit RPC with changed owner, snapshots, totals, revision, source, origin, model/digest or group parent. | Server-derived owner and exact authoritative input checks reject each mutation; transaction leaves no partial derived record. | SQL |
| GL23-F3-04 | R07: Snapshot every participant | MEALS: Create combined request, inspect all membership revisions/portion facts/provenance/time/model/context and null legacy anchor. | Exactly all three memberships plus immutable aggregate/context captured; no fake eaten meal or arbitrary sole anchor. | SQL + API |
| GL23-F3-05 | R08: Idempotent request creation | FAILURES: Lose create response and retry same key/payload; reorder selected ID list without changing semantics. | One request/group set exists; canonical identical retries return original receipt; no duplicate snapshots. | API + SQL |
| GL23-F3-06 | R08: Key and preview conflicts | MEALS: Reuse key with changed amount/revision/source/origin/model/grouping; submit an old expected digest. | 409 conflict before new accepted inputs; no reuse for a changed configuration. | API |
| GL23-F3-07 | R07: Atomic preparation failure | FAILURES: Fail after first membership/group insert and at source verification. | No partial accepted request/inputs; rollback is complete; safe retry succeeds once. | SQL |
| GL23-F3-08 | R07: Concurrent revision change | MEALS: Edit/cancel selected meal between preview/create and during inference before commit. | Creation or final commit rejects stale revision; existing successful results remain immutable; stale group requires new review. | SQL + API |
| GL23-F3-09 | R08: Attempt claims and late commit | FAILURES: Two workers claim one group; expire/reclaim lease; old attempt submits a valid-looking result. | Exactly one current attempt may commit once; old lease cannot overwrite/recomplete group. | SQL |
| GL23-F3-10 | R12: Capacity and growth gate | CAPACITY: Measure actual request/50 memberships/10 contexts/results/index bytes, pilot growth, reserve and physical/WAL evidence. | No apply when logical+growth+100MB exceeds400MB; physical headroom reported separately; no data deletion/upgrade workaround. | Integration + Inspection |
| GL23-F3-11 | R10: Export and deletion include copies | OWNERS: Export A's partial/successful requests; delete scoped A through approved account lifecycle; read with B/stale client. | Owned input copies/results included in export then removed on deletion; no orphan/leak; no password/token in export. | Integration |
| GL23-F3-12 | R07: Saved result remains frozen | MEALS: After successful result, change/cancel original meal and catalog facts; reload result and old baseline forecast. | Historical inputs/result unchanged; UI shows contributing revision; changed current log does not rewrite saved forecast. | API + SQL |

## F4 Model execution and recovery

Implementation target: group runner/context builder, common adapters, registry and trusted result commit.

| ID | Requirement and scenario | Fixture and actions/required variants | Expected validation | Primary layer |
|---|---|---|---|---|
| GL23-F4-01 | R09: Single-selection parity | SOURCES: Run legacy and new one-meal original simulation with the same frozen model/context. | Input tensors/features and output points match declared deterministic tolerance; model/provenance/interval identities identical. | Unit + Real Model |
| GL23-F4-02 | R04: Combined nutrients enter once | MEALS: Run combined M1/M2/M3 against one frozen virtual context; inspect adapter request. | Current C50/P37/F6/fiber5 sent once for Chronos and C50 for native; background current-carbs exclusion preserved. | Unit |
| GL23-F4-03 | R03: Independent contexts stay separate | SOURCES: Run original simulation groups at two eligible origins and virtual comparisons at one chosen origin. | Each group uses its declared context; outputs/results remain separate; no curve sum or predicted-as-observed input. | Unit + API |
| GL23-F4-04 | R05: Past history belongs to source | SOURCES: Select personal foods for virtual reuse; alter unselected personal breakfast and source historical meal_events. | Virtual past carbs follow source metadata only; personal foods enter current scenario once; unselected real meals do not rewrite virtual physiology. | Unit |
| GL23-F4-05 | R09: Future/late information exclusion | DATES: Append future CGM/insulin/carbs/outcomes and past-timestamp records available only after origin. | All late/future values excluded or context rejected; features and predictions unchanged for excluded inputs. | Unit |
| GL23-F4-06 | R09: Exact model and interval identity | MODELS: Alter bundle/calibration digest, feature version, protocol, model availability; run native with signed tails. | Mismatch/unavailability fails with no substitute; valid signed marginal bands and native quantiles keep distinct schemas. | Contract + API |
| GL23-F4-07 | R08: Busy execution capacity | FAILURES: Execute two groups/requests and portion comparison concurrently in the single-worker runtime. | One model execution at a time; losers get recoverable busy/in-progress state; no duplicate or lock leak. | Component/API |
| GL23-F4-08 | R08: Timeout and restart recovery | FAILURES: Timeout model, crash before commit, restart after commit before response, then inspect/retry. | Frozen request survives; lock/lease recovers; completed result reused; incomplete group retried under new valid attempt only. | Integration |
| GL23-F4-09 | R08: Partial batch retry | FAILURES: Three groups: success, transient503, final invalid-context failure; retry remaining work. | Success retained and not rerun; only retryable group executes; final/stale failure demands review; counts truthful. | API |
| GL23-F4-10 | R09: Validate model output before write | MODELS: Return NaN/Inf, wrong grid/count, crossing bands, wrong model identity and malformed response. | No invalid forecast points committed; privacy-safe failure recorded; current capacity released. | Contract + API |
| GL23-F4-11 | R09: Sensitivity remains separate from plumbing | MODELS: Use frozen context with sum50 versus altered carbohydrate, equal-carb composition, repeated identical inputs. | Saved feature changes exact; repeats stable; capability measured/reported independently without assuming monotonicity or accuracy. | Real Model + Analysis |
| GL23-F4-12 | R03: No automatic arbitrary-meal actuals | SOURCES: Finish virtual personal-food scenario, advance preset simulator, request legacy actuals/scenario handlers on group result. | Unsupported group handlers fail clearly; preset future never saved as matching meal truth; legacy single path still works. | API |

## F5 Logging-to-review user flow

Implementation target: MealComposer, QuickAddMeal, shared review dialog and save/selection handoff.

| ID | Requirement and scenario | Fixture and actions/required variants | Expected validation | Primary layer |
|---|---|---|---|---|
| GL23-F5-01 | R02: Saved-ID handoff | MEALS: Save new planned/eaten meal, select Save and review forecast; inspect durable acknowledgement and request order. | Exactly one meal saves before review; ID/revision used; planned/eaten state and nutrition totals remain correct. | Browser |
| GL23-F5-02 | R08: Lost save response and model failure | FAILURES: Lose meal-save response, retry; then fail forecast execution and retry. | One saved meal and one successful result maximum; model failure never rolls back or duplicates meal logging. | Browser + API |
| GL23-F5-03 | R02: Shared flow from every entry point | MEALS: Open review from row/detail, full composer, Home/Search quick-add and existing log selection. | Same selection/preview rules apply; no second food entry, save implementation or double Add action. | Browser |
| GL23-F5-04 | R11: Cancel/back/navigation behavior | MEALS: Open/cancel review; go Back/Forward; close nested picker; leave before accepting. | URL/filter/scroll and focus return as designed; cancel causes no request creation/model call; original saved meals preserved. | Browser |
| GL23-F5-05 | R11: Responsive geometry | MEALS: Review1/50 items with long names at320/390/768/1440px, short landscape and mobile keyboard. | No horizontal overflow/clipped source or actions; list scroll usable; sticky bar clears nav/safe area. | Browser |
| GL23-F5-06 | R11: Keyboard and screen-reader flow | MEALS: Tab/Shift-Tab, Space/Enter, Escape, error summary and asynchronous progress with a screen reader. | Focus trap/return and labels/count announcements usable; no focus stolen on every preview; manual evidence recorded. | Browser + Manual |
| GL23-F5-07 | R05: Source disclosure before execution | SOURCES: Review personal food reuse against virtual origin and independent same-context comparisons. | Virtual-patient wording/original versus virtual times visible before confirmation; no personal-glucose/day-forecast claim. | Browser + Manual |
| GL23-F5-08 | R02: Debounce and stale responses | FAILURES: Rapidly toggle/modify portion draft; resolve older preview after newer; cancel dialog mid-request. | No stale totals/confirmation or auto inference; debounced calls bounded; cancel cannot re-open review. | Component |
| GL23-F5-09 | R04: Review freshness and missing data | MEALS: Edit saved selection, encounter missing required/unused nutrients; retry failed calculation. | Fresh explicit review required; unknown/pending/failed/zero distinct; blockers explained; unused native macros remain qualified. | Browser |
| GL23-F5-10 | R02: New-save scope and selection limits | PAGES: Save while source/date changes; add same returned ID twice; attempt51st meal/11th group. | No wrong-scope insertion, duplicates or silent truncation; review limits explained; save itself remains durable. | Component |

## F6 Results, history and compatibility

Implementation target: ForecastHistory, SavedForecast, chart/types, meal backlinks and lifecycle APIs.

| ID | Requirement and scenario | Fixture and actions/required variants | Expected validation | Primary layer |
|---|---|---|---|---|
| GL23-F6-01 | R10: Combined result provenance | MEALS: Open combined result from request completion and bookmark. | All selected names/IDs/revisions/portions and aggregate/source/origin visible; no arbitrary single-meal attribution. | Browser + API |
| GL23-F6-02 | R10: Independent progress and results | FAILURES: Open partially completed request, reload, finish one failed group, revisit history. | Per-group status/result correct after reload; no duplicate successful result; no misleading single daily trajectory. | Browser |
| GL23-F6-03 | R10: Workspace-aware routing | SOURCES: Open legacy/group simulation deep links from personal route and reverse navigation; include P0-ready contract fixture only. | Actual execution workspace drives route; personal food provenance alone does not relabel result personal; no redirect loop. | Browser |
| GL23-F6-04 | R10: Legacy client compatibility | LEGACY: Use old list contract/client with mixed legacy/group saved rows; new client opts into group union. | Old client receives supported rows only; old detail/bookmarks remain valid; new client sees both input kinds correctly. | Contract + API |
| GL23-F6-05 | R09: Chart, units and interval semantics | MODELS: Reload Chronos/native group result; switch mg/dL/mmol/L and display table. | Stored canonical values unchanged;24 points and30/60/120 summaries accurate; uncertainty type/source and model limits visible. | Component + Browser |
| GL23-F6-06 | R07: Meal revision backlinks | MEALS: Visit originating meal after later edit/cancellation; open group result backlink. | Link identifies frozen versus current revision; historical result is not advertised as recomputed for latest meal. | Browser |
| GL23-F6-07 | R10: Group action gating | SOURCES: Use portion comparison/actuals controls on legacy and new group forecasts. | Legacy supported behavior preserved; unsupported group actions disabled with reason or server rejected; no synthetic accuracy attachment. | Browser + API |
| GL23-F6-08 | R10: Owned result export/deletion surface | OWNERS: Export/download result via UI; verify unauthorized link and deleted account state. | Owned selection/group provenance retained in export, no other-user records; deletion shows no surviving private result. | Browser + Integration |
| GL23-F6-09 | R02: Stale history responses | FAILURES: Change account/source/workspace while loading request/result/history. | Late old result cannot paint under new identity/scope; private cache cleared; correct retry state. | Component |
| GL23-F6-10 | R11: Result accessibility and limitations | MODELS: Read chart alternative/table, progress/errors and meal-response qualification with keyboard/screen reader. | Source, uncertain estimates and model limitations understandable without color/chart alone; no dose/safe-meal language. | Manual |

## F7 Integrated validation and performance

Implementation target: scoped dev runner, SQL acceptance, browser suites and production checks.

| ID | Requirement and scenario | Fixture and actions/required variants | Expected validation | Primary layer |
|---|---|---|---|---|
| GL23-F7-01 | R06: Real two-owner journey | OWNERS: Against guarded dedicated dev target, A saves/reviews/runs/reads; B attempts selected-meal/source/request/result/point access. | Declared real Auth/API/model path succeeds for A; all B variants denied; run-tagged cleanup inventory complete. | Live Integration |
| GL23-F7-02 | R09: Real cached model/simulator transport | SOURCES: Run new/replay short Chronos and eligible48h native group journeys with frozen local artifacts. | Valid source/inputs/model identities persist/read unchanged; native off path no fallback; transport not reported as clinical accuracy. | Live Integration |
| GL23-F7-03 | R11: Chrome and manual acceptance | MEALS: Review critical flows in installed Chrome at desktop/mobile/tablet widths plus keyboard,200%zoom, contrast and screen reader. | Distinct real/manual evidence for applicable variants; emulation does not claim physical-device or physical-camera acceptance. | Chrome + Manual |
| GL23-F7-04 | R12: Preview and selection performance | CAPACITY: At least100 warm probes spanning1/50 meals,1/10 groups, all modes, missingness and off-page selectors. | Report p50/p95/errors/bytes/plans; proposed warm p95<=1.5s; no model/provider calls or per-card catalog fan-out. | Performance |
| GL23-F7-05 | R12: Model/batch resource budgets | CAPACITY: Measure cold/warm1/5/10 groups and two clients, model-only versus end-to-end timings and memory. | Observed p50/p95/error/resource distributions recorded; timeouts/leases chosen before rollout; no silent concurrency amplification. | Performance |
| GL23-F7-06 | R12: Capacity and preservation recheck | CAPACITY: After scoped pilot compare full retained logical growth/reserve, WAL/physical observations and baseline digests. | Operating reserve respected; old user/catalog/forecast facts preserved; unmeasured physical capacity remains qualified. | Integration |
| GL23-F7-07 | R07: Affected regression and build | LEGACY: Run relevant meal/catalog-source/workspace/context/security regressions, frontend unit/lint/typecheck/production build and API contract checks. | Actual commands/revisions/results recorded; new evidence does not relabel unrelated existing partial acceptance. | Regression |
| GL23-F7-08 | R08: Network/dependency failure matrix | FAILURES: Use401/409/422/429/503, slow/disconnected client, storage outage and restart during accepted groups. | No loss/duplication/leak; resume semantics and safe messages match contract; transient/final/stale failures distinguished. | Integration |

## F8 Controlled rollout and recovery

Implementation target: capability/config, compatible deployment, delivery report and handoff.

| ID | Requirement and scenario | Fixture and actions/required variants | Expected validation | Primary layer |
|---|---|---|---|---|
| GL23-F8-01 | R13: Feature gate default and off | LEGACY: Start default/off/unknown capability, attempt old and new endpoints and load saved group result. | Existing flows/owned reads remain usable; new selection execution unavailable; personal/source guards always retained. | API + Browser |
| GL23-F8-02 | R13: Deployment order and stale clients | LEGACY: Rehearse compatible schema->API->UI, old UI/new API and new UI/off API; interrupt deployment. | No unexpected group row in old contract, broken logged meals, partial accepted inputs or incorrect enabled UI. | Integration |
| GL23-F8-03 | R08: Mid-run disable and recovery | FAILURES: Disable new execution during a claimed group, restart, reconcile state, then re-enable. | Accepted current attempt follows defined finish/lease policy; new claims stop; result/receipt retained and recoverable. | Integration |
| GL23-F8-04 | R07: Before/after data invariants | LEGACY: Compare private baseline IDs/counts/value digests and model/catalog identities after rollout/recovery. | No original timestamps/nutrients/results/weights/bundles changed; only run-scoped/new-feature additions accounted. | Inspection |
| GL23-F8-05 | R06: Scoped cleanup and privacy | OWNERS: Delete disposable owners/files through guarded cleanup; inspect retained public report/log/error payloads. | Exact synthetic inventory removed; no broad deletes, other-owner loss, credentials or identifiable health rows published. | Integration + Inspection |
| GL23-F8-06 | R13: Evidence and result reconciliation | LEGACY: Validate catalog/ledger mappings, variants, attempts and phase exit decisions. | No unexecuted/partial/manual case becomes PASS;90 main/10 conditional cases reconciled; unresolved gates explicit. | Inspection |
| GL23-F8-07 | R13: Rollback preserves user records | MEALS: Disable UI/API slice after pilot with successful/failed requests and new saved meals. | All accepted logs/results/inputs retained; correct-forward recovery works; no cloud reset/drop/reclassification. | Integration |
| GL23-F8-08 | R13: Completion and handoff scope | LEGACY: Review release report, rollback commands, actual manifests, model limitations and P0/S0 status. | F0-F8 engineering disposition accurate; personal connector/scheduled forecasts/public deployment remain separately gated; next action clear. | Inspection |

## P0 Conditional personal source integration

Implementation target: future source connector, context builders, personal forecast routes and accepted privacy/protocol design.

| ID | Requirement and scenario | Fixture and actions/required variants | Expected validation | Primary layer |
|---|---|---|---|---|
| GL23-P0-01 | R14: Source and privacy prerequisite | PERSONAL: Review selected provider rights, approved data scope/consent, retention, credentials and actual availability/latency. | No personal enablement before accepted design and verified source; sandbox data never labeled actual user physiology. | Inspection |
| GL23-P0-02 | R14: Real clock and supported context | PERSONAL: Test personal source fresh/stale/gaps/units/missing insulin or event coverage and insufficient history. | Actual profile-local time/source used; unsupported context unavailable; virtual source never substituted. | API + Integration |
| GL23-P0-03 | R14: Logged carbohydrate history and dedup | PERSONAL: Supply previous eaten/planned/cancelled/late-entered meals and duplicate imported/log IDs; include current selected meal. | Only eligible prior available consumed events enter once; planned/cancelled/current/late records excluded appropriately; unknown coverage not0. | Unit + Integration |
| GL23-P0-04 | R14: Retrospective versus prospective | PERSONAL: Log food after consumption; compare genuinely issued forecast with reconstructed historical scenario. | Knowledge/availability cutoff enforced; reconstructed scenario labeled separately; no later outcomes used for issued prediction. | Unit + Analysis |
| GL23-P0-05 | R14: Personal history and lifecycle | PERSONAL: Run owned personal eligible forecast, load Home/history/bookmark/export, then delete scoped owner. | Personal result stays personal; no unconditional demo redirect; owner/data/retention controls pass across lifecycle. | Integration + Browser |
| GL23-P0-06 | R14: Personal scientific acceptance | PERSONAL: Execute preaccepted matched-outcome protocol on a newly approved source with failures,baseline/accuracy/coverage measures. | Technical transport and scientific validity reported separately; no new accuracy claim without qualifying untouched evidence. | Scientific Evaluation |

## S0 Conditional scheduled-meal research

Implementation target: future versioned schedule encoder, protocol and evaluation adapter.

| ID | Requirement and scenario | Fixture and actions/required variants | Expected validation | Primary layer |
|---|---|---|---|---|
| GL23-S0-01 | R15: Current schedule rejection | SCHEDULE: Inject future meal timestamps through current selection/adapter contract. | Current encoder rejects rather than drops/collapses future meals; no day forecast created. | Contract |
| GL23-S0-02 | R15: Versioned known-future covariates | SCHEDULE: Under separately accepted feature version encode known schedules and absent/unknown future events. | Timing retained on correct grid; no unobserved CGM/insulin invented; unknown and confirmed zero distinct. | Unit |
| GL23-S0-03 | R15: New protocol and calibration boundary | SCHEDULE: Freeze source/splits/metrics/horizon/baselines before new schedule evaluation. | Consumed cohorts not relabeled untouched; test outcomes not used to select features/calibration; failures counted. | Scientific Evaluation |
| GL23-S0-04 | R15: Continuous forecast acceptance | SCHEDULE: Evaluate new trajectory versus genuinely matching meal schedule/outcomes and unchanged baselines. | New measured capability/accuracy/uncertainty disposition required; summed/stitched independent curves never accepted as substitute. | Scientific Evaluation |

## Phase acceptance and completion

Use the phase table in Plan23 and the ledger for exact exits. F0-F8 are the initial delivery;
P0/S0 cannot be silently removed or counted as passed when summarizing full personal/scheduled forecasting.
Report applicable cases/variants executed, successes/failures and unobserved evidence separately.
Initial engineering acceptance does not close Chronos meal-response capability, GL-P09-012 matching-outcome
accuracy, physical-device/camera, public release or existing partial milestone gates.
