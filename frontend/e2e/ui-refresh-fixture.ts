import {type Page} from "@playwright/test";
import {mockAccount} from "./account-fixture";
export const rid="81000000-0000-4000-8000-000000000001",sid="82000000-0000-4000-8000-000000000001",mid="83000000-0000-4000-8000-000000000001";
const nutrients={calories:"800",carbs_g:"120",protein_g:"40",fat_g:"20",fiber_g:"8"};
const entry={kind:"recipe",source_id:sid,name:"Synthetic recipe 01",basis:"per_recipe",basis_grams:null,yield_servings:"4",fingerprint:"a".repeat(64),nutrients};
const summary={kind:"recipe",source_id:sid,name:entry.name,can_log:true,can_customize_draft:false,can_lookup_barcode:false,reason_codes:[],total_minutes:30,difficulty:"easy",meal_type:"dinner",display_basis:"per_serving",display_nutrition:{calories:200,carbs_g:30,protein_g:10,fat_g:5,fiber_g:2}};
export async function fixture(page:Page,{secondFailure=false,unknown=false,longTitles=false}={}){
 await page.clock.install({time:new Date("2026-11-30T17:00:00Z")});await mockAccount(page);
 let saved:Record<string,unknown>|undefined,targets:unknown[]=[],requests=0,failSecond=secondFailure;
 const fact=(total:number|null)=>({total,known_total:total??10,known_meals:total===null?0:1,missing_meals:total===null?1:0});
 const days=Array.from({length:7},(_,i)=>({day:`2026-11-${24+i}`,meal_count:1,nutrients:{calories:fact(unknown?null:200),protein_g:fact(10),carbs_g:fact(20),fat_g:fact(10),fiber_g:fact(2)}}));
 const meal={id:mid,workspace:"personal",name:"Synthetic dinner",state:"logged",recorded_at:"2026-11-29T12:00:00Z",consumed_at:"2026-11-30T12:00:00Z",meal_type:"dinner",revision:1,source_session_id:null,calories:200,carbs_g:30,protein_g:10,fat_g:5,fiber_g:2,meal_items:[],nutrition_provenance:{food_snapshots:[],catalog_snapshots:[]}};
 await page.route("**/api/v1/**",async route=>{
 const url=new URL(route.request().url()),p=url.pathname,method=route.request().method();
 if(p==="/api/v1/catalog/status")return route.fulfill({json:{enabled:true,ui_refresh_enabled:true,release_id:rid,counts:{recipe:75,product:2,ingredient:3},cuisines:[{id:rid,name:"Indian"}],categories:[{id:rid,name:"Pantry"}]}});
 if(p==="/api/v1/catalog/browse"){
 requests++;const after=Number(url.searchParams.get("after")??0),kind=url.searchParams.get("kind")??"recipe",filtered=url.searchParams.has("nutrition"),empty=url.searchParams.get("q")==="zznomatch";
 if(after===25&&failSecond){failSecond=false;return route.fulfill({status:503,json:{detail:"Synthetic second-page failure"}});}
 const total=empty?0:filtered?2:kind==="recipe"?75:2;
 const rows=Array.from({length:Math.max(0,Math.min(25,total-after))},(_,i)=>({...summary,kind,source_id:i+after===0?sid:`82000000-0000-4000-8000-${String(i+after+2).padStart(12,"0")}`,name:longTitles?`A very long recipe name with sausage, artichoke hearts, and sun-dried tomatoes ${i+after+1}`:`Synthetic ${kind} ${String(i+after+1).padStart(2,"0")}`,can_log:!unknown,display_nutrition:unknown?null:summary.display_nutrition}));
 return route.fulfill({json:{release_id:rid,entries:rows,next_cursor:after+25<total?String(after+25):null,match_count:total}});
 }
 if(p.endsWith("/components")){const offset=url.searchParams.has("after")?25:0;return route.fulfill({json:{entries:Array.from({length:offset?5:25},(_,i)=>({id:`line-${offset+i}`,name:`Synthetic ingredient ${offset+i+1}`,quantity:"20",unit:"g",grams:"20",is_optional:false})),next_cursor:offset?null:"next-components"}});}
 if(p.startsWith("/api/v1/catalog/discovery/")){
 const kind=p.split("/")[6];return route.fulfill({json:{...summary,kind,name:kind==="product"?"Synthetic product detail":"Synthetic recipe 01",discovery_release_id:rid,snapshot_id:rid,brand:kind==="product"?"Synthetic brand":null,description:null,instructions:["Preheat the oven.","Literal <script>alert('test')</script> text."],source_url:null,source_label:"Synthetic fixture",reported_nutrition:{...nutrients,fiber_g:unknown?null:"0"},reported_basis:"per_recipe",servings:"4",serving_size_g:null,details:{prep_minutes:"10",cook_minutes:"20",total_minutes:"30",difficulty:"easy",meal_type:"dinner"},nutrition_issues:unknown?[{nutrient:"fiber_g",reason:"missing"}]:[],can_log:!unknown,canonical:unknown?null:{release_id:rid,kind,source_id:sid,entry:{...entry,kind}}}});
 }
 if(p===`/api/v1/catalog/${rid}/recipe/${sid}`)return route.fulfill({json:{release_id:rid,entry}});
 if(p==="/api/v1/catalog/favorites/v2")return route.fulfill({json:method==="POST"?{enabled:true}:{favorites:[],next_cursor:null}});
 if(p==="/api/v1/home"||p==="/api/v1/nutrition")return route.fulfill({json:{available:true,workspace:"personal",clock_at:"2026-11-30T17:00:00Z",timezone:"UTC",day:url.searchParams.get("day")??"2026-11-30",source:null,days,goals:targets,meals:[]}});
 if(p==="/api/v1/nutrition/targets"){
 if(method==="POST"){const body=route.request().postDataJSON();targets=body.values.map((v:object)=>({...v,effective_date:body.effective_date}));return route.fulfill({json:{values:body.values}});}return route.fulfill({json:{values:[]}});
 }
 if(p==="/api/v1/meal-calendar"){const start=Date.parse(url.searchParams.get("start_day")!+"T12:00Z"),end=Date.parse(url.searchParams.get("end_day")!+"T12:00Z");const ds=Array.from({length:Math.round((end-start)/86400000)},(_,i)=>new Date(start+i*86400000).toISOString().slice(0,10));return route.fulfill({json:{days:ds.map(day=>({day,eaten:day==="2026-11-30"?1:0,planned:0,cancelled:0})),nutrition:ds.map(day=>({...days[6],day}))}});}
 if(p==="/api/v1/meals/preview"){const amount=Number(route.request().postDataJSON().items[0].amount);return route.fulfill({json:{totals:{calories:200*amount,carbs_g:30*amount,protein_g:10*amount,fat_g:5*amount,fiber_g:2*amount}}});}
 if(p==="/api/v1/meals"){if(method==="POST"){saved=route.request().postDataJSON();return route.fulfill({json:{meal_id:mid,revision:1}});}return route.fulfill({json:{meals:[meal],has_more:false}});}
 if(p===`/api/v1/meals/${mid}`)return route.fulfill({json:[meal]});
 return route.fallback();
 });return {requests:()=>requests,saved:()=>saved};
}
