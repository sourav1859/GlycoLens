# Dexcom sandbox test catalog

Date: November 30, 2026. **IMPLEMENTED BASE ENGINEERING; ACTUAL ACCEPTANCE PARTIAL.**

[Plan 24](../planning/GlycoLens_24_Dexcom_Sandbox_Integration.md) defines architecture,
requirements R01–R15, fixture oracles, limits and phase exits. The
[execution ledger](dexcom-sandbox-results.json) is authoritative for actual results.

100 formal cases: 90 initial delivery / 10 conditional. Each case requires all described variants; one successful variant does not pass
the case. Original proposed locations remain below for traceability. Actual
implemented tests are `backend/tests/test_dexcom_context.py`,
`backend/tests/test_dexcom_flow.py`, `tests/sql/dexcom_sandbox.sql`,
`scripts/validation/validate_dexcom_sandbox.py` and frontend unit/browser suites.
The execution ledger maps evidence and unfinished variants; no live dataset
observation satisfies formal acceptance.

Formal cases use our independently authored F-AUTH/F-CGM/F-RANGE/F-TIME/
F-QUALITY/F-EVENT/F-BACKFILL/F-MEALS/F-FAIL/F-CAP fixtures from Plan 24.
Provider sandbox activity is exploratory only: no captured dataset is used
for formal validation, model training, calibration or accuracy evaluation.

## Requirement coverage

| Requirement | Formal cases |
|---|---|
| R01 | DX-D0-001, DX-D2-001, DX-D2-004, DX-D4-001, DX-D5-004, DX-D8-001, DX-D8-005, DX-P0-001 |
| R02 | DX-D0-003, DX-D1-002, DX-D1-003, DX-D2-001, DX-D2-002, DX-D2-003, DX-D2-004, DX-D2-005, DX-D3-014, DX-D5-008, DX-D6-001, DX-D7-001 |
| R03 | DX-D0-003, DX-D1-004, DX-D2-005, DX-D2-006, DX-D2-007, DX-D2-008, DX-D2-009, DX-D2-010, DX-D2-011, DX-D2-012, DX-D2-013, DX-D2-014, DX-D3-015, DX-D4-004, DX-D6-003, DX-D7-001, DX-D7-007, DX-D7-008, DX-D8-003, DX-D8-007, DX-P0-003 |
| R04 | DX-D1-001, DX-D1-003, DX-D1-005, DX-D3-001, DX-D3-008, DX-D3-009, DX-D3-010, DX-D3-011, DX-D3-013, DX-D3-014, DX-D4-005, DX-D6-001, DX-D6-002, DX-D6-003 |
| R05 | DX-D0-004, DX-D3-001, DX-D3-002, DX-D3-003, DX-D3-004, DX-D3-011, DX-D4-002, DX-D4-008, DX-D5-003, DX-D6-004, DX-C0-001, DX-L0-002, DX-P0-002 |
| R06 | DX-D0-005, DX-D3-005, DX-D3-006, DX-D3-007, DX-D3-010, DX-D4-002 |
| R07 | DX-D3-012, DX-D5-002, DX-C0-002, DX-L0-001 |
| R08 | DX-D0-006, DX-D3-004, DX-D3-011, DX-D5-001, DX-D5-002, DX-D5-003, DX-D5-004, DX-D5-008, DX-D5-010, DX-D6-004, DX-C0-001, DX-C0-002, DX-C0-004, DX-L0-001, DX-L0-002, DX-L0-003, DX-P0-002 |
| R09 | DX-D0-008, DX-D4-009, DX-D5-005, DX-D5-006, DX-D5-007, DX-D6-005, DX-C0-003 |
| R10 | DX-D0-001, DX-D0-006, DX-D1-001, DX-D1-006, DX-D1-009, DX-D3-009, DX-D4-006, DX-D4-007, DX-D5-004, DX-D5-006, DX-D5-008, DX-D5-009, DX-D7-006, DX-D8-002, DX-D8-004, DX-C0-003, DX-L0-002 |
| R11 | DX-D1-002, DX-D1-004, DX-D1-007, DX-D1-008, DX-D2-003, DX-D2-012, DX-D2-013, DX-D4-003, DX-D4-006, DX-D6-001, DX-D7-001, DX-D7-002, DX-D8-006, DX-P0-001, DX-P0-003 |
| R12 | DX-D0-002, DX-D6-002, DX-D6-004, DX-D6-006, DX-D7-008, DX-D8-008, DX-C0-004, DX-L0-003, DX-P0-001 |
| R13 | DX-D0-007, DX-D1-010, DX-D2-008, DX-D3-002, DX-D3-007, DX-D3-014, DX-D3-015, DX-D3-016, DX-D7-003, DX-D7-004, DX-D7-007, DX-D8-005 |
| R14 | DX-D0-008, DX-D4-001, DX-D4-002, DX-D4-004, DX-D4-005, DX-D4-007, DX-D4-008, DX-D4-009, DX-D4-010, DX-D5-007, DX-D5-010, DX-D6-005, DX-D7-005, DX-C0-004, DX-P0-002 |
| R15 | DX-D0-008, DX-D1-009, DX-D2-010, DX-D2-014, DX-D3-013, DX-D5-009, DX-D6-003, DX-D6-006, DX-D7-002, DX-D7-004, DX-D7-007, DX-D8-001, DX-D8-002, DX-D8-003, DX-D8-004, DX-D8-005, DX-D8-006, DX-D8-007, DX-D8-008, DX-P0-003 |

## D0 — Contracts and independent oracles

8 cases; base delivery.

| Case / requirements | Layer / proposed test location | Fixture and action | Expected evidence |
|---|---|---|---|
| DX-D0-001 (R01, R10) | Design/contract<br>`tests/quality/test_dexcom_plan_contract.py` | **Source matrix** — Review virtual simulation, replay, Dexcom sandbox, production and unclassified source combinations. | Provider/environment/data-kind stay orthogonal; no sandbox-as-personal or fake simulator identity. |
| DX-D0-002 (R12) | Governance<br>`tests/quality/test_dexcom_plan_contract.py` | **Official policy and fixture manifest** — Review fixture origins and sandbox-use boundary. | Every formal fixture is independently authored; provider exploration is excluded from training, validation and formal PASS evidence. |
| DX-D0-003 (R02, R03) | Threat model<br>`tests/quality/test_dexcom_plan_contract.py` | **F-AUTH** — Trace callback, owner handoff, refresh and delete trust boundaries. | Owner/session validation, private key custody, token redaction and ambiguous-rotation recovery are specified before enablement. |
| DX-D0-004 (R05) | Unit/oracle<br>`tests/quality/test_dexcom_plan_contract.py` | **F-RANGE, F-TIME** — Freeze expected UTC conversions and adjacent-window identities. | 12:00/12:05 included and 12:10 excluded; DST repetitions map to 05:30Z/06:30Z without collision. |
| DX-D0-005 (R06) | Unit/oracle<br>`tests/quality/test_dexcom_plan_contract.py` | **F-QUALITY** — Freeze valid, null, 39/401, unit and invalid-number expectations. | 40/400 exact; 39/401 censored; null/unknown never zero; unsupported units block canonical/model admission. |
| DX-D0-006 (R08, R10) | Contract<br>`tests/quality/test_dexcom_plan_contract.py` | **F-CGM** — Review source-aware model eligibility and existing legacy contracts. | 24/288 counts and insulin semantics are explicit; existing source guards remain; new execution default is denied. |
| DX-D0-007 (R13) | Capacity design<br>`tests/quality/test_dexcom_plan_contract.py` | **F-CAP** — Review logical reserve, physical headroom, byte/version/call/time/row caps. | Projected retained costs and outstanding reservations fit or pilot stays disabled; limits have boundary oracles. |
| DX-D0-008 (R09, R14, R15) | Traceability<br>`tests/quality/test_dexcom_plan_contract.py` | **Requirements R01–R15** — Map each requirement, phase gate, test layer, error state and owner to evidence. | No unmapped requirement; human reviews and live prerequisites cannot be replaced by automated results. |

## D1 — Storage, ownership and preservation

10 cases; base delivery.

| Case / requirements | Layer / proposed test location | Fixture and action | Expected evidence |
|---|---|---|---|
| DX-D1-001 (R04, R10) | SQL/migration<br>`tests/sql/dexcom_sandbox.sql` | **Fresh synthetic schema + prior schema** — Apply forward migration in a reviewed scoped test environment; inspect old constraints. | New relations/indexes/functions exist and rerun policy is defined; old simulator mode/source validation remains unchanged. |
| DX-D1-002 (R02, R11) | SQL/RLS<br>`tests/sql/dexcom_sandbox.sql` | **F-AUTH owners A/B** — Read/write A records as A, B, anonymous and browser roles; inspect views/function grants and self-edited test-account metadata. | Only approved owner reads succeed; foreign/anonymous and direct trusted-record writes denied; views cannot bypass RLS, privileged EXECUTE is restricted and self-edited metadata grants no test access. |
| DX-D1-003 (R02, R04) | SQL/integration<br>`tests/sql/dexcom_sandbox.sql` | **F-AUTH mixed owner references** — Insert a connection/run/record/snapshot referencing another owner or environment. | Composite owner/environment references reject the entire mutation; no orphan or mixed-owner row. |
| DX-D1-004 (R03, R11) | SQL/security<br>`tests/sql/dexcom_sandbox.sql` | **Synthetic encrypted credential pair** — Try exposed REST, user RPC, ordinary export and browser-role access to private credentials. | No secret bytes/ciphertext or credential fields are returned; only narrowly authorized server paths can access them. |
| DX-D1-005 (R04) | SQL<br>`tests/sql/dexcom_sandbox.sql` | **F-BACKFILL** — Insert identical IDs in the same and different connections/subjects/types; add changed versions. | Same content is idempotent; changed content is versioned; distinct connection/type identities never overwrite each other. |
| DX-D1-006 (R10) | SQL/integration<br>`tests/sql/dexcom_sandbox.sql` | **Frozen context digest** — Correct raw records after saving a context snapshot. | Saved snapshot bytes/digest and existing forecasts remain unchanged; newer projection is separately addressable. |
| DX-D1-007 (R11) | SQL/privacy<br>`tests/sql/dexcom_sandbox.sql` | **Two tagged owners with integration children** — Hard-delete A using existing account-delete orchestration. | A credentials/transactions/runs/records/snapshots are removed; B and unrelated existing data remain intact. |
| DX-D1-008 (R11) | API/privacy<br>`tests/sql/dexcom_sandbox.sql` | **Owned metadata/records + credential canaries** — Export A data and inspect fields. | Owned source/copy provenance included by explicit policy; no tokens, encryption material, B rows or raw secret-bearing transport payloads. |
| DX-D1-009 (R10, R15) | Migration/preservation<br>`tests/sql/dexcom_sandbox.sql` | **Approved counts and one-way checksums** — Capture pre/post aggregates for existing meals and forecasts; exercise additive disablement. | Original counts/checksums match; no record contents emitted; rollback does not drop retained user data. |
| DX-D1-010 (R13) | Capacity/integration<br>`tests/sql/dexcom_sandbox.sql` | **F-CAP** — Project tables/indexes/version/snapshot growth plus reserve and pending commitments before apply. | Admission refuses insufficient headroom; dated logical measurement is not asserted to prove physical/WAL capacity. |

## D2 — OAuth and credential lifecycle

14 cases; base delivery.

| Case / requirements | Layer / proposed test location | Fixture and action | Expected evidence |
|---|---|---|---|
| DX-D2-001 (R01, R02) | API<br>`tests/api/test_dexcom_oauth.py` | **F-AUTH** — Begin connect as authenticated tagged A; repeat as anonymous/untagged/flag-off owner. | Only tagged enabled A receives a sandbox authorization URL; denied requests create no provider connection. |
| DX-D2-002 (R02) | API/security<br>`tests/api/test_dexcom_oauth.py` | **F-AUTH state variants** — Complete with matching, absent, altered, expired and already-consumed state. | Only first valid transaction can proceed; all invalid/replay variants make no token exchange or attachment. |
| DX-D2-003 (R02, R11) | API/security<br>`tests/api/test_dexcom_oauth.py` | **F-AUTH A→logout/B/account-delete** — Switch session/account, log out or delete A between connect, callback and /complete; use still-signed revoked-session JWT, expired session and pending-pair TTL. | Pending credentials unusable for sync/refresh; only the same server-verified active initiating owner/session can activate; revoked session, wrong owner, expired/absent cookie or pending TTL yields no attachment/resurrection and erases pending secrets. |
| DX-D2-004 (R01, R02) | Contract/security<br>`tests/api/test_dexcom_oauth.py` | **Fixed callback + hostile return URI** — Supply changed redirect, host-header injection, production host and external return path. | Exact configured callback/sandbox allowlist enforced; no SSRF, open redirect or production request. |
| DX-D2-005 (R02, R03) | API/HTTP contract<br>`tests/api/test_dexcom_oauth.py` | **F-AUTH fake code and clock** — Exchange fresh code once; simulate code age >60 seconds, denial, duplicate and malformed token response. | Valid request uses form grant/offline flow; all other variants fail safely without tokens in URL/logs or partial credentials. |
| DX-D2-006 (R03) | Unit/security<br>`tests/api/test_dexcom_oauth.py` | **Synthetic token canaries and two owner AAD values** — Encrypt/decrypt and attempt tampered ciphertext, wrong owner/environment/AAD and missing key. | Only exact authenticated binding decrypts; failures disable connection safely with no plaintext in persistence or errors. |
| DX-D2-007 (R03) | Unit/contract<br>`tests/api/test_dexcom_oauth.py` | **Fake expires_in values and clock** — Read before expiry, at refresh threshold and after expiry; vary expires_in. | Returned metadata drives deadlines; sample 7200 is not hardcoded; no expired token is reused blindly. |
| DX-D2-008 (R03, R13) | Concurrency/integration<br>`tests/api/test_dexcom_oauth.py` | **F-FAIL rotating token** — Launch concurrent workers needing refresh for one connection. | Exactly one provider refresh consumes the generation; other workers reuse the committed new pair or wait boundedly. |
| DX-D2-009 (R03) | Concurrency/integration<br>`tests/api/test_dexcom_oauth.py` | **Old/new refresh responses** — Deliver an older response after a newer committed generation or reconnect. | Compare-and-swap rejects stale overwrite; credentials remain attached to current generation/subject only. |
| DX-D2-010 (R03, R15) | Failure/integration<br>`tests/api/test_dexcom_oauth.py` | **F-FAIL consumed refresh then timeout/DB failure** — Lose provider response after consumption or fail atomic replacement commit. | Connection requires recoverable reauthorization; old single-use refresh is never blindly retried and no half-pair is used. |
| DX-D2-011 (R03) | HTTP contract<br>`tests/api/test_dexcom_oauth.py` | **F-FAIL data401 then refresh400 or second401** — Exercise one successful refresh/retry and invalid-refresh/repeated-401 branches. | At most one data retry after refresh; invalid refresh prompts reauthorize; no infinite loop or app logout. |
| DX-D2-012 (R03, R11) | Concurrency/integration<br>`tests/api/test_dexcom_oauth.py` | **F-FAIL callback/refresh/sync vs disconnect/delete** — Invalidate generation during each outstanding operation. | Local disconnect/delete wins; late token or data writes cannot resurrect credentials or the connection. |
| DX-D2-013 (R03, R11) | Security/trace<br>`tests/api/test_dexcom_oauth.py` | **Unique synthetic token/code/state canaries** — Inspect API responses, UI storage, application/proxy logs, error traces and export. | Canaries absent from public surfaces; only private encrypted token storage contains authorized material. |
| DX-D2-014 (R03, R15) | Recovery/security<br>`tests/api/test_dexcom_oauth.py` | **Old/new key IDs and unavailable key** — Rotate test encryption keys; read prior token, re-encrypt and recover from missing old key. | Documented server-only key recovery/rotation works or connection becomes reauth-required; meal logging remains usable. |

## D3 — Ingestion, normalization and recovery

16 cases; base delivery.

| Case / requirements | Layer / proposed test location | Fixture and action | Expected evidence |
|---|---|---|---|
| DX-D3-001 (R04, R05) | HTTP contract<br>`tests/integration/test_dexcom_sync.py` | **F-RANGE changing dataRange** — Discover range initially and after lastSyncTime with a bounded overlap. | Query changes use committed synchronization watermark; max observation time is never substituted as cursor. |
| DX-D3-002 (R05, R13) | Unit/property<br>`tests/integration/test_dexcom_sync.py` | **F-RANGE** — Generate adjacent chunks, empty ranges, reversed bounds and >30-day requests. | Inclusive start/exclusive end; every expected ID once; invalid windows rejected before provider call; app caps stricter than provider. |
| DX-D3-003 (R05) | Unit/property<br>`tests/integration/test_dexcom_sync.py` | **F-TIME** — Parse mobile offsets, offset-free receiver/dataRange systemTime and invalid dates under different host zones. | Identical canonical UTC across hosts; repeated local DST time stays distinct; displayTime never drives ordering. |
| DX-D3-004 (R05, R08) | Unit<br>`tests/integration/test_dexcom_sync.py` | **F-CGM seconds + missing/jitter/future point** — Normalize without rounding and assess candidate interval grid. | 12:10:55 origin preserved; off-grid/gap/future samples are not repaired or borrowed; reason is explicit. |
| DX-D3-005 (R06) | Unit<br>`tests/integration/test_dexcom_sync.py` | **F-QUALITY unit variants** — Ingest mg/dL, unknown, contradictory and mmol/L unit variants; change user display units. | mg/dL stored unchanged; unknown/contradictory/mmol/L payload units quarantined under initial policy; display preference never changes canonical values or converts twice. |
| DX-D3-006 (R06) | Unit/contract<br>`tests/integration/test_dexcom_sync.py` | **F-QUALITY null/39/40/400/401** — Normalize and expose chart-quality DTO. | Null retained as missing; <40/>400 status preserved; exact endpoints distinguishable; null/censored cannot enter initial inference. |
| DX-D3-007 (R06, R13) | Unit/HTTP contract<br>`tests/integration/test_dexcom_sync.py` | **Malformed JSON/schema/nonfinite/oversized body** — Feed missing IDs, wrong recordVersion/type, negative/invalid values, unexpected schema and body overflow. | Validation refuses/quarantines with safe counts; no silent zero, unbounded allocation or successful cursor advance. |
| DX-D3-008 (R04) | SQL/integration<br>`tests/integration/test_dexcom_sync.py` | **F-BACKFILL repeated identical response** — Sync the same successful range twice, including network retry. | Second run creates no duplicate record versions and no double-counted chart points; stable canonical digests. |
| DX-D3-009 (R04, R10) | SQL/integration<br>`tests/integration/test_dexcom_sync.py` | **F-BACKFILL corrected/deleted records** — Apply created→updated→deleted transitions and repeat tombstone. | Current projection respects latest state; version history retained; old frozen context/forecast unchanged. |
| DX-D3-010 (R04, R06) | Unit/integration<br>`tests/integration/test_dexcom_sync.py` | **Two record IDs at same timestamp** — Return agreeing and conflicting same-time values across devices. | Raw identities preserved; conflict quality blocks automatic model selection; no averaging or timestamp-only overwrite. |
| DX-D3-011 (R04, R05, R08) | Integration<br>`tests/integration/test_dexcom_sync.py` | **F-BACKFILL late old observation** — Receive old recorded_at after prior watermark; compare old/new snapshots and capture cutoffs. | Late data discovered without re-dating; old snapshot stable; new retrospective capture never claims prior prospective availability. |
| DX-D3-012 (R07) | Unit/contract<br>`tests/integration/test_dexcom_sync.py` | **F-EVENT** — Normalize fastActing, longActing, carbs, unknown and deleted user entries; empty device events. | Raw semantics/state retained; no longActing→basal-rate or fastActing→R coercion; empty coverage is unknown. |
| DX-D3-013 (R04, R15) | Failure/integration<br>`tests/integration/test_dexcom_sync.py` | **F-FAIL chunk/event fetch/commit crashes** — Fail each required chunk and DB stage; retry after crash before and after commit. | Checkpoint advances only with complete transaction; incomplete staging not visible; replay idempotent after uncertain receipt. |
| DX-D3-014 (R02, R04, R13) | Concurrency/integration<br>`tests/integration/test_dexcom_sync.py` | **Same connection and subject mismatch** — Launch two syncs; change provider userId mid-run; expire/disconnect generation before commit. | One active job; mismatched subject or invalid generation rejects whole commit; no cross-subject rows/checkpoint. |
| DX-D3-015 (R03, R13) | HTTP/failure<br>`tests/integration/test_dexcom_sync.py` | **F-FAIL 429/5xx/timeouts** — Exercise retry-after within/beyond budget, transient GET failures and exhausted retry budget. | Jitter/backoff bounded; no more than 10 calls/job or two GET retries/request; >budget delay defers safely; no refresh blind retry. |
| DX-D3-016 (R13) | Boundary/performance<br>`tests/integration/test_dexcom_sync.py` | **F-CAP** — Run at/beyond 1000 EGV, 600 events, 5 MiB, 120 seconds, cooldown and retained-version budget. | All caps enforced; no silent truncation, cursor loss, old-data eviction or unbounded job; overflow receipt permits explicit bounded follow-up. |

## D4 — Sandbox timeline and connection UX

10 cases; base delivery.

| Case / requirements | Layer / proposed test location | Fixture and action | Expected evidence |
|---|---|---|---|
| DX-D4-001 (R01, R14) | Browser/API<br>`frontend/e2e/dexcom-sandbox.spec.ts` | **F-AUTH allowed and denied owners** — Open settings and research panel with flag/test-account combinations. | Only eligible test owners see connection actions; server denies direct bypass; ordinary meal log remains available. |
| DX-D4-002 (R05, R06, R14) | Browser<br>`frontend/e2e/dexcom-sandbox.spec.ts` | **F-CGM + F-QUALITY** — Render labelled timeline with source clock, lag, exact/censored/null and gaps. | Dexcom sandbox synthetic label persistent; correct timestamps/units; no line bridging a known gap or exact 39/401 display. |
| DX-D4-003 (R11) | API/security<br>`frontend/e2e/dexcom-sandbox.spec.ts` | **F-AUTH A/B guessed connection IDs** — Read bounded status/timeline using valid, foreign, absent and malformed IDs. | Only owned source returned; foreign lookup leaks no existence/data; excessive windows rejected. |
| DX-D4-004 (R03, R14) | Browser<br>`frontend/e2e/dexcom-sandbox.spec.ts` | **F-FAIL consent denial/reauth/outage** — Navigate cancellation, denied consent, invalid refresh and provider unavailability states. | Specific accessible recover/reconnect action; no credential detail or misleading connected/ready state. |
| DX-D4-005 (R04, R14) | Browser<br>`frontend/e2e/dexcom-sandbox.spec.ts` | **Slow/empty/failed/partial sync receipts** — Click sync repeatedly and refresh UI during/after each state. | One active operation shown; existing committed chart remains; partial data never reported as complete sync. |
| DX-D4-006 (R10, R11) | Browser/integration<br>`frontend/e2e/dexcom-sandbox.spec.ts` | **A/B cached timelines** — Log out/switch owners and switch virtual/Dexcom sources during in-flight fetch. | Owner query caches cleared; stale response discarded; no prior-owner/source frame displayed. |
| DX-D4-007 (R10, R14) | Browser<br>`frontend/e2e/dexcom-sandbox.spec.ts` | **Personal totals + simulator + sandbox rows** — Navigate Home, Nutrition, similar meals, Forecast history and sandbox view. | Sandbox data never changes personal totals/outcomes; old simulation history/source remains separately discoverable. |
| DX-D4-008 (R05, R14) | Browser<br>`frontend/e2e/dexcom-sandbox.spec.ts` | **One-hour/three-hour lag and old dates** — Compare wall now, latest reading, source origin and proposed two-hour horizon. | UI shows actual lag and historic horizon; does not say next two hours from now or rewrite old source dates. |
| DX-D4-009 (R09, R14) | Browser<br>`frontend/e2e/dexcom-sandbox.spec.ts` | **F-MEALS and linked source** — Open review through row, slot/day and save-then-review actions. | Same shared review and saved facts; clear source choice; no automatic hidden source substitution or execution. |
| DX-D4-010 (R14) | Accessibility/browser<br>`frontend/e2e/dexcom-sandbox.spec.ts` | **Desktop, narrow viewport, keyboard** — Connect/open/close dialogs, read errors and restore focus without pointer. | Named controls, visible focus, announced loading/errors and responsive layout; source meaning does not depend on color. |

## D5 — Eligibility and dynamic meal review

10 cases; base delivery.

| Case / requirements | Layer / proposed test location | Fixture and action | Expected evidence |
|---|---|---|---|
| DX-D5-001 (R08) | API/unit<br>`tests/api/test_dexcom_eligibility.py` | **F-CGM 23/24/287/288 + gaps** — Evaluate each source/model history requirement without invoking inference. | Exact sample thresholds exposed; insufficient/ambiguous/null/censored/off-grid history blocked; usable CGM alone not equal full model eligibility. |
| DX-D5-002 (R07, R08) | API/unit<br>`tests/api/test_dexcom_eligibility.py` | **F-EVENT empty/incomplete/non-R insulin** — Request current C3/native eligibility with only Dexcom entered events. | Precise insulin/coverage/adapter blocker; no missing→zero, fabricated basal rate, synthetic R or long-protocol metadata. |
| DX-D5-003 (R05, R08) | Unit/contract<br>`tests/api/test_dexcom_eligibility.py` | **Observed time vs import/capture/available time** — Evaluate historical replay and prospective cutoff with late future-available values. | Retrospective mode labelled; prospective history excludes unavailable/future records; no leakage across cutoff. |
| DX-D5-004 (R01, R08, R10) | API/security<br>`tests/api/test_dexcom_eligibility.py` | **Owned sandbox source and personal meal** — Call capabilities, old forecast endpoint and old trusted preparation paths directly. | personal_source_available remains false; legacy simulator guards reject sandbox; no new source model execution in base delivery. |
| DX-D5-005 (R09) | API/browser<br>`tests/api/test_dexcom_eligibility.py` | **F-MEALS** — Select 15.4+30.0 g, remove/re-add first, include duplicate ID and change serving revision. | 45.4→30.0→45.4 g once per identity; authoritative facts only; changed revision requires renewed review, not optimistic client totals. |
| DX-D5-006 (R09, R10) | API/contract<br>`tests/api/test_dexcom_eligibility.py` | **F-MEALS stale digest/source correction** — Create preview, then change saved meal/source snapshot/connection generation. | Create/execute admission rejects stale digest/generation with review action; no mixing old meal revision with new source context. |
| DX-D5-007 (R09, R14) | Browser<br>`tests/api/test_dexcom_eligibility.py` | **F-MEALS combined/independent and original dates** — Switch interpretation and sandbox source; confirm hypothetical reuse explicitly. | Original meal timestamps retained; combined totals once at source origin; independent results not labelled a continuous day. |
| DX-D5-008 (R02, R08, R10) | API/security<br>`tests/api/test_dexcom_eligibility.py` | **Two owners/connections and mixed groups** — Submit foreign source, mixed-source single group or client-fabricated snapshot/provider fields. | Server resolves owned frozen context only; foreign/mixed/coerced inputs rejected atomically. |
| DX-D5-009 (R10, R15) | Regression/API<br>`tests/api/test_dexcom_eligibility.py` | **Legacy simulation/replay fixtures** — Run old single-meal and saved-selection preview paths with flags on and off. | Original source/origin/nutrition/model guards and response contracts remain; no automatic Dexcom fallback. |
| DX-D5-010 (R08, R14) | Browser/contract<br>`tests/api/test_dexcom_eligibility.py` | **Chronos/native eligibility matrix** — Open model selector and source-quality explanation in all readiness states. | Distinct linked/synced/eligible/executable states; failed Chronos meal sensitivity and native limitations remain visible. |

## D6 — Integrated evidence and contracts

6 cases; base delivery.

| Case / requirements | Layer / proposed test location | Fixture and action | Expected evidence |
|---|---|---|---|
| DX-D6-001 (R02, R04, R11) | Integration/API<br>`tests/integration/test_dexcom_journey.py` | **F-AUTH + authored provider transport** — Run disposable-owner connect→sync→timeline→disconnect journey without live provider data. | Formal fixture journey passes under verified app Auth; source/ownership receipts and scoped cleanup recorded. |
| DX-D6-002 (R04, R12) | Contract<br>`tests/integration/test_dexcom_journey.py` | **Independently authored request/response schemas** — Compare typed HTTP client, backend OpenAPI, generated frontend types and safe errors. | No unreviewed schema drift or token fields; fixtures document provenance; provider mock-server URLs are not runtime endpoints. |
| DX-D6-003 (R03, R04, R15) | Integration/failure<br>`tests/integration/test_dexcom_journey.py` | **F-FAIL clock and crash sequence** — Restart workers after leases/commit ambiguity and recover connection/job. | Durable receipt converges without duplicate data or repeated refresh consumption; recovery status understandable. |
| DX-D6-004 (R05, R08, R12) | Leakage/contract<br>`tests/integration/test_dexcom_journey.py` | **F-BACKFILL + reserved research paths** — Inspect ingestion/adapters for future targets, consumed cohorts and sandbox dataset use. | Only declared cutoff context exposed; no held-out targets, training/calibration or formal validation on provider sandbox data. |
| DX-D6-005 (R09, R14) | Browser/integration<br>`tests/integration/test_dexcom_journey.py` | **Authored source + F-MEALS** — Complete settings→sandbox chart→dynamic meal review→blocked forecast→recovery flow. | Selection persists correctly; blocker is actionable; meal save succeeds independently of provider/model failure. |
| DX-D6-006 (R12, R15) | Evidence audit<br>`tests/integration/test_dexcom_journey.py` | **Formal ledger + OBS log** — Reconcile commands, variants, sanitized outputs, current build and observation entries. | PASS has actual complete evidence; provider observations/prior Plan23 passes never satisfy a new formal case; no skipped case converted to PASS. |

## D7 — Security, privacy, accessibility and bounds

8 cases; base delivery.

| Case / requirements | Layer / proposed test location | Fixture and action | Expected evidence |
|---|---|---|---|
| DX-D7-001 (R02, R03, R11) | Security/API/RLS<br>`tests/security/test_dexcom_boundary.py` | **A/B/anonymous + secret canaries** — Review authorization matrix, trusted RPC grants, callback redaction, CSRF and request abuse. | No high-severity owner/token/host bypass; no token/state/code leakage in app/proxy/browser/export artifacts. |
| DX-D7-002 (R11, R15) | Privacy/integration<br>`tests/security/test_dexcom_boundary.py` | **Two owned fixture trees + active jobs** — Export A, disconnect A, delete A during sync/refresh and retry owned-file cleanup. | Policy-correct retained copies after disconnect; immediate delete removes all A rows/secrets; B unaffected; late writes denied. |
| DX-D7-003 (R13) | Performance<br>`tests/performance/test_dexcom_limits.py` | **F-CAP; 100 mocked sync attempts, two owners** — Probe contention/admission with fake provider and fixed workload; measure calls, rows, latency and memory. | One active job/connection; cooldown rejects duplicates; all call/time/byte/storage bounds hold without unbounded memory or retry growth. |
| DX-D7-004 (R13, R15) | Capacity/operations<br>`tests/security/test_dexcom_boundary.py` | **Exact approved development target** — Measure projected and retained logical/index/version/snapshot costs plus pending reservations; inspect physical/WAL evidence. | 100 MB logical reserve maintained; physical headroom separately evidenced; no assumption that logical PASS proves provider capacity. |
| DX-D7-005 (R14) | Human accessibility<br>`frontend/e2e/dexcom-sandbox.spec.ts + human review record` | **Actual browser, keyboard, screen reader, 200% zoom** — Review connection, chart alternatives, source selection, modal focus and every error/loading state. | No clipped controls/focus trap; names/announcements and non-color chart alternatives understood; reviewer/build recorded. |
| DX-D7-006 (R10) | Regression/API/browser<br>`tests/security/test_dexcom_boundary.py` | **Existing fixture and contract suites** — Run impacted meal logging, personal clock/totals, simulator/replay, Plan23 selection and old forecast routes. | No old data/source/model behavior regression; historical ledgers preserved; new failures traced to actual changed files. |
| DX-D7-007 (R03, R13, R15) | Failure/integration<br>`tests/security/test_dexcom_boundary.py` | **Provider 401/429/5xx/down + DB/key unavailable** — Degrade dependencies while creating/reading personal meals and old simulation. | Connector fails boundedly; no token consumption loop or cascade outage to unrelated workflows. |
| DX-D7-008 (R03, R12) | Secret/data-boundary audit<br>`tests/security/test_dexcom_boundary.py` | **Diff/build/test evidence/fixtures** — Inspect new tracked files and generated browser/network evidence before release. | No credentials, identifiable health records, provider dataset copies or private export contents committed; synthetic fixture origin recorded. |

## D8 — Controlled rollout and recovery

8 cases; base delivery.

| Case / requirements | Layer / proposed test location | Fixture and action | Expected evidence |
|---|---|---|---|
| DX-D8-001 (R01, R15) | Release/config<br>`tests/integration/test_dexcom_rollout.py` | **Clean template and server build** — Start absent/false/true feature flag with allowed/untagged owners and missing config. | Default-off shipped; invalid/missing prerequisites keep connector disabled; client flag alone grants nothing. |
| DX-D8-002 (R10, R15) | Migration/operations<br>`tests/integration/test_dexcom_rollout.py` | **Reviewed SQL + exact target preflight** — Preview/apply only approved additive migration and compare existing aggregates. | Correct development project confirmed; original meal/forecast counts/checksums match; no reset/broad cleanup or production writes. |
| DX-D8-003 (R03, R15) | Recovery/concurrency<br>`tests/integration/test_dexcom_rollout.py` | **F-FAIL active callback/refresh/sync** — Disable feature during all three operations and attempt late completion. | New work and late writes denied through generation invalidation; no credential/source resurrection; safe receipts remain. |
| DX-D8-004 (R10, R15) | Recovery/browser<br>`tests/integration/test_dexcom_rollout.py` | **Retained sandbox copies + old meals/forecasts** — Exercise rollback and read authorized retained snapshots/history. | Old meal/simulation workflows usable; immutable saved results retain provenance; no schema drop or timestamp rewrite. |
| DX-D8-005 (R01, R13, R15) | Controlled pilot/readiness<br>`tests/integration/test_dexcom_rollout.py` | **Two tagged disposable owners, private config** — Audit registration, callback, key recovery, capacities and observer checklist before bounded manual exploration. | Only authorized bounded pilot may start; missing provider prerequisite leaves observation NOT_OBSERVED; no false live-success claim. |
| DX-D8-006 (R11, R15) | Cleanup/integration<br>`tests/integration/test_dexcom_rollout.py` | **Run-scoped fixture owner IDs** — Delete only disposable owned pilot fixtures and verify aggregate deltas. | Cleanup scope exact and retry-safe; original data unchanged; no provider-backup erasure claim. |
| DX-D8-007 (R03, R15) | Recovery/operations<br>`tests/integration/test_dexcom_rollout.py` | **Approved private backup/key recovery environment** — Rehearse restoration of private connector metadata/keys and disable/reconnect behavior without hosted reset. | Off-device restore/key access separately evidenced or gate stays open; logical checksum alone insufficient. |
| DX-D8-008 (R12, R15) | Acceptance audit<br>`tests/integration/test_dexcom_rollout.py` | **All base cases and conditional gates** — Reconcile actual formal cases, provider observations, limitations, rollout status and docs. | Only complete base evidence permits acceptance; conditional C0/L0/P0 remain separate; no clinical/public-release or model-accuracy claim. |

## C0 — Conditional Chronos source adapter

4 cases; conditional, excluded from base acceptance.

| Case / requirements | Layer / proposed test location | Fixture and action | Expected evidence |
|---|---|---|---|
| DX-C0-001 (R05, R08) | Unit/contract<br>`tests/api/test_dexcom_chronos_context.py` | **F-CGM seconds-anchored exact grid** — Build new source-aware history-only context at 12:10:55Z with 24 points; remove/jitter/insert future points. | New versioned contract preserves exact source origin; bad intervals unavailable; old simulator origin policy remains unchanged. |
| DX-C0-002 (R07, R08) | Unit/API<br>`tests/api/test_dexcom_chronos_context.py` | **No insulin vs independently reviewed C3 coverage** — Request CGM-only and C3 variants under explicit adapter policy. | History-only is labelled trend context and uses supported adapter; C3 unavailable unless genuine declared requirements met; no empty-as-zero workaround. |
| DX-C0-003 (R09, R10) | API/SQL/integration<br>`tests/api/test_dexcom_chronos_context.py` | **F-MEALS + frozen source context** — Prepare/execute/resume new source-aware groups; correct provider records afterwards. | All meal revisions, mapping/context/model IDs and digests frozen; no fake source_session; repeat execution idempotent; old result unchanged. |
| DX-C0-004 (R08, R12, R14) | Contract/browser<br>`tests/api/test_dexcom_chronos_context.py` | **Authored synthetic outputs + sensitivity notice** — Inspect result mode/context/provenance, failure states and notices. | Correct sandbox/trend vs meal semantics; Chronos meal-effect failure retained; no matching-outcome accuracy or prospective claim from sandbox transport. |

## L0 — Conditional native source transfer

3 cases; conditional, excluded from base acceptance.

| Case / requirements | Layer / proposed test location | Fixture and action | Expected evidence |
|---|---|---|---|
| DX-L0-001 (R07, R08) | Semantic/unit<br>`tests/api/test_dexcom_native_context.py` | **F-EVENT dose/rate/type variants** — Try native mapping with only ordinary Dexcom user-entered doses. | No basal-rate/R-kind/protocol fabrication; native eligibility remains false without independent approved feature/coverage policy. |
| DX-L0-002 (R05, R08, R10) | Contract/regression<br>`tests/api/test_dexcom_native_context.py` | **F-CGM288 + event coverage variants** — Review new transfer mapping for grid, availability, missingness, units and artifact identity. | Training-compatible features independently evidenced; frozen original native bundle/calibration remains unchanged and no inherited coverage claim. |
| DX-L0-003 (R08, R12) | Scientific/governance<br>`tests/api/test_dexcom_native_context.py` | **Independent allowed evaluation protocol** — Audit transfer dataset permissions, splits, metrics and no-sandbox training/evaluation. | New transfer accuracy/coverage only through independent preregistered evidence; consumed cohorts not reopened; absent evidence keeps source disabled. |

## P0 — Conditional genuine personal source

3 cases; conditional, excluded from base acceptance.

| Case / requirements | Layer / proposed test location | Fixture and action | Expected evidence |
|---|---|---|---|
| DX-P0-001 (R01, R11, R12) | Access/privacy review<br>`tests/security/test_dexcom_personal_gate.py` | **Production approval and real consent matrix** — Audit approved production access, region/host, genuine source authorization and data-use policy. | Sandbox flags/tokens/data cannot satisfy P0; actual approval and consent needed; no real PHI imported under sandbox scope. |
| DX-P0-002 (R05, R08, R14) | Contract/scientific review<br>`tests/security/test_dexcom_personal_gate.py` | **Prospective delayed-feed protocol** — Review source lag, availability, two-hour horizon relative to now and real-person model claims. | Historical/retrospective horizons explicit; real-time/meal-response claims require independent evidence and appropriate product scope. |
| DX-P0-003 (R03, R11, R15) | Security/release review<br>`tests/security/test_dexcom_personal_gate.py` | **Production revocation/retention and key recovery policy** — Review real revocation, disconnect/export/delete and incident/restore evidence. | Actual source lifecycle independently accepted; sandbox simulated revocation tests do not prove provider revoke UI or production readiness. |

## Provider exploration log — separate from formal cases

All eight entries start NOT_OBSERVED. Future observations record date, build,
tagged disposable account/run reference, safe operational summary, limitations
and cleanup. Do not store tokens, provider account identifiers or raw CGM in
tracked evidence. An observed provider behavior is not a formal PASS or a
scientific validation result. Do not force failures by consuming tokens twice.

| Entry | Topic | Observation to record |
|---|---|---|
| OBS-001 | Developer app and callback | Registration/access and exact registered callback match privately configured sandbox client; no secrets recorded. |
| OBS-002 | Sandbox OAuth connection | Developer observes dropdown authorization/denial and safe return to the same tagged app account. |
| OBS-003 | Range discovery | Actual dataRange availability recorded as sanitized coverage/count metadata; no hardcoded sandbox dates/users. |
| OBS-004 | Device/event variation | Observe currently available device/event coverage and missingness; do not infer pump/basal completeness. |
| OBS-005 | Bounded EGV/event sync and chart | Observe source-labelled imported window/counts/lag/gaps; no captured datasets enter formal fixtures or training. |
| OBS-006 | Natural expiry/reconnection | Observe available token-expiry/reconnect behavior without racing refresh or reusing consumed tokens deliberately. |
| OBS-007 | Local disconnect and relink | Observe local generation invalidation and explicit reconnect; provider sandbox revoke UI remains unavailable. |
| OBS-008 | Provider changes/degradation | Record any observed empty/changed/backfilled/unavailable source state; absence of a state is not a tested PASS. |

## Execution rules

- PASS requires complete expected/observed evidence for every variant on the current implementation.
- PARTIAL, FAIL, BLOCKED, NOT_RUN and WAIVED remain distinguishable; a waiver cannot bypass owner/token/source/capacity hard gates.
- Keep build, runner command, environment, fixture/run IDs, sanitized evidence and cleanup with each result.
- Use the lowest effective test layer; browser and human tests cover behavior automated unit tests cannot establish.
- Human accessibility, provider physical/WAL capacity and off-device/key restore remain separate gates when not executed.
- Prior Plan 23 passes remain baseline evidence only. Conditional cases require their own scope decision and evidence.
