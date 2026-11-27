import { expect,it } from "vitest";
import { customizedItem, limitationText, reportedBasisText, nutrientIssueText } from "./discovery";
import type { CatalogEntry } from "./catalog";

it("submits unscaled batch grams so the server applies servings once",()=>{
 const draft={release_id:"synthetic-release",entry:{source_id:"synthetic-source",fingerprint:"a".repeat(64)} as CatalogEntry,batch_yield:"4",consumed_servings:"1.5",components:[{line:0,source_id:"synthetic-ingredient",grams:"40",included:true,name:"Synthetic name"}]};
 const item=customizedItem(draft);expect(item.components[0].grams).toBe("40");expect(item.components[0]).not.toHaveProperty("name");expect(item).not.toHaveProperty("calories");
});
it('states the gram serving instead of an unspecified serving',()=>{
 expect(reportedBasisText({reported_basis:'per_serving',serving_size_g:'28.0',servings:null,reason_codes:[]})).toBe('per 28 g serving');
 expect(reportedBasisText({reported_basis:'per_serving',serving_size_g:'283',servings:null,reason_codes:['SERVING_LABEL_CONFLICT']})).toContain('serving weights disagree');
});
it('identifies missing fiber support without silently approving a displayed zero',()=>{
 expect(nutrientIssueText({nutrient:'fiber_g',reason:'missing'})).toBe('Fiber: no supporting source nutrition entry. The displayed source value is unconfirmed.');
 expect(limitationText(['FACT_AUTHORITY_AMBIGUOUS'])[0]).toMatch(/supporting/i);
 expect(limitationText(['SERVING_LABEL_CONFLICT'])[0]).toMatch(/serving/);
});
it("keeps barcode restrictions separate from nutrition restrictions",()=>{
 expect(limitationText(["INVALID_GTIN"])).toEqual(["Barcode lookup is unavailable; search by name."]);
 expect(limitationText(["COMPOSITION_NOT_ADMITTED"])[0]).toMatch(/customization/);
});
