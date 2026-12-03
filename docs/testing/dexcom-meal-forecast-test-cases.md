# Dexcom meal-forecast implementation test catalog

Date: November 30, 2026 (America/New_York).
Status: **SCOPED LOCAL PILOT ENABLED BY USER EXCEPTION; FORMAL ACCEPTANCE PARTIAL**. See the result ledger for every case and unrun variant.

The [implementation plan](../planning/GlycoLens_25_Dexcom_Meal_Forecasting_Implementation.md)
defines the frozen core and conditional contracts. The [result ledger](dexcom-meal-forecast-results.json)
records actual outcomes. There are 60 core and 12 conditional cases (six L-CGM,
six M0). A case requires every listed variant; a subset becomes PARTIAL, not PASS.
Core implementation and a separate default-off flag exist; the explicit December 1 exception enables only the existing local account while human/off-device recovery and the formal authored rollout repeat remain partial. This catalog remains the required variant list; implementation does not itself pass a case.

## Independent fixtures and evidence

| Key | Fixture/oracle |
|---|---|
| A | Two tagged disposable owned app accounts; signed-out/anonymous/untagged/revoked-session variants. No real user content. |
| M | Authored dinner portions 15.4g and 30g carbohydrates; unknown nutrients; planned/eaten/cancelled/revision changes; original dates and timezone. |
| G | Handcrafted UTC origin 2026-01-02T12:10:55.154Z; constant/rising/falling 24/288-point series; +/-1ms and +/-30s boundary offsets; explicit long gaps. |
| Q | Authored null/censored/duplicate/malformed/invalid-unit points and corrected provider identities; no captured provider rows. |
| T | Source/decision/import clocks, 48h boundary and explicit America/New_York DST offsets; later/future information canaries. |
| C | Server-owned option/config/feature identities; available/blocked/unknown choices and all flag combinations. |
| O | Deterministic stub model outputs plus independently authored real-model inputs; invalid shapes/quantiles/errors and call-count oracle. |
| S | Scoped managed-dev SQL/Auth fixtures and BEGIN/ROLLBACK tests; aggregate-only preservation of unrelated existing rows. |
| B | Exact proposed count/byte/capacity boundaries, pending reservations and declared profiled budgets. |
| R | Controlled concurrency, source/meal mutation, timeouts, expired leases, restart and late-result schedules. |
| U | Desktop/mobile authored API/browser fixtures plus separately performed human screen-reader/keyboard/200%-zoom observations. |
| N | Independently authored miniature native parity artifact or separately eligible frozen C1 artifact; trusted hashes/profile/history/features/calibration. |
| P | Rights/protocol/cohort/operational evidence. Research outcomes require separately permitted untouched data; real provider observations never satisfy formal or scientific cases. |

Expected errors/thresholds are frozen in E0 before implementation. Executable test locations and exact commands are recorded in the implementation report. Record build,
environment, command, fixture/run ID, observed output, all variants, cleanup and
sanitized evidence before changing status. Do not copy CGM datasets or secrets
into this catalog/ledger. Existing Plan 23/24 acceptance stays separate.

## Requirement traceability

| Requirement | Cases |
|---|---|
| F01 | DF-E0-001, DF-E2-001, DF-E2-002, DF-E2-007, DF-E3-010, DF-E4-006, DF-E5-004, DF-E6-001, DF-E6-003, DF-E7-001, DF-E7-002 |
| F02 | DF-E2-006, DF-E3-002, DF-E3-007, DF-E4-001, DF-E4-002, DF-E4-003, DF-E4-004, DF-E4-005, DF-E6-001, DF-E6-006 |
| F03 | DF-E0-002, DF-E1-006, DF-E1-007, DF-E4-001, DF-E4-002, DF-E4-006, DF-E4-008, DF-E5-002, DF-M0-003 |
| F04 | DF-E0-002, DF-E0-005, DF-E1-001, DF-E1-002, DF-E1-003, DF-E1-004, DF-E1-005, DF-E1-006, DF-E1-009, DF-E1-010, DF-E3-001, DF-E6-006, DF-LC-002, DF-M0-003 |
| F05 | DF-E1-005, DF-E1-008, DF-E4-010 |
| F06 | DF-E0-001, DF-E0-003, DF-E1-003, DF-E1-007, DF-E1-010, DF-E3-003, DF-E4-006, DF-E4-007, DF-LC-006, DF-M0-006 |
| F07 | DF-E0-003, DF-E1-001, DF-E3-001, DF-E3-002, DF-E3-009, DF-E3-010, DF-E4-004, DF-E4-007, DF-E4-008, DF-E5-006, DF-E6-001, DF-E7-002, DF-M0-002, DF-M0-006 |
| F08 | DF-E0-004, DF-E0-005, DF-E1-009, DF-E2-003, DF-E3-001, DF-E3-003, DF-E3-004, DF-E3-009, DF-E5-001, DF-E5-003, DF-E5-004, DF-E6-002, DF-E6-006, DF-LC-002, DF-LC-003, DF-LC-004, DF-LC-006, DF-M0-001 |
| F09 | DF-E0-005, DF-E1-002, DF-E1-004, DF-E1-006, DF-E1-009, DF-E2-002, DF-E2-003, DF-E2-005, DF-E2-008, DF-E3-006, DF-E3-007, DF-E4-004, DF-E4-005, DF-E5-001, DF-E5-005, DF-E6-005, DF-E6-006, DF-E7-003, DF-M0-003 |
| F10 | DF-E2-005, DF-E2-008, DF-E3-002, DF-E3-004, DF-E3-005, DF-E3-006, DF-E3-007, DF-E3-008, DF-E4-009, DF-E5-005, DF-E6-004, DF-E6-005, DF-E7-003 |
| F11 | DF-E2-001, DF-E2-002, DF-E2-004, DF-E2-007, DF-E2-008, DF-E5-001, DF-E5-002, DF-E5-004, DF-E5-005, DF-E6-001, DF-E7-003, DF-E7-004 |
| F12 | DF-E2-003, DF-E2-004, DF-E2-006, DF-E3-005, DF-E3-008, DF-E3-010, DF-E4-003, DF-E6-003, DF-E6-004, DF-E6-005, DF-E7-001, DF-E7-004, DF-LC-003 |
| F13 | DF-E0-001, DF-E2-001, DF-E2-002, DF-E2-008, DF-E3-006, DF-E6-003, DF-E7-001, DF-E7-002, DF-E7-003, DF-LC-006 |
| F14 | DF-E1-008, DF-E1-010, DF-E3-008, DF-E4-001, DF-E4-005, DF-E4-008, DF-E4-009, DF-E4-010, DF-E6-005 |
| F15 | DF-E0-006, DF-E3-009, DF-E5-006, DF-E6-001, DF-E7-001, DF-E7-002, DF-E7-004, DF-LC-001, DF-LC-004, DF-LC-005, DF-M0-001, DF-M0-002, DF-M0-004, DF-M0-005 |
| F16 | DF-E0-003, DF-E3-003, DF-E4-007, DF-LC-001, DF-LC-002, DF-LC-003, DF-LC-004, DF-LC-005, DF-LC-006 |
| F17 | DF-E0-006, DF-E5-006, DF-LC-005, DF-M0-001, DF-M0-002, DF-M0-003, DF-M0-004, DF-M0-005, DF-M0-006 |
| F18 | DF-E0-001, DF-E0-002, DF-E0-004, DF-E0-006, DF-E2-004, DF-E4-002, DF-E5-002, DF-E5-003, DF-E6-002, DF-E7-002, DF-E7-004, DF-LC-006, DF-M0-006 |

## E0 — 6 cases

| ID / requirements | Layer / fixture | Action and required variants | Expected result |
|---|---|---|---|
| DF-E0-001 / F01, F06, F13, F18 | API/contract / A,C | Read capabilities as enabled A, flag-off A, anonymous, untagged and signed-out sessions. | Only a verified allowed owner can become execution-eligible; unavailable capability is explained; no inference or provider work starts. |
| DF-E0-002 / F03, F04, F18 | Contract/unit / T,G | Submit source-time, actual-dinner-time, future-time and unknown modes; inspect source/capture fields. | Only latest_available_source is supported initially; other modes reject explicitly, original meal times remain intact and no now/source substitution occurs. |
| DF-E0-003 / F06, F07, F16 | Registry/contract / C | Enumerate Chronos C1, current events-native and absent native-C1 options; change selected family/config. | Availability, context readiness and meal-effect evidence are independent; current native is disabled for Dexcom; no silent fallback or profile switch. |
| DF-E0-004 / F08, F18 | Schema / O | Validate complete v3 result; vary purpose, data_kind, provider, model ID, endpoint count/order and context configuration. | Valid C1 result is synthetic/glucose_trend/meal_inputs_used=false with exact identity; malformed or contradictory output fails; v1/v2 schemas stay strict. |
| DF-E0-005 / F04, F08, F09 | Contract/unit / G,T | Freeze old strict review-v1 and new alignment-v1 inputs; vary policy parameter or feature/model revision. | Old snapshots are unchanged and non-executable; new identity/digest changes; no old snapshot is silently reprocessed or promoted. |
| DF-E0-006 / F15, F17, F18 | Governance/quality / P | Audit authored-fixture manifests, prior cohort usage, provider OBS and all new result statuses. | Captured Dexcom data never becomes formal fixture/training/calibration evidence; new cases remain NOT_RUN until executed; prior pass counts are not inherited. |

## E1 — 10 cases

Native-manifest repetitions apply only after a native-CGM artifact is admitted under L-CGM. None is admitted; the core verifies the 24-slot Chronos contract and explicit native-option denial. This does not pass any conditional L-CGM case or invent a native history length.

| ID / requirements | Layer / fixture | Action and required variants | Expected result |
|---|---|---|---|
| DF-E1-001 / F04, F07 | Unit/property / G | Prepare 24 exactly regular samples at an origin containing seconds/milliseconds; repeat with the declared native manifest length. | Canonical ordered history matches every requested slot; origin is unchanged; model-length configuration is explicit and no wall-clock rounding occurs. |
| DF-E1-002 / F04, F09 | Unit/boundary / G | Use authored offsets -30s, +30s, -30.001s, +30.001s, and +/-1ms across past slots. | Inclusive proposed tolerance admits only one candidate per slot at <=30s; outside candidates reject; raw/model timestamps and offsets are preserved. Raw time after origin always rejects. |
| DF-E1-003 / F04, F06 | Unit / G,Q | Remove one required reading; insert 10-minute and one-hour gaps; provide 264 total points without a complete required window. | Empty required slot blocks execution with exact missing-bin explanation; total record count does not override it; no fill/interpolation or ignored-gap success. |
| DF-E1-004 / F04, F09 | Unit/property / G,Q | Supply two distinct IDs near one slot, equal-time duplicates, corrected versions and candidate tie orderings. | Current-version projection is deterministic; ambiguous surviving candidates reject; no duplicate source point occupies multiple slots and input order cannot change the result. |
| DF-E1-005 / F04, F05 | Unit / Q | Exercise exact 40/400, censored 39/401, null, nonfinite, unsupported units and quality flags. | Only finite exact accepted mg/dL readings enter model slots; censored/null remain visible and unusable; ingestion units/quality are never silently changed. |
| DF-E1-006 / F03, F04, F09 | Unit/temporal / T,G | Add raw observations after origin, imports after capture, out-of-window backfill and later source revisions. | Unknown/future-origin data cannot enter context; retrospective capture semantics are explicit; later updates create a new preview without rewriting old inputs. |
| DF-E1-007 / F03, F06 | Unit/API / T | Use source age 48h and 48h+1ms, dinner after source origin, explicit NY DST offsets and timezone changes. | Proposed 48h bound is deterministic, dinner/source dates stay separate, invalid actual-time mode rejects and UTC windows do not duplicate or skip DST observations. |
| DF-E1-008 / F05, F14 | Frontend / G,Q,U | Render isolated points, near-five-minute jitter, 330s/330.001s edges, long gaps, censoring and an empty series. | Raw points are visible; only eligible <=330s edges connect; longer gaps break; table preserves raw times/quality, chart is responsive and empty state is explained. |
| DF-E1-009 / F04, F08, F09 | Unit/property / G | Serialize identical context in different input order; then change one version/value/alignment parameter. | Equivalent canonical context has identical digest; meaningful input/policy changes differ; replay never mutates raw facts or silently mixes policy versions. |
| DF-E1-010 / F04, F06, F14 | API/frontend / G,C | Present exact-grid, aligned-ready, missing, ambiguous, stale and unsupported-artifact cases. | Readiness names the actual blocking reason and usable/required slots; it distinguishes exact value quality, timing alignment, loading and model support. |

## E2 — 8 cases

| ID / requirements | Layer / fixture | Action and required variants | Expected result |
|---|---|---|---|
| DF-E2-001 / F01, F11, F13 | API/auth / A | Access preview/create/execute/history across A/B, anonymous, untagged, expired or revoked sessions and forged origins. | Unauthenticated/revoked sessions get 401; mutations require the pilot owner and exact Origin; cross-owner IDs are ownership-safe 404. Own retained reads/export survive pilot removal without granting new compute. |
| DF-E2-002 / F01, F09, F11, F13 | SQL/RLS / A,S | Query all new owned tables and private execution control as A/B/anon; attempt browser writes, cross-owner foreign keys and callable privileged RPCs. | Owned SELECT only; private control and browser writes/privileged calls denied; owner/connection/request/group/prediction foreign keys cannot disagree. |
| DF-E2-003 / F08, F09, F12 | SQL/API / S,G | Attempt mutation of frozen context/meal snapshots, result identity and generation; submit oversized JSON and incomplete references. | Immutable fields cannot be rewritten; only valid state transitions are mutable; bounded typed inputs reject without partial retained rows. |
| DF-E2-004 / F11, F12, F18 | Migration/integration / S | Preview/apply one reviewed additive migration to the exact dedicated dev target; compare aggregate checksums and rollback transaction fixtures. | No original meal/forecast/catalog changes; no hosted reset or edited applied migration; grants/index/constraint evidence and aggregate-only preservation are recorded. |
| DF-E2-005 / F09, F10 | API/SQL / M,R | Create with same key/fingerprint twice, then reuse the key after meal/source/policy/model changes. | Same request ID is returned once; changed fingerprint is 409; no duplicate groups, input copies, predictions or reservations. |
| DF-E2-006 / F02, F12 | Boundary/SQL / B | Exercise 50/51 meals, 10/11 groups, 5/6 requests, 20/21 total groups, context/input/output byte caps and shared reserve including pending work. | Exact limits behave as frozen; over-limit requests reject clearly without truncation, original-data eviction or leaked reservations; concurrency cannot oversubscribe the reserve. |
| DF-E2-007 / F01, F11 | Privacy/integration / A,S | Export owned requests/contexts/results; disconnect; fresh-password hard-delete one exact disposable account while B survives. | Export omits secrets/token boxes; disconnected copies remain owned/readable; account deletion cascades only its new tables and existing privacy behavior remains intact. |
| DF-E2-008 / F09, F10, F11, F13 | Lifecycle/SQL / A,R | Disconnect/reconnect or disable execution while requests are READY/RUNNING; read a previously completed result. | New claims and late commits fail generation checks; completed immutable history remains available to its owner; connector flag/token state is independently controlled. |

## E3 — 10 cases

| ID / requirements | Layer / fixture | Action and required variants | Expected result |
|---|---|---|---|
| DF-E3-001 / F04, F07, F08 | Builder/unit / G,M | Build Chronos C1 with reviewed glucose and selected dinner snapshots; add meal and insulin metadata. | Only the canonical glucose series is passed to the C1 adapter; no fabricated zero insulin or nutrient channels; associated meals remain exact metadata. |
| DF-E3-002 / F02, F07, F10 | Inference/unit / M,O | Change dinner portions/group interpretation with identical source input; request multiple groups. | Meal digest/totals update, model-input digest is invariant, one shared prediction/call serves same-input groups and UI does not imply independent meal effects. |
| DF-E3-003 / F06, F08, F16 | Registry/unit / C,N | Change configured model revision/feature hash after preview, select unknown option or current events-native. | Wrong/unsupported identity rejects before inference; no fitting/download/loader substitution and old simulator option identities remain unchanged. |
| DF-E3-004 / F08, F10 | Inference/contract / O | Return NaN/infinite values, reversed quantiles, wrong length/horizon/unit/model ID or an adapter exception. | No invalid result commits; stable terminal/retryable classification is stored; valid outputs retain declared interval meaning without clipping into apparent success. |
| DF-E3-005 / F10, F12 | Concurrency/API/SQL / R,O | Race duplicate execution across threads/processes and repeat a succeeded request. | Durable claim admits one active attempt per input and duplicate callers reconcile status; at most one result commits. Reconciled recomputation after crash is allowed, not an exactly-once physical-compute promise. |
| DF-E3-006 / F09, F10, F13 | Recovery/SQL / R | Crash before/after claim, expire a lease, restart, then deliver the old attempt result. | Attempt/CAS prevents late overwrite; retry/reconciliation is bounded; reservations recover and an old worker cannot commit into a new attempt or source generation. |
| DF-E3-007 / F02, F09, F10 | Race/integration / M,R | Edit/cancel dinner, sync/change source revision, disconnect or replace model identity during inference. | Commit rejects stale admission; original facts and earlier completed results remain intact; a new preview/confirmation is required. |
| DF-E3-008 / F10, F12, F14 | Timeout/integration / R,O | Timeout the HTTP client while model runs, poll status, reconnect and repeat execution; simulate a hung model/operator restart. | Client timeout never implies compute cancellation; no blind duplicate call; state/lease/lock reconciliation and late-result rejection are demonstrated. |
| DF-E3-009 / F07, F08, F15 | Real-model authored smoke / G,O | Run the pinned local Chronos on independently authored regular inputs and repeat identical inputs three times. | All 24 finite ordered endpoints and identity validate; repeat differences meet predeclared 0.001 mg/dL tolerance or remain failed/qualified; no accuracy or meal-effect PASS is inferred. |
| DF-E3-010 / F01, F07, F12 | API/transport / A,O | Execute from an already imported frozen context while provider transport is unavailable; inspect all call paths. | Execution uses no Dexcom token/provider request or recipe LLM call; missing context asks for manual sync; no credentials are sent to the model. |

## E4 — 10 cases

| ID / requirements | Layer / fixture | Action and required variants | Expected result |
|---|---|---|---|
| DF-E4-001 / F02, F03, F14 | Frontend/API / M,U | Save a planned personal dinner, use the after-save review action and reload meal detail. | Dinner and authoritative portions are saved once; eaten totals exclude it; review opens with neutral wording and explicit source/model choice. |
| DF-E4-002 / F02, F03, F18 | Frontend/API / M,T | Save eaten dinner with explicit timezone/consumed_at, then attach a source-time forecast context. | Personal nutrition uses the real eaten time; snapshot/source mapping cannot change its date, workspace, meal_type or daily totals. |
| DF-E4-003 / F02, F12 | Frontend/API / M,U | Select one meal, a paginated dinner slot and a whole day including cancelled entries and >50 matches. | Server selection includes the complete eligible set, not the visible page; cancellations are excluded; overflow explains narrowing rather than silently truncating. |
| DF-E4-004 / F02, F07, F09 | Frontend/unit / M | Select authored 15.4g +30g portions, remove the first, then include an unknown nutrient. | Authoritative sum changes 45.4g ->30g once; confirmation/input digest resets; unknown remains unknown and C1 does not falsely require nutrition it never uses. |
| DF-E4-005 / F02, F09, F14 | Frontend/integration / M,R | Edit a selected meal in another tab; cancel it; refresh saved revisions and retry a stale save. | Old preview/confirmation is cleared; correct revised facts are fetched; stale/cancelled selection cannot execute, and already saved meal logging is preserved. |
| DF-E4-006 / F01, F03, F06 | Frontend / A,C,U | Switch virtual/sandbox context, source connection and model option; sign out or switch owners during pending responses. | Request authority is explicit and owner-scoped; old async results/drafts are discarded; virtual inputs never bleed into sandbox or personal state. |
| DF-E4-007 / F06, F07, F16 | Frontend / C,U | Open model dropdown with ready/incomplete Chronos C1, absent native-C1 and current events bundle. | Available options show purpose/history; blocked options explain why; unsupported selection cannot run and no invisible model replacement occurs. |
| DF-E4-008 / F03, F07, F14 | Frontend/API / T,U | Select dinner whose real time is later than source origin and attempt to proceed without hypothetical acknowledgement. | Original/source/capture times and lag remain visible; acknowledgement is required; action says trend and explains meals are not model inputs; actual-time mode is not fabricated. |
| DF-E4-009 / F10, F14 | Frontend/integration / R,U | Double-click Run on slow network; lose response; reload/poll/retry; return from an error after meal save. | One saved request/idempotency key is reused correctly; working/status/error states are visible; successful logging is not rolled back and duplicate inference is avoided. |
| DF-E4-010 / F05, F14 | Browser/human accessibility / U | Use desktop/mobile, keyboard-only dialog open/close, focus return, errors, screen reader and 200% zoom. | Controls have usable names/order/focus and no clipping; live status and blockers are announced; actual human AT/zoom evidence is required, not inferred from DOM tests. |

## E5 — 6 cases

| ID / requirements | Layer / fixture | Action and required variants | Expected result |
|---|---|---|---|
| DF-E5-001 / F08, F09, F11 | API/browser / M,G | Reload a succeeded request, edit dinner and import later corrections; revisit/export the saved result. | Frozen meal facts/raw-aligned context/model identity/curve stay unchanged; current meal changes are explained without rewriting historical input. |
| DF-E5-002 / F03, F11, F18 | Routing/frontend / A,U | Open owned sandbox results from Meal Log/Connections, then personal nutrition and legacy demo histories. | Source-labelled sandbox history is distinct, ownership is checked and synthetic curves never enter personal glucose/totals or legacy simulator lists. |
| DF-E5-003 / F08, F18 | Compatibility/contract / O,C | Render existing forecast v1/v2 and new sandbox v3, including unsupported versions. | Old contracts/renderers remain unchanged; v3 C1 is not relabelled C3; unsupported data fails safely rather than filling missing provenance. |
| DF-E5-004 / F01, F08, F11 | API/security / A,O | Tamper with result/request IDs, source/model hashes, server response schemas and cross-owner deep links. | No unauthorized or contradictory result is displayed; complete typed identity is checked; credentials and provider subject secrets remain absent. |
| DF-E5-005 / F09, F10, F11 | History/frontend / M,R | Read terminal retryable/final/invalidated requests, disconnected sources and later-cancelled meals. | History explains status and retained frozen facts; only eligible current requests can retry; no read silently performs computation or reconnects OAuth. |
| DF-E5-006 / F07, F15, F17 | Product/contract / M,O | View shared C1 curves for different dinner groups and attempt portion-effect/actual-outcome comparisons. | One curve is explicitly shared because meal inputs are unused; unsupported meal-effect/accuracy features stay unavailable; provider future data is not called a matched dinner outcome. |

## E6 — 6 cases

| ID / requirements | Layer / fixture | Action and required variants | Expected result |
|---|---|---|---|
| DF-E6-001 / F01, F02, F07, F11, F15 | Managed Auth/DB integration / A,S,M,O | Run authored save dinner -> select -> preview -> confirm -> execute -> reload/history/export with two scoped owners and a stub model. | Owned end-to-end path and all state transitions match contracts; untouched owner and original records survive; fake-model plumbing is not model accuracy evidence. |
| DF-E6-002 / F08, F18 | Regression/parity / G,M,O | Run legacy meal save, virtual original/combined/independent forecasts, scenarios and applicable native/Chronos parity checks. | Old source guards, model identity, quantiles/history routes and meal semantics retain their accepted behavior; no new source is auto-routed into simulator RPCs. |
| DF-E6-003 / F01, F12, F13 | Security/static/logging / A,C | Scan tracked/browser artifacts and deployed proxy/API errors; probe oversized/invalid payloads, CORS/origins and private caching. | No client secret/token/key/password/CGM body exposure; no unsafe cross-origin write or public-cache result; errors are stable and sanitized. |
| DF-E6-004 / F10, F12 | Load/profile / B,R,O | Measure cold and warm latency, true process RSS and bounded concurrent claims at configured caps; include one rejected job. | Record real measurements and frozen budget comparison; one-worker resource admission holds, reserve accounting includes pending input/results and traced allocation is not called RSS. |
| DF-E6-005 / F09, F10, F12, F14 | Failure/recovery / R,S | Fail database commit/status writes, model load and network response; restart while requests are active. | Atomicity prevents partial result/ownership corruption; receipts reconcile retries, leases/capacity recover and no paid/provider/model fallback is hidden. |
| DF-E6-006 / F02, F04, F08, F09 | API tampering / M,G,C | Submit altered client food totals, history arrays, alignment parameters, model paths and digest with otherwise valid IDs. | Server resolves authoritative saved facts/config/history and rejects unsupported fields or stale digest; client cannot smuggle future data or choose arbitrary executable artifacts. |

## E7 — 4 cases

| ID / requirements | Layer / fixture | Action and required variants | Expected result |
|---|---|---|---|
| DF-E7-001 / F01, F12, F13, F15 | Operations/preflight / A,B,P | Review exact managed-dev target, default-off build, key recovery, backup restrictions, physical/logical/WAL headroom and deployment worker count. | Only bounded prepared scope can proceed; required missing evidence remains open; no new login credential file, paid upgrade or unrelated process change is made. |
| DF-E7-002 / F01, F07, F13, F15, F18 | Scoped rollout/authored fixture / A,G,O,P | After core gates, verify scoped execution activation with independent authored source/model fixtures; record any optional real-provider workflow separately as OBS. | Only the scoped owner gets the truthful trend option; base connector/native flags remain independent; formal checks use authored fixtures and real OBS outcomes never pass this case or claim personal meal accuracy. |
| DF-E7-003 / F09, F10, F11, F13 | Rollback/recovery / R,S | Disable durable execution control and rotate epoch before worker recreation; exercise off-then-on during inference, unavailable storage and old late results. | Old attempts never revive across off/on even if connection generation is unchanged; stopped-worker reconciliation is explicit on storage failure; source credentials/data/meals/history remain preserved, with no schema drop or false cancellation claim. |
| DF-E7-004 / F11, F12, F15, F18 | Cleanup/evidence / A,S,P | Clean only run-tagged fixtures, revoke verifier sessions and compare original aggregate counts/checksums plus result/operational ledgers. | Cleanup is exact/retry-safe, current pilot account is preserved and original rows are unchanged; remaining human/off-device/conditional gates are reported without fabricated PASS. |

## LC — 6 cases

| ID / requirements | Layer / fixture | Action and required variants | Expected result |
|---|---|---|---|
| DF-LC-001 / F15, F16 | Artifact/governance / N,P | Inventory eligible existing C1 metadata; compare feature/profile/history and prior dataset/test-cohort use. | Only a compatible permitted artifact can proceed; absence is reported; events weights are not relabelled C1 and consumed cohorts are not reopened for tuning. |
| DF-LC-002 / F04, F08, F16 | Feature/unit / N,G | Extract C1 features at the artifact history length with correct/missing masks and compare ordered feature names/dimensions. | Features match trained C1 semantics exactly, no insulin/meal features are manufactured and unsupported history/profile/mask units reject. |
| DF-LC-003 / F08, F12, F16 | Native loader/security / N | Exercise trusted C1 manifest then tamper with file/hash/path/profile/history/feature order/calibration/package identity. | Only verified native allowlisted bytes load; no pickle or fitting in serving; every mismatch fails closed without defaulting to another model. |
| DF-LC-004 / F08, F15, F16 | Native parity/calibration / N,G | Package a matching authored or eligible frozen C1 artifact; compare source/native outputs and calibration identities. | Native parity meets frozen tolerance; the new profile has matching interval metadata and no old events-domain coverage claim or calibration is inherited. |
| DF-LC-005 / F15, F16, F17 | Independent model evaluation / P | Evaluate the frozen C1 candidate against persistence and declared reference on permitted untouched subject/time-separated outcomes. | Predeclared accuracy/uncertainty/failure/transfer criteria and provenance are reported; insufficient evidence remains inconclusive; sandbox data is excluded. |
| DF-LC-006 / F06, F08, F13, F16, F18 | Integration/UI/regression / N,C,U | Enable only the verified C1 native option, change context/identity and compare legacy events-native behavior. | Selector shows the distinct artifact/history/purpose; ineligible source rejects with reason, no fallback occurs and the old native/simulator bundle remains unchanged. |

## M0 — 6 cases

| ID / requirements | Layer / fixture | Action and required variants | Expected result |
|---|---|---|---|
| DF-M0-001 / F08, F15, F17 | Research/input contract / M,P | Freeze a candidate that actually uses declared dinner nutrients and inspect captured input channels before any outcome analysis. | Every meal feature and unit is traceable to authoritative portions; required unknown nutrients block; untrained feature semantics cannot be presented as meal response. |
| DF-M0-002 / F07, F15, F17 | Authored sensitivity / M,G,P | Run predeclared flat/rising/falling contexts, multiple nutrient profiles, portion contrasts and repeated identical controls. | Input differences and output repeatability are verified; invariant/unstable candidates fail meal-response gate; nonzero response alone is not accuracy; C1 invariance remains expected. |
| DF-M0-003 / F03, F04, F09, F17 | Temporal/subject leakage / T,P | Construct matching meal windows, then inject later CGM/events/imports, mixed subjects and post-outcome feature choices. | Past-only availability/subject/time boundaries reject leakage; matching meal/portion/time uncertainty is recorded and captured later data is not called prospectively known. |
| DF-M0-004 / F15, F17 | Outcome evaluation / P | Freeze untouched permitted evaluation data, minimum sample sizes, model/metric protocol and improvement rules before accessing outcomes. | Participant/time isolation and matching observations are demonstrated; trajectory/+30/+60/+120 metrics compare declared baselines; no consumed test retuning or sandbox validation occurs. |
| DF-M0-005 / F15, F17 | Uncertainty/statistics / P | Evaluate interval coverage/width, failure accounting, portions/compositions and participant-level uncertainty including sparse strata. | Every requested/unusable/failed run is counted; selection bias and insufficient power are explicit; no reliable/clinical/causal claim follows from a point estimate or sensitivity alone. |
| DF-M0-006 / F06, F07, F17, F18 | Capability/UI gate / C,U,P | Present candidates with failed sensitivity, inconclusive accuracy, limited features and separately accepted evidence. | Only evidence-matched capability names/actions appear; no unsupported dinner-effect/portion advice, clinical guarantee or dosing behavior; personal-source P0 remains unstarted. |

December 3 UI regression: saved account timezone wins over a different device timezone; local virtual input preserves UTC instants and rejects missing/repeated clock-change times; complete-but-stale history stays blocked with a manual-sync explanation. See [actual evidence](../reports/dexcom-meal-forecast-implementation-2026-12-01.md#december-3-account-time-and-readiness-clarity). These authored checks do not close pending human, recovery or formal rollout variants.

December 3 sync regression: explicit UTC request watermark, atomic backfill rejection, readable provider/backfill recovery and preserved charts pass (189 backend, 13 focused UI and two authored desktop/mobile journeys). The verified test preference update preserves existing timestamps. Provider observations do not promote formal cases; fresh consent/import is still required. See [evidence](../reports/dexcom-meal-forecast-implementation-2026-12-01.md#december-3-repeat-sync-repair-and-test-account-timezone-update).
