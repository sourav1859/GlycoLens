"use client";
import Link from "next/link";
import { formatAccountTime } from "../../lib/account-time";
import { displayNutrient } from "../../lib/meal-facts";
import { ComparisonChart } from "./ComparisonChart";
import { comparisonReason,contextLabels,orderedVariants,type SavedComparison } from "./contracts";
const nutrientLabels:Record<string,string>={calories:"Calories",carbs_g:"Carbs",protein_g:"Protein",fat_g:"Fat",fiber_g:"Fibre"};

export function ComparisonView({request,zone,onNavigate}:{request:SavedComparison;zone:string;onNavigate?:()=>void}){
 return <section aria-label="Saved context comparison"><h2>Saved input comparison</h2><p role="status">Comparison status: {request.state}.</p><Link className="button secondary" href={`/demo/context-comparisons/${request.id}`} onClick={onNavigate}>Open saved comparison</Link>
  <p className="notice-panel">Virtual-patient research. Added inputs may leave the curve unchanged or worsen accuracy. This comparison does not establish your personal meal response.</p>
  {request.groups.map(group=>{const ids=request.links.filter(l=>l.group_id===group.id).map(l=>l.variant_id);const variants=orderedVariants(request.variants.filter(v=>ids.includes(v.id)));return <section key={group.id} className="comparison-group"><h3>Meal scenario {group.ordinal+1}</h3><p>Account timezone: {zone}. Origin: {formatAccountTime(group.input.origin,zone)}.</p>
   <details><summary>Review associated saved meals</summary><ul>{group.input.meals.map(m=><li key={m.id}><strong>{m.name}</strong> · {m.meal_type??"meal"} · revision {m.revision}<p>{formatAccountTime(m.consumed_at??m.recorded_at,zone)} · {displayNutrient(m.carbs_g)} g carbohydrate</p></li>)}</ul></details>
   <dl className="nutrition-totals">{Object.keys(nutrientLabels).map(field=><div key={field}><dt>{nutrientLabels[field]}</dt><dd>{displayNutrient(group.input.totals[field])} {field==="calories"?"kcal":"g"}</dd></div>)}</dl><p className="small">Calories are displayed nutrition information, not a model input.</p>
   <ul>{variants.map(v=><li key={v.id}><strong>{contextLabels[v.definition.context]} · {v.definition.option}</strong>: {v.state}{(v.error_code??v.definition.reason)&&` · ${comparisonReason(v.error_code??v.definition.reason??"")}`}<p className="small">{v.definition.feature_inputs.join(", ")} · {v.definition.identity.history_samples??"unavailable"} history samples · {v.definition.identity.experiment}</p></li>)}</ul>
   <ComparisonChart key={`${request.id}:${group.id}`} variants={variants} zone={zone}/>
  </section>;})}
  <p>No matching observed outcome is attached. Accuracy has not been measured for these scenarios.</p>
 </section>;
}
