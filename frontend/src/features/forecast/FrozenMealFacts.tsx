import { displayNutrient, nutrientFields, type Meal } from "../../lib/meal-facts";

/** Read the immutable saved portion facts; never reapply servings or catalog data. */
export function FrozenMealFacts({meal}:{meal:Meal}) {
 return <details><summary>Saved portions and nutrition</summary>
  {meal.nutrition_provenance.food_snapshots.map((f,i)=><p key={`food:${i}`}>{f.name} · {f.grams} g · {f.source}</p>)}
  {(meal.nutrition_provenance.catalog_snapshots??[]).map((s,i)=><p key={`catalog:${i}`}>{s.entry.name} · {s.amount} {s.unit} · catalog release {s.release_id.slice(0,8)}</p>)}
  {(meal.nutrition_provenance.customization_snapshots??[]).map((s,i)=><p key={`custom:${i}`}>{s.parent_entry.name} (customized) · {s.consumed_servings} servings from a {s.batch_yield}-serving batch</p>)}
  <dl className="nutrition-totals">{nutrientFields.map(n=><div key={n}><dt>{n.replace("_g", "")}</dt><dd>{displayNutrient(meal[n])} {n==="calories"?"kcal":"g"}</dd></div>)}</dl>
 </details>;
}
