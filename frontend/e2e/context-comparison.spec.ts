import { expect,test,type Page } from "@playwright/test";
import { fixture,mid } from "./ui-refresh-fixture";
import { login } from "./account-fixture";
import { authoredComparison,authoredPreview,succeededComparison } from "../src/features/context-comparison/authored-fixture";

async function comparisonFixture(page:Page,slow=false){
 await fixture(page);let created=0,executed=0;
 const source="84000000-0000-4000-8000-000000000001",value=authoredComparison();
 const meal={...value.groups[0].input.meals[0],id:mid,workspace:"personal",state:"logged",source_session_id:null,calories:300,protein_g:12,fat_g:8,fiber_g:3,nutrition_provenance:{food_snapshots:[]}};
 await page.route("**/api/v1/**",async route=>{
  const p=new URL(route.request().url()).pathname;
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

test("CA task selection, automatic saved-page navigation and sequential results",async({page},info)=>{
 const f=await comparisonFixture(page);
 let singleRequests=0;page.on("request",r=>{if(new URL(r.url()).pathname==="/api/v1/forecast-requests")singleRequests++;});
 await page.getByRole("button",{name:"Select meals for this day"}).click();await page.getByRole("button",{name:"Review forecast (1)"}).click();const modal=page.getByRole("dialog");
 await modal.getByLabel("Virtual source",{exact:true}).selectOption(f.source);await modal.getByLabel(/I confirm these entries/).check();await modal.getByRole("radio",{name:"Compare C0–C3 inputs"}).check();
 await expect(modal.getByRole("button",{name:"Run single forecast"})).toHaveCount(0);
 await expect(modal.getByLabel(/separately trained profiles/)).toBeDisabled();await modal.getByRole("button",{name:"Review comparison inputs"}).click();await expect(modal.getByRole("button",{name:"Save and open comparison"})).toBeDisabled();expect(f.executed()).toBe(0);
 expect(await modal.evaluate(el=>el.scrollWidth<=el.clientWidth+1)).toBe(true);
 await page.screenshot({path:`../.cache/context-comparison/task-${info.project.name}.png`,fullPage:true});
 await modal.getByLabel(/I reviewed these saved portions/).check();await modal.getByRole("button",{name:"Save and open comparison"}).click();
 await expect(page).toHaveURL(/\/demo\/context-comparisons\/authored-request$/);await expect(modal).not.toBeVisible();await expect(page.getByText(/Comparison saved. The curves have not/)).toBeVisible();expect(f.executed()).toBe(0);
 await page.getByRole("button",{name:"Run or resume comparison"}).click();await expect(page.getByText("Comparison status: SUCCEEDED.")).toBeVisible();expect(f.created()).toBe(1);expect(f.executed()).toBe(4);expect(singleRequests).toBe(0);
 await expect(page.getByText(/Some curves overlap/)).toBeVisible();
 await expect(page.getByRole("heading",{name:"Saved input comparison",level:1})).toBeVisible();await page.reload();await expect(page.getByText("Comparison status: SUCCEEDED.")).toBeVisible();expect(f.executed()).toBe(4);
 await page.getByRole("link",{name:"All input comparisons"}).click();await expect(page.getByRole("link",{name:"View comparison result"})).toHaveClass(/button/);expect(f.executed()).toBe(4);
});

test("CA chart/table controls fit narrow views and are keyboard reachable",async({page})=>{
 await comparisonFixture(page);
 await page.route("**/api/v1/research/context-comparisons/authored-request",route=>route.fulfill({json:succeededComparison()}));
 await page.goto("/demo/context-comparisons/authored-request");await expect(page.getByText("Comparison status: SUCCEEDED.")).toBeVisible();
 for(const width of [320,390,768,1440]){await page.setViewportSize({width,height:900});expect(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth)).toBe(true);}
 const context=page.getByRole("checkbox",{name:/C0 · Glucose only/});await context.focus();await page.keyboard.press("Space");await expect(context).not.toBeChecked();
 await page.getByRole("button",{name:"Values",exact:true}).click();await expect(page.getByRole("table",{name:/All saved median values/})).toBeVisible();
 await expect(page.getByRole("button",{name:"Run or resume comparison"})).toBeDisabled();
});

test("CA leaving the saved page stops scheduling and resumes only unfinished contexts",async({page})=>{
 const f=await comparisonFixture(page,true);await page.getByRole("button",{name:"Select meals for this day"}).click();await page.getByRole("button",{name:"Review forecast (1)"}).click();const modal=page.getByRole("dialog");await modal.getByLabel("Virtual source",{exact:true}).selectOption(f.source);await modal.getByLabel(/I confirm these entries/).check();await modal.getByRole("radio",{name:"Compare C0–C3 inputs"}).check();await modal.getByText("Review comparison inputs").click();await modal.getByLabel(/I reviewed these saved portions/).check();await modal.getByText("Save and open comparison").click();
 await expect(page).toHaveURL(/\/demo\/context-comparisons\/authored-request$/);
 const pending=page.waitForRequest("**/execute-next"),finished=page.waitForResponse("**/execute-next");await page.getByRole("button",{name:"Run or resume comparison"}).click();await pending;await page.getByRole("link",{name:"All input comparisons"}).click();await finished;
 await page.goto("/demo/context-comparisons/authored-request");await expect(page.getByText("Comparison status: READY.")).toBeVisible();expect(f.executed()).toBe(1);
 await page.getByRole("button",{name:"Run or resume comparison"}).click();await expect(page.getByText("Comparison status: SUCCEEDED.")).toBeVisible();expect(f.executed()).toBe(4);expect(f.created()).toBe(1);
});
