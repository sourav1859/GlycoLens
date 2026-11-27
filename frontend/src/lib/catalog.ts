import { nutrientFields, type Nutrient } from "./meal-facts";
export type CatalogKind = "recipe" | "ingredient" | "product";
export type CatalogEntry = {kind:CatalogKind; source_id:string; name:string; basis:"per_100g"|"per_recipe"|"per_serving"; basis_grams:string|null; yield_servings:string|null; fingerprint:string; nutrients:Record<Nutrient,string>; attribution?:{source:string;url:string|null}; instructions?:string|string[]; components?:{source_id:string;grams:string;is_optional:boolean}[]};
export type CatalogResult={release_id:string;kind:CatalogKind;source_id:string;entry:CatalogEntry};
export type CatalogDraft={release_id:string;entry:CatalogEntry;amount:string;unit:"g"|"servings"};
export type CatalogSnapshot={release_id:string;entity_type:CatalogKind;source_id:string;entry_fingerprint:string;entry:CatalogEntry;amount:number;unit:"g"|"servings";customization_group?:number};
export function isCatalogEntry(value:unknown):value is CatalogEntry {
 if(!value||typeof value!=="object")return false;
 const e=value as CatalogEntry;
 return ["recipe","ingredient","product"].includes(e.kind)&&typeof e.source_id==="string"&&typeof e.name==="string"&&typeof e.fingerprint==="string"&&/^[0-9a-f]{64}$/.test(e.fingerprint)&&["per_100g","per_recipe","per_serving"].includes(e.basis)&&nutrientFields.every(n=>typeof e.nutrients?.[n]==="string"&&Number.isFinite(Number(e.nutrients[n]))&&Number(e.nutrients[n])>=0)&&(e.basis!=="per_100g"||Number(e.basis_grams)===100)&&(e.basis!=="per_recipe"||Number.isFinite(Number(e.yield_servings))&&Number(e.yield_servings)>0);
}
export function isCatalogResult(value:unknown):value is CatalogResult {
 const row=value as CatalogResult|null;
 return !!row&&typeof row.release_id==="string"&&isCatalogEntry(row.entry)&&row.kind===row.entry.kind&&row.source_id===row.entry.source_id;
}
export function catalogItem(draft:CatalogDraft) {
 return {kind:"catalog",release_id:draft.release_id,entity_type:draft.entry.kind,source_id:draft.entry.source_id,entry_fingerprint:draft.entry.fingerprint,amount:draft.amount,unit:draft.unit};
}
export function catalogDraft(row:CatalogResult):CatalogDraft {
 return {release_id:row.release_id,entry:row.entry,amount:row.entry.basis==="per_100g"?"100":"1",unit:row.entry.basis==="per_100g"?"g":"servings"};
}
