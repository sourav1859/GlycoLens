# Codex Session Handoff

## Goal

Implement authorized Plan 22 UI changes and validate the current local GlycoLens app.

## Accepted decisions

Retain teal/plain CSS, modular monolith, five supported nutrients, authoritative
meal review, source admission, personal clock and simulation partition. Optional
user-entered targets included. Controlled development migration/disposable Auth
tests authorized; no Figma write, paid extraction, Git push or public deployment.

## Current repository state

Working-tree implementation; no commit/push. Local web/API are healthy at 3001/8000.
Private local refresh capability is enabled; template/default remains off.
Migration `20261130085407_figma_ui_refresh.sql` is applied to the approved project.
Temporary test API on 8101 was stopped. Test owners/credential fixtures were cleaned.

## Files changed

See [Plan 22](../planning/GlycoLens_22_Figma_UI_Refresh_Implementation.md) and
[execution report](figma-ui-refresh-2026-11-30.md): Home, catalog/search/details,
calendar/quick add/shared composer, targets/charts, UI primitives/styles, authenticated
API/SQL reads/writes, stateless pooled database transport and test runners.

## Documentation reviewed/updated

Plans 00/01/03/04/06/08/09/17/19/21/22, root README, responsive architecture,
testing README/strategy, 78-case catalog/ledger, ADR 0028 and execution report.
Plans 19/21 retain historical evidence. Catalog archive/serving ADRs and reports
were reviewed as invariants. Model/scientific plans were not changed because no
dataset, inference, experiment or research decision changed.

## Checks completed

88 frontend tests; 186 backend/affected quality tests; 14 new desktop/mobile UI
journeys; 46 relevant legacy browser variants including the corrected-copy retest;
60 existing plus 43 new full-size SQL checks; 33 live Auth/API checks including
100 probes at 881.21 ms p95; real production browser smoke; lint/type/Docker builds;
public-static credential scan; links/78-ID reconciliation and original-digest check.

## Known failures or blockers

Corrected failures/retests remain in the ledger. Expanded case acceptance is
12 PASS / 66 PARTIAL; remaining variants are not silently passed. Manual screen
reader/zoom/keyboard-device protocols and provider physical headroom are incomplete.
Full Home latency distribution and deployment-interruption rehearsal are incomplete.

## Remaining risks

Only about 5.78 MB remains after the operating reserve; no new catalog copies/indexes
were added. Logical size is not provider free-disk/WAL peak evidence. Sparse source
recipe images are intentionally omitted when absent/invalid. Supplied screenshots
were adapted only where GlycoLens has relevant facts/services.

## Next action

User can refresh http://127.0.0.1:3001 and review the delivered app/report. Any future
acceptance work should target specific PARTIAL variants, reuse valid evidence, keep
fixtures scoped, and preserve all original data. Public deployment requires its own
authorization and release checks. Rollback uses the UI capability, never data deletion.
