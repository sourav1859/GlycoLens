# Meal log Edit and Delete from log

Date: December 6, 2026. User-approved scope: expose per-entry editing/removal in
the personal and simulation meal logs, using existing revision/cancellation APIs.

## Delivered behavior

Active log rows show Edit, Forecast when available, and Delete from log. Action
controls are siblings of the meal detail link and wrap on narrow screens. Read-only
legacy/unclassified and cancelled entries have no edit/delete control. Nutrition
pages reuse the read-only rows without displaying inactive mutation buttons.

Edit reuses the full saved-meal composer and its authoritative portion preview.
The saved record loads before controls become editable, preventing a late fetch
from overwriting early typing/status changes. Saves retain the record ID and source
partition, send its expected revision and create a new revision. Safe same-workspace
return URLs preserve day, calendar view, slot, page and cancelled-history filters.
Cancel editing discards that draft and returns without a write. Conflicts offer an
explicit reload/remount from saved facts; stale nutrition previews also expose reload.

Delete from log reuses DELETE /api/v1/meals/{id}, whose server implementation is
cancellation. The confirmation names the meal, explains nutrition/history effects,
focuses Keep meal and supports keyboard dismissal before submission. A pending
request locks confirmation and dismissal; retries reuse the same idempotency key.
A revision conflict requires reload and a new reviewed confirmation. A cancelled
record found during reconciliation is treated as already removed. Late completion
after leaving the dialog/account/workspace does not redirect or call obsolete view
callbacks. Confirmed writes still publish owner/workspace-scoped invalidation so
the correct log can refresh; other owners/workspaces reject that notification.

Successful writes invalidate current log rows, daily totals and full calendar
counts. An empty non-first page returns directly to the first page. Forecast review
acknowledgements are invalidated; deleted IDs leave forecast selection. Copy
selection is cleared on changes. An owner-keyed tab channel refreshes matching
workspace logs in other tabs, sending identity/invalidation metadata without meal
names, foods or nutrition. Existing forecast selection invalidation remains active.

Cancelled entries are hidden by default, including simulation history, and remain
readable under Show cancelled history. Cancellation clears current consumed_at;
cancelled history therefore uses the original meal date, explicitly disclosed in
the confirmation. The prior consumed time remains in revision history. Cancelled
records cannot be restored in place; Copy as new draft remains available.

No schema migration, permanent data erasure, new forecast computation, source sync,
scientific/model admission or modification of saved forecast values is introduced.
Existing owned reads/trusted writes, revision checks and immutable source facts
remain authoritative.

## Acceptance and validation mapping

| Case | Expected behavior | Evidence |
|---|---|---|
| Row controls | Edit/delete visible in personal and simulation logs; no nested links | Component tests; personal/simulation browser journeys |
| Saved editing | Prefilled name/portions/status/time/slot; load before interaction | Loading regression; browser edits |
| Safe return | Same-workspace list filters; reject external/cross-workspace destinations | Navigation tests; date/view browser return |
| Cancel editing | No PATCH; discard edit draft | Browser cancellation/reopen |
| Nutrition edits | Server preview used; updated values on return | Browser 100g to 150g and Planned to Eaten |
| Planned deletion | Entry hidden; eaten total stays zero | Browser status case |
| Eaten deletion | Entry hidden; eaten nutrition/counts decrease | Browser status case |
| Keep meal | No mutation; focus returns to trigger | Component/browser confirmation |
| Conflict | Block stale deletion/save until reloaded facts are reviewed | Component delete and browser edit |
| Retry/pending | One submission while pending; retry same key after failure | Component and browser failure checks |
| Scope exit | No obsolete view callback; owner-scoped invalidation; reject foreign notifications | Component checks |
| Other tab | Re-fetch matching log without manual reload | Real two-tab authored browser check |
| Forecast state | Remove deleted selected meal; invalidate prior review | Browser selection assertion; existing forecast regressions |
| Retained history | Cancelled row readable; no edit/delete; original-date policy | Browser history/date cases |
| Responsive controls | Visible controls without horizontal overflow at 320/390/768/1280 | Browser geometry and captured screenshots |
| Existing contracts | Meal lifecycle/catalog snapshots and native forecast inputs remain valid | 163 offline backend tests |

New feature tests initially failed because row actions and return navigation did not
exist. Focused checks passed after implementation. Browser selectors were corrected
to use the actual accessible time and slot names after inspecting captured output.
Separately, saved-record loading now has a regression against early interaction
being overwritten by initial data.

Final local validation on 2026-12-06:

- `pnpm frontend:check`: 309 tests in 44 files, lint, typecheck and production build passed.
- Existing offline backend lifecycle, catalog, forecast selection, context comparison
  and Dexcom contracts: 163 tests passed.
- Forecast workspace browser regression suite: 116 checks passed across desktop,
  mobile and the existing tablet coverage, including 24 new meal-action checks.
- The local web image was rebuilt and installed at `http://localhost:3001`.
  All 24 meal-action checks passed again against that installed image.
- Local web and API containers are running and healthy. No backend image rebuild
  was needed because backend code is unchanged.

Evidence logs are ignored local artifacts under `.cache/forecast-workspace/`:
`meal-actions-delivery-check.log`, `meal-actions-backend-contracts.log`,
`meal-actions-browser-regression.log`, `meal-actions-installed.log` and
`meal-actions-docker-build.log`. Responsive row/dialog screenshots were also inspected.

Tests use authored synthetic meals and intercepted/mocked API responses. They do
not mutate a managed account, use private health records, call a provider or run a
scientific model. They do not claim new human screen-reader, physical-device,
clinical accuracy or hosted persistence acceptance. Earlier acceptance ledgers are
unchanged. Git publication requires a separate user instruction.

Sources: [row actions and mutation tests](../../frontend/src/features/meal/MealLogActions.test.tsx),
[saved-record loading regression](../../frontend/src/features/meal/MealEditor.test.tsx),
[return navigation cases](../../frontend/src/features/meal/meal-log-navigation.test.ts),
[authored browser journeys](../../frontend/e2e/meal-log-actions.spec.ts).
