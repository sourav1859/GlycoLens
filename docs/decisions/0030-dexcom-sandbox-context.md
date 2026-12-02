# ADR 0030: Isolated Dexcom sandbox context with independent acceptance fixtures

Date: November 30, 2026. **Status: ACCEPTED — bounded development implementation; approved single-owner local pilot enabled; acceptance partial.**

## Context

GlycoLens users currently have profiles and meal logs, without personal CGM.
The user requested a phased plan for attaching Dexcom test glucose to development
test accounts. The current app only executes reviewed simulator contexts; merely
connecting another CGM source cannot meet its insulin/history/model requirements.
[Plan 24](../planning/GlycoLens_24_Dexcom_Sandbox_Integration.md) records the code
audit, proposed design, dependencies, tests and provider references.

Dexcom allows sandbox connection/UI development but excludes sandbox data from
formal validation and algorithm training. Use independent synthetic fixtures for
formal software evidence; keep live provider exploration separate. See the
[official sandbox guide](https://developer.dexcom.com/docs/dexcom/sandbox-data).

## Options and recommendation

Judgment scores below are planning comparisons, not measured performance. Scores
1–5, higher better. Weights: owner/secret safety 30%, scientific honesty 25%,
actual connector workflow 20%, maintainability 15%, delivery cost 10%.

| Option | Safety | Honesty | Workflow | Maintainability | Cost | Weighted score |
|---|---|---|---|---|---|---|
| Only authored fixtures, no provider connection | 5 | 5 | 1 | 4 | 5 | 4.05 |
| Coerce Dexcom rows into existing simulation RPC/model path | 2 | 1 | 4 | 2 | 4 | 2.35 |
| Isolated sandbox connector plus independent fixture acceptance | 5 | 5 | 5 | 4 | 2 | 4.55 |

Recommend the isolated connector. Fixtures alone remain valuable but do not
exercise the requested account connection. Reusing simulator labels to bypass
existing guards would erase provider/event semantics and permit misleading results.

## Accepted implementation decision

1. Bind a sandbox connection to a verified, tagged, disposable app owner. Keep
   provider/client/subject/environment/data-kind separate from app identity and
   meal provenance. Test glucose never becomes personal glucose.
2. Use private encrypted token storage and a mandatory owner/session-bound OAuth
   transaction. Serialize single-use token refresh with generation checks and
   recover through reauthorization after ambiguous consumption. No browser token
   storage, remote-host override or public credential RPC.
3. Add integration-owned record/version/sync storage and immutable typed context
   snapshots. Keep old simulator RPCs and legacy contracts unchanged. Preserve
   provider record identity, both clocks, quality, event tombstones and first-seen
   availability; bounded transactional sync cannot rewrite old forecast inputs.
4. Deliver source-labelled ingestion/charts before model enablement. Add an
   eligibility explanation to the existing dynamic meal review; a successful sync
   does not mean the model can execute. Keep personal_source_available=false.
5. Gate source-aware Chronos execution (Plan 24 C0), native-source transfer (L0)
   and genuine production/personal data (P0) separately. A history-only result is
   a trend experiment, not established meal-response prediction. Existing Chronos
   meal-sensitivity failure remains a visible limit.
6. Ship default-off with small manual-sync limits and reversible developer rollout.
   Review retained size plus reserve, provider physical limits, privacy deletion,
   key recovery and off-device restore before acceptance. The user subsequently authorized controlled implementation: migration
   20261130233444 is applied. Subsequent explicit approval enabled the private
   local pilot for one prepared disposable owner, without an extra credentials
   file. The user subsequently completed consent and the first 24h import
   succeeded with 264 glucose readings/two events. These are exploratory provider
   observations; the shipped template stays off and new-source execution is denied.

## Acceptance and consequences

Require the [formal test catalog](../testing/dexcom-sandbox-test-cases.md) and
[actual result ledger](../testing/dexcom-sandbox-results.json). Current executed evidence is linked in the
[implementation report](../reports/dexcom-sandbox-implementation-2026-11-30.md).
The 90 base / 10 conditional cases and eight provider observations remain separate;
selected fixture passes do not establish complete release acceptance.
An observed live provider response does not pass a formal fixture case or validate
model accuracy. D0–D8 acceptance may complete while all new-source inference stays
unavailable. Do not hide that limitation in the product or project reporting.

This implementation adds encryption-key operations, source-specific ingestion and storage
costs. It avoids a false claim of personal physiology and permits useful connector
development without altering frozen research. Revisit if provider terms/access,
measured capacity, event completeness or the intended model contract changes.
Changing the provider host alone must never promote the sandbox to production.

D0 resolved retention as a maximum 48-hour query/timeline window plus capped
immutable archival copies (3,000 versions/connection, 100 receipts/connection,
20 snapshots/owner), retained through disconnect until account deletion. No rolling
eviction rewrites saved evidence. Source-clock changes on an existing provider ID
are quarantined for review; broader recovery and history import remain gated.

Proposed execution follow-up: [Plan 25](../planning/GlycoLens_25_Dexcom_Meal_Forecasting_Implementation.md) and [ADR 0031](0031-source-aware-sandbox-forecasting.md) expand conditional C0/native work. They remain drafts and do not change this accepted connector boundary or enable inference.
