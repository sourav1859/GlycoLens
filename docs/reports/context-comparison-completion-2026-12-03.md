# Plan 26 engineering completion and remaining prerequisites

Later December 3 follow-up: the bounded consumed-development withholding study and additional browser/readiness work are now delivered. CA-P6-007 is PARTIAL, giving **61 PASS / 15 PARTIAL / 6 BLOCKED**. The [research follow-up](context-withholding-exploratory-2026-12-03.md) and [device report](context-device-readiness-2026-12-03.md) supersede this report's earlier unstarted-study/device observations; independent scientific and operational gates remain open. The figures below retain the original engineering-completion checkpoint.

Date: December 3, 2026. This is the latest acceptance checkpoint and supersedes earlier same-day open engineering matrices. The 82-case ledger now records **61 PASS / 14 PARTIAL / 7 BLOCKED / 0 FAIL / 0 NOT_RUN**. All **20 visualization cases PASS**, including the user's previously confirmed four human checks and the newly completed logout/Back/tab matrix. Counts describe acceptance cases, not a claim of scientific or public-release completion.

The user explicitly confirmed **no additional research dataset is available**. No new real-data LightGBM model, independent calibration cohort or untouched confirmation cohort was invented. The existing single disposable local pilot is preserved; shipped configuration stays default-off. Dexcom remains a separate C0 glucose-only trend, and app meal scenarios retain `NO_MATCHED_OUTCOME`.

## Changes delivered

- Rejected nonvirtual source modes in authoritative comparison preview and in the database's reviewed-source guard. A virtual research comparison cannot reuse a Dexcom/personal source by changing its label.
- Enforced the 4 MiB batch budget against decomposed stored JSON **plus 64 KiB reserved for every executable result not yet saved**. The old incoming-review-only guard could miss that future storage. Rejection rolls back the entire RPC statement; existing records and model artifacts are preserved.
- Completed the input/output, source/workspace, authentication, immutable-child/link, deduplication, capacity, recovery and UI matrices described below.
- Added research-only common-target/persistence scoring with independent arithmetic tests. The scorer verifies matched grids/history and preserves explicit missing predictions; it does not admit data, attach app accuracy, train models or establish benefit.
- Added `/demo/research-results`, reached through **View historical research evaluation** on saved input comparison pages. It displays the retained October Chronos development and native LightGBM independent study aggregates, their sample sizes, history policies, failures and interval limitations. It never transfers those scores to a current meal, masked regime, new profile or Dexcom curve.

Two additive managed-development migrations were applied with their recorded versions:

1. `20261203210443_context_comparison_source_integrity.sql`.
2. `20261203211751_context_comparison_batch_budget.sql`.

There are now six comparison migrations. No legacy forecast constraints, existing records, original weights/calibration, source instants, private flags or pilot epoch were rewritten.

## Validation

| Check | Actual result and limits |
|---|---|
| Backend/research regression | **574 PASS**, one existing Starlette/httpx deprecation warning; includes source, grid, strict models, Auth, metadata-only holdout guards, training scaffolds and metric arithmetic |
| Frontend regression | **244 PASS** across 34 files; includes report-to-UI aggregate checks, missing-C3/actionable explanations and blocked-save behavior |
| Installed browser journeys | **56 PASS**, zero skipped/failed, across desktop and touch viewports using intercepted authored Auth/API fixtures |
| Managed PostgreSQL | **43 named checks PASS**, generated-owner transaction rolled back; no retained fixture records |
| Real HTTP recovery | A 0.3-second client read timeout during deterministic work still produced exactly one saved result and attempt; repeated execution was a no-op |
| Actual worker crash/restart | Terminated isolated worker during computation; restart refused another claim until the **real 300-second lease** expired, then saved success on attempt two. No lease timestamp was edited in this process test |
| Reader-compatible image rollback | Previous immutable API image `309c5363235524bb8d1183053fce29334d211b279fbd00a4471335fb5fe76d5d` read identical saved JSON with comparison execution disabled; execution returned 403 and saved rows remained unchanged |
| Export/deletion | Real managed Auth/RLS fixture export included owned comparison snapshots/results; fresh-password deletion cascaded only the generated owner. Passwords/tokens remained in memory |
| Local schema restore | Standalone PostgreSQL **17.12** container, network disabled, no host ports, tmpfs data. All six comparison migrations/five tables restored with identical row fingerprints; **43 checks passed again** after restore |
| Actual concurrent SQL sessions | Same idempotency key returned one new batch/one reuse. With room for one 4 MiB reservation, two concurrent different creates admitted exactly one and denied the other |
| Existing record preservation | Authorized before/after aggregate counts and one-way hashes of existing meals, CGM, comparison requests and variants matched. No contents were returned as fixtures |
| Contracts/static checks | OpenAPI unchanged; Python lint/format, focused ESLint and TypeScript checks passed. Public-file/secret/diff/evidence checks are recorded at delivery |

The managed SQL transaction covers all child write grants/other-owner reads; foreign, anonymous and revoked sessions; source mode/clock/generation changes; source/session mutation during computation; exact object byte caps and oversized denial; 23/25 points/crossed intervals; all immutable children; cross-owner and same-owner/cross-request links; two-group C0 sharing with distinct C2 variants; eight logical identities including blocked C3; fifth-attempt terminal failure/no sixth claim; exact ten-owner-batch cap; aggregate response reservations; exact global capacity/+1; epoch fencing and atomic creation.

Browser coverage includes breakfast/lunch/dinner/snack review/save/run, saved-page reload, history pagination/empty/error recovery, spring/fall New York DST with a Los Angeles device timezone, interrupted-response reconciliation, leave/resume, historical research navigation and all four visualization views' logout/Back/next-owner/cross-tab clearing. A cross-tab test initially expected an auth redirect on the intentionally guest-accessible simulation route. Inspection confirmed private results already cleared to **Sign in to continue**; the assertion was corrected to the intended behavior. No unnecessary Auth change was introduced.

One pre-existing component assertion observed navigation before the asynchronous dialog-close effect completed; it now waits for the close. Real browser navigation/closure passes. Informational JSDOM full-document-navigation warnings are not treated as browser failures.

### Model resources and parity

`profile_context_comparisons.py` ran **five authored offline batches with seven executable variants**: Chronos C0–C3 and the unchanged frozen LightGBM C0–C2 diagnostic. Thirty-five batch predictions plus three reload-parity predictions were made, with no provider calls, database writes or observed research targets.

- Batch durations: 3.206 / 0.403 / 0.498 / 0.446 / 0.438 seconds; empirical p95 **2.665 seconds**.
- Peak observed **process** RSS: **995,024,896 bytes**, below 2 GiB. These are sampled process observations, not continuous whole-container peaks.
- Every observed variant completed below the 180-second soft budget. The soft check is not hard cancellation.
- Reloaded native C0/C1/C2 median and quantile differences were **exactly zero**. Original trusted native-export/reference evidence remains valid because weights did not change; existing transfer bands are still unvalidated for newly masked regimes.

This is a local authored engineering benchmark, not representative real-cohort p95, clinical performance or an eight-admitted-variant benchmark. Frozen LightGBM C3 has no supported nutrient features; an eighth executable option was not fabricated.

### Capacity and recovery scope

Managed database size measured about **298.4 MB**. The organization was verified on the Free plan; its documented database quota is 500 MB. This establishes database-quota headroom only. The stricter application rule still includes all counted relation bytes, pending reservations and a 100 MB reserve against its 400 MB threshold. Exact/concurrent boundary checks pass. [Supabase database-size documentation](https://supabase.com/docs/guides/platform/database-size).

Provider allocated-disk/WAL headroom telemetry was not obtained and is not inferred from the database quota. No server-file inspection, cleanup of existing records or limit relaxation was used to manufacture capacity.

The isolated restore includes the complete new comparison schema, functions, constraints, grants and authored data with explicitly authored dependency stubs. It is **not** a backup/restore of the complete managed project, production Auth implementation or real health data. Real managed Auth/RLS has its separate integration evidence above. The test container and temporary owners are removed after validation; the original one-account admission and epoch are retained.

The user's approved vault remains on the same computer. **Off-device recovery is still pending**; a local dump/export and that vault do not close it. The earlier scoped local-pilot exception remains exact and is not expanded into public or general-account approval.

The original untagged pre-fix image became unavailable after the application rebuild. A reader image was reconstructed from the previously published `f9b6a6a` commit, explicitly retained as local tag `glycolens-api-reader-plan26:f9b6a6a`, and retested successfully by immutable ID `sha256:87fddf8498d05fcf3e65c76c9a7df0318b75b33a42878969a25780d3345b54ab`. Its saved-result equality, disabled execution, portable worker launch, export/deletion and fixture cleanup all passed. The runner now checks image availability before creating an Auth fixture. This image is local; no container registry publication or off-device image backup is claimed.

## Execution-state clarification

The existing aggregate convention is now explicit in Plan 26 and CA-P4-005: a batch is `RUNNING` while a variant runs, `READY` while eligible pending/retryable work remains, `SUCCEEDED` only if all requested variants succeed, and `PARTIAL` for terminal mixed outcomes with saved successes. Each variant retains its own success/blocked/retryable/final reason throughout. This avoids falsely treating a resumable batch as finished and preserves pending-storage accounting. The SQL mixed-state test now proves both pending and terminal cases; no state-machine migration or reservation relaxation was made.

## Remaining work

All P1–P5 engineering cases and the 20-case visualization supplement are closed. Remaining **14 PARTIAL / 7 BLOCKED** cases are explicitly listed in the [ledger](../testing/context-comparison-results.json):

| Remaining area | Dependency / actual next step |
|---|---|
| P0 source/protocol qualification | Rights/access/alias/insulin chronology audit, suitable paired nutrients, untouched roles and precision justification. User has no additional dataset; 649 metadata-only candidate IDs are not a qualified fresh cohort |
| P6 missingness accuracy study | Qualified source-consistent outcomes for observed/sparse/withheld regimes. Authored sensitivity/parity is complete engineering evidence and cannot replace it |
| P7 new LightGBM C0–C3 profiles | Qualify data and unused people, freeze/purge splits, train/select four intended schemas, independently calibrate, package/parity-check and admit. No new real-data weights are currently eligible |
| P8 independent accuracy | Matched common-eligible observed outcomes, access-audited untouched holdout, paired participant inference and per-regime/whole-curve coverage. Metric/baseline arithmetic and historical viewer are implemented; new empirical results remain blocked |
| P9 operations | Provider physical/WAL headroom, representative real-data/resource profiling and conditional eight-variant run when models exist; complete managed-project/off-device recovery. Supported seven-variant profiling, real recovery and previous-image reader rollback are completed |
| Broader device evidence | Four named human checks remain user-verified PASS and are not requested again. Additional device-specific/mobile human observations were not specified; automated desktop/touch journeys pass. CA-P9-006 retains that narrower documentation gap |
| Conditional expansion | Dexcom C1–C3 requires verified source-specific event/nutrient inputs/adapters/evidence; sandbox remains C0. C4/activity is deferred outside this increment |

No pending scientific or operational gate is marked PASS merely because no additional dataset or device evidence is available. Newly trained options stay unavailable. This completion cycle does not reopen the four human checks the user already passed.

## Reproduction and delivery

Use the configured project Python/frontend environments; generated reports/dumps stay ignored under `.cache`:

```text
python -m pytest backend/tests tests/research/models/test_chronos2_adapter.py tests/research/models/test_forecast_adapters.py tests/research/test_m2_metrics.py tests/research/test_context_comparison_protocol.py tests/research/test_context_comparison_profiles.py tests/research/test_context_comparison_metrics.py -q -p no:cacheprovider
node node_modules/vitest/vitest.mjs run
node node_modules/@playwright/test/cli.js test --config playwright.comparison.config.ts --reporter=json
python scripts/validation/validate_context_comparison_restore.py --authored-offline-restore
python scripts/validation/validate_context_comparison_evidence.py
```

Run frontend commands from `frontend`. The restore runner requires the already reviewed/pulled official PostgreSQL 17 image; it creates only its generated network-disabled container. The recovery runner requires explicit managed-dev opt-in and a separately admitted generated owner/go-file; preserve the original pilot/epoch and remove only that fixture admission afterward. `--reader-image` accepts an immutable reader-compatible API image for the shorter rollback test. Offline model profiling requires the configured read-only native/Hugging Face mounts and `HF_HUB_OFFLINE=1`.

Local API/web images were rebuilt and installed on **8000/3001**, both healthy. The unrelated port-3000 application was untouched. Graphify and commit/push outcomes are recorded after the final supported edits; semantic document extraction is not implied by a code-only graph refresh.

Final tooling audit: Graphify 0.9.69 is ACTIVE after one explicit code-only refresh: **5,902 nodes / 14,216 edges / 420 communities**. No semantic document extraction or LLM community relabeling was requested. The optional SQL parser is unavailable, so 44 SQL files are omitted; SQL validation comes from the actual database checks above. The 905-file public-candidate audit found zero private files/credential findings; private-configuration-value matching returned no paths. Evidence/local links and whitespace checks pass. These metadata-only audit notes do not alter supported source extraction.
