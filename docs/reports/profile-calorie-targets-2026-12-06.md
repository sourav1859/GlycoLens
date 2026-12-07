# Profile calorie targets — December 6, 2026

The user approved the proposed Profile calorie-target implementation after a
source/API/storage review. Scope: make existing dated nutrition goals accessible
from Profile, offer an explicit 2,000 kcal reference preset, show inherited active
targets, and refresh personal summaries after a confirmed save. Earlier meal-log
Edit/Delete changes remain present and uncommitted; this work does not replace them.

## Product behavior and evidence

The [FDA reference](https://www.fda.gov/food/nutrition-facts-label/calories-nutrition-facts-label)
uses 2,000 kcal/day for general guidance and states that individual calorie needs
vary. 2,200 kcal is accepted as a user's own choice, not described as a universal
standard. Profile offers **Use 2,000 kcal reference**; this fills the input without
writing a target. Only **Save target** persists the chosen value. No goal is silently
created for new or existing users, and no body metrics or calculated prescription
are introduced. Existing "no default calorie prescription" decisions still apply.

The UI-refresh Profile page now includes a Daily calorie target card with saved
value/effective date, editable kcal/day input, account-local effective date,
reference explanation/source link, save/reload progress, and recovery messages.
The existing Nutrition editor shares the same component. Empty calorie summaries
link to `/profile#calorie-target`. Daily drawing/math and missing-fact treatment
are unchanged; targets do not alter meal nutrition facts or forecast model inputs.

## API and persistence

GET `/api/v1/nutrition/targets?day=YYYY-MM-DD` preserves `values` as the exact-date
write-conflict baseline and adds `active` as the latest applicable value per
nutrient, including effective date. This prevents an inherited active target from
appearing blank, without sending inherited values as an incorrect same-date
expected baseline. The GET rejects days outside 1970–2100 and remains behind the
existing UI-refresh capability and authenticated owned reads.

POST and the existing `app_set_nutrition_goals` trusted RPC are unchanged. Saves
submit only edited, nonblank nutrient values and the full exact-date baseline.
Profile writes calories only, preserving other nutrients. Existing finite positive
values up to 10,000 and paired kcal/g units remain technical bounds, not dietary
recommendations. Dates start today or later in the confirmed account timezone;
historical dates are read-only and future targets do not apply early. Blank fields
leave values unchanged; disabling/removing targets remains outside this increment.

Retries after an unavailable/unconfirmed response retain the request key. A 409
blocks resubmission until reload and review. Pending saves lock the date and form
controls. Scope exit suppresses obsolete view callbacks; a confirmed save can still
publish owner-scoped invalidation. Owner/timezone and date changes remount private
form state. No schema migration, new preference column, dependency, model change,
provider call or cloud configuration is introduced.

## Refresh behavior

A dedicated owner-keyed channel/event carries only kind/owner/tab-origin metadata,
never target values or meal facts. Personal Home, Meal log and Nutrition summaries
re-read after matching changes and browser focus. Profile/Nutrition editors reload
when clean; dirty editors retain unsaved values and require explicit reload before
another save when another tab or focus revalidation may have changed the baseline.
This avoids silently overwriting edits. Foreign-owner notifications are ignored;
personal totals never borrow simulation intake. Native forecast selections are not
invalidated merely because a display goal changed.

## Requirement-to-validation mapping

| Requirement | Check |
|---|---|
| No automatic goal / explicit reference | Component and browser: opening Profile and choosing reference produce no POST |
| Custom target persists | Browser: save 2,200, reload Profile, inspect Home/Meal log/Nutrition |
| Older active target is displayed | API/unit/browser: inherited 2,000 with earlier effective date |
| Exact-date concurrency baseline | API and component: inherited calorie value excluded, same-date protein retained |
| Calories-only editing | Component/browser: one calorie row posted; protein goal remains unchanged |
| Historical/future semantics | Browser: yesterday retains 2,000; future 2,400 does not change today; history read-only |
| Retry/conflict recovery | Component/browser: same key/body retry; stale save blocked until authoritative reload |
| Pending/scope exit | Component: locked date/buttons, no late callback, scoped invalidation after confirmed write |
| Cross-tab refresh | Browser: real second tab saves; first meal-log ring updates |
| Unsaved work protected | Browser: foreign-tab save leaves draft value intact and requests reload |
| Owner/privacy boundary | Notification component test: ignore foreign owner; metadata contains no nutrition facts |
| Responsive usability | Browser geometry at 320/390/768/1280; mobile screenshot inspection |
| Existing nutrition/lifecycle | Existing UI-refresh browser journeys and frontend/backend regression checks |

Final validation on December 6:

- `pnpm frontend:check`: lint, 316 tests in 46 files, typecheck and production
  build passed. Existing nonfatal jsdom document-navigation output remains.
- Offline target/UI-refresh/workspace/Home contracts: 20 backend tests passed;
  the existing Starlette/httpx deprecation warning is unchanged.
- Focused Profile/Nutrition journeys: 28 desktop/mobile browser checks passed.
- Complete configured related regression: 144 browser checks passed, including
  existing Forecasts, meal actions, Dexcom, source separation and tablet cases.
- Rebuilt local API and web images; guarded install kept ports 8000/3001.
  Both containers are healthy. All 14 Profile browser cases passed again against
  the installed web. An offline mocked-read check inside the installed API image
  confirmed the additive target contract. No managed account target was written.
- Inspected the mobile Profile screenshot; geometry checks cover 320, 390, 768
  and 1280 pixels. Whitespace and high-confidence credential-pattern checks passed.

The initial API/component tests failed on absent active-goal/Profile behavior and
passed after implementation. An early browser assertion was narrowed to the card
because Next also supplies a route-announcer alert. A test-only missing method call
was fixed after typecheck; the final checks above include the correction.

Ignored local evidence is under `.cache/forecast-workspace/`: `calorie-targets-frontend-check.log`,
`calorie-targets-backend.log`, `calorie-targets-browser.log`,
`calorie-targets-browser-regression.log`, `calorie-targets-installed.log`,
`calorie-targets-installed-api.log`, `calorie-targets-docker-build.log` and
`profile-calorie-target-mobile.png`.

All new fixtures are authored synthetic records with intercepted API/Auth responses or
offline database mocks. They do not mutate managed user data, call paid/provider
services or establish hosted persistence, clinical, human screen-reader or physical
device acceptance. Earlier scientific and acceptance ledgers remain qualified.

## Documentation review

Updated planning 00/01 (navigation/status), 03 (Profile flow), 04 (additive read API),
08 (reference wording/privacy), 17 (delivery), and 22 (target-editor behavior), plus
architecture/testing navigation and README. Plans 19/23/27 were reviewed for
workspace and forecast effects; their contracts do not change, so no new sections
were added. Existing effective-date and optional-target decisions are preserved;
no new architecture ADR is necessary for this additive UI/read projection.

Rollback is an application-image/code rollback only: existing goal rows remain
valid for the previous Nutrition editor and require no schema rollback. The new
GET field is additive; the exact-date `values` write baseline remains compatible.

Sources: [shared editor](../../frontend/src/features/nutrition/TargetEditor.tsx),
[notification hook](../../frontend/src/features/nutrition/target-changes.ts),
[API](../../backend/app/api/nutrition.py),
[API tests](../../backend/tests/test_profile_calorie_targets.py),
[browser journeys](../../frontend/e2e/profile-targets.spec.ts).
