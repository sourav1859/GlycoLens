# ADR 0036: Shared Forecasts entry with explicit research-source adapters

Date: December 6, 2026. Status: **ACCEPTED AND IMPLEMENTED; acceptance qualified**.

The user authorized complete Plan 27 implementation. [Execution evidence](../reports/unified-forecast-workspace-implementation-2026-12-06.md)
records the shared frame/hub, immutable summaries, scoped progress/navigation and
read-only merged feed. No schema change or broader model/source admission occurred.
The initial option analysis below is retained as decision rationale, not current
unimplemented status. Hosted-owner and new human/device acceptance remain qualified.

The user requested analysis of simulation styling, a Forecasts entry for both
virtual and Dexcom research, richer input-comparison history and slow-operation
feedback. Current simulation routes use a public banner instead of the app frame;
forecast launch/history/result behavior is split across source-specific components.

Recommend the shared-frame and typed-adapter option evaluated in
[Plan 27](../planning/GlycoLens_27_Unified_Forecast_Workspace_Implementation.md).
One hub provides source/readiness, task, meal selection, review, progress and saved
history. Existing virtual, comparison and Dexcom executors/readers retain their
distinct frozen contracts and server admission. A compact owner-scoped activity
read model unifies discovery without a new mutable activity database.

The alternative of cosmetic changes plus links leaves orchestration fragmented.
Replacing all existing tables/executors is unnecessary migration risk. The plan
records weighted tradeoffs, phased delivery, compatibility and test cases.

The proposal preserves ADR 0023's personal/simulation clocks and partitions,
ADR 0032's explicit saved-comparison execution and sequential recovery, and
ADR 0035's assessment-only Dexcom C1–C3. Dexcom remains synthetic CGM-only trend
research; its selected foods do not change its curve. A shared UI grants no new
execution capability and makes no meal-response or accuracy claim.

Loading feedback distinguishes navigation, client data preparation and computation.
Navigation occurs only for a validated saved identity and current operation intent.
Timeouts reconcile existing requests; closing a view cannot promise model cancellation.
Saved GETs never execute inference. History comes from frozen snapshots, with
unknown legacy details labeled rather than reconstructed from current catalog data.

Rollout is UI-reversible; old URLs/readers remain. No schema mutation was required.
Any later query helper/index needs additive migration review and ownership/budget
validation. Actual tests and remaining variants are recorded in the implementation
report/ledger. Pilot settings, model admission and previous acceptance ledgers remain
unchanged.

December 6 timing correction: simulation meal detail uses the shared review as its
single forecast action when available. The compatibility direct executor rejects
new Eaten events at another time before computation, while reusing matching saved
receipts. This avoids changing its recorded-time database contract or historical
snapshots. [Validation and fallback policy](../reports/meal-forecast-time-consistency-2026-12-06.md).
