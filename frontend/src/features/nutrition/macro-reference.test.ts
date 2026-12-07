import { expect,test } from "vitest";
import { macroReference } from "./macro-reference";
test.each([
 [2000,{carbs_g:250,protein_g:100,fat_g:66.7,fiber_g:28}],
 [2200,{carbs_g:275,protein_g:110,fat_g:73.3,fiber_g:30.8}],
 [2400,{carbs_g:300,protein_g:120,fat_g:80,fiber_g:33.6}],
])("reference grams for %s kcal use the adult example and fibre density",(calories,expected)=>{
 expect(macroReference(calories)).toEqual(expected);
});
test.each([undefined,NaN,Infinity,-1,0,0.001,10001])("invalid or unrepresentable calories %s produce no invented target",value=>{
 expect(macroReference(value)).toBeNull();
});
