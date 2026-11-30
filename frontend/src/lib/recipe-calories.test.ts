import {describe,it,expect} from "vitest";
import {recipeCalories} from "./recipe-calories";
import type {DiscoveryDetail} from "./discovery";
const source=(calories:unknown,basis="per_serving",servings:unknown="1")=>({canonical:null,reported_nutrition:{calories},reported_basis:basis,servings,reason_codes:["SOURCE_REQUIRES_REVIEW"]}) as DiscoveryDetail;
describe("recipe calorie display preserves basis and provenance",()=>{
 it("shows source-only per-serving calories without enabling meal logging",()=>{expect(recipeCalories(source("620"))).toMatchObject({value:620,source:"reported"});});
 it("divides whole recipes once and never divides per-serving values",()=>{expect(recipeCalories(source("800","per_recipe","4")).value).toBe(200);expect(recipeCalories(source("200","per_serving","4")).value).toBe(200);});
 it("prefers canonical calories independently of absent macro facts",()=>{const d={...source("620"),canonical:{entry:{basis:"per_recipe",yield_servings:"4",nutrients:{calories:"800",fiber_g:null}}}} as unknown as DiscoveryDetail;expect(recipeCalories(d)).toMatchObject({value:200,source:"canonical"});});
 it.each([null,undefined,""," ","no",NaN,Infinity,-1,"-2"])("does not turn invalid calories %s into zero",v=>{expect(recipeCalories(source(v)).value).toBeNull();});
 it.each(["0",0])("keeps an explicit numeric zero %s",v=>{expect(recipeCalories(source(v)).value).toBe(0);});
 it.each([null,"",0,-1,"NaN","Infinity"])("rejects an invalid whole recipe yield %s",v=>{expect(recipeCalories(source("800","per_recipe",v)).value).toBeNull();});
 it("does not infer basis from a yield of one or from per-100g facts",()=>{expect(recipeCalories(source("620","unknown")).value).toBeNull();expect(recipeCalories(source("620","per_100g")).value).toBeNull();});
});
