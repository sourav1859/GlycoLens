# Unified Forecasts workspace: test design and validation

Date: December 6, 2026. Status: **IMPLEMENTED TEST DESIGN; ACTUAL DISPOSITIONS TRACKED**.

Requirement source: [Plan 27](../planning/GlycoLens_27_Unified_Forecast_Workspace_Implementation.md).
The implementation adds hub, history, progress, local-time, scope and backend-feed
tests and extends authored browser journeys. Actual observations and remaining
variants are in the [result ledger](unified-forecast-workspace-results.json) and
[execution report](../reports/unified-forecast-workspace-implementation-2026-12-06.md).
The original case definitions below remain the validation targets.

## 1. Fixtures and evidence rules

Use deterministic authored data, never private CGM exports or real personal data.

| Fixture | Required content |
|---|---|
| OWNERS | Owners A/B, active-session and signed-out states; capability-enabled/disabled variants. All IDs synthetic. |
| FOOD | A personal meal with user title “Lunch” and frozen catalog recipe “Chicken a La Impress Me”, 1 serving; product/ingredient/manual-food meals; a customized recipe with parent name, yield and consumed servings; duplicate display names with distinct IDs; null nutrients and explicit numeric zero. |
| SOURCES | Two owned virtual sessions, original short protocol and reviewed 48-hour protocol; replay; one foreign session; deterministic virtual origin independent of current account-local day. |
| DEXCOM | Synthetic sandbox source: exact eligible 24-point history, stale-but-complete history, missing/conflicting history, disconnected state and a source revision that changes during a request. |
| COMPARISONS | Multi-model/multi-context batch; READY/RUNNING/SUCCEEDED/PARTIAL/FAILED/INVALIDATED; BLOCKED, retryable/final and succeeded variants; groups sharing C0/C1 computations; native interval identities. |
| HISTORY | At least 45 mixed-family activities, equal timestamps crossing family and UUID boundaries, selected-meal parents with child forecasts, unknown legacy provenance, edited/deleted current catalog entries and modified current meal revisions. |
| NETWORK | Deferred promises or intercepted requests for 0/2/10-second delays, lost create reply, timed-out execution that commits successfully, malformed payload, 401/404/409/429/503 and interrupted route data. Use fake timers where appropriate. |
| TIME | Saved `America/New_York` account, browser timezone deliberately different; winter/summer times, 2026-03-08 02:30 nonexistent local time and 2026-11-01 01:30 repeated local time; explicit historical meal time. |

Each executed case records case ID, status, expected/observed result, environment,
fixture/version, application commit and evidence path. PASS requires every listed
variant. Use PARTIAL/BLOCKED/NOT_RUN honestly; do not convert a historical pass,
mocked browser result or user report into an unobserved cloud/device result.

## 2. Requirement-to-test traceability

| Requirement / risk | Cases | Primary phases | Main implementation targets |
|---|---|---|---|
| Theme, navigation, workspace and guest boundaries | NAV-001–008 | U1 | AppFrame/AppShell/SimulationShell, navigation, layouts/CSS. |
| One source-aware Forecasts entry | FLOW-001–010 | U3 | ForecastWorkspace, shared launcher, source steps, MealForecastSelection, Dexcom review. |
| Useful immutable history, paging and efficiency | HIST-001–012 | U2 | Activity DTO/service/API, summaries, history row/detail components. |
| Truthful waits and destination rules | LOAD-001–012 | U4 | Progress, route skeletons, source/run controllers, API/read hooks. |
| Concurrent work, stale intent and recovery | LIFE-001–010 | U3/U4 | Scope ticket, operation locks, preview reset, saved request controllers. |
| Ownership and read-contract security | API-001–008 | U2/U5 | Feed/native APIs, strict models, user-session database reads; RLS if helper added. |
| Accessible responsive dialogs/progress/history | A11Y-001–006 | U1/U5 | Shared frame/dialogs, history layout and progress component. |
| Existing models, clocks, saved results and rollback | REG-001–006 | U5 | Source adapters, legacy readers, regression fixtures and UI feature control. |

## 3. Concrete test catalog

Statuses are recorded individually in the result ledger; case design alone is not
passing evidence. Human/hosted variants are separately qualified.

### Navigation and theme

| ID | Fixture and action | Expected result / validation oracle | Lowest effective layer |
|---|---|---|---|
| NAV-001 | Open personal Home and a saved demo comparison at 1280px. | Same frame tokens/header/sidebar structure; one main landmark and one h1; persistent simulation strip only on the demo page; no giant public hero style on the comparison title. | Authored Playwright visual/layout checks. |
| NAV-002 | Open demo overview, search, meal detail, forecasts, comparison detail, saved sessions and legacy history. | Each link resolves to an existing intended route; correct active navigation and nested title; no accidental `/demo/nutrition` or personal Add action. | Navigation unit table; one browser route sweep. |
| NAV-003 | Open Dexcom history/detail under `/research/dexcom`. | Forecasts is active; location title identifies saved sandbox trends rather than generic GlycoLens; source label remains visible. | Navigation unit. |
| NAV-004 | Resize demo frame to 320, 390, 768, 1024 and 1440px. | Desktop/rail/mobile navigation follows existing breakpoints; long labels wrap; no page-wide horizontal overflow; actions remain reachable above mobile navigation. | Playwright geometry. |
| NAV-005 | Start at Forecasts, enter simulation, then Exit, Back and reload. | Intended allowed return path works; tab-local simulation selection is cleared on Exit; personal local date/totals restored; saved simulation stays accessible. | Playwright with SOURCES/TIME. |
| NAV-006 | Open `/demo` as guest, signed-in incomplete-onboarding account and complete account. | Preserve existing deliberate demo entry/sign-in behavior; frame refactor does not force the personal gate or expose authenticated actions to a guest. | Authored browser session variants. |
| NAV-007 | Use Add simulation meal with no session, then with an owned selected session. | First action opens setup; second opens a simulation-scoped draft with virtual time; no `workspace=personal` recent-meal request/save occurs. | Component integration with API spies. |
| NAV-008 | Use shared catalog/favorites in personal and simulation quick add. | Catalog facts remain authoritative; recent/copy candidates, destinations, draft key and saved meal workspace/source match the active context. | Component integration. |

### Unified source/run flow

| ID | Fixture and action | Expected result / validation oracle | Lowest effective layer |
|---|---|---|---|
| FLOW-001 | Open Forecasts with no existing selection and choose Virtual. | Source/session setup and saved-meal picker are available from the hub; no inference is invoked merely by opening/choosing source. | Component integration. |
| FLOW-002 | Personal FOOD → virtual source → single forecast → confirm → run. | Correct `virtual_scenario` selection, source/origin/model/digest used; one succeeded group reaches its validated saved virtual result; personal meal timestamps/totals unchanged. | Authored end-to-end journey. |
| FLOW-003 | Choose original simulation meals and independent grouping. | Only original owned source accepted; each eligible group retains its actual origin; curves are not concatenated into a day forecast. | API contract; browser grouping presentation. |
| FLOW-004 | Choose virtual comparison with Chronos C0–C3 and frozen LightGBM C0–C2. | Correct option identities/history requirements; LightGBM C3 remains visibly blocked; no hidden model/context fallback; save and execute remain distinct actions. | Comparison component/API contracts. |
| FLOW-005 | From Forecasts choose eligible Dexcom, personal meals and CGM-only run. | Uses existing sandbox preview/create/execute contract; meal inputs unused is visible; valid success opens its saved Dexcom detail after the modal closes. | Authored end-to-end journey. |
| FLOW-006 | DEXCOM stale complete / missing / conflict / disconnected variants. | Distinct blocker text; complete-but-stale is not called missing; explicit sync/connection action offered where applicable; refresh readiness makes no provider-sync call. | Dexcom review component. |
| FLOW-007 | Select Dexcom richer context or unavailable LightGBM. | Assessment-only C1–C3 cannot run; native incompatible option cannot silently execute Chronos; data readiness alone never enables it. | Capability/component contract. |
| FLOW-008 | Virtual single capability off; Dexcom eligible. Then inverse and capability-fetch failure variants. | Independent source/task availability; virtual flag does not hide eligible Dexcom; unavailable and failed-to-check differ; saved history remains readable. | Hub component. |
| FLOW-009 | Launch from Home, meal row, day/slot selection and meal detail. | Each entry reaches the same review/controller with correct saved IDs/revisions; deduplicated membership; no competing run path bypasses review. | Entry-point component tests plus one browser smoke. |
| FLOW-010 | Select 50/51 meals, 10/11 independent groups and 8/9 executable comparison variants; mixed-source and unconfirmed-combined cases. | At-limit choices obey current native rules; over-limit/invalid choices fail explicitly without truncation, implicit combining or partial saving. | Backend contract tests. |

### Frozen history and pagination

| ID | Fixture and action | Expected result / validation oracle | Lowest effective layer |
|---|---|---|---|
| HIST-001 | Read comparison history for FOOD whose user title is “Lunch”. | Show “Lunch” and frozen “Chicken a La Impress Me”, 1 serving; grouping, source, models and contexts visible without opening every row. | Summary projection unit + row component. |
| HIST-002 | Read product, ingredient, manual/provider food and customized recipe summaries. | Correct saved source name/basis/amount; customized parent/yield/consumed servings preserved; unsupported fields explicitly unknown. | Projection unit with independent expected labels. |
| HIST-003 | Change current meal name/revision and catalog release, then reread old history. | Summary and detail stay tied to frozen snapshots; no current catalog/meal lookup changes old labels or nutrition. | Backend read-service integration. |
| HIST-004 | Read virtual, replay and Dexcom activities using personal food snapshots. | Execution source and food workspace are separate; Dexcom row never says meal nutrition changed the trend; comparison history is not falsely labeled Dexcom. | DTO/row component. |
| HIST-005 | Read multi-model C0–C3 comparison with shared variant links. | All requested model/context identities appear; group count and unique executable/saved/blocked counts calculated correctly without double-counting shared variants. | Projection unit. |
| HIST-006 | Read READY/RUNNING/PARTIAL/FAILED/INVALIDATED and all-succeeded variants. | Correct action labels/progress; parent result existence does not imply full success; no GET or link activation invokes model execution. | History component spies. |
| HIST-007 | Read old snapshots lacking recipe/model-version details. | Useful recorded fields remain visible; explicit legacy unknown; no crash, guessed context or fake recipe. | DTO/renderer unit. |
| HIST-008 | Show equal-created-time HISTORY rows with browser timezone differing from account. | Created and origin/capture times are separately labeled and use account timezone; stored instants are unchanged. | Formatting/component unit. |
| HIST-009 | Page across 45 activities with equal timestamps spanning all families. | Compare concatenated feed to independently sorted expected tuples: exact set/order, no gaps/duplicates, correct final `has_more`. | Feed/cursor integration. |
| HIST-010 | Insert newer activity between pages; change filters; submit incompatible/tampered cursor. | Stable seek continuation; filter change starts fresh; incompatible/malformed cursor rejected; cursor cannot change owner authority. | Feed/API integration. |
| HIST-011 | Include selected-meal parent and child forecasts; apply source/model/status/task filters. | One parent activity with child links, no duplicate standalone children; filters apply before LIMIT across all native families. | Feed integration. |
| HIST-012 | Load 20 worst-case summary rows; fail one family. | Proposed ≤128 KiB/≤8 database-read budgets measured; no N+1/detail/curve/raw-history download. Family failure is explicit, never a complete-looking empty history. | Instrumented service/API test and network inspection. |

### Loading and result navigation

| ID | Fixture and action | Expected result / validation oracle | Lowest effective layer |
|---|---|---|---|
| LOAD-001 | Delay dynamic forecast route response by 2 seconds. | Route skeleton/pending feedback appears; frame remains usable; destination renders when ready; no artificial timer delays fast navigation. | Playwright interception. |
| LOAD-002 | Route mounts immediately, but delay its client API response. | Component loading is visible until validated data arrives; route fallback alone is not relied on. | Component deferred promise. |
| LOAD-003 | Delay virtual source preparation. | Immediate disabled/busy action and Preparing simulation status; no false progress percent; remain in review with only the new valid source selected after response. | Component deferred promise. |
| LOAD-004 | Delay authoritative preview and then change portions/model/source. | Loading corresponds to latest review; old preview cannot restore confirmation; changed inputs require fresh review. | Controller deferred-promise test. |
| LOAD-005 | Run one virtual group with delayed save/execute/read. | Stage text follows actual events; known request link available after save; validated success redirects once to correct forecast. | Controller/navigation spy. |
| LOAD-006 | Run several virtual groups with one retryable failure. | Saved progress counts truthful; succeeded groups retained; destination is request status, not an arbitrary first curve or success screen. | Controller integration. |
| LOAD-007 | Save virtual comparison without choosing Run. | Saving feedback then saved detail with ready-to-run message; zero execute calls before explicit Run. | Existing comparison/selection unit suites extended. |
| LOAD-008 | Run/resume comparison with each variant delayed. | Progress uses real saved counts, results remain available between variants, at most one execute-next request in flight, no second redirect required. | ComparisonRun unit. |
| LOAD-009 | Dexcom execute succeeds slowly. | Progress remains mounted; validated success closes review then navigates to correct owned saved detail; no inline duplicated result plus unexpected later jump. | Dexcom review/navigation integration. |
| LOAD-010 | Lose create response, retry unchanged review. | Same body/key reused; exactly one persisted request; changing reviewed body creates a new intent/key rather than reusing mismatched authority. | Component plus idempotent backend fixture. |
| LOAD-011 | Execute times out but backend succeeds; status GET then succeeds/fails variants. | Reconcile known request first; no blind execute/create retry; success can open validated result, failed reconciliation leaves saved-status recovery and no false success. | Controller/API integration. |
| LOAD-012 | Return 401/404/409/429/503, malformed saved result, and a 10-second wait. | No redirect to unvalidated success; useful session/stale/capacity/service recovery; long wait still has named progress/status action; no fake ETA. | Parameterized progress/controller unit. |

### Lifecycle, concurrency and interruption

| ID | Fixture and action | Expected result / validation oracle | Lowest effective layer |
|---|---|---|---|
| LIFE-001 | Double-click/press Enter twice during slow create/run. | One foreground submission/claim, stable idempotency key; no repeated navigation. | Controller unit. |
| LIFE-002 | Close review while single forecast or Dexcom execute is in flight. | Late response cannot reopen dialog or redirect; known saved result may complete; UI never says computation was cancelled. | Deferred controller test. |
| LIFE-003 | Leave saved comparison/group status during an active computation. | No further groups/contexts scheduled after unmount; already active work may complete; reopen offers only native-eligible unfinished work. | Controller test plus existing comparison browser journey. |
| LIFE-004 | Switch source/task while availability/preview/source preparation is delayed. | Late response cannot select old source or revive old acknowledgement; new scope shows its own loading/errors. | Deferred controller unit. |
| LIFE-005 | Owner A signs out/B signs in during summary/read/preview/run. | A's data never appears in B's view; pending redirect and private selection cleared; old status is not reconciled under B. | Component owner transition + API ownership checks. |
| LIFE-006 | Meal edit/cancel event from another tab during review or execution. | Exact review invalidates; native stale checks reject invalid finish/retry as appropriate; original saved successes remain unchanged. | Broadcast/component and existing backend stale tests. |
| LIFE-007 | Virtual simulation opens in another tab while personal draft/forecast view remains open. | Personal clock, draft and selected food scope unchanged; no global source pointer is used as request authority. | Workspace-separation Playwright fixture. |
| LIFE-008 | Run attempt loses response, reload detail, attempt resume with active and expired lease variants. | Saved status/attempt policy controls recovery; no re-execution of SUCCEEDED; no assumption that client elapsed time kills worker; existing lock/lease denial is respected. | Backend execution integration. |
| LIFE-009 | Browser Back/route failure during pending navigation, then reopen result. | Pending indicator clears with scoped navigation intent; no permanently blocked app or redirect loop; owned saved URL remains readable. | Playwright slow-route variant. |
| LIFE-010 | Hide tab during GET polling and then foreground/unmount. | Bounded polling pauses/cleans up, resumes with fresh status where appropriate, does not poll another owner or trigger POST execute. | Fake-timer controller unit. |

### API contracts and ownership

| ID | Fixture and action | Expected result / validation oracle | Lowest effective layer |
|---|---|---|---|
| API-001 | Anonymous/expired session requests summary/feed; A requests B's IDs. | Existing 401/non-enumerating inaccessible-record behavior; no foreign meal/source/model details disclosed. | FastAPI API integration. |
| API-002 | A and B have same timestamp/filter/query shapes. | User-session/RLS query scope prevents cross-owner list/cursor contamination; no service-role unscoped union. | Scoped database integration if new SQL; API fixture otherwise. |
| API-003 | Request history with execution flags off or Dexcom disconnected. | Owned saved copies still readable; capabilities/admission not required to read; zero model load/provider sync/trusted writes. | API spies plus existing read tests. |
| API-004 | Supply unknown filter enums, oversized names/cursor, invalid timestamp/id and conflicting query modes. | Strict bounded validation and stable errors; no raw database/error payload leakage. | Parameterized API contract. |
| API-005 | Return missing/malformed summary model/source/progress fields and unknown schema version. | Runtime validator rejects unsafe shape or applies documented nullable legacy fallback; existing result validators remain strict. | Backend model + TypeScript validator unit. |
| API-006 | Native history old client without compact-summary option, and new client with it. | Backward-compatible response behavior; Dexcom response model exposes declared summary fields; old readers continue working. | OpenAPI/response contract. |
| API-007 | Add query helper/view/index only if implementation requires it. | Reviewed additive migration, explicit target, least privilege; view does not bypass RLS; old readers and grants preserved; measured reserve stays acceptable. | Conditional migration/RLS rehearsal; NOT_APPLICABLE only after design confirms no schema change. |
| API-008 | Inspect summary response, diagnostic events and navigation URL on all paths. | No credentials/raw source data/model paths/private event payloads in summaries/logs/URLs; no new public cache or persistent health-data browser store. | Schema/diagnostic unit plus network inspection. |

### Accessibility and responsive validation

| ID | Fixture and action | Expected result / validation oracle | Lowest effective layer |
|---|---|---|---|
| A11Y-001 | Keyboard-only source/task selection, meal picking, Run, Close, Exit and status recovery. | Logical focus order, named controls, visible focus, no focus trap outside modal, focus returned to valid trigger or destination heading. | Browser keyboard; human confirmation separately recorded. |
| A11Y-002 | Progress stages and partial results with screen reader. | Named status and busy region; informative announcements without continuous repetition; error announces and is reachable. | DOM checks plus human screen-reader evidence. |
| A11Y-003 | 200% browser zoom and long recipe/model/timezone text at narrow widths. | Titles, summary cards, dropdowns and sticky actions remain usable; horizontal scrolling confined to intended data tables. | Browser geometry plus human zoom review. |
| A11Y-004 | Reduced motion; grayscale/color differentiation. | Progress understandable without animation; source/status not conveyed by color alone; existing context texture/key retained. | Media-query/DOM checks plus human visual review. |
| A11Y-005 | Open Quick Add/forecast review, nested portion dialog, Escape/backdrop and mobile virtual keyboard. | Only owning dialog closes; single intentional scroll area; sticky header/actions and close remain reachable; no nested-modal event regression. | AdaptiveDialog/meal component tests plus mobile browser inspection. |
| A11Y-006 | Enter local meal/eaten time under TIME fixture, including DST gaps/repetition. | Friendly local controls; profile timezone visible; exact UTC round-trip for valid times; DST errors explicit; old saved timestamps preserved until deliberate edit. | Existing account-time helper tests + composer integration. |

### Regression and rollback

| ID | Fixture and action | Expected result / validation oracle | Lowest effective layer |
|---|---|---|---|
| REG-001 | Render retained virtual v1/v2, comparison and Dexcom v3 saved fixtures before/after UI refactor. | Same canonical endpoint values/model/interval/source identity; no result-schema weakening or reinterpretation; compare canonical saved hashes. | Reader/contract tests. |
| REG-002 | Exercise fixed-scale chart, Curves/Differences/Matrix/Values, bands and tables. | Existing numeric/visibility/axis behavior unchanged; native history differences remain disclosed. | Existing visualization suites. |
| REG-003 | Log personal meal without CGM; enter/replay/exit short and long simulation. | Personal today/consumption unaffected; original simulation history remains under original sessions; planned/logged and unknown/zero semantics preserved. | Existing workspace/meal regression journeys. |
| REG-004 | Run eligible authored adapter fixture and ineligible source/context through existing executors. | Exact requested channels/history and existing capability denials preserved; no new artifact/holdout access or model default change. | Existing backend offline contracts, not a new scientific experiment. |
| REG-005 | Turn off new UI control after creating/reading synthetic requests. | Old routes/readers still work; no lost history, deleted rows, stuck reservations or changed execution admission; return navigation remains internal. | Fixture rollback journey; scoped dev smoke if approved. |
| REG-006 | Existing export/delete contract fixtures with all activity families. | Summary/feed introduces no independently retained health copy; owner deletion/export semantics unchanged; no actual account deletion during this plan. | Existing API/database contract fixtures. |

## 4. Verification ladder and commands

U0 establishes the exact package/runtime environment without upgrading dependencies.
The December 6 baseline attempt was:

```powershell
pnpm.cmd --dir frontend test src/features/context-comparison/Comparison.test.tsx src/features/forecast/MealForecastSelection.test.tsx src/features/integrations/DexcomForecastReview.test.tsx src/features/integrations/DexcomForecastHistory.test.tsx src/components/ui/AdaptiveDialog.test.tsx
```

Observed: Corepack raised `EPERM` reading its per-user `lastKnownGood.json` before
Vitest started. No assertions ran. Restore normal runner access in the intended
developer environment before using this as a baseline; do not label it PASS/FAIL
for application behavior. Installed-package declaration inspection also encountered
an access denial. No dependency installation/upgrade was attempted.

During implementation, run the smallest affected suites first, then the required
lint/type/build checks once the change is stable:

```powershell
pnpm.cmd --dir frontend test src/features/forecast/MealForecastSelection.test.tsx src/features/context-comparison/Comparison.test.tsx src/features/integrations/DexcomForecastReview.test.tsx src/features/integrations/DexcomForecastHistory.test.tsx src/components/ui/AdaptiveDialog.test.tsx src/lib/navigation.test.ts
pnpm.cmd frontend:lint
pnpm.cmd frontend:typecheck
pnpm.cmd frontend:build
```

Add the implemented hub, progress and summary test paths to that targeted command.
Once narrow checks pass, run the complete frontend suite because the frame,
provider and dialog changes affect shared application surfaces. Do not repeatedly
rerun passed checks without a relevant change/failure.

Use the repository's configured Python 3.12/locked environment for focused backend
tests, after verifying it is available:

```powershell
uv run --locked --group dev python -m pytest -q backend/tests/test_context_comparison_contracts.py backend/tests/test_context_comparison_execution.py backend/tests/test_context_comparison_boundaries.py backend/tests/test_forecast_selections.py backend/tests/test_dexcom_forecasting.py backend/tests/test_dexcom_context_readiness.py
```

Include new summary/feed/cursor tests when implemented. If a suite requires a
missing dependency or real checkpoint, report that prerequisite; do not fetch
weights, invoke paid services or substitute a live private source for fixtures.

Run authored browser tests against the correct local app port **3001**, never the
unrelated service on 3000. Reuse comparison fixtures/configuration and extend a
combined fixture configuration to include the hub, Dexcom, shell and workspace
journeys. For the existing configured comparison set:

```powershell
pnpm.cmd --dir frontend exec playwright test --config=playwright.comparison.config.ts
```

Use actual runner-supported projects for desktop/mobile/tablet/keyboard/slow-network
variants. Existing comparison configuration defines desktop and mobile, not tablet
or installed Chrome. Do not infer manual Chrome, physical phone or screen-reader
acceptance from those projects. Record app server/build versions and whether API
requests were intercepted. Managed-development smoke tests use only tagged scoped
synthetic records after explicit target verification; no hosted reset/broad cleanup.

## 5. Release validation and stop conditions

Before declaring the increment complete:

1. All four user requests have demonstrated journeys and exact expected/observed
   evidence. New test cases have actual dispositions, not inherited pass counts.
2. Frozen names, model/context/source identities and curves match their originals;
   personal totals and clock boundaries pass regression.
3. History paging/filtering, independent capability gates, duplicate-submission,
   timeout/reload/close/account/source and partial-result tests pass.
4. Navigation and computation show distinct meaningful waits, and no callback
   redirects after its initiating intent is withdrawn.
5. Payload/query/feedback targets are measured against authored fixtures, with
   deficiencies recorded; no invisible provider/model calls or unbounded polling.
6. Human/device gaps remain separately qualified; UI rollback preserves old readers
   and source execution restrictions. Updated plan/ADR/docs reflect implemented
   behavior and the exact remaining limitations.

Stop rollout for cross-owner display, personal/simulation mixing, lost frozen
provenance, duplicate inference, stale redirects, unreadable saved results or
unsupported context execution. Correct the implementation while keeping old owned
read routes available. A new source/model admission or independent accuracy claim
requires its existing separate evidence gates, not a UI test pass.
