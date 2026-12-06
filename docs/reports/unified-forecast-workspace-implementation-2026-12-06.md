# Unified Forecasts workspace implementation

Date: December 6, 2026. Scope: user-approved [Plan 27](../planning/GlycoLens_27_Unified_Forecast_Workspace_Implementation.md).

## Delivered behavior

- Personal and simulation routes share an application frame: responsive sidebar,
  header, correctly named actions, mobile navigation, nested route titles and a
  compact simulation/source-clock strip. Exit retains the personal Home default.
  Anonymous simulation entry is retained without applying the personal account gate.
- `/forecasts` and `/demo/forecasts` now host New run, History and Input comparisons.
  Users choose virtual or Dexcom research, pick saved meals and enter the same
  authoritative review used by meal/day/slot/save shortcuts. Virtual and Dexcom
  availability are independent, with loading/error/retry and native capability checks.
- Input comparison and activity history display frozen meal/recipe/portion names,
  execution source, food workspace, grouping, model/context, creation/origin/capture
  times and saved/blocked result counts. Multiple shared variants do not hide a
  second model. Recipe details never come from a new catalog or meal revision.
- Read-only `/api/v1/forecast-activity` merges existing record families with a
  filter-bound, owner-bound keyset cursor and deterministic timestamp/kind/ID order.
  Group-produced forecasts are shown under their parent request, not duplicated.
  Source/task/model/status filters on the hub are restorable in its URL.
- Progress distinguishes route loading, source preparation, preview/save, computation
  and result navigation. Dexcom now opens its saved result after validated success.
  Comparison saving still does not compute; Run/resume remains explicit. Partial
  work remains visible and recoverable. Saved Dexcom detail supports explicit resume.
- Scope tickets, locks, unmount/route/Back handling and obsolete-read aborts prevent
  duplicate submission, scheduling after leaving, and stale result/source redirects.
  Native timeout reconciliation/idempotency/leases remain authoritative. No automatic
  retry loop, background poller or hard model cancellation was introduced.
- Quick Add queries, copy candidates, links and draft keys respect workspace/source.
  Dialogs have a single scrolling body, reachable header/actions and a wider forecast
  review. Meal/eaten times use account-local controls with explicit DST errors;
  invalid eaten time cannot silently fall back to the planned time and be saved.
- `NEXT_PUBLIC_UNIFIED_FORECASTS_ENABLED=false`, followed by a web rebuild, restores
  the previous Forecasts/demo entry. It changes UI only; native saved routes/readers
  and server execution controls remain available and authoritative.

## Preserved boundaries

No database schema, stored snapshot, model weight, calibration, dataset, provider
connection or execution allowlist was changed. Dexcom remains synthetic CGM-only
research: associated foods do not change its curve and C1–C3 readiness does not grant
execution. Existing virtual model/history/context restrictions remain. Personal
consumption and current local time are separate from virtual scenarios.

The feed reuses user-token database reads/RLS. It has no service-role list shortcut,
new mutable activity table or external-message side effect. The OpenAPI snapshot
was deliberately updated and rechecked for the additive endpoint/response metadata.

## Verification evidence

| Check | Actual observation |
|---|---|
| Initial focused frontend baseline | 74 passed after running with normal filesystem access. Earlier Corepack EPERM did not represent a product test failure. |
| Final frontend check | Lint, 285 tests across 40 files, typecheck and production build passed. |
| Focused backend regression | 249 passed: activity, comparison contracts/execution/boundaries, selections, Dexcom forecasting/readiness. Existing Starlette/httpx deprecation warning remains. |
| Backend static checks | New/touched modules pass the pinned Ruff checks; new Python modules formatted. |
| API contract | Updated reviewed OpenAPI snapshot; exact check passes. |
| Initial complete browser matrix | 52 passed across desktop/mobile regression plus tablet workspace cases. |
| Extended browser matrix | 88 passed across desktop/mobile and tablet workspace cases, including both Forecasts source flows, Dexcom readiness, Quick Add local-time/invalid-input behavior and workspace separation. Auth/API are intercepted. |
| Hosted schema contract | Seven explicit GET `limit=0` projection checks passed against the guarded development target; zero returned records and zero external mutations. |
| Hosted disposable-owner journey | BLOCKED before execution by automatic approval review; no account was created. |

The browser work uses an isolated production-build server on port 3002. It does not
stop the unrelated service on 3000. Screenshots in ignored `.cache/forecast-workspace`
were inspected for the shared simulation frame and narrow-layout behavior. Existing
tests were updated where behavior deliberately changed: Dexcom's result is now a
saved-page destination and meal times display local datetime values, not ISO text.

Two issues found during validation were corrected: collapsed sidebar links needed
explicit accessible names, and an invalid eaten-time edit needed its own invalid
state rather than the old `consumedAt || at` fallback. A test-only native-dialog mock
was also added to the new isolated Quick Add scope tests. Failed intermediate runs
are not counted as passing evidence.

## Performance, compatibility and deliberate qualifications

- A mixed 20-row authored summary page passes the 128 KiB output and eight-read
  default-page targets. List code batches group/variant metadata and excludes raw
  histories/results from the response; no per-row detail request is made.
- Selective filters are evaluated before the public page limit by scanning bounded
  native seek windows, rather than adding a SQL view/index. Rare filters may need
  more than eight reads. A 160-read ceiling rejects with an explicit refine-filter
  message instead of silently returning incomplete history. This is a documented
  departure from applying the eight-read target to every possible filtered page.
- The 100 ms acknowledgement target and worst-case retained-payload/production
  latency are not certified by these authored fixtures. No inference speedup is
  claimed. Saved progress makes slow work observable.
- History details missing from old snapshots stay unknown. Existing native history
  routes remain compatible; compact comparison history omits full review JSON while
  preserving the old default read contract.
- Full source preparation is reused in review and remains available through existing
  simulation setup/session links. There is no duplicate embedded legacy composer.
- Current automated browser checks use installed Playwright browser projects. They
  are not a new human screen-reader, 200%-zoom, physical-phone or installed-Chrome
  acceptance result. Prior human acceptance is historical, not silently reapplied.

## Automatic review rejection and remaining acceptance

Automatic approval review rejected a smoke command that would create/delete one
generated Auth owner in the external development project. The stated reason was
that this external mutation had not been specifically authorized. The script did
not run, and no workaround performed the rejected mutation. The safe alternative
validated only zero-row schema projections. The guarded optional owner smoke script
is retained for a separately authorized run; it must not be invoked without that
approval. Its risk is limited account lifecycle mutation in the development project,
but it is still an external change.

The [72-case result ledger](../testing/unified-forecast-workspace-results.json)
separates observed automated coverage from missing variants, human/device checks,
the blocked hosted-owner exercise and inapplicable schema/polling work. No earlier
scientific, recovery, pilot or milestone ledger is promoted by this increment.

## Local installation and final execution update

Local web/API images were built and installed on the existing `127.0.0.1:3001`
web / `127.0.0.1:8000` API bindings after verifying the resolved web port. Both
services reported healthy. The installed new activity endpoint rejects anonymous
reads with 401. Eleven additional synthetic browser smokes passed against the
installed build, covering virtual and Dexcom launch, frozen history and simulation
navigation on desktop/mobile/tablet. They intercept all Auth/API calls and are
separate from real hosted-owner acceptance.

The final screenshot review removed a sticky save-button overlap with confirmation
text; the dialog retains its fixed header and one scrollable body with in-flow
actions. The final web image includes that spacing correction. Four installed
desktop/mobile dialog checks passed afterward, including a geometry assertion that
confirmation text ends above the save action.

Final storage-contract review verified that comparison request reviews intentionally
omit groups/variants. Both history readers now embed the frozen child groups and
variant definitions through the owned parent relationship. Dedicated feed/native
compact-reader regressions and the rechecked hosted zero-row relationship projection
pass. The final API image includes this correction; recipe identity is never
reconstructed from a current meal or catalog lookup.

The 72-case ledger records **52 PASS / 17 PARTIAL / 1 BLOCKED / 2 NOT_APPLICABLE**.
This is engineering delivery with qualified acceptance, not a claim that all 72
case variants, new human checks or the rejected hosted-owner smoke passed.
