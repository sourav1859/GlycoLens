# Dexcom sandbox implementation handoff — November 30, 2026

Status: **BASE ENGINEERING IMPLEMENTED; ACCEPTANCE PARTIAL; APPROVED SINGLE-OWNER LOCAL PILOT CONNECTED; FIRST 24H IMPORT OBSERVED**.

The user authorized implementation after Plan 24 and supplied sandbox client
configuration. Code, additive development schema and local builds are delivered.
This supersedes the planning-only handoff. The historical setup report's 404
callback is not current runtime state.

Read [Plan 24](../planning/GlycoLens_24_Dexcom_Sandbox_Integration.md),
[ADR 0030](../decisions/0030-dexcom-sandbox-context.md),
[implementation evidence](../reports/dexcom-sandbox-implementation-2026-11-30.md),
[test catalog](../testing/dexcom-sandbox-test-cases.md) and
[actual ledger](../testing/dexcom-sandbox-results.json).

## Delivered

Owner/session-bound two-stage OAuth, encrypted token boxes, single-flight rotation,
generation invalidation, fixed TLS sandbox transport, bounded atomic 24/48-hour
manual sync, versioned identities, source UTC/quality handling and owned research
snapshots are implemented. Settings includes connection controls, lag and a
chart/table. Shared row/day/slot meal review has an explicit context choice,
authoritative saved portions/revisions and renewed hypothetical confirmation.
All new-source inference stays denied; personal dates/totals remain intact.

Migration `20261130233444_dexcom_sandbox_connector.sql` is applied to the exact
dedicated managed development project. Do not reset hosted Supabase, edit an
applied migration or drop retained data to roll back. Later SQL changes require
forward migrations. Legacy simulator RPC/source guards are preserved.

## Evidence and private state

The report records 264 backend regression passes plus one additional key-rotation
oracle, 132 frontend passes, six new desktop/mobile
browser cases, ten existing selection browser regressions, rolled-back SQL/RLS
oracles and a real managed-Auth/cloud-DB journey with authored provider responses.
The ledger retains incomplete variants and human/operational gates. No provider
dataset was used for formal validation/training and no model ran.

The privacy journeys hard-deleted only the tagged second fixture owners,
including its earlier failed harness attempt's test tree. Final aggregate checks
found zero integration fixture records, credential pairs and pending transactions;
the original five meals/four forecasts have unchanged checksums. The original tagged
owner remains prepared; at most two were live at any time. Its ignored receipt is `.cache/gl24-pilot.json`; never
copy passwords/JWTs into tracked files or chat. The deleted owner is marked in
that receipt and removed from the current allowlist.

Private client settings and AES keyring are in ignored root `.env`. The normal
flag is true for the one surviving prepared disposable owner after explicit user
approval; the shipped template stays false. The user completed Dexcom consent
and same-session attachment. The configured client completed token exchange and
the first 24h sync succeeded: 264 glucose readings plus two events. The fixture journey
used authored token sentinels and made zero Dexcom network calls.

Local app/API: `http://localhost:3001` / `http://localhost:8000`.
Callback: `/api/v1/integrations/dexcom/sandbox/callback`. Start OAuth using localhost
consistently so the HTTP-only transaction cookie matches. The unrelated app on
3000 is untouched; isolated browser tests use 3002.

## Required next gates

1. User-approved local backup is complete under sibling `Capstone/vault/
   GlycoLens-Dexcom-Sandbox`, with current-user/SYSTEM-only ACL and verified
   decryption restore. Old/new/missing-key unit recovery passes. Off-device
   database/key restore remains open; no additional login-credentials file exists.
2. Review actual provider storage/quota/WAL headroom and remaining boundary/failure,
   deployed-log/proxy and human accessibility variants. Logical bytes and a WAL
   directory aggregate do not prove free-disk capacity. Preserve the 100 MB reserve.
3. The user explicitly approved single-owner activation after the initial automatic
   review rejection. Only the private flag was enabled and the API recreated;
   no extra login file was created. Real Auth status is enabled/disconnected,
   unauthenticated status is 401, wrong-origin connect is 403, invalid callback
   safely redirects and execute stays 422. A direct current-owner guard denies
   a non-allowlisted UUID; no second live Auth negative journey is claimed.
   The user subsequently completed consent/attachment. The first approved 24h
   import succeeded. Refresh the existing browser status to load 264 glucose
   points; browser rendering after import is still unobserved. Do not repeat the
   first sync merely to refresh the chart.
4. Record live observations as OBS evidence separately. Never turn a provider
   observation into formal acceptance, training data or personal-accuracy evidence.

The cloud harness is opt-in and requires exactly two pre-created tagged disposable
owners plus explicit fixture-deletion and stopped-worker flags. Its second owner
was deleted: do not rerun using a stale receipt. During a future controlled test,
stop normal API cleanup workers while the isolated test process temporarily
enables itself and replaces provider transport; restore the approved scoped
configuration and service afterward. Never
replace provider transport in the deployed application or send fixture tokens to
Dexcom. The final journey reran on current strict envelopes/DTOs and passed 100 sync
attempts across two owners/eight workers in 9.594 seconds: two admitted jobs,
98 busy/cooldown rejections, ten authored provider calls. Exact fixture cleanup
and the first temporary Auth-session logout were verified.

## Limits and rollback

Maximum query/timeline window is 48h, with separately capped immutable archival
copies. Out-of-window backfill and provider-ID source-time changes stop without
acknowledging unseen data. Entered insulin never supplies complete delivery or
simulator R-insulin/basal semantics. Contexts are retrospective and non-executable.

Disable and recreate all API workers to roll back. Cleanup invalidates generations
and removes token/pending pairs within its 30-second cycle; inspect aggregate
receipts if storage is unavailable. Preserve the additive schema and owned
exportable research copies. Local disconnect/delete does not prove remote provider
revocation or backup erasure. C0 Chronos, L0 native transfer, P0 personal data and
public hosting remain separate unstarted gates. Existing Chronos meal sensitivity
failed. No commit/push, public deployment or paid model call occurred.

The initial automatic approval rejection is resolved by the user's subsequent
explicit activation approval. The rejected combined helper was removed without
execution; its extra credentials-file action remains unperformed. The browser
access host is unavailable. Automatic review blocked selecting existing Chrome
because its automatic accessibility snapshot could reveal unrelated developer
credentials; launching fresh Chrome timed out and no fresh window appeared in
the returned inventory. No browser input or credential entry occurred. The user
must open `http://localhost:3001/settings/connections` manually and sign in with
the surviving prepared disposable entry in the existing ignored receipt. No
additional login file was created. Do not automate authentication or final consent.

Current operator update: the manual sign-in/consent handoff described above is
complete. First import evidence is in the report. Current strict history counts
are Chronos 1/24 and LightGBM 2/288 because source timestamps do not satisfy the
exact cadence checks; adapters remain disabled. No model or personal-source gate
is promoted. The first private import receipt prevents accidental duplicate runs.
