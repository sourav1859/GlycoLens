# Plan 22 meal logging and serving-calorie follow-up

Date: November 30, 2026 (America/New_York).
Status: implementation delivered to the local development app; final case evidence
is recorded in [the follow-up ledger](../testing/figma-ui-followup-results.json).
This is separate from the original 78-case UI22 acceptance record.

## Delivered behavior

- Home, Search and refreshed food details open a native logging dialog in place.
  Catalog selection stages once into a compact `MealComposer` view. The full
  composer remains available for provider/manual/customized/multi-item flows.
- Meal Log's picker has one recipe per row regardless of desktop viewport width.
  Dialog controls wrap within the available width; selected catalog review is
  single-column and omits unrelated provider batch-yield controls.
- The shared `useMealPreview` hook debounces valid portion changes by 250ms,
  accepts only the current request identity, and cancels acceptance of stale
  responses. Calculating, failure/retry, invalid portion and real missing facts
  have separate presentation. A new preview and explicit confirmation remain
  prerequisites for saving. Full-page review retains a manual recalculation action.
- Compact review uses the existing authoritative save path, workspace context,
  fingerprint/revision checks and idempotency key. A synchronous save lock prevents
  concurrent submissions; a failed request retains its key for an unchanged retry.
- Recipe details display basis-aware calories independently of unrelated macro
  availability. The screenshot's Antipasto recipe shows **620 kcal per serving**
  with **Source-reported; requires review**. It remains unavailable for logging.
  Recipe yield and source whole-recipe nutrition remain explicitly labelled.
  Browse summaries without enough evidence remain unavailable, with no per-row
  detail-fetch fanout. No new browse API or database migration was needed.

## Verification evidence and limits

- All 117 frontend unit/component tests passed, including 21 new calorie boundary
  cases, six automatic-preview concurrency/error tests and two nested-dialog event
  regressions. The calorie test was
  introduced before its resolver and initially failed for the missing module.
- Frontend lint, TypeScript checking and the Docker production web build passed.
- The final fixture browser run passed **60 desktop/mobile variants** across
  UI22, catalog, customization, workspace, meal pages and seven follow-up journeys.
  Two additional cancel-before-clock-lookup variants passed, bringing the distinct
  fixture total to **62**. Tests include nested filters, past date/slot, long titles,
  search failure recovery, stale previews and unchanged save retry identity.
- Managed-development real Auth/API checks passed **34 checks**, including Pantry
  Raid at 1, 1.5 and 2 servings against an independent Decimal oracle, reviewed
  saving, idempotent retries, ownership and planned/eaten/cancelled consumption.
  Both disposable owners were deleted successfully. Performance sampling was
  deliberately disabled; this run makes no new latency-distribution claim.
- A real browser against the rebuilt app on port 3001 passed source-only calorie
  display, Home modal cancellation, Search modal portion preview and Eaten save,
  matching Home/Meal Log/Nutrition totals, one-row picker at 320/390/768/1440px,
  and logout. Its disposable owner was deleted and its private credential fixture
  removed. The Meal Log shows the same saved meal in its slot and general list;
  the browser verifies these links resolve to one distinct meal identity.

Private evidence is under ignored `.cache/ui-refresh/followup/`: fixture reports,
real API receipts, production-browser results/screenshots and web build log.
The raw database portion function retains more decimal places than the application
preview/save contract, which rounds to three decimal places. UI values round only
for display. Prior read-only SQL observations are separate investigation evidence.

## Corrected attempts

The first follow-up browser run passed 22 of 24 variants. The status select's label
included option text, so an explicit accessible label was added. A fixture assertion
was changed from strict floating-point equality to a numerical tolerance; actual
API checks use an independent three-decimal Decimal oracle. Corrected journeys
passed in the subsequent 42-variant run. The legacy canonical catalog fixture also
needed an explicit disabled discovery capability instead of an unrelated status
outage. No production fallback was weakened to accommodate that fixture.

The first production-browser attempt stopped on a strict locator matching the same
meal in both the slot and general list. The assertion was scoped to the slot and
additionally checks one distinct meal link identity. The corrected real run passed;
all attempts cleaned their disposable owners and removed credential fixtures.
A post-dialog-fix production attempt exceeded the picker assertion's five-second
wait; the cloud-backed picker now uses the same explicit 30-second allowance as
Home in this test. The final production run passed. The timed-out receipt is
retained as `slow-picker-live-browser.json`; no latency claim is inferred from
this functional retest.

The expanded picker run reproduced nested filter close/cancel events reaching the
parent dialog, plus duplicate close callbacks. Two failing component tests were
added first; dialog handlers now check event ownership and notify once. A date
locator was narrowed to distinguish Local day from Copy to local day. Fixture and
live Playwright output directories were separated after simultaneous runs caused
artifact collisions; generated test output is excluded from ESLint traversal.
A separate close/reopen check covers cancelling before the initial clock lookup
returns; restored catalog drafts with an empty time now initialize it again.

## Documentation and delivery boundary

Plans 00/01/03/04/08/22, root/testing navigation, responsive architecture, the test catalog, follow-up ledger and this report describe
the correction. Plans 00/01 provide current status; Plan 03 covers UX; Plan 04
records shared preview/save architecture; Plan 08 preserves evidence/admission
boundaries. Original milestones, scientific/model strategy, schema and data
admission are unchanged. The original 78-case ledger remains 12 PASS / 66 PARTIAL;
these follow-ups do not close its manual/provider/public-release gaps.

Only the local web service was rebuilt/recreated. The existing API remains healthy
on 8000 and the updated app on 3001. No public deployment, push, source activation,
catalog rewrite, new infrastructure or paid model/provider call occurred. Source,
canonical releases and original account records were not targets of test writes.
The follow-up implementation initially used direct source review because its
Graphify wrapper was blocked by shell execution policy. At the subsequent
user-requested commit/graph checkpoint, the local code-only refresh succeeded
with a process-only override (4,645 nodes / 10,558 edges / 364 communities).
No external semantic backend was enabled; 28 SQL AST omissions remain explicit.

All twelve follow-up case rows are PASS for their defined automated development
variants. The [ledger](../testing/figma-ui-followup-results.json) preserves their
observations independently from the original partial acceptance.
