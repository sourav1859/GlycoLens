import {type Page} from "@playwright/test";
import { fixture,mid } from "./ui-refresh-fixture";
import { login } from "./account-fixture";
import { authoredComparison,authoredPreview,succeededComparison } from "../src/features/context-comparison/authored-fixture";

export async function comparisonFixture(page:Page,slow=false,slot="dinner"){
 await fixture(page);let created=0,executed=0;
 const source="84000000-0000-4000-8000-000000000001",value=authoredComparison();
 const meal={...value.groups[0].input.meals[0],id:mid,name:`Authored ${slot}`,meal_type:slot,workspace:"personal",state:"logged",source_session_id:null,calories:300,protein_g:12,fat_g:8,fiber_g:3,nutrition_provenance:{food_snapshots:[]}};
 await page.route("**/api/v1/**",async route=>{
  const p=new URL(route.request().url()).pathname;
  if(p==="/api/v1/meals"&&route.request().method()==="GET")return route.fulfill({json:{meals:[meal],has_more:false}});
  if(p==="/api/v1/forecast-selections/capabilities")return route.fulfill({json:{enabled:true}});
  if(p==="/api/v1/forecast-selections/resolve")return route.fulfill({json:{meals:[meal]}});
  if(p==="/api/v1/forecasts/models")return route.fulfill({json:{models:[{key:"chronos",label:"Chronos",available:true}]}});
  if(p.startsWith("/api/v1/simulation/sources"))return route.fulfill({json:p.endsWith(source)?{clock_at:value.created_at,mode:"simulation"}:{sources:[{id:source,clock_at:value.created_at,mode:"simulation"}],has_more:false}});
  if(p==="/api/v1/forecast-selections/preview")return route.fulfill({json:{digest:"b".repeat(64),groups:[{...value.groups[0].input,meals:[meal]}]}});
  if(p==="/api/v1/research/context-comparisons/capabilities")return route.fulfill({json:{enabled:true,models:[{key:"chronos",label:"Chronos · frozen context comparison",available:true},{key:"lightgbm_profiles",label:"LightGBM · separately trained profiles",available:false,reason:"NO_ADMITTED_CONTEXT_PROFILE_ARTIFACTS"}]}});
  if(p==="/api/v1/research/context-comparisons/previews")return route.fulfill({json:authoredPreview()});
  if(p==="/api/v1/research/context-comparisons"&&route.request().method()==="POST"){created++;return route.fulfill({json:{request_id:value.id}});}
  if(p.endsWith("/execute-next")){if(slow)await new Promise(resolve=>setTimeout(resolve,500));value.variants[executed]=succeededComparison().variants[executed];executed++;if(executed===4)value.state="SUCCEEDED";return route.fulfill({json:value});}
  if(p===`/api/v1/research/context-comparisons/${value.id}`)return route.fulfill({json:value});
  if(p==="/api/v1/research/context-comparisons")return route.fulfill({json:{requests:created?[{id:value.id,created_at:value.created_at,state:value.state}]:[],has_more:false}});
  return route.fallback();
 });
 await login(page);await page.goto("/meals");return {source,created:()=>created,executed:()=>executed};
}
