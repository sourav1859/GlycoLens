import { expect,test } from "vitest";
import { isPreview,isSavedComparison,orderedVariants } from "./contracts";
import { authoredPreview,succeededComparison } from "./authored-fixture";
test("validates authored saved results and authoritative input review",()=>{expect(isPreview(authoredPreview())).toBe(true);expect(isSavedComparison(succeededComparison())).toBe(true);});
test("persisted random IDs cannot scramble incremental context order",()=>{const rows=succeededComparison().variants.reverse();expect(orderedVariants(rows).map(v=>v.definition.context)).toEqual(["C0","C1","C2","C3"]);expect(rows[0].definition.context).toBe("C3");});
test.each(["context","grid","quantiles","history","unit","unknownSchema","link"])('rejects malformed saved %s before chart rendering',change=>{
 const value=succeededComparison(),result=value.variants[0].response!;
 if(change==="context")result.context="C1";
 if(change==="grid")result.forecast[0].minute=6;
 if(change==="quantiles")result.forecast[0].q10_mg_dl=200;
 if(change==="history")result.history[0].value=Infinity;
 if(change==="unit")Object.assign(result,{unit:"mmol/L"});
 if(change==="unknownSchema")Object.assign(result,{schema_version:"sandbox-3"});
 if(change==="link")value.links[0].variant_id="foreign";
 expect(isSavedComparison(value)).toBe(false);
});
test("rejects an incomplete meal snapshot or source before input review",()=>{const value=authoredPreview();Object.assign(value.review.groups[0].meals[0],{revision:undefined});expect(isPreview(value)).toBe(false);});
