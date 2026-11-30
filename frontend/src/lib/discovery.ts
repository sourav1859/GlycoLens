import { nutrientFields, type Nutrient } from "./meal-facts";
import { isCatalogResult, type CatalogEntry, type CatalogKind, type CatalogResult } from "./catalog";

export type DiscoverySummary = {kind:CatalogKind;source_id:string;name:string;can_log:boolean;can_customize_draft:boolean;can_lookup_barcode:boolean;reason_codes:string[];image_url?:string|null;brand?:string|null;total_minutes?:number|null;difficulty?:string|null;meal_type?:string|null;display_basis?:string|null;display_nutrition?:Record<Nutrient,number|null>|null};
export type DiscoveryDetail = DiscoverySummary & {discovery_release_id:string;snapshot_id:string;brand:string|null;description:string|null;instructions:string|string[]|null;source_url:string|null;source_label:string;reported_nutrition:Record<Nutrient,string|null>;reported_basis:string|null;servings:string|null;serving_size_g:string|null;details?:Record<string,string|string[]>;canonical:CatalogResult|null;nutrition_issues?:NutrientIssue[]};
export type CustomComponentDraft = {line:number;source_id:string;grams:string;included:boolean;name?:string};
export type NutrientIssue = {nutrient:Nutrient;reason:"missing"|"ambiguous"|"basis"|"unit"|"value"};
export type CustomizedDraft = {release_id:string;entry:CatalogEntry;batch_yield:string;consumed_servings:string;components:CustomComponentDraft[]};
export type CustomizationSnapshot = {kind:"customized_recipe";release_id:string;source_id:string;entry_fingerprint:string;batch_yield:number;consumed_servings:number;parent_entry:CatalogEntry;components:{line:number;source_id:string;grams:number;included:boolean;name?:string}[]};

export function servingFacts(entry:CatalogEntry){
 const divisor=entry.basis==="per_recipe"?Number(entry.yield_servings):entry.basis==="per_serving"?1:NaN;
 if(!Number.isFinite(divisor)||divisor<=0||nutrientFields.some(n=>!Number.isFinite(Number(entry.nutrients[n]))||Number(entry.nutrients[n])<0))return null;
 return Object.fromEntries(nutrientFields.map(n=>[n,Number(entry.nutrients[n])/divisor])) as Record<Nutrient,number>;
}

export function isDiscoverySummary(value:unknown):value is DiscoverySummary {
 const r=value as DiscoverySummary|null;
 return !!r&&["recipe","ingredient","product"].includes(r.kind)&&typeof r.source_id==="string"&&typeof r.name==="string"&&[r.can_log,r.can_customize_draft,r.can_lookup_barcode].every(v=>typeof v==="boolean")&&Array.isArray(r.reason_codes)&&r.reason_codes.every(v=>typeof v==="string");
}
export function isDiscoveryDetail(value:unknown):value is DiscoveryDetail {
 const r=value as DiscoveryDetail|null;
 return isDiscoverySummary(r)&&typeof r.discovery_release_id==="string"&&typeof r.snapshot_id==="string"&&!!r.reported_nutrition&&nutrientFields.every(n=>r.reported_nutrition[n]===null||typeof r.reported_nutrition[n]==="string")&&(r.nutrition_issues===undefined||(Array.isArray(r.nutrition_issues)&&r.nutrition_issues.every(i=>!!i&&nutrientFields.includes(i.nutrient)&&["missing","ambiguous","basis","unit","value"].includes(i.reason))))&&(r.canonical===null||isCatalogResult(r.canonical))&&r.can_log===(r.canonical!==null);
}
export function customizedItem(draft:CustomizedDraft) {
 return {kind:"customized_recipe",release_id:draft.release_id,source_id:draft.entry.source_id,entry_fingerprint:draft.entry.fingerprint,batch_yield:draft.batch_yield,consumed_servings:draft.consumed_servings,components:draft.components.map(({line,source_id,grams,included})=>({line,source_id,grams,included}))};
}
export function customizationDraft(snapshot:CustomizationSnapshot):CustomizedDraft {
 return {release_id:snapshot.release_id,entry:snapshot.parent_entry,batch_yield:String(snapshot.batch_yield),consumed_servings:String(snapshot.consumed_servings),components:snapshot.components.map(c=>({...c,grams:String(c.grams)}))};
}
export function limitationText(codes:string[]) {
 const messages=new Set<string>();
 for(const code of codes){
  if(code==="INVALID_GTIN")messages.add("Barcode lookup is unavailable; search by name.");
  else if(code.startsWith("COMPOSITION")||code.startsWith("COMPONENT")||code==="TOO_MANY_COMPONENTS")messages.add("Ingredient customization is unavailable with the current component data.");
  else if(code==="NUTRIENT_MISSING")messages.add("Some source nutrients are unknown.");
  else if(code==="GENERATED_LINEAGE"||code==="SOURCE_REQUIRES_REVIEW")messages.add("The source includes estimated or generated nutrition requiring review.");
  else if(code==="SERVING_MASS_INVALID")messages.add("A usable gram serving weight is missing.");
  else if(code==="FACT_AUTHORITY_AMBIGUOUS")messages.add("Supporting source nutrition entries are missing or ambiguous; review the nutrient details below.");
  else if(code==="SERVING_LABEL_CONFLICT")messages.add("The source serving label and numeric gram serving weight disagree. Meal logging needs source review.");
  else messages.add("Source nutrition or portion information needs review before calculation.");
 }
 return [...messages];
}

export function reportedBasisText(detail:Pick<DiscoveryDetail,"reported_basis"|"serving_size_g"|"servings"|"reason_codes">) {
 if(detail.reported_basis==="per_recipe")return `for the whole recipe; yield ${detail.servings??"unknown"} servings`;
 if(detail.reported_basis==="per_100g")return "per 100 g";
 if(detail.reported_basis!=="per_serving")return "with an unresolved basis";
 if(detail.reason_codes.includes("SERVING_LABEL_CONFLICT"))return "per source serving; serving weights disagree";
 const grams=detail.serving_size_g===null?NaN:Number(detail.serving_size_g);
 return Number.isFinite(grams)&&grams>0?`per ${grams} g serving`:"per serving; gram weight unknown";
}

export function nutrientIssueText(issue:NutrientIssue) {
 const name:Record<Nutrient,string>={calories:"Calories",carbs_g:"Carbohydrate",protein_g:"Protein",fat_g:"Fat",fiber_g:"Fiber"};
 const reasons={missing:"no supporting source nutrition entry",ambiguous:"multiple supporting source nutrition entries",basis:"the supporting entry has a different nutrition basis",unit:"the supporting entry has an unsupported unit",value:"the summary and supporting source value disagree"};
 return `${name[issue.nutrient]}: ${reasons[issue.reason]}. The displayed source value is unconfirmed.`;
}
