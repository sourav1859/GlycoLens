# ADR 0029: Meal log forecast selections

Date: 2026-11-30. Status: **ACCEPTED for bounded development implementation; formal acceptance remains partial**.

## Context

Meal Log saves reviewed personal meal revisions; current inference accepts one
simulation meal and rejects personal meals without a personal glucose connector.
Its future meal encoding is origin-only. A single meal ID is also the current
forecast persistence anchor. UI selection alone cannot represent multiple input
revisions, correct event timing, explicit virtual food reuse or resumable work.

The user requested a detailed phasewise implementation plan after a read-only
review. [Plan 23](../planning/GlycoLens_23_Meal_Log_Forecast_Integration.md) and its
[tests](../testing/meal-log-forecast-test-cases.md) were approved for implementation by the subsequent user instruction. Existing personal/
simulation separation, catalog admission and model defaults remain authoritative.

## Options and accepted choice

Scores are design judgments from 1 to 5, not measured product results. Weights
reflect current capstone needs: input correctness30%, privacy/source separation20%,
delivery fit25%, maintainability15%, compatible rollback10%.

| Option | Correctness30 | Privacy20 | Delivery25 | Maintenance15 | Rollback10 | Weighted score /5 |
|---|---:|---:|---:|---:|---:|---:|
| Retain manual re-entry in simulation | 3 | 4 | 2 | 3 | 5 | 3.15 |
| Browser aggregates selected totals into old single-meal endpoint | 2 | 2 | 4 | 2 | 3 | 2.60 |
| Shared server selection/preview plus immutable group execution | 5 | 5 | 4 | 4 | 4 | 4.50 |

Manual re-entry retains the existing system but leaves the requested workflow
unresolved and introduces transcription/portion risk. Browser aggregation fits
the visible UI quickly but cannot authorize client totals, bind every revision,
represent different times or satisfy the one-meal trusted RPC safely. The shared
server option needs additive storage/compatibility work but reuses adapters and
the current monolith while making input ownership, time and retries explicit.

Adopt the shared server option, with two modes: confirmed combined_meal
and independent groups. One source policy retains original owned simulation
event context; another explicitly reuses personal food snapshots in a virtual
scenario. Original personal records remain unchanged. Day/slot actions select
records; they do not imply a continuous day prediction.

## Proposed contract and storage

Resolve a complete bounded ID/revision selection, preview authoritative saved
facts/grouping/eligibility, then freeze a request and execute claimed groups one
at a time. Keep legacy /forecasts and app_commit_forecast behavior compatible.
New request/membership/group records bind every original meal revision and
frozen context; group results use a unique group anchor rather than a fake eaten
aggregate meal. A new trusted preparation/result commit path validates ownership,
source, model identity, output, attempt and input hash. Do not weaken the old RPC
to admit ambiguous personal/simulation input.

Preserve single-worker model capacity. Use durable per-group attempt claims and
resumable HTTP execution without introducing a queue service. Old clients do not
receive unsupported group rows. Export/deletion include the new owned snapshots.

New execution is behind a server capability defaulting off. Disablement stops
new claims while allowing an already valid claimed attempt to finish; successful
results/receipts remain readable. Rollback preserves new and old user data.

## Acceptance and limits

Require the F0-F8 test gates, migration/capacity review, scoped cloud evidence,
legacy compatibility and actual human accessibility review before declaring
initial delivery accepted. Remeasure retained pilot growth against the project
reserve; controlled development migration 20261130201341 and local rollout are complete.
[Actual validation](../reports/meal-log-forecast-implementation-2026-11-30.md)
records automated evidence and open gates. This is not public-release approval.

Chronos remains default with its failed synthetic meal-response capability
disclosed. Native LightGBM remains optional and carbohydrate-only for current
meal features. No new accuracy, interval coverage or clinical claim follows.

Actual personal source integration and scheduled future-meal modeling have
separate prerequisite/design/scientific gates. Source data access does not
establish personal predictive accuracy. Revisit this recommendation if a supported
personal connector changes source semantics, measured work exceeds bounded
single-worker capacity, or database headroom cannot support the pilot safely.

## Consequences

A user can reuse logged foods without entering them again and review every
input. Multiple different-time meals remain separate outputs. The extra records
and compatibility path add implementation and retention cost, which must be
measured rather than hidden in a synthetic success demonstration.
