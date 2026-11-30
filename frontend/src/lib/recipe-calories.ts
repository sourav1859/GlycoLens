import type {DiscoveryDetail} from "./discovery";

function nonnegative(value:unknown):number|null {
 if(value==null||typeof value!=="number"&&typeof value!=="string"||typeof value==="string"&&!value.trim())return null;
 const n=Number(value);return Number.isFinite(n)&&n>=0?n:null;
}
function perServing(value:unknown,basis:unknown,yieldServings:unknown):number|null {
 const calories=nonnegative(value);
 if(calories===null)return null;
 if(basis==="per_serving")return calories;
 const yieldValue=nonnegative(yieldServings);
 return basis==="per_recipe"&&yieldValue!==null&&yieldValue>0?calories/yieldValue:null;
}
/** Display evidence only. Never grants catalog admission or meal eligibility. */
export function recipeCalories(detail:Pick<DiscoveryDetail,"canonical"|"reported_nutrition"|"reported_basis"|"servings">) {
 const entry=detail.canonical?.entry;
 const canonical=entry?perServing(entry.nutrients.calories,entry.basis,entry.yield_servings):null;
 if(canonical!==null)return {value:canonical,source:"canonical" as const,qualifier:"Reviewed nutrition per serving"};
 const reported=perServing(detail.reported_nutrition.calories,detail.reported_basis,detail.servings);
 return {value:reported,source:"reported" as const,qualifier:reported===null?"Calories per serving unavailable: source calories or serving basis need review.":"Source-reported; requires review"};
}
