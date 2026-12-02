# Dexcom sandbox implementation — November 30, 2026

Status: **BASE ENGINEERING IMPLEMENTED; RELEASE ACCEPTANCE PARTIAL; APPROVED SINGLE-OWNER LOCAL PILOT CONNECTED; FIRST 24H IMPORT OBSERVED**.

The user authorized implementation after Plan 24 and provided sandbox client
configuration. This delivery connects the application architecture to an owned
Dexcom test context. It does not claim personal physiology or enable a new model.
The [100-case ledger](../testing/dexcom-sandbox-results.json) is authoritative for
complete versus partial test variants; executable-test counts are different.
Current formal counts: **28 PASS / 61 PARTIAL / 0 BLOCKED / 11 NOT_RUN**.
Ten unrun cases are conditional C0/L0/P0; the other is human accessibility review.
Scoped activation, user-completed consent and the first 24h import are observed.
Provider observations do not promote formal cases or new-source inference.
Local key recovery and the 100-attempt contention check are complete; full
off-device recovery remains partial.

## Delivered behavior

| Phase | Implemented work | Current validation boundary |
|---|---|---|
| D0 | Fixed sandbox host/callback, source identity, threat boundaries, authored fixtures, capped retention and model-denial policies | Design/code review and fixture oracles; recovery/capacity gates remain open |
| D1 | Additive owned integration connections, run receipts, immutable record versions and context snapshots; private token/transaction storage | Applied managed-development migration; transactional SQL/RLS, export/delete and original-data preservation checks pass selected variants |
| D2 | App-session/cookie/state-bound OAuth; pending handoff; AES-GCM token boxes; expiry metadata; single-flight rotating refresh; safe errors/log redaction | Authored HTTP/crypto and durable SQL claims; real app Auth with fake provider journey; initial live consent/token exchange now observed separately from formal fixtures |
| D3 | Manual 24/48-hour sync; v3 envelope validation; UTC clocks; censored/missing quality; versioned identities; atomic watermark/receipt; bounded retries/calls/bytes | Authored success, subject mismatch, chunk failure, out-of-window backfill, schema drift, duplicate identity conflict and flag-disable oracles |
| D4 | Settings connection panel, pending completion, sync recovery, lag/source time, chart/table, pagination and disconnect | Desktop/mobile fixtures; source names, failed receipt preservation and keyboard dialog close; full human assistive-technology review remains open |
| D5 | Existing meal row/day/slot review with explicit context choice; server-resolved portions and revisions; combined/independent groups; hypothetical confirmation; frozen research review | 15.4 + 30.0 = 45.4 g; removal = 30.0 g; changed selection/revision/source requires renewed review; no Dexcom forecast execution |
| D6 | Reviewed OpenAPI snapshot, integration journey and evidence ledger | Selected software variants validated; complete base acceptance remains open |
| D7 | RLS/grants, owner isolation, privacy cascade/export, storage admission and legacy regression | No new critical advisory identified; additional boundary/failure, proxy/deployed-log review, human accessibility and external restore remain open |
| D8 | Local production builds, default-off template, approved single-owner private pilot and scoped disposable fixture cleanup | Runtime activation smoke and first provider import succeed; full operational acceptance remains incomplete |

Personal meal dates and nutrition totals are never rewritten to match a source
clock. A sandbox research review reuses saved food at the source's historical
origin and retains original meal facts separately. Successful connection, synced
history, sufficient regular glucose, and executable model admission are distinct.
Chronos and LightGBM both remain unavailable for this new context. Existing
virtual-patient forecasts continue through their existing guards.

## Architecture and configuration

`backend/app/api/integrations.py` exposes
`/api/v1/integrations/dexcom/sandbox/{status,connect,callback,complete,sync,timeline,disconnect,review,snapshots,execute}`.
All owned operations verify managed Auth and current session state. Only the
OAuth callback is anonymous; it cannot log in or attach an app account by itself.
Callback completion requires the exact initiating live app session and a matching
HTTP-only transaction cookie. Pending credentials expire after 120 seconds;
periodic cleanup runs every 30 seconds. Callback access logs omit query strings.

The server service package owns provider transport, normalization, eligibility,
token encryption and orchestration. Authlib 1.9.10 prepares OAuth forms; TLS >=1.3,
redirect denial and fixed provider paths constrain httpx. Cryptography 50.0.2
provides AES-GCM with fresh random nonce and owner/connection/environment/key-ID
binding. Codes are never persisted. Browser responses/export exclude credential
boxes; direct authenticated/anonymous execution of the trusted RPC is denied.

The two-stage bearer-session handoff avoids placing app JWTs in redirect URLs.
Provider codes and refresh-token POSTs are never automatically retried. Durable
refresh claims serialize workers; ambiguous rotation requires reauthorization.
Generation checks prevent disconnected, expired or deleted sources from returning
to active use through late writes.

Migration `20261130233444_dexcom_sandbox_connector.sql` was reviewed, previewed with
rolled-back authored SQL fixtures, and applied to the exact dedicated GlycoLens
managed development project. It changes no legacy simulator RPC/source validation.
Public owned reads use RLS; private credentials and OAuth hashes have no browser
grants or policies. Security advisor INFO notices for those two policy-free
private tables reflect intentional server-only access, not a request to expose them.

Server settings remain private in ignored `.env`. `.env.example` documents names,
default-off enablement, a maximum two-owner operator allowlist, keyring and exact
origin requirements. No profile edit enables the pilot. The original tagged disposable account remains prepared; two subsequent fixture
owners were hard-deleted across the privacy journeys. At most two were live at
once; the current allowlist contains only the surviving prepared owner. No password, key,
client secret, JWT or provider token belongs in tracked evidence.

Local OAuth must start at `http://localhost:3001/settings/connections` because the
registered callback uses `localhost:8000`. Mixing `127.0.0.1` with `localhost`
would prevent the transaction cookie from completing this flow. Only connect and
completion use the configured-origin cookie handoff; all owned requests also
require the verified app bearer session. Production requires HTTPS.

## Bounds, time and retention decisions

Each job permits at most 10 provider calls, 5 MiB decoded responses, 1,000 EGV
records, 600 event records and 120 seconds; each HTTP request times out at 10
seconds. GETs allow two bounded retries with backoff/jitter and Retry-After.
There is one active sync lease, a 60-second cooldown and an idempotency receipt.
All required chunks validate before records and the started-at watermark commit
together. Failed/running receipts are never presented as a successful sync.

Provider system clocks normalize to UTC without wall-clock rounding; display
clocks are preserved for explanation. Values 39/401 are shown as <40/>400 and
excluded from exact model history. Null is unknown, never glucose zero. Unknown
or contradictory incoming glucose units fail canonical admission. Same-time
identities are preserved and block automatic model selection; duplicate IDs with
conflicting content within one batch fail atomically.

The maximum query and timeline window is 48 hours. D0 settled a separate archival
policy: retain up to 3,000 immutable record versions and 100 run receipts per
connection, and 20 research context snapshots per owner. Snapshots are <500 KB;
atomic JSON batches are at most 1,600 rows / 2 MiB. Payload/index estimates and
the shared logical reserve can reject admission earlier. No automatic rolling
eviction deletes audit copies. Disconnect destroys tokens and invalidates work,
while research copies remain in the owner's export until account deletion.

Late corrections outside the selected window fail without advancing the cursor;
the UI offers a 48-hour follow-up. Older changes need a separately reviewed,
bounded recovery operation. An existing provider ID whose source timestamp changes
is conservatively quarantined as `IDENTITY_TIME_CONFLICT`, rather than rewriting
history. These recovery limits are explicit; this is not a full historical importer.

All contexts are retrospective captures. They do not claim that late-imported
records were available at the historical origin. No prospective source adapter,
interpolation, complete insulin coverage, basal rate or simulator R-insulin
semantics are invented from entered Dexcom events.

## Executed evidence

- Backend regression: **264 PASS**. New authored normalization, crypto, config,
  OAuth/API, transport, sync and eligibility oracles are in
  `backend/tests/test_dexcom_context.py` and `test_dexcom_flow.py`.
- Frontend regression: **132 PASS / 26 files**; TypeScript and ESLint pass.
  Research-review confirmation/reset, safe account switching and stale-save
  recovery are exercised by the integration feature unit tests.
- Browser: **6 Dexcom cases PASS**, three each on desktop and mobile. Existing
  meal-selection regression: **10 PASS** in the combined run. Early independent
  harness failures (fixture shape, strict alert/label selectors) were corrected;
  they are not final acceptance passes. The browser work also exposed a missing
  dialog name in the browser accessibility tree; the shared dialog now uses its
  title directly as its accessible name. Human screen-reader/200% zoom review is
  still unperformed.
- SQL on the applied development schema: `tests/sql/dexcom_sandbox.sql` passed
  inside a transaction followed by rollback. Oracles cover state replay, wrong
  owner handoff, serialized refresh, repeated/corrected versions, immutable stale
  meal snapshots, reserve denial, subject mismatch/checkpoint preservation,
  cooldown, generation invalidation, RLS/grants and account-delete cascade.
- Managed-Auth/cloud-DB journey: PASS selected variants using
  `scripts/validation/validate_dexcom_sandbox.py`. Only provider transport was
  replaced with authored responses. The journey exercised OAuth handoff → 24
  exact points → receipt replay → owned timeline → dynamic food totals → frozen
  snapshot → stale revision denial → export → disconnect → fresh-password hard
  deletion. The other disposable owner stayed valid. **Zero Dexcom network calls
  and zero model calls.**
- The first cloud harness attempt stopped on a test expectation that PATCH would
  return 204; the existing representation preference correctly returned 200.
  The corrected journey passed and deleted the exact fixture owner, including the
  earlier attempt's retained test tree. Final aggregate counts show no fixture
  records, credential pairs or pending transactions remain.
- Python Ruff and the reviewed API snapshot check pass. The client retains the
  repository's existing hand-written DTO convention; no new type generator is
  claimed. The final local API and production web builds pass.
- Pre-activation rollout checks: API health and web return 200; all ten integration paths
  (eleven HTTP operations) are present. Authenticated status returns disabled with
  no personal source; unauthenticated status returns 401. The implemented callback
  returns 503 while the flag is off. The running API source matches the final
  workspace. Scanning 806 public candidates and 40 built browser artifacts found
  zero private credential/key/password byte matches; 779 relative document links
  resolved and the prior Plan 23 result counts remained unchanged.

The final managed-Auth/cloud-DB journey was rerun after the stricter v3 envelopes,
duplicate guards and typed DTOs. It passed on the current implementation. An
additional authored key-rotation test passed after the 264-test regression run.
The contention workload submitted 100 sync attempts over eight workers/two owned
connections: two succeeded (one per owner), 98 were rejected busy/cooldown, and
only the two admitted jobs made ten authored provider calls. Total time was
9.594 seconds, p95 request time 1.218 seconds, peak traced Python allocations
3,182,351 bytes. This allocation measure is not full process RSS. The exact first
owner test connection was purged after disconnect; the new second owner was hard
deleted. No unrelated data or the first app account was deleted.
Remaining failure/concurrency/capacity matrices and human/operational variants remain
partial or unrun in the formal ledger. Complete base release acceptance is not
claimed from these selected passes.

Developer relationship-graph checks use code-only extraction; semantic document
extraction is not authorized or claimed as validation. Unsupported SQL parsing is
not a substitute for the explicit source review and transactional SQL oracles.

## Preservation and capacity

Approved aggregate-only preservation checks returned no meal/forecast contents.
Before and after migration, fixture journey and cleanup:

| Relation | Count | One-way row-aggregate checksum |
|---|---:|---|
| Existing meals | 5 | `698f924569bbd504876dd82903f63e46` |
| Existing forecasts | 4 | `fc620691b94fd6f72dd24253eab1ee30` |

After migration/rolled-back SQL checks, retained relation bytes were 283,459,584,
with zero outstanding forecast reservations; the 100,000,000-byte reserve leaves
16,540,416 bytes below the 400,000,000-byte logical operating limit. The final
database allocation observed after fixture cleanup was 295,777,971 bytes. These
measurements have different scopes and must not be substituted for one another.
An aggregate WAL-directory read observed 10 files / 134,218,128 bytes. No provider
free-disk/quota or WAL growth headroom guarantee follows from these figures.
Complete provider dashboard/physical capacity review remains an operational
acceptance gate; bounded development approval does not establish free-disk capacity.
Nothing was deleted from the original catalog/meals/forecasts to create headroom.

## Remaining gates and operational handoff

1. The user selected `Capstone/vault`. A dedicated `GlycoLens-Dexcom-Sandbox`
   folder now contains the separate keyring backup, restricted to the current
   Windows user and SYSTEM. A real local decryption restore and an authored
   old/new/missing-key recovery oracle passed. Record a separate off-device
   database/key restore drill before full acceptance. The user-approved sibling vault copy and local restore are now verified;
   off-device/database restore is still unperformed. Never place it in a report, public bundle, normal account export
   or the same unreviewed data path as the token boxes.
2. Review complete provider storage/quota/WAL headroom, remaining boundary/concurrency
   and error variants, browser/proxy secret handling and human accessibility.
   These remain full-acceptance gates. The shipped template remains off; explicit
   user approval covers only the bounded single-owner private local pilot.
3. Automatic review initially rejected activation and an extra login-credentials
   file because backup-location approval alone was insufficient. The user then
   explicitly approved single-owner activation without that extra file. The
   private flag is now true, the sole API instance was recreated and runtime
   smoke validation passes. No extra credentials file was created. Open Settings → Connections
   using localhost. The account holder completes Dexcom's authorization/consent
   step. Then finish the same-app-session handoff within two minutes and manually
   sync 24 hours. Record live observations separately as OBS entries.
4. User-completed callback/attachment and first import now establish that the
   current client configuration completed token exchange. This does not establish
   refresh/reconnect variants or model accuracy. Never use captured sandbox
   glucose as formal validation/training.

Rollback is a feature disable, not a schema drop: set
`GLYCOLENS_DEXCOM_SANDBOX_ENABLED=false`, recreate all local API workers and verify
status disables new connections. The cleanup worker invalidates generations,
stops running jobs and removes credential/pending pairs within its 30-second cycle;
inspect aggregate receipts if storage is unavailable. Retained copies remain
exportable. Keep the additive schema and legacy user records; use a forward
migration for any later SQL change. No public deployment, Git push or paid model
call was performed.

C0 source-specific Chronos execution, L0 native model transfer and P0 genuine
personal CGM/production access remain unstarted. Existing Chronos meal sensitivity
failed; a connector cannot establish useful meal effects or clinical accuracy.

## Final capacity and local recovery follow-up

After the final contention journey/cleanup, aggregate preservation still matches
the table above. No fixture connections, records, credential pairs or pending
transactions remain. Retained relation bytes are 283,566,080 (16,433,920 bytes
remaining below the logical operating limit after the 100 MB reserve); current
database allocation is 295,786,163 bytes. All cluster databases total 310,901,457
bytes, WAL is 134,218,128 bytes, default read-only is off, and no replication slot
is retaining WAL. The connected organization reports Free plan.

Current [Supabase documentation](https://supabase.com/docs/guides/platform/database-size)
describes a 2 GB fixed Free disk and separate database-size quota; WAL can grow
during writes. The SQL measurements cover database/WAL allocation rather than
every filesystem component. They support a bounded development review, not a
free-disk guarantee or unlimited import permission. No paid upgrade or database
configuration change was made.

The approved backup contains only the encryption keyring/active key ID, not Dexcom
client credentials or app-login passwords. It is protected by a dedicated ACL,
excluded from Git and outside the GlycoLens project. It is on the same computer,
so off-device recovery remains open. The code relationship graph was refreshed
without semantic extraction; the final contention/key test-harness additions
were reviewed directly after that refresh. No second semantic/model run occurred.

## Approved single-owner activation follow-up

The user explicitly approved the existing prepared disposable owner's sandbox
OAuth and manual simulated-CGM sync. The private allowlist contains exactly that
one surviving owner. Backup keyring equality and the existing successful restore
receipt were checked before updating only the ignored feature flag. The API was
recreated without rebuilding or changing external provider/cloud configuration.
The shipped `.env.example` remains false. No additional login-credentials file
was created; the existing ignored fixture receipt is unchanged.

The bounded runtime smoke used the prepared owner's real managed Auth:

- API and web health return 200; status is enabled, disconnected and empty.
- Unauthenticated status is 401; wrong-origin connect is 403 and starts no OAuth.
- An invalid callback returns 303 to the local failed-consent page with
  `Referrer-Policy: no-referrer`, without contacting Dexcom.
- New-source execute is 422; personal-source availability stays false and the
  empty timeline returns no imported points.
- The current configured owner guard rejects a non-allowlisted UUID with 403.
  This is a direct guard oracle, not a second live managed-Auth negative journey.
- Only the verifier's temporary Auth session was revoked after the smoke.

No provider authorization, token exchange, import or model call occurred. The
client secret is still unverified against Dexcom. DX-D8-005 moves from BLOCKED to
PARTIAL because activation is authorized and verified; the full observer/readiness
case still has unfinished variants. The account holder must sign in to the app,
complete Dexcom's sandbox consent, return to the same app session and select
**Finish sandbox connection** within two minutes. Start with a manual 24h sync.
Record actual provider outcomes separately as OBS evidence.

Activation status is synchronized in planning 00/01/04/06/08/17/19/23/24, the
root README, ADR 0030, handoff and result ledger. The scope, source semantics,
model/dataset contracts and scientific acceptance requirements are unchanged.
The activation follow-up's single code-only graph refresh rebuilt 5,114 nodes,
11,762 edges and 377 communities. PowerShell reported a nonzero result for the
missing optional SQL parser warning, although graph files were updated. SQL and
documentation remain directly reviewed; no semantic extraction was requested.

Browser preparation remains a manual operator step. The browser access host was
unavailable; automatic review rejected selecting existing Chrome because an
automatic accessibility snapshot could expose unrelated developer credentials.
The safer fresh-Chrome launch timed out; a subsequent window inventory showed
no new window. No UI input, app sign-in or provider consent was automated. Open
`http://localhost:3001/settings/connections` manually with the surviving prepared
test account from the existing ignored receipt, then complete sandbox consent.


## First live sandbox consent and 24h import observation

This supersedes earlier statements that consent, token exchange and import were
pending. The user manually selected a sandbox profile and completed provider
consent plus the same-app-session attachment. The API reports the sole prepared
owner connected/active. The approved one-time 24h sync returned HTTP 200 and
`succeeded`, importing 266 records: 264 exact glucose readings and two event records.
The owned timeline returns all 264 glucose points without further pagination.
Observed source coverage is 2026-11-30T01:10:02.486Z through
2026-12-01T00:05:02.154Z; the successful job started 2026-12-01T01:09:35.363278Z.
These are UTC times, still November 30 in the project timezone.

The source window is based on provider availability rather than an assumed current
24h of uninterrupted data. Of 263 adjacent intervals, 262 differ from exactly
300 seconds. This includes timestamp jitter and must not be reported as 262
missing-data gaps. No timestamps were rounded, resampled or imputed. Current
strict eligibility reports Chronos 1/24 and LightGBM 2/288 usable samples, both
history-incomplete, with source adapters disabled and insulin coverage unverified.
No model executed; personal_source_available stays false.

Provider activity is exploratory OBS evidence only. The formal ledger remains
28 PASS / 61 PARTIAL / 0 BLOCKED / 11 NOT_RUN. At least seven authenticated
provider requests are implied by successful code exchange, attachment discovery
and the five-request initial sync path; retries/other browser attempts are not
instrumented, so no exact total is claimed. No captured dataset enters formal
fixtures, training, calibration or accuracy evaluation. Only the verifier's own
temporary app Auth session was revoked; the user's browser session is preserved.

Refresh connection status in the existing browser to load the imported chart.
The actual browser rendering after import has not yet been observed. A saved
meal may then be reviewed against this labelled hypothetical context, while
forecast execution remains unavailable. No code, schema or feature flags changed
in this observation cycle; the existing first-party fixture results are reused.
Planning 00/01/04/06/08/17/19/23/24, README, ADR and handoff now reflect this state.
