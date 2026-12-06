# GlycoLens 24: Dexcom sandbox integration implementation plan

## December 6: unified Forecasts workspace implemented

Plan 27 makes sandbox readiness and the CGM-only trend discoverable from Forecasts. Connection/sync remain explicit; no connector, token, observation, source-age, allowlist or provider behavior changed. [Implementation and actual validation](../reports/unified-forecast-workspace-implementation-2026-12-06.md); [72-case ledger](../testing/unified-forecast-workspace-results.json).

## December 4: Dexcom source readiness implemented

Saved Dexcom records now feed a separate versioned retrospective assessment adapter and visible C1–C3 readiness. It preserves source and capture clocks, typed dose/carbohydrate units and revision/deletion semantics without a duplicate importer or provider request. No C1–C3 execution is enabled. [Implementation, validation and remaining gates](../reports/dexcom-context-readiness-2026-12-04.md).


## December 3: account-local forecast times and truthful readiness

December 3 history-button follow-up: the Connections page presents **Saved sandbox trends** as a filled teal button. Each entry in the saved history now has its own **View result** button beside the account-local date and status; unfinished/failed entries offer **View status**. The responsive rows preserve the existing owned detail route and load saved data without rerunning inference. This is a visual discoverability change; saved results and model behavior are unchanged.

December 3 sync follow-up: all current saved accounts now use `America/New_York` after the user-authorized update of the sole UTC disposable test preference. Stored meal/glucose instants are preserved. A repeat-sync bug omitted the UTC suffix on `lastSyncTime`; this is repaired and installed locally with backend/UI regressions passing. During diagnosis, changes exceeding the 48-hour window required same-sandbox-user consent/reconnect and a fresh bounded import. The user subsequently completed that flow; a read-only aggregate check confirmed one succeeded request and one stored prediction. The source-age rule, model capability, pilot scope and formal gates are unchanged. See [sync repair and recovery evidence](../reports/dexcom-meal-forecast-implementation-2026-12-01.md#december-3-repeat-sync-repair-and-test-account-timezone-update).

The user chose the saved account timezone for forecast UI, matching meal-day grouping across devices. Review, source choices, simulation starts, Dexcom charts/tables and saved trend/request history now use that timezone consistently. Virtual starts are prefilled from the source and edited as local date/time; conversion to UTC rejects missing/repeated clock-change times instead of guessing. Stored/API timestamps, original meals and glucose, source-time policy and server history/five-minute checks are unchanged.

Complete-but-stale Dexcom history is distinguished from missing/invalid samples, with a link to manual sync and an explanation that availability refresh does not import readings. The existing one-account Chronos pilot remains enabled under the December 1 exception. Selected food does not influence its CGM-only curve: 24 five-minute future points cover two hours after the latest eligible source reading. The 48-hour age rule, conditional LightGBM/meal-response work and partial formal/human/recovery gates remain unchanged. See [UI validation evidence](../reports/dexcom-meal-forecast-implementation-2026-12-01.md#december-3-account-time-and-readiness-clarity).

## December 1: Dexcom CGM-only trend engineering, execution disabled

[Plan 25](GlycoLens_25_Dexcom_Meal_Forecasting_Implementation.md) core engineering now includes versioned alignment, separate source-aware requests/results, meal review, explicit model blockers and owned history. The managed-dev additive schema/forward fix and local build retain execution **off**. [Actual implementation evidence](../reports/dexcom-meal-forecast-implementation-2026-12-01.md) and the [72-case ledger](../testing/dexcom-meal-forecast-results.json) separate automated checks from partial/unrun acceptance. This is a CGM-only trend with meals as associated context; LightGBM C1 and meaningful meal effects remain conditional. Prior dated checkpoints below retain their original meaning.

## November 30: proposed Dexcom meal-to-forecast follow-up

The conditional execution follow-up is now drafted in [Plan 25](GlycoLens_25_Dexcom_Meal_Forecasting_Implementation.md), with proposed Chronos C1, conditional native C1 and meal-response tracks plus 72 NOT_RUN cases. This expands the earlier provisional C0 estimate without changing delivered D0-D8 behavior or enabling inference.

## November 30 implementation checkpoint

**BASE CONNECTOR ENGINEERING IMPLEMENTED; FULL ACCEPTANCE PARTIAL.** The user
authorized implementation and controlled development changes after the original
draft. The additive cloud migration is applied; the local API/web build includes
OAuth, encrypted credentials, bounded sync, charts and dynamic meal research review.
Authored fixture tests and a managed-Auth/cloud-DB journey provide software evidence.
The user completed provider consent and same-session attachment. The first 24h
sync succeeded with 264 glucose readings and two events; the configured client
completed token exchange. These are provider observations, not formal acceptance.
Explicit user approval enabled
the private local pilot for one prepared disposable owner. Runtime Auth/origin
checks pass and new-source execution stays denied; the shipped template stays off.

See [implementation evidence](../reports/dexcom-sandbox-implementation-2026-11-30.md),
[actual 100-case ledger](../testing/dexcom-sandbox-results.json),
[test catalog](../testing/dexcom-sandbox-test-cases.md),
[accepted bounded ADR 0030](../decisions/0030-dexcom-sandbox-context.md) and
[handoff](../tooling/dexcom-sandbox-plan-handoff-2026-11-30.md).
Incomplete variants, human review, stress, physical headroom and off-device key
recovery remain explicit gates. Conditional C0/L0/P0 are not implemented.
The design/test requirements below remain the acceptance contract; a working
connector alone does not pass all of them. The earlier setup-only report is dated
historical evidence, superseded for current runtime state by this checkpoint.

## 1. Outcome and delivery boundary

Attach a **Dexcom simulated account to an owned GlycoLens development test account**
through OAuth. Retrieve bounded CGM history, show its actual source time and quality,
and let the existing meal review explain whether that context is usable. This
replaces neither the user's physiology nor the existing py-mgipsim workflow.

Deliver in three increments:

1. **D0–D4: connection, ingestion and read-only sandbox charts.** Useful without
   any new model execution. Existing personal meal logging continues independently.
2. **D5–D8: source eligibility, meal-review integration, validation and controlled
   developer rollout.** An ineligible source gives precise reasons and recovery
   actions. All new source execution remains disabled until its conditional gate.
3. **Conditional C0/L0/P0: new Chronos source adapter, native-model transfer, and
   genuine personal-source access respectively.** These are separate deliverables;
   completing the connector does not complete any of them.

The base estimate is **10–18 focused developer days**, excluding external access
waits, conditional model work, public hosting and scientific studies. It is a
historical planning estimate, not a measured completion date. Current executed
evidence is in the implementation report and ledger.

## 2. Evidence and constraints

### Provider facts checked against official documentation

Dexcom's [sandbox guide](https://developer.dexcom.com/docs/dexcom/sandbox-data)
provides simulated accounts for developing connections, ingestion and UI. Their
data may change, contain gaps and repeat across sessions. The guide excludes this
data from formal validation and algorithm training. **Use independently authored
synthetic fixtures for repeatable acceptance; live sandbox activity is exploratory
provider observation only.** Sandbox consent revocation cannot be exercised through
the simulated account's provider settings.

The [authentication guide](https://developer.dexcom.com/docs/dexcom/authentication)
specifies authorization code, `offline_access`, exact registered redirects,
server-side token storage, one-minute single-use codes and rotating single-use
refresh tokens. Use returned expiry metadata. Our additional mandatory state,
ownership and refresh-lock controls below are application design decisions.

The [endpoint overview](https://developer.dexcom.com/docs/dexcomv3/endpoint-overview)
lists read endpoints, TLS 1.3, windows no longer than 30 days, and start-inclusive /
end-exclusive queries. Mobile data has a documented one-hour US / three-hour
outside-US delay; receiver uploads have different availability. This is not a
real-time feed. A two-hour forecast beginning three hours behind wall time ends
in the past. There is no documented endpoint here for writing EGVs into Dexcom.

The [EGV contract](https://developer.dexcom.com/docs/swaggerv3/other/getestimatedglucosevaluesv3)
provides record identity, nullable values, units, status and two clocks. Values
39/401 indicate censoring below/above the measuring range. Do not display them as
exact measured concentrations. Mobile and receiver timestamp forms differ.

The [events contract](https://developer.dexcom.com/docs/swaggerv3/other/geteventsv3)
describes user-entered, device-dependent events and update/delete status. A
long-acting injection is not a basal rate; a logged fast-acting dose does not
establish complete insulin coverage. Empty events cannot establish zero insulin.

The [dataRange contract](https://developer.dexcom.com/docs/swaggerv3/other/getdatarangev3)
supports available-range discovery and changes since `lastSyncTime`. That cursor
concerns synchronization, not the latest glucose timestamp. Its range timestamps
omit offsets; interpret documented system time as UTC, not the machine timezone.

[Access documentation](https://developer.dexcom.com/docs/dexcom/scopes-access)
separates registered-developer sandbox access from approved production access.
Production permission, consent and genuine user data are separate P0 prerequisites.
Confirm current developer agreement/data handling terms at registration; this plan
does not assert redistribution rights or production authorization.

### Original repository findings before implementation

This table records the audit baseline. Current delivery and runtime state are in
the implementation checkpoint and report; the missing routes below are now added.

| Area | Existing behavior | Consequence for this plan |
|---|---|---|
| Configuration | `.env.example` lists Dexcom names and an old unversioned callback placeholder | Names alone are not a connector. Update the placeholder only with implemented routes. |
| API | No Dexcom route in `backend/contracts/openapi.json` | Add typed, authenticated integration endpoints and regenerate contracts. |
| Account/source | `workspaces.py`, Plan 19 and source-session RPCs distinguish personal/simulation; existing source mode is simulation/replay | Store provider/environment explicitly; never pretend Dexcom is a simulator run. |
| Chronos app builder | `inference/application.py::build_request` requires 24 regular five-minute samples, simulated source and recent insulin plus reviewed nutrition | Linking CGM alone must not enable the current C3 path. |
| Native builder | `inference/tabular_context.py` requires 288 samples, long-protocol metadata, six-hour event coverage and verified synthetic R insulin units | Ordinary Dexcom dose logs cannot satisfy this contract by relabeling fields. |
| Meal selection | `inference/selections.py` accepts original_simulation/virtual_scenario, simulation queries and a wall-clock-aligned origin | New source dispatch and timestamp policy need their own contract; preserve the legacy guards. |
| Capability | `api/forecast_selections.py` returns `personal_source_available=false` | Keep it false for sandbox. Advertise a separate sandbox capability. |
| Forecast output | `models/forecast.py` currently supports synthetic_demo/simulated modes | Any new execution must carry explicit provider/environment/context identity through a reviewed versioned contract. |
| Storage | Existing CGM uniqueness is owner/source-session/time/source; no provider-record identity or refresh generation | Add isolated ingestion storage; timestamp-only deduplication is insufficient. |
| Security/privacy | Server-authorized writes, RLS, explicit export table lists and immediate owned-account deletion | Extend export/delete deliberately; credentials must stay outside public API/export access. |
| Model evidence | Chronos meal-sensitivity gate failed; native current meal features are carbohydrate-only | Transport or sandbox charts cannot establish personal meal-response accuracy. |

Plan 23's implemented development workflows and its **18 PASS / 68 PARTIAL /
1 BLOCKED / 13 NOT_RUN** ledger remain historical evidence for that work, not
evidence for this connector. No dataset split, frozen model, calibration or consumed
cohort is changed by Plan 24.

## 3. Requirements and success criteria

| ID | Requirement | Primary phases |
|---|---|---|
| R01 | Test-account-only, server-controlled sandbox enablement; exact environment isolation | D0, D2, D8 |
| R02 | Authenticated owner/session-bound OAuth; no account-switch or state-replay attachment | D1, D2 |
| R03 | Private encrypted credentials and safe expiry/refresh/disconnection | D1, D2, D7 |
| R04 | Idempotent provider identity, versioned updates and transactional incremental sync | D1, D3 |
| R05 | Correct endpoint-specific clocks, UTC windows, source lag and backfill handling | D0, D3, D4 |
| R06 | Explicit units, null/censored status and data-quality handling | D0, D3, D4 |
| R07 | Device-dependent event semantics and honest missing insulin coverage | D3, D5 |
| R08 | Model-specific fail-closed eligibility and past-only, availability-aware context | D5, C0, L0 |
| R09 | Dynamic saved-meal selection retains authoritative portions, revisions and interpretation | D4, D5, C0 |
| R10 | Immutable source/model/meal provenance and legacy simulator compatibility | D1, D5, D7, C0 |
| R11 | Owner isolation, privacy export, disconnection and immediate account deletion | D1, D2, D7, D8 |
| R12 | Independent synthetic acceptance fixtures; provider observations separate from scientific claims | D0, D6, P0 |
| R13 | Bounded calls, rows, retries, storage and concurrent jobs | D0, D3, D7, D8 |
| R14 | Accessible connection/review/error flows and truthful synthetic-source wording | D4, D5, D7 |
| R15 | Reversible rollout, recovery, status/evidence and safe operational handoff | D6, D8 |

Initial acceptance requires every applicable D0–D8 case to pass, required human
reviews to be recorded, no unresolved owner/token leakage defect, and capacity /
recovery gates to pass. A partial variant keeps its case PARTIAL. A controlled
developer pilot may be labeled partial; it must list unresolved cases and may not
claim full acceptance. Conditional cases remain NOT_RUN until their scope opens.

## 4. Proposed architecture and contracts

### Source classification and ownership

Keep Supabase Auth as application identity. Dexcom OAuth only connects an external
source. Bind `owner_id`, `connection_id`, provider client identity, provider subject,
`provider=dexcom`, `environment=sandbox`, `data_kind=synthetic`, connection generation
and immutable context snapshot ID. The provider subject is not a GlycoLens user ID.
The same simulated Dexcom account linked by two test owners must remain isolated.

Keep the test-owner allowlist server-managed; a self-edited profile or user
metadata must not grant sandbox access. Inspect explicit table/function grants
and exposed-schema RLS; safe views must obey owner policies, and privileged
functions need narrowly restricted execution and pinned search paths. These
controls follow the [Supabase RLS guidance](https://supabase.com/docs/guides/database/postgres/row-level-security).

For sensitive connect/complete/disconnect/credential operations, verify current
account and session validity server-side, including signed `session_id` binding
and revocation/time restrictions. A still-valid JWT signature alone does not prove
the user remains signed in. Use a narrow server-only session check, never expose
Auth session rows to the browser. See [Supabase session guidance](https://supabase.com/docs/guides/auth/sessions).

Use the existing simulation workspace/navigation for sandbox research views, with
an explicit **Dexcom sandbox** source kind. Do not add these records to personal
nutrition totals, health summaries, similar-meal outcomes or production dashboards.
Do not copy the GlycoLens profile onto the simulated patient or retime historic
readings to today. Connection ownership grants access, not physiological identity.

### Additive storage proposal — finalize exact SQL at D1

| Proposed relation | Purpose and invariants |
|---|---|
| `integration_connections` | Owner/provider/environment/client/subject binding, lifecycle, generation, safe timestamps; composite owner keys; one active sandbox connection per test owner initially. API exposes only approved metadata. |
| `app_private.dexcom_credentials` | Encrypted access/refresh pair, key ID, expiry and refresh generation; no exposed schema, browser grant, user-token read RPC or privacy export. Encryption key lives outside the database. |
| `integration_sync_runs` | Owner/connection generation, bounded query windows, state, lease and committed synchronization watermark; safe counts/errors only. |
| `integration_records` | Owner/connection/environment/subject/record-type/provider-record-ID identity, immutable content versions, observed/imported/first-seen times, raw time/unit/status and normalized fields. Tombstones remain distinguishable. |
| `glucose_context_snapshots` | Frozen typed history, quality, event coverage, source origin, knowledge cutoff, mapping-policy version and digest; existing snapshots never change after backfill. Add only when D5 needs them. |

Prefer integration-owned tables and an explicit read adapter over widening the old
`app_store_source_context` RPC, which writes simulator records. Browser clients
cannot author trusted provider rows or token fields. Restrict server write paths,
pin owner/connection server-side, and use RLS/owner checks for every read. Exact
indexes and retained payload sizes must pass D1/D7 capacity review before applying
any migration. Do not retain unbounded full HTTP response bodies.

For C0, propose a new versioned source-aware preview/request contract and immutable
result provenance. Preserve Plan 23 routes and RPC checks for existing simulator
requests. Do not attach a fake source_session UUID or add a fake consumed meal to
make a new source pass the old pipeline. Reuse authoritative meal resolution and
group execution machinery only through explicit typed source dispatch.

### Proposed API surface — absent until implemented

Use `/api/v1/integrations/dexcom/sandbox` as a consistent prefix:

| Operation | Proposed route | Contract |
|---|---|---|
| Begin connection | `POST /connect` | Verified app session and tagged test owner; issue short-lived, single-use state and safe authorization URL. |
| OAuth callback | `GET /callback` | State-bound server transaction; re-establish the same active app owner/session before attachment; exchange code immediately; redirect to fixed safe UI path. |
| Complete attachment | `POST /complete` | Fresh verified app session must match the initiating owner/session and short-lived callback transaction; activate the pending connection atomically. |
| Read status | `GET /status` | Safe connection state, source kind, latest observed time, sync time, quality and eligible-model reasons; no credentials/provider payload dump. |
| Synchronize | `POST /sync` | Idempotency key; one active job per connection; accept only bounded server-approved ranges. Return durable job/status receipt. |
| Read timeline | `GET /timeline` | Owner-scoped, bounded window/cursor; source-labelled points and gaps. No aggregate of unrelated connections. |
| Disconnect | `POST /disconnect` | Local credentials destroyed, generation invalidated, new work stopped; explicit choice for retained imported research copies according to disclosed policy. |

Register the exact implemented callback URL with Dexcom; do not assume that
`.env.example`'s current `/api/dexcom/callback` is functional. Validate callback
scheme/host/path against fixed configuration, never request headers or user input.
For the current bearer-based app, propose a two-stage completion: `/connect`
binds a transaction to the verified owner/session and sets an HttpOnly transaction
cookie. `/callback` requires that cookie plus matching state, exchanges the code
immediately and stores the encrypted pair as a **pending**, unusable connection.
Redirect to a fixed app route, without the provider code, token or app JWT. The
app then calls `/complete` with its current authenticated session. Require the
same initiating owner/session, live account and valid transaction before activation;
expire and erase an uncompleted pending pair after a proposed 120 seconds.
Cookie scope, SameSite/CORS/CSRF, Secure policy and exact local host consistency
must be reviewed at D0/D2; HTTPS is required outside the explicitly configured
loopback development exception. Account switch/logout/delete invalidates pending
work. State or a callback cookie alone is never login/attachment authority.

Stable application errors should include `SANDBOX_DISABLED`, `TEST_ACCOUNT_ONLY`,
`CONNECTION_REQUIRED`, `OAUTH_STATE_INVALID`, `REAUTH_REQUIRED`, `SYNC_BUSY`,
`SOURCE_NOT_READY`, `CONTEXT_INELIGIBLE`, `CAPACITY_LIMIT` and `PROVIDER_UNAVAILABLE`.
Use 401 for no app authentication, 404 for inaccessible owned IDs, 409 for stale
generation/revision or active work, 422 for invalid/unsupported context, 429 for
bounded local admission and 503 for temporary dependency failures. A provider
token failure must not log the app user out. Keep internal provider errors private.

### OAuth and credential lifecycle

1. Select a maintained OAuth client and authenticated encryption dependency after
   reviewing current backend dependencies. Pin versions and review their official
   documentation at implementation. PKCE support has not been verified for Dexcom;
   do not claim it or improvise unsupported parameters.
2. Make state mandatory, unpredictable, hashed at rest, single-use, short-lived
   (proposed 10 minutes) and bound to initiating owner, app session, environment,
   redirect and fixed return route. This state TTL does not extend the provider
   authorization code's one-minute lifetime. Denial/replay/expired state writes
   no connection. Redact callback query strings and set a strict referrer policy.
3. Exchange the code immediately, validate token fields and encrypt credentials
   using authenticated encryption with owner/connection/provider/environment as
   associated data. Keep the pair pending until verified `/complete`; no sync or
   refresh is allowed while pending. Pin the provider subject on first fetch;
   reject a later unexpected subject change. Clear expired transactions and
   pending pairs, and never persist codes.
4. Serialize refresh across processes using a short database claim and generation
   compare-and-swap. Persist the replacement token pair atomically. Slow older
   responses cannot overwrite newer credentials. A refresh timeout after possible
   consumption must end in a recoverable reauthorization state; never retry that
   single-use refresh token blindly. Database commit failure after rotation has
   the same fail-closed recovery requirement.
5. Retry a data 401 at most once after successful refresh. Invalid refresh/400
   requires reauthorization. Disconnect/delete invalidates generation and all
   outstanding work before erasing secrets, so a callback, refresh or sync cannot
   resurrect the connection. Local disconnect is not a claim of remote revocation.
6. Define key storage, backup access, rotation, old-key read/re-encryption and
   missing-key behavior before enablement. Key absence or decryption failure
   disables the connector without affecting meals or the old simulator.

### Synchronization and normalization

- Discover `/dataRange`; fetch EGVs and events for the chosen bounded window. Fetch
  minimal device metadata only when needed for interpretation. Alerts/calibrations
  are out of initial scope. Do not invent pagination tokens absent from the API;
  use bounded time-window chunks and validate the current provider schema.
- A sync run records its start watermark. Stage/validate all required chunks before
  committing records and checkpoint together. A failed/incomplete run never
  advances the cursor. Use `lastSyncTime` and bounded overlap to discover late
  updates/backfill, not `max(recorded_at)` as the synchronization cursor. Changes
  outside retention/budget require an explicit bounded follow-up, never a full
  historical download. Empty changed ranges do not erase prior data. Send the
  incremental request watermark as UTC with an explicit `Z`; offset-free range
  response system clocks do not define the outgoing parameter format. If changes
  exceed even the 48-hour option, the test pilot can explicitly reconnect the same
  sandbox user and import a fresh window. Prior copies remain saved; this does
  not acknowledge or import old missing changes on the previous connection.
- Deduplicate on connection/environment/client subject + record type + provider
  record ID. Identical repeats add no version. Changed payloads create a new
  version; delete events add tombstones. Multiple records at the same timestamp
  remain auditable; choose one for a model only under a frozen conflict policy.
  Never silently average conflicting glucose records.
- Preserve raw clocks. Normalize documented system time to UTC, including
  offset-free receiver/dataRange system timestamps. Never infer UTC from display
  time, account timezone or host timezone. Preserve display time for explanation;
  reject invalid dates, contradictory schema or unexplained future clock drift.
- Canonical storage is mg/dL. Initially admit only a consistent `mg/dL` unit;
  unknown, contradictory or `mmol/L` payload units are quarantined with a precise
  unsupported-unit reason. Supporting another incoming unit requires a reviewed
  conversion policy and new oracles. User display conversion must not mutate
  canonical stored values or convert an already converted number twice.
- Store null and censored readings with quality status; show `<40` / `>400` where
  applicable. Initial model eligibility excludes null/censored/ambiguous samples
  instead of treating them as exact numbers. Preserve gaps, trend availability,
  device changes and signal loss. No interpolation or imputation in initial scope.
- Preserve entered event category, subtype, dose/unit and created/updated/deleted
  state. Do not write longActing injections into the existing basal-rate table or
  mark fastActing as simulator R insulin. Missing, deleted or unsupported event
  coverage remains unknown.
- Record observation time, import/first-seen time and snapshot capture time
  separately. A retrospective sandbox replay may use data known at capture time
  and must be labelled retrospective; it cannot claim those records were available
  at an earlier forecast origin. A prospective cutoff includes only data actually
  available by that cutoff. Later backfill must not improve an old saved forecast.

### Pilot limits — proposed defaults to verify, not provider quotas

Default server flag `GLYCOLENS_DEXCOM_SANDBOX_ENABLED=false`; initially at most
two tagged disposable app owners, one active connection/job per owner, manual sync
only, 24-hour initial query window and 48-hour maximum query/timeline observation window.
D0 implementation decision: retain immutable copies under a separate hard cap of
3,000 record versions/connection, 100 run receipts/connection and 20 context
snapshots/owner. Copies may span older dates and are retained through disconnect
until owned account deletion; no rolling eviction silently discards audit history.
Each snapshot is <500 KB; each atomic batch is at most 1,600 rows / 2 MiB.
Admission additionally uses the shared 100 MB logical reserve and payload/index
headroom estimate. Limits can stop the pilot well before these row maxima.
Use at most 10 provider calls per job including bounded retries, 1,000 EGV records,
600 event records and a 5 MiB decoded response budget per job. Every retained version,
snapshot and index counts toward storage limits; row caps alone are insufficient.
Stop with a resumable receipt on overflow rather than silently truncate or evict
records needed by a saved result. Set a per-connection 60-second sync cooldown,
10-second HTTP timeout and 120-second job budget, with at most two additional
GET retries inside both call and time limits. Respect Retry-After; defer when it
exceeds the remaining budget. Token rotation has its separate no-blind-retry rule.

Before schema apply, remeasure managed development logical size, projected new
indexes/data, outstanding reservations and growth. The November 30 checkpoint
was 283,140,096 bytes + 100,000,000 reserve against a 400,000,000 operating limit:
only 16,859,904 bytes unallocated. This is dated logical evidence, not physical/WAL
headroom. Require provider physical/WAL review separately. If projected retention
cannot fit while preserving the reserve, reduce pilot scope or defer the import;
do not delete old meals/forecasts/catalog data to make space.

## 5. User experience and meal integration

Use an account-level **Connect Dexcom sandbox** action in research Settings or a
dedicated sandbox panel. Keep the ordinary profile/meal-log screen usable without
connection. Show connection state, source label, last reading, last sync, lag,
history coverage, gaps and reconnect/disconnect actions. The server decides whether
the tagged owner may see this developer feature.

In the existing shared meal-forecast review:

1. Keep per-meal Forecast, meal-slot/day selection and dynamic add/remove review
   from Plan 23. A day/slot shortcut selects meals; it still does not mean one
   continuous daily forecast.
2. Replace the technical source dropdown, for eligible sandbox test accounts,
   with a readable **Glucose context** choice: existing Virtual patient and linked
   Dexcom sandbox. Auto-select the sole eligible research source only after a
   visible source summary and explicit scenario review; never silently substitute
   one provider for another.
3. Display **Dexcom sandbox — simulated glucose; not your readings** and the actual
   source origin with timezone. Read-only source time replaces manual typing for
   this path. Keep original logged/consumed meal dates visible. Reusing today's
   saved food in older sandbox context is a confirmed hypothetical scenario.
4. Adding/removing meals recalculates authoritative saved portions/nutrition and
   invalidates the old preview digest. Editing a saved meal requires explicit
   refresh/review. Combined mode sums once at the chosen scenario origin;
   independent mode retains separate results and never chains one meal's forecast
   into another's history. Mixing sources within one group is rejected.
5. Show a model-specific eligibility panel: enough history, known units, usable
   samples/grid, insulin/event support, knowledge cutoff and supported adapter.
   In the base delivery, new-source execution says **Forecast unavailable for this
   context** with precise reasons. Sync success must never imply forecast readiness.
6. Under conditional C0 only, enable the correctly named research-context forecast
   after immutable review. If CGM-only, say **Glucose trend forecast**; do not promise
   a meal effect. Keep Chronos' failed meal-sensitivity result visible. No matching
   post-meal actuals, insulin advice or claims about the user's glucose follow.

Loading, no data, cancellation, consent denial, expired token, provider outage,
partial sync, stale source, logout/account switch and feature disablement each need
an accessible recovery state. Keyboard focus returns to the initiating action;
modal errors are announced; source/quality labels are available without color.

## 6. Ordered implementation phases

All phases are **PLANNED**. D6–D7 integrate checks written alongside the earlier
phases; testing is not deferred until the end. Review design exits before the next
dependent phase; independent offline fixture work may proceed without credentials.

| Phase | Effort | Depends on | Deliverable and exit gate | Formal cases |
|---|---|---|---|---|
| D0 — Freeze contracts and oracles | 0.5–1 day | Current app/source audit | Approved source taxonomy, trust boundaries, limits, fixtures and traceability; provider restrictions recorded | 8 |
| D1 — Storage and isolation | 1–2 days | D0 | Reviewed additive SQL, private credential path, owner matrix, preservation and capacity preview; synthetic SQL/RLS tests pass | 10 |
| D2 — OAuth and lifecycle | 2–3 days | D1 | Owner-bound connection, encrypted token lifecycle, serialized refresh, safe disconnect and recovery validated with authored mocks | 14 |
| D3 — Ingestion and normalization | 2–3 days | D1, D2 | Bounded, idempotent incremental sync; time/unit/identity/event rules; atomic checkpoint and crash recovery verified | 16 |
| D4 — Sandbox timeline and UX | 1–2 days | D2, D3 | Labelled charts/settings/read APIs; account/source isolation and accessible error states; no new inference execution | 10 |
| D5 — Eligibility and meal review | 1–2 days | D3, D4 | Dynamic selection uses typed context; blockers explained; old simulator preserved; new source cannot bypass model guards | 10 |
| D6 — Integrated evidence | 1–2 days | D0–D5 | Deterministic contract/API end-to-end evidence plus separately recorded provider observations; all missing prerequisites explicit | 6 |
| D7 — Nonfunctional and regression | 1–2 days | D1–D6 | Privacy/security/accessibility/resource tests, legacy regression and headroom gates pass or pilot remains qualified | 8 |
| D8 — Controlled rollout and recovery | 0.5–1 day | D6, D7 | Default-off release, scoped development pilot, rollback drill, aggregate preservation and honest handoff | 8 |
| C0 — Conditional Chronos source adapter | Additional 2–4 days, provisional | D5 plus separate context-contract decision | New source-aware input/output and snapshot path; permitted history-only or reviewed C3 semantics; no inherited simulator assumptions | 4 |
| L0 — Conditional native-source transfer | Research scope, not estimated | D5, independent semantic/evaluation protocol | Training-compatible insulin/coverage/grid policy and independent transfer evidence; otherwise disabled for Dexcom | 3 |
| P0 — Genuine personal data | External/research scope, not estimated | Provider approval + privacy/consent + actual device data + independent release gates | Real-source contract and freshness/scientific review; never satisfied by sandbox completion | 3 |

### D0 work package

Record the observed code guards from section 2. Freeze the response/error schemas,
provider/client/environment allowlist, source clock and retrospective semantics.
Review the registered developer terms without inventing permissions. Create fixture
generators with expected outputs authored independently of provider data. Establish
an evidence directory convention and record safety invariants before coding.

**Validation:** DX-D0-001…008. Exit includes numerical/time-window oracles, a negative
source matrix and a requirement-to-test-to-file mapping. Missing live credentials
blocks only provider observations, not mock-based design or implementation.

### D1 work package

Draft versioned forward SQL and a table/function permission matrix. Define encrypted
credential storage and account-delete/export behavior. Run migration contract tests
and synthetic database tests in a scoped fixture environment; inspect the exact
managed development target before any later controlled application. Capture only
approved aggregate counts/checksums for existing meal/forecast preservation; never
return record contents. The user's earlier aggregate preservation approval remains
applicable, but no such database operation occurs during this planning task.

**Validation:** DX-D1-001…010. Exit requires same-owner composite references, denied
browser writes/credential reads, unchanged old-source constraints, measured storage
projection and an additive rollback strategy that preserves data.

### D2 work package

Implement the OAuth transaction and fixed callback safely for the current bearer
session model. Add token encryption, expiry, single-use refresh serialization,
reauthorization and generation invalidation. Update private configuration examples
only after route/dependency review. Redact credentials, state/code, query strings
and authorization headers in app/proxy/test traces.

**Validation:** DX-D2-001…014. Exit requires state replay/account-switch denial,
concurrent refresh exactly once, rotated-token commit failure recovery and
disconnect/delete winning against all in-flight writes.

### D3 work package

Implement a private HTTP provider client, strict schemas and endpoint-specific
timestamp parsers. Add dataRange discovery, bounded chunks, raw record versions,
canonical quality fields, event tombstones, atomic cursor commit and restart.
Keep the provider network outside long database transactions. Stage work under a
lease; verify owner/generation again at commit. Use timeout/call/byte/row budgets.

**Validation:** DX-D3-001…016. Exit requires exact boundary/oracle results,
idempotent repeat sync, immutable old snapshots after corrections, unchanged cursor
on partial failure and explicit overflow behavior without silent loss.

### D4 work package

Add safe status/timeline contracts, settings connection management and a sandbox
chart view. Show true source time, lag, gaps, unit and synthetic provenance. Link
the existing meal review to source status without enabling execution. On logout
or account/source change, cancel requests and clear owner-specific query caches.

**Validation:** DX-D4-001…010. Exit requires owner-bound visible data, no tokens in
browser traffic/storage, readable censored/gap states, and responsive recovery flows.

### D5 work package

Introduce explicit source eligibility separate from inference. Check history,
quality, availability and event compatibility per model; retain every old guard.
Freeze context snapshot metadata and meal revision digest for a reviewed sandbox
scenario. Present blockers rather than coercing sparse inputs to C3/native.

**Validation:** DX-D5-001…010. Exit requires correct dynamic add/remove behavior,
stale-review rejection, impossible source combinations rejected, and explicit
new-source execution denial until C0/L0. `personal_source_available` remains false.

### D6 work package

Run deterministic tests with authored HTTP responses/fake clocks, then a disposable
Auth/API/browser journey using only our own fixture rows. After registration,
configured secrets and controlled pilot approval, explore real sandbox OAuth,
discovery/sync/reconnect behavior. Keep only sanitized operational observations
and private bounded imports; do not commit provider datasets or treat observations
as formal acceptance/accuracy evidence. A sandbox outage does not invalidate the
independent fixture suite, but leaves the live connector pilot unobserved.

**Validation:** DX-D6-001…006 and separate OBS-001…008. The ledger must distinguish
software evidence, developer observations, prior Plan 23 evidence and scientific
claims. No live request or paid model call is authorized by the plan itself.

### D7 work package

Perform targeted owner/token/RLS review, export/delete checks and deterministic
failure/load probes. Verify accessibility manually in the actual browser, including
keyboard, screen-reader announcement, narrow viewport and 200% zoom. Run regression
on logging, simulator/replay, existing forecast selections, source clocks and
legacy contracts. Recheck logical capacity plus pending reservations and physical
provider constraints before controlled ingestion.

**Validation:** DX-D7-001…008. Exit has no high-severity auth/credential leak, no
source/personal mixing, bounded work under repeated sync and no existing feature
regression. Unexecuted human/physical checks remain open, not inferred from CI.

### D8 work package

Ship the implementation default-off. Apply only reviewed migrations to the exact
approved development project after prerequisites; never reset a hosted database.
Use two run-tagged disposable owners and a single bounded window per connection.
Record aggregate preservation, resource deltas, cleanup IDs and restore/rollback
evidence. Disable on any owner/source leak, unexpected environment, credential
exposure, runaway calls or capacity violation.

**Validation:** DX-D8-001…008. Exercise disablement during OAuth, refresh and sync;
invalidate generations so unfinished work cannot commit. Preserve previously saved
meals/forecasts and immutable source copies. Local disconnect retains imported
copies only as disclosed; immediate account deletion removes all owned integration
rows and credentials according to existing policy. Record provider backup/log
limits accurately. No production rollout is included.

### Conditional gates

**C0:** Decide explicitly between a CGM-only trend experiment and a properly
specified source-aware C3 adapter. Review current research adapter capabilities;
the application currently forces C3. History-only operation needs a versioned
context/output contract, never empty insulin arrays disguised as observed zero.
Start fail-closed with exact five-minute intervals anchored at the actual source
origin (seconds allowed); do not round to wall-clock multiples or fill gaps.
Revisit that proposal only through documented preprocessing/evaluation review.
Even after a transport pass, Chronos remains unproven for meal effects.

**L0:** Do not reuse the simulator protocol flag, regular-insulin kind, basal-rate
mapping or calibrated coverage claims for Dexcom. Require independently reviewed
feature semantics, missingness and transfer evaluation using an allowed dataset.
No sandbox data is used to train/calibrate/validate the model. No new model serving
is promised within the base estimate.

**P0:** Real production access, appropriate consent/rights/security/retention review,
genuine device data, delayed-feed UX, prospective availability and scientific
acceptance are distinct prerequisites. Separate real-source capabilities from
sandbox capabilities. Plan 23's P0 and continuous-meal S0 gates remain open.

## 7. Test strategy and concrete validation oracles

The [catalog](../testing/dexcom-sandbox-test-cases.md) defines **100 formal cases:
90 base / 10 conditional**. Every row names phase, requirement, layer, fixture,
action, expected evidence and original proposed test location. Actual statuses and
implemented locations are in the execution ledger.
Eight provider observations are recorded separately and initially NOT_OBSERVED.
Case counts are not executable-test counts; split parametrized variants as needed.

Independently authored fixture families:

| Fixture | Definition and mandatory oracle |
|---|---|
| F-AUTH | Two disposable app owners A/B, deterministic fake OAuth codes/tokens, provider subjects and fake monotonic clock; no real credentials. |
| F-CGM | 24 exact points from 2026-01-02T10:15:55Z to 12:10:55Z inclusive, 300-second intervals; 288-point variant begins 2026-01-01T12:15:55Z. 23/287-point and gap variants must be ineligible. |
| F-RANGE | Query [12:00:00Z,12:10:00Z): points at 12:00 and 12:05 included, 12:10 excluded; adjacent windows yield each identity once. Offset-free dataRange system value 12:10:55 means 12:10:55Z regardless of host timezone. |
| F-TIME | Mobile offset 2026-11-01T01:30:00-04:00 = 05:30Z; repeated 01:30-05:00 = 06:30Z. Distinct records survive DST. Offset-free receiver system time is UTC; display time is not an ordering key. |
| F-QUALITY | Exact 40/400 vs censored 39/401; null; unsupported unit; malformed/nonfinite payload; conflicting same-time IDs. Preserve evidence, exclude unusable model samples, never invent glucose zero. |
| F-EVENT | Authored created/updated/deleted dose/carbohydrate events; fastActing/longActing/unknown; no basal delivery completeness claim. Missing events remain unknown. |
| F-BACKFILL | Old observed time arrives after prior checkpoint; same ID repeat/correction, tombstone and subject mismatch. Current projection changes only on valid complete commit; old context digest does not. |
| F-MEALS | Owned saved portions: 15.4 g + 30.0 g carbohydrate = 45.4 g combined; remove first gives 30.0 g; independent groups retain 15.4 and 30.0. Distinct saved revisions, duplicate IDs and stale preview variants. |
| F-FAIL | Authored 401/400/429/5xx, timeout before/after refresh consumption, crash before/after DB commit, lease expiry and disconnect races. No cursor advance or resurrection on failure. |
| F-CAP | Rows/bytes/call/time limits at limit and one beyond; reserve already includes outstanding commitments. Capacity admission stops before violating reserve and never deletes prior records. |

Formal evidence uses the lowest useful layer: parser/unit properties, API/contract,
SQL/RLS, auth/privacy integration, browser behavior and bounded performance.
Use fake clock/HTTP transports for deterministic retry/rotation assertions. Real
provider credentials must never be needed for unit/CI execution.

Implemented locations: `backend/app/services/integrations/dexcom/`,
`backend/app/api/integrations.py`,
`backend/app/api/privacy.py`, `frontend/src/features/integrations/`, existing meal
selection review, the additive migration and the reviewed API contract.
These locations now contain implementation; exact exercised test locations are
recorded in the ledger. The existing manual TypeScript DTO convention is retained
with a reviewed backend OpenAPI snapshot rather than introducing a new generator.

Actual implementation runners (execute using the documented working runtime):

```text
python -m pytest backend/tests/test_dexcom_context.py backend/tests/test_dexcom_flow.py
python -m pytest backend/tests -q
python scripts/quality/check_api_contract.py
pnpm --dir frontend test
pnpm --dir frontend typecheck
pnpm --dir frontend lint
pnpm --dir frontend build
pnpm --dir frontend exec playwright test e2e/dexcom-sandbox.spec.ts
```

These commands are not themselves evidence; the ledger records actual runs.
`tests/sql/dexcom_sandbox.sql` requires BEGIN/ROLLBACK on the approved development
target. The opt-in `scripts/validation/validate_dexcom_sandbox.py` requires two
tagged disposable owners and explicit deletion/stopped-worker flags; consult its
guarded usage and handoff before running it. The existing second owner was deleted
and its private receipt cannot be reused blindly. Full stress remains unrun.
Use available Python 3.12 and
the repo's pinned frontend runtime. The broken local `.venv` launcher is an
environment issue to resolve or bypass explicitly; it does not justify skipping
tests or inventing passes. No blanket hosted reset or broad cleanup is permitted.

For every executed case record build/commit, environment, fixture/run IDs, command,
expected/observed, sanitized evidence path, all required variants and cleanup.
PASS requires all variants. FAIL/PARTIAL/BLOCKED/NOT_RUN remain distinct. No pass
percentage substitutes for the owner isolation, token, source, preservation or
capacity hard gates. Matching-outcome accuracy is outside this test plan.

## 8. Risks, stop conditions and rollback

| Risk | Control | Stop/recovery trigger |
|---|---|---|
| Test glucose mistaken for personal physiology | Permanent synthetic source identity, isolated views and unchanged personal-source capability | Stop enablement on any mislabeled result or personal-total mixing. |
| Refresh token consumed twice / lost rotation | Per-connection claim/generation, atomic replacement, reauthorize on ambiguous failure | Stop jobs on invalid/unknown credential state; never retry old refresh blindly. |
| Wrong account receives callback or sync | Verified owner/session, state binding, composite keys, commit generation check | Any cross-owner effect blocks rollout. |
| Delay, clock drift or backfill implies live prediction | Distinct source/import clocks, immutable snapshots, explicit retrospective mode | Unknown cutoff/grid/quality blocks inference. |
| Missing insulin becomes zero | Raw event semantics and coverage metadata, model-specific admission | Unsupported C3/native context remains unavailable. |
| Storage or provider call growth | Small retention, byte/version caps, reserve admission, bounded manual sync | Overflow stops the job and leaves a resumable/error receipt. |
| Sandbox availability/data changes | Independent fixture acceptance and separate observation log | Provider pilot remains unobserved/degraded; meals and simulator still work. |
| Credentials leak through exports/logs/browser | Private encryption path, redaction, safe views and secret scans | Stop connector, contain exposure and follow existing incident process. |

Rollback: turn off server capability, stop new connect/sync/claims, invalidate active
generations and reject late writes. Do not drop tables or rewrite old results as a
rollback. Keep authorized owner reads of retained copies safe; hide provider actions
when disabled. Restore the old virtual-source picker and meal workflows. Re-enable
only after failure diagnosis, scoped regression and capacity checks. Existing
backups/restore drills and private encryption-key recovery require separate
evidence; logical checksums alone do not demonstrate off-device recovery.

## 9. Dependencies, decisions and current status

Before live developer exploration: register the intended Dexcom developer app,
accept applicable terms, obtain client configuration privately, register the exact
callback, configure encryption/key recovery, verify TLS and exact sandbox host,
approve the controlled schema/pilot scope and provision tagged disposable owners.
No provider token or real user account is needed to draft or run authored fixtures.

D0 must settle the OAuth library and validate the proposed two-stage bearer-session
handoff, exact retention/byte budget, projection/index costs, owner-visible copy
retention on disconnect, and whether separately scoped C0 work is worthwhile given
current meal sensitivity.
Until reviewed otherwise, fail closed: one connection, manual bounded sync,
no imputation, no new-source execution and no production host.

**Current delivery boundary:** base engineering and selected fixture validation
are implemented. Initial provider consent/import is observed; complete 90-case
base acceptance, off-device recovery, physical headroom and human review remain open. The private
local pilot is enabled for one explicitly approved disposable owner; the shipped
template stays off. No model or personal-source gate has been promoted.

### Resolved implementation policies

- Authlib 1.9.10 builds OAuth forms; httpx uses TLS >=1.3 with fixed sandbox paths.
  AES-GCM uses random nonces and owner/connection/environment/key-ID associated
  data. Old keys can decrypt while retained in the private keyring; refresh writes
  with the current key. An approved off-device backup/restore drill is still needed.
- State and cookie hashes bind an exact active app Auth session. Callback exchanges
  once into a pending encrypted pair; same-session completion is required within
  120 seconds. Periodic cleanup runs every 30 seconds. No code is persisted.
- v3 record headers and range shape are validated before cursor acknowledgement.
  Late corrections outside the chosen window fail without advancing the cursor;
  the UI offers 48 hours. Older changes need a reviewed bounded follow-up, not an
  unrestricted history import. A provider ID whose source timestamp changes is
  conservatively quarantined as IDENTITY_TIME_CONFLICT; no old version is overwritten.
- Contexts are retrospective captures only. Future source times and unavailable
  adapters block admission. Missing/censored/duplicate/off-grid readings never
  become invented exact samples or complete insulin coverage.
- Source/digest/revision changes require renewed meal review. Personal food
  timestamps and totals stay intact; source-time mapping occurs in the hypothetical
  research copy. Saved reviews remain immutable; all new-source inference is denied.

### Final implementation validation and operator gate

The current strict-envelope/typed-DTO Auth/DB journey and 100-attempt two-owner
contention workload passed; the latter admitted two jobs and rejected 98 within
the cooldown/lease policy. User-approved local key backup under sibling
`Capstone/vault/GlycoLens-Dexcom-Sandbox` has restricted ACL and verified restore.
Old/new/missing-key oracles pass; this is still a same-device recovery copy.
The formal ledger is 28 PASS / 61 PARTIAL / 0 BLOCKED / 11 NOT_RUN. Automatic
review initially rejected enabling the pilot and creating an extra login file
because backup approval alone did not authorize activation. The user subsequently
approved single-owner activation without an extra credentials file. Only that
activation was applied, and the API was recreated. Real managed-Auth status is
enabled with no connection; unauthenticated access is 401, wrong-origin connect
is 403, invalid callback returns a safe failed redirect, and execution remains
422. A direct configured-owner guard rejects a non-allowlisted UUID; no second
live Auth account was created. No provider call or import occurred. Keep full
acceptance, off-device/human checks and C0/L0/P0 separate.

### Dinner-to-forecast code audit after the first provider import

The same prepared app owner can save a personal dinner as planned or eaten,
select the dinner slot or individual entries, and dynamically review/save their
authoritative portions against the owned Dexcom sandbox context. The meal schema
already supports dinner; no connector is needed to log food. The existing
virtual-patient branch can execute reviewed simulator forecasts. The Dexcom branch
has no Run action, its review is explicitly non-executable, and its `/execute`
endpoint unconditionally returns 422. This is the implemented D0-D8 boundary.

The audit traced composer/calendar/history, meal validation, shared selection,
integration review/status/eligibility, both legacy and grouped executors, common
request/response contracts, registry/adapters and source/snapshot SQL. Important
findings, without changing model policy:

- Legacy application builders read simulator tables and require simulator source
  identity/insulin. Grouped requests have a source_sessions foreign key. Dexcom
  integration records/snapshots are separate; a genuine source-aware executor and
  immutable result contract are required. Existing v2 Chronos responses enforce
  C3; research ForecastRequest can represent CGM-only input, but the application
  has no corresponding enabled path.
- Current eligibility requires exact timestamps anchored at the latest source
  reading. A fresh read-only observation at 2026-12-01T01:20:42Z found 264 exact
  glucose points but only 1/24 Chronos and 2/288 LightGBM matching grid samples.
  An independent authored 24-point case with 1 ms incremental jitter reproduces
  1/24, while an exactly regular authored case gives 24/24. Neither enables execution.
- The chart similarly draws only exact 300,000 ms intervals. Of 263 adjacent pairs,
  it draws one; 258 are within five seconds of 300 seconds, while two exceed
  5m30s and the maximum gap is 3,600.605 seconds. Quality 'exact' describes a numeric
  measurement, not cadence/completeness. A display fix must not silently round or
  impute model history; C0 preprocessing needs its own versioned review and tests.
- The latest observed source reading was 19:05:02 EST on November 30, 75.7 minutes
  behind the audit. Current sandbox review maps every group to that latest source
  origin, preserving original dinner dates in the copied meal facts. It does not
  forecast from the actual dinner time or model a future dinner schedule. Explicit
  source-time scenario versus actual-time freshness semantics are required.
- Chronos' existing changed-meal diagnostic remains FAIL_INVARIANT. LightGBM is
  carbohydrate-only and needs 288 regular points plus reviewed event coverage,
  synthetic R-insulin semantics and native transfer evidence. Logging food does
  not change the provider's preset simulated glucose trajectory. A CGM-only trend
  experiment and a meal-response predictor are separate capabilities.

Recommended follow-up within the existing conditional gates: first correct chart
and readiness explanations; specify an explicit source origin and preprocessing
policy; implement a versioned sandbox context executor/request/result/history path
with owner, generation, revision and idempotency guards; then expose only the model
capability actually demonstrated. C0 could deliver a clearly named CGM-only trend
experiment. A useful dinner/portion response needs separate permitted-data model
evidence; do not infer that capability from a successful connection or trend curve.
Keep L0/P0 and all actual execution gates unchanged during this audit.

Audit verification: 119 focused backend tests and 15 focused frontend tests pass;
seven additional independently authored contract/timing oracles pass. Runners were
`pytest backend/tests/test_dexcom_context.py backend/tests/test_dexcom_flow.py
backend/tests/test_forecast_selections.py backend/tests/test_workspace_separation.py -q`
and Vitest for `DexcomSandbox.test.tsx`/`MealForecastSelection.test.tsx`. The authored
oracles validate planned/eaten dinner payloads, source separation, exact/jittered
grids and CGM-only research request construction. No real meal was written, no
provider call/model inference was made, and no captured provider data became a
formal fixture. The actual 100-case acceptance disposition remains unchanged.
