# ADR 0037: Calorie-based adult macro references with custom overrides

Date: December 6, 2026. Status: **ACCEPTED; implemented, acceptance qualified**.

The user requested dynamic macro targets based on standards plus editable Profile
values. This extends the earlier calorie-only Profile work and the earlier
no-computed-macro-target presentation in Plan 22. It does not assign a calorie goal.

The current [Health Canada DRI tables](https://www.canada.ca/en/health-canada/services/food-nutrition/healthy-eating/dietary-reference-intakes/tables/reference-values-macronutrients.html)
give adult AMDR ranges: carbohydrate 45–65%, protein 10–35%, fat 20–35% of energy.
The fibre AI basis is 14 g/1,000 kcal. These are reference ranges, not a universal
individual split or a diabetes treatment plan. The app selects an explicitly
labelled 50%/20%/30% example within those ranges and fibre density 14 g/1,000 kcal.
The exact example is an application choice, not a claim of a mandated standard.

For personal daily views, resolve the latest applicable saved calorie goal and
custom nutrient goals. Where a custom gram goal is absent, derive a reference
using calories/8 carbohydrate, calories/20 protein, calories/30 fat and
calories*0.014 fibre. Round to 0.1 g. Preserve missing inputs and suppress
unrepresentable/nonpositive results. Never overwrite or persist derived rows.
Reference responses identify source, calorie basis and policy version
`adult-50-20-30-fiber14-v1`; saved custom goals are labelled user values.

Profile and Nutrition preview the same calculation while calorie input changes.
Only edited, nonblank fields enter existing atomic trusted goal writes. Editing
and saving grams creates a fixed custom override; later calorie changes cannot
rescale it. Existing saved custom goals keep priority. Clearing a field still
means unchanged, not removal. Returning a saved custom override to automatic
calculation would require a separately defined dated reset contract; this task
does not invent deletion or null/zero target semantics.

Historical references are an explicitly computed overlay against that day's
calorie goal, not evidence the user chose a macro goal then. Existing saved goals,
meal facts, timestamps, forecasts and acceptance ledgers remain unchanged. No
automatic reference overlay is applied to simulation totals. No body metrics,
age inference, disease-specific nutrition advice or model inputs are added.

Alternatives considered: fixed label Daily Values do not scale as requested;
persisting generated numbers would lose automatic scaling and hide provenance;
a new mode table/reset schema is unnecessary for missing-goal references and
would add migration/reader complexity. Reusing existing custom goals plus a
read-only reference overlay meets the current requirement without a schema change.

Rollback restores prior application images; no schema/data rollback is needed.
Previously saved custom goals remain valid. Qualification and actual checks are
recorded in the [implementation report](../reports/profile-macro-targets-2026-12-06.md).
