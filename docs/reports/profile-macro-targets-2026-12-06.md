# Profile macro targets — December 6, 2026

The user requested automatic calorie-based macro targets and editable Profile
values. [ADR 0037](../decisions/0037-adult-macro-reference-overlay.md) records the
reference policy, custom priority and retained data boundaries. Previous calorie
and meal-action work remains present and uncommitted.

## Reference and calculation

Verified the current [Health Canada DRI reference tables](https://www.canada.ca/en/health-canada/services/food-nutrition/healthy-eating/dietary-reference-intakes/tables/reference-values-macronutrients.html).
Adult AMDR ranges are 45–65% carbohydrate, 10–35% protein and 20–35% fat; fibre
reference density is 14 g/1,000 kcal. The app explicitly describes 50%/20%/30% as
one adult example within those ranges, not a mandatory standard, personalised
recommendation or diabetes meal plan. Fibre is separate from macro energy share.

At 2,200 kcal the example gives 275 g carbohydrate, 110 g protein, 73.3 g fat and
30.8 g fibre. At 2,400 kcal it gives 300/120/80/33.6 g respectively. The calorie
goal remains explicitly chosen by the user; no body metrics or calorie estimate
are introduced. References are rounded to 0.1 g and absent for invalid, missing
or unrepresentably small calorie values.

## Implementation

- Profile expands the existing card to calories, carbohydrate, protein, fat and
  fibre. The shared Nutrition editor also previews calculated missing targets.
  Automatic fields follow calorie edits live. Source descriptions distinguish
  calculated references, saved custom goals and unsaved custom entries.
- Personal summaries resolve the latest applicable saved goal per nutrient, then
  fill only missing gram goals with calculated references. Custom goals remain
  fixed across calorie changes, including existing saved goals from earlier dates.
- GET target reads retain exact-date `values` and saved applicable `active`, and
  add separate `references`. Derived entries never enter write-conflict baselines.
  Summary goal metadata identifies `user` or `calorie_reference`, calorie basis
  and reference-policy version. No table, migration or trusted write changes.
- Only edited nonblank values are posted. Saving calories alone keeps reference
  macros dynamic; saving grams stores a custom override. Blank means unchanged;
  removal/reset remains unavailable under the existing dated target contract.
- Daily macro progress shows gram targets and source labels. Existing missing-fact
  handling and capped drawing/uncapped text percentages remain intact. Legacy
  personal Nutrition labels also identify references.
- Historical computed references use the selected day's calorie goal; a future
  calorie goal cannot affect earlier days. These references do not claim past
  user acceptance of macro goals. Stored history is never rewritten.
- The overlay is personal-only. Simulation intake, immutable meals/forecasts,
  model admission and forecast inputs are unchanged. Existing owner-scoped target
  invalidation, retry/conflict protection and cross-tab draft preservation remain.

## Requirement-to-check mapping

| Requirement | Evidence |
|---|---|
| Correct example / fibre density | Pure backend and frontend oracle cases at 2,000/2,200/2,400 kcal |
| Dynamic Profile preview | Component and browser: change calories and inspect gram inputs |
| Reference stays dynamic after save | Browser: calorie-only POST, reload, then personal macro progress |
| Custom editing | Component/browser: save custom grams and retain them after calorie change |
| Derived values not stored as overrides | Component/browser: POST contains only edited calorie or gram rows |
| Custom/derived provenance | Resolver metadata and visible Profile/summary labels |
| Historical/future dates | Resolver and existing dated browser journeys; earlier day keeps earlier reference |
| Personal/simulation boundary | Actual summary function with offline source/database mocks |
| Invalid/unknown inputs | Pure calculation tests; existing incomplete-nutrition progress tests |
| Retry, conflicts, pending and scope exit | Existing target component/browser regressions retained |
| Cross-tab and responsive behavior | Existing Profile browser cases plus macro-card desktop/mobile screenshots |

Final local validation on December 6:

- `pnpm frontend:check`: lint, 327 tests in 47 files, typecheck and production
  build passed. The existing nonfatal jsdom navigation warning remains.
- Target/UI-refresh/workspace/Home offline backend suite: 25 tests passed;
  the existing Starlette/httpx deprecation warning remains.
- Focused Profile/Nutrition desktop/mobile browser suite: 32 passed.
- Complete configured related app regression: 148 browser checks passed, including
  existing Forecasts, meal actions, Dexcom and workspace/tablet coverage.
- Rebuilt and installed local API/web images after verifying ports 8000/3001;
  both containers are healthy. All 18 Profile cases passed against the installed
  web. The installed API also passed an offline mocked-read contract check for
  the four 2,200-kcal reference values. No managed user goals were written.
- Inspected macro-card mobile and desktop captures; existing geometry checks
  cover 320/390/768/1280. Tracked/new-file whitespace and high-confidence
  credential-pattern checks passed.

Initial reference tests failed before the missing implementation existed. An input
source description was kept out of its accessible name using an explicit label;
the final component tests cover exact field names. An early browser expectation
was corrected to the calendar fixture's actual 20 g carbohydrate intake, keeping
the expected reference target unchanged.

Ignored local evidence under `.cache/forecast-workspace/` includes
`macro-targets-frontend-check.log`, `macro-targets-backend.log`,
`macro-targets-browser.log`, `macro-targets-browser-regression.log`,
`macro-targets-installed.log`, `macro-targets-installed-api.log`,
`macro-targets-docker-build.log` and `profile-macro-targets-{desktop,mobile}.png`.

Fixtures are authored synthetic records; database/Auth/browser calls are mocked
or intercepted. No managed account goals are modified by tests. Hosted persistence,
physical devices, new human assistive-technology acceptance and clinical nutrition
validation are not inferred. Earlier acceptance ledgers stay qualified.

Documentation reviewed/updated: planning 00/01, 03, 04, 08, 17 and 22, architecture,
testing navigation and README. Workspace/forecast plans 19/23/27 keep their existing
contracts; no source admission or forecast behavior changes. Earlier calorie-only
reports remain dated evidence; this report supersedes their no-derived-macro UI.

Sources: [backend resolver](../../backend/app/services/nutrition/targets.py),
[backend checks](../../backend/tests/test_macro_targets.py),
[live calculation](../../frontend/src/features/nutrition/macro-reference.ts),
[editor](../../frontend/src/features/nutrition/TargetEditor.tsx),
[browser cases](../../frontend/e2e/profile-targets.spec.ts).
