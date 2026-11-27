import { describe,it,expect } from "vitest";
import { catalogDraft,catalogItem,isCatalogEntry,isCatalogResult,type CatalogResult } from "./catalog";
const entry={kind:"recipe" as const,source_id:"00000000-0000-4000-8000-000000000001",name:"Synthetic",basis:"per_recipe" as const,basis_grams:null,yield_servings:"4",fingerprint:"a".repeat(64),nutrients:{calories:"800",carbs_g:"100",protein_g:"40",fat_g:"20",fiber_g:"10"}};
const row:CatalogResult={release_id:"00000000-0000-4000-8000-000000000002",kind:"recipe",source_id:entry.source_id,entry};
describe("catalog boundary",()=>{
 it("keeps recipe portions as servings without grams",()=>{const item=catalogItem(catalogDraft(row));expect(item.amount).toBe("1");expect(item.unit).toBe("servings");expect(item).not.toHaveProperty("grams");});
 it("uses grams only for a valid 100g basis",()=>{const product={...entry,kind:"product" as const,basis:"per_100g" as const,basis_grams:"100",yield_servings:null};expect(catalogDraft({...row,kind:"product",entry:product}).unit).toBe("g");expect(isCatalogEntry({...product,basis_grams:"0"})).toBe(false);});
 it("rejects nonfinite nutrients and invalid yields",()=>{expect(isCatalogEntry({...entry,nutrients:{...entry.nutrients,calories:"Infinity"}})).toBe(false);expect(isCatalogEntry({...entry,yield_servings:"NaN"})).toBe(false);expect(isCatalogEntry({...entry,yield_servings:null})).toBe(false);});
 it("requires response identity to match its entry",()=>{expect(isCatalogResult(row)).toBe(true);expect(isCatalogResult({...row,kind:"ingredient"})).toBe(false);expect(isCatalogResult({...row,source_id:"changed"})).toBe(false);});
});
