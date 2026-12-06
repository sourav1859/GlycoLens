export const COMPARISON_BASE = "/research/context-comparisons";
export const levels = ["C0", "C1", "C2", "C3"] as const;
export type Level = typeof levels[number];
export const contextLabels: Record<Level,string> = {
  C0:"C0 · Glucose only", C1:"C1 · Add recorded insulin",
  C2:"C2 · Add carbohydrates", C3:"C3 · Add protein, fat and fibre",
};
export function comparisonReason(code:string):string{
 const messages:Record<string,string>={
  COMBINED_ORIGIN_MISMATCH:"These simulation meals have different start times. Choose independent forecasts.",
  MIXED_SOURCE:"Choose the simulation source these meals belong to. A different source cannot replace their original glucose context.",
  VIRTUAL_SOURCE_REQUIRED:"Choose a virtual simulation or replay source for this comparison. Dexcom remains a separate CGM-only trend.",
  COMPARISON_VARIANT_LIMIT:"This selection needs more than eight unique computations. Select fewer independent meals or input levels.",
  PREPARE_REVIEWED_48_HOUR_SOURCE:"This LightGBM diagnostic needs the reviewed 48-hour simulation and its 24-hour glucose history.",
  C3_UNSUPPORTED_BY_FROZEN_EVENT_WEIGHTS:"These frozen LightGBM weights have no protein, fat or fibre predictors. Use C0–C2 for this diagnostic.",
  NO_ADMITTED_CONTEXT_PROFILE_ARTIFACTS:"New context-specific models still need qualified data, independent evaluation and verified artifacts.",
  FROZEN_LIGHTGBM_DIAGNOSTIC_NOT_ADMITTED:"The frozen LightGBM diagnostic is not enabled for this pilot.",
  INSUFFICIENT_GLUCOSE_HISTORY:"A complete two-hour glucose history is missing at this start time.",
  RECORDED_INSULIN_UNAVAILABLE:"No recorded insulin is available at this origin. C1–C3 cannot be reviewed.",
  VERIFIED_MODEL_CONTEXT_UNAVAILABLE:"Verified history or event inputs required by this model are missing. Review the source and its coverage.",
 };
 if(code.startsWith("INCOMPLETE_NUTRITION_"))return `The saved portions have unknown ${code.slice(21).toLowerCase().replace(/_g$/," ").trim()}. Review their nutrition before using this context.`;
 return messages[code]??code;
}
export type Selection = {
  meals:{meal_id:string;expected_revision:number}[]; input_workspace:"personal"|"simulation";
  source_policy:"original_simulation"|"virtual_scenario"; execution_source_id:string;
  origin?:string; mode:"combined_meal"|"independent"; confirmed_combined:boolean;
};
export type Definition={key:string;option:string;context:Level;origin:string;reason:string|null;
  identity:{experiment:string;history_samples?:number;model_id?:string;model_version?:string;interval_kind?:string};
  feature_inputs:string[];meal_inputs_used:boolean};
export type Point={minute:number;q10_mg_dl:number;q50_mg_dl:number;q90_mg_dl:number};
export type Result={schema_version:"context-comparison-1";context:Level;origin:string;unit:"mg/dL";
  interval_kind:string;history:{at:string;value:number}[];forecast:Point[];latency_ms:number;
  accuracy_status:"NO_MATCHED_OUTCOME";limitations:string[]};
export type MealSnapshot={id:string;name:string;revision:number;meal_type:string|null;recorded_at:string;consumed_at:string|null;carbs_g:number|null;nutrition_provenance?:import("../../lib/meal-facts").Meal["nutrition_provenance"]};
export type GroupInput={ordinal:number;origin:string;meals:MealSnapshot[];totals:Record<string,number|null>;variant_keys?:string[]};
export type Preview={digest:string;schema_version:"context-comparison-1";review:{timezone:string;
  source:{id:string;mode:string;clock_at:string};groups:GroupInput[];variants:Definition[];limitations:string[]}};
export type Variant={id:string;definition:Definition;state:string;error_code:string|null;attempt_count:number;response:Result|null};
export function orderedVariants(variants:Variant[]):Variant[]{return [...variants].sort((a,b)=>a.definition.option.localeCompare(b.definition.option)||levels.indexOf(a.definition.context)-levels.indexOf(b.definition.context)||a.id.localeCompare(b.id));}
export type SavedComparison={id:string;state:string;created_at:string;review:{schema_version:"context-comparison-1";timezone:string;source:{id:string;mode:string;clock_at:string};limitations:string[];selection?:{mode:string;input_workspace:string}};
  groups:{id:string;ordinal:number;input:GroupInput}[];variants:Variant[];
  links:{group_id:string;variant_id:string}[]};
export type Capabilities={schema_version:string;enabled:boolean;models:{key:string;label:string;available:boolean;reason?:string}[];limitations:string[]};

function record(v:unknown):v is Record<string,unknown>{return typeof v==="object"&&v!==null;}
function finite(v:unknown):v is number{return typeof v==="number"&&Number.isFinite(v);}
function aware(v:unknown):v is string{return typeof v==="string"&&/(Z|[+-]\d{2}:\d{2})$/.test(v)&&Number.isFinite(Date.parse(v));}
function definition(v:unknown):v is Definition{return record(v)&&typeof v.key==="string"&&typeof v.option==="string"&&levels.includes(v.context as Level)&&aware(v.origin)&&record(v.identity)&&Array.isArray(v.feature_inputs)&&v.feature_inputs.every(x=>typeof x==="string")&&typeof v.meal_inputs_used==="boolean"&&(v.reason===null||typeof v.reason==="string");}
export function isResult(v:unknown):v is Result{
  return record(v)&&v.schema_version==="context-comparison-1"&&v.unit==="mg/dL"&&levels.includes(v.context as Level)&&aware(v.origin)&&
    v.accuracy_status==="NO_MATCHED_OUTCOME"&&typeof v.interval_kind==="string"&&finite(v.latency_ms)&&v.latency_ms>=0&&
    Array.isArray(v.limitations)&&v.limitations.every(x=>typeof x==="string")&&Array.isArray(v.history)&&[24,288].includes(v.history.length)&&
    v.history.every((p,i)=>record(p)&&aware(p.at)&&finite(p.value)&&Date.parse(p.at)===Date.parse(v.origin as string)-(v.history as unknown[]).length*300000+(i+1)*300000)&&
    Array.isArray(v.forecast)&&v.forecast.length===24&&v.forecast.every((p,i)=>record(p)&&p.minute===(i+1)*5&&finite(p.q10_mg_dl)&&finite(p.q50_mg_dl)&&finite(p.q90_mg_dl)&&p.q10_mg_dl<=p.q50_mg_dl&&p.q50_mg_dl<=p.q90_mg_dl);
}
function strings(v:unknown):v is string[]{return Array.isArray(v)&&v.every(x=>typeof x==="string");}
function source(v:unknown):boolean{return record(v)&&typeof v.id==="string"&&typeof v.mode==="string"&&aware(v.clock_at);}
function group(v:unknown):v is GroupInput{return record(v)&&Number.isInteger(v.ordinal)&&aware(v.origin)&&record(v.totals)&&["calories","carbs_g","protein_g","fat_g","fiber_g"].every(k=>v.totals!==null&&record(v.totals)&&(v.totals[k]===null||finite(v.totals[k])))&&Array.isArray(v.meals)&&v.meals.length>0&&v.meals.every(m=>record(m)&&typeof m.id==="string"&&typeof m.name==="string"&&Number.isInteger(m.revision)&&aware(m.recorded_at)&&(m.consumed_at===null||aware(m.consumed_at))&&(m.meal_type===null||typeof m.meal_type==="string")&&(m.carbs_g===null||finite(m.carbs_g)));}
export function isPreview(v:unknown):v is Preview{return record(v)&&v.schema_version==="context-comparison-1"&&typeof v.digest==="string"&&/^[a-f0-9]{64}$/.test(v.digest)&&record(v.review)&&typeof v.review.timezone==="string"&&source(v.review.source)&&Array.isArray(v.review.groups)&&v.review.groups.every(group)&&Array.isArray(v.review.variants)&&v.review.variants.every(definition)&&strings(v.review.limitations);}
export function isSavedComparison(v:unknown):v is SavedComparison{
  if(!record(v)||typeof v.id!=="string"||typeof v.state!=="string"||!aware(v.created_at)||!record(v.review)||v.review.schema_version!=="context-comparison-1"||typeof v.review.timezone!=="string"||!source(v.review.source)||!strings(v.review.limitations)||!Array.isArray(v.groups)||!Array.isArray(v.variants)||!Array.isArray(v.links))return false;
  if(!v.groups.every(g=>record(g)&&typeof g.id==="string"&&Number.isInteger(g.ordinal)&&group(g.input)))return false;
  if(!v.variants.every(row=>record(row)&&typeof row.id==="string"&&definition(row.definition)&&typeof row.state==="string"&&(row.state==="SUCCEEDED"?isResult(row.response)&&row.response.context===row.definition.context&&row.response.origin===row.definition.origin:row.response===null)))return false;
  const groupIds=new Set(v.groups.map(g=>(g as Record<string,unknown>).id)),variantIds=new Set(v.variants.map(r=>(r as Record<string,unknown>).id));
  return v.links.every(link=>record(link)&&groupIds.has(link.group_id)&&variantIds.has(link.variant_id));
}
