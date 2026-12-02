# Dexcom sandbox configuration and preflight — November 30, 2026

Status at this historical setup checkpoint: **PRIVATE CONFIGURATION COMPLETE;
CONNECTOR NOT YET IMPLEMENTED**. Superseded for current runtime status by the
[implementation report](dexcom-sandbox-implementation-2026-11-30.md); no live
provider token exchange/import has occurred in either checkpoint.

The user created a GlycoLens Sandbox developer application and supplied its
credentials for setup. Their screenshot shows sandbox access and the planned
callback. Credential values and the screenshot must not enter tracked evidence.

## Completed configuration

Updated only four entries in the existing ignored root `.env`:
`DEXCOM_CLIENT_ID`, `DEXCOM_CLIENT_SECRET`, `DEXCOM_REDIRECT_URI` and
`DEXCOM_BASE_URL`. Readback verified each entry exactly once and all unrelated
configuration was preserved. Git confirms `.env` is ignored. No credential value
is included in this report, the environment template or frontend configuration.

Configured sandbox base: `https://sandbox-api.dexcom.com`.
Configured/planned callback:
`http://localhost:8000/api/v1/integrations/dexcom/sandbox/callback`.
This matches the user-supplied screenshot. Registered callback persistence and
end-to-end authorization are not established by a screenshot alone.

## Observed checks

| Check | Expected | Observed / qualification |
|---|---|---|
| Private configuration | All four settings present; no unrelated changes | Verified by private readback without printing values. |
| Git boundary | Real configuration excluded | `.env` is ignored; credential values excluded from tracked documentation. |
| Sandbox reachability | Official authorization endpoint responds | One successful read-only GET returned HTTP 302 to provider host `developer-api-prod-us.platform.dexcomdev.com`, path `/sandbox/login`. The redirect was not followed. |
| Local API | Healthy schema endpoint | `http://127.0.0.1:8000/openapi.json` returned 200 with 51 paths. |
| Callback implementation | Existing route required before OAuth | No Dexcom routes in current schema; configured callback returned 404. |
| Client-secret validity | Successful authorized token exchange | **NOT CHECKED**: no authorization code or token exchange occurred. A login redirect does not validate the secret. |
| Account connection/import | Implemented owner-bound OAuth and ingestion | **NOT STARTED**: zero connected provider accounts, token exchanges or imported records. |

The first network attempt was denied by the local execution sandbox. A diagnostic
identified PermissionError; the same bounded read-only preflight then succeeded
with approved network access. TLS verification remained enabled. No client secret
was transmitted, no consent accepted and no glucose endpoint called.

Browser inventory found native Chrome but reported the browser access host
unavailable. No portal action, credential regeneration or Save operation was
performed. No need to restart the API solely for unused connector settings;
container environment loading will be verified when the connector is implemented.

## Evidence and next dependency

Ignored helper/output: `.cache/dexcom-setup/preflight.py` and `preflight.json`.
The helper reads private configuration and returns safe status metadata only.
It is a setup diagnostic, not the application's OAuth implementation or an
acceptance test. It does not provide an authorization flow for an app owner.

Setup/document validation passed: 789 public Git candidates scanned with zero
matches for the supplied credential values, 309 relative links resolved, and the
scoped Git whitespace check passed. All 100 formal cases and the separate
PARTIAL/NOT_OBSERVED observation counts reconcile with the ledger. These checks
do not establish a functioning connector or client-secret validity.

[Plan 24](../planning/GlycoLens_24_Dexcom_Sandbox_Integration.md) implementation
remains pending. Complete D0–D2's owner/session binding, private token storage,
callback and verified completion before authorizing a sandbox user. Bounded
ingestion/charts then require D3–D4. Existing model execution gates remain.

The [ledger](../testing/dexcom-sandbox-results.json) retains all 100 formal cases
NOT_RUN. OBS-001 is PARTIAL for user-created application/private configuration
and a read-only preflight; the other seven provider observations are NOT_OBSERVED.
No live observation constitutes formal software or scientific validation.

The secret was shared in chat. Treat it as private sandbox configuration only
and regenerate it before any production use; update `.env` privately afterward.
No rotation was performed on the user's behalf. Dexcom documents server-side
credential storage, exact redirect matching and regeneration in its
[authentication guidance](https://developer.dexcom.com/docs/dexcom/authentication).
