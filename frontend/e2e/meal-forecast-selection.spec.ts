import {expect,test,type Page} from "@playwright/test";
import {fixture,mid} from "./ui-refresh-fixture";
import {login} from "./account-fixture";

// Saved account UTC must win over this deliberately different device timezone.
test.use({timezoneId:"America/Los_Angeles"});

async function selections(page:Page,count=3,failSecond=false){
 const base=await fixture(page);let created=0;const executions:number[]=[];
 const meals=Array.from({length:count},(_,i)=>({id:i===0?mid:`83000000-0000-4000-8000-${String(i+2).padStart(12,"0")}`,workspace:"personal",name:`Saved meal ${i+1} with a long title for portion review`,state:"logged",recorded_at:"2026-11-30T12:00:00Z",consumed_at:"2026-11-30T12:30:00Z",meal_type:"lunch",revision:1,source_session_id:null,calories:200,carbs_g:30,protein_g:10,fat_g:5,fiber_g:2,nutrition_provenance:{food_snapshots:[]}}));
 const source="84000000-0000-4000-8000-000000000001",requestId="85000000-0000-4000-8000-000000000001";
 let groups:{id:string;ordinal:number;origin:string;state:string;error_code:string|null;forecast_id:string|null}[]=[];
 let mode="combined_meal";
 await page.route("**/api/v1/**",async route=>{const p=new URL(route.request().url()).pathname;
  if(p==="/api/v1/forecast-selections/capabilities")return route.fulfill({json:{enabled:true}});
  if(p==="/api/v1/forecast-selections/resolve")return route.fulfill({json:{meals}});
  if(p==="/api/v1/forecast-selections/preview"){const body=route.request().postDataJSON();mode=body.mode;const selected=meals.filter(m=>body.meals.some((r:{meal_id:string})=>r.meal_id===m.id));const parts=mode==="independent"?selected.map(m=>[m]):[selected];return route.fulfill({json:{digest:"a".repeat(64),groups:parts.map((ms,i)=>({ordinal:i,origin:"2026-01-01T12:00:00Z",meals:ms,totals:{calories:ms.length*200,carbs_g:ms.length*30,protein_g:ms.length*10,fat_g:ms.length*5,fiber_g:ms.length*2}}))}});}
  if(p==="/api/v1/forecasts/models")return route.fulfill({json:{models:[{key:"chronos",label:"Chronos",available:true},{key:"lightgbm",label:"LightGBM",available:false}]}});
  if(p.startsWith("/api/v1/simulation/sources"))return route.fulfill({json:p.endsWith(source)?{clock_at:"2026-01-01T12:00:00Z",mode:"simulation"}:{sources:[{id:source,mode:"simulation",clock_at:"2026-01-01T12:00:00Z"}],has_more:false}});
  if(p==="/api/v1/forecast-requests"&&route.request().method()==="POST"){created++;groups=Array.from({length:mode==="independent"?count:1},(_,i)=>({id:`group-${i}`,ordinal:i,origin:"2026-01-01T12:00:00Z",state:"READY",error_code:null,forecast_id:null}));return route.fulfill({json:{request_id:requestId}});}
  if(p.endsWith("/execute")){const i=Number(p.split("/").at(-2)!.split("-")[1]);executions.push(i);if(failSecond&&i===1&&executions.filter(n=>n===1).length===1){groups[i].state="FAILED_RETRYABLE";return route.fulfill({status:503,json:{detail:"Synthetic model timeout"}});}groups[i].state="SUCCEEDED";groups[i].forecast_id=`result-${i}`;return route.fulfill({json:{forecast_id:`result-${i}`}});}
  if(p===`/api/v1/forecast-requests/${requestId}`)return route.fulfill({json:{id:requestId,selection:{mode,source_policy:"virtual_scenario",input_workspace:"personal",execution_source_id:source},groups}});
  return route.fallback();
 });
 await login(page);await page.goto("/meals");
 return {source,created:()=>created,executions,saved:base.saved};
}

test("GL23 complete day selection, dynamic removal, explicit virtual review and responsive geometry",async({page},info)=>{
 const f=await selections(page,45);await page.getByRole("button",{name:"Select meals for this day"}).click();await page.getByRole("button",{name:"Review forecast (45)"}).click();const d=page.getByRole("dialog",{name:"Review selected meals for forecasting"});await expect(d.locator(".forecast-selected-list li")).toHaveCount(45);await d.getByRole("button",{name:/Remove Saved meal 45/}).click();await expect(d.locator(".forecast-selected-list li")).toHaveCount(44);await d.getByLabel("Virtual source",{exact:true}).selectOption(f.source);await d.getByLabel(/I confirm these entries/).check();await expect(d.getByRole("heading",{name:"1 forecast group(s)"})).toBeVisible();await expect(d.getByRole("button",{name:"Run single forecast"})).toBeDisabled();
 await expect(d.getByLabel("Simulation forecast start time")).toHaveValue("2026-01-01T12:00");
 await expect(d.getByText(/Forecast starts at:/)).toContainText("(UTC)");
 for(const width of [320,390,768,1024,1440]){await page.setViewportSize({width,height:850});expect(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth)).toBe(true);expect(await d.evaluate(el=>el.scrollWidth<=el.clientWidth+1)).toBe(true);}
 await page.screenshot({path:`../.cache/meal-forecast/selection-${info.project.name}.png`,fullPage:true});expect(f.created()).toBe(0);expect(f.executions).toEqual([]);await page.keyboard.press("Escape");await expect(d).not.toBeVisible();
});

test("GL23 independent partial batch retries only unfinished groups and reloads saved progress",async({page})=>{
 const f=await selections(page,2,true);await page.getByRole("button",{name:"Select meals for this day"}).click();await page.getByRole("button",{name:"Review forecast (2)"}).click();const d=page.getByRole("dialog");await d.getByLabel("Forecast interpretation").selectOption("independent");await d.getByLabel("Virtual source",{exact:true}).selectOption(f.source);await expect(d.getByRole("heading",{name:"2 forecast group(s)"})).toBeVisible();await d.getByLabel(/I reviewed these exact/).check();await d.getByRole("button",{name:"Run single forecast"}).click();await expect(page).toHaveURL(/\/demo\/forecast-requests\//);await expect(d).not.toBeVisible();await expect(page.getByText(/Group 2: FAILED_RETRYABLE/)).toBeVisible();await page.getByRole("button",{name:"Retry unfinished groups"}).click();await expect(page.getByText(/Group 2: SUCCEEDED/)).toBeVisible();expect(f.created()).toBe(1);expect(f.executions).toEqual([0,1,1]);await expect(page.getByRole("heading",{name:"Saved meal forecast request"})).toBeVisible();await page.reload();await expect(page.getByText(/Group 1: SUCCEEDED/)).toBeVisible();
});

test("GL23 clearing date scope never changes copy selection semantics",async({page})=>{
 await selections(page);await page.getByRole("button",{name:"Select meals for this day"}).click();await expect(page.getByRole("button",{name:"Review forecast (3)"})).toBeVisible();await expect(page.getByRole("button",{name:"Copy selected (0/50)"})).toBeDisabled();await page.getByLabel("Local day",{exact:true}).fill("2026-11-29");await expect(page.getByRole("complementary",{name:"Forecast selection"})).toHaveCount(0);
});

for(const state of ["planned","logged"]){
 test(`meal detail ${state} uses shared review and the correct original simulation time`,async({page})=>{
  const flow=await selections(page,1);let directRuns=0;
  const at=state==="logged"?"2026-01-01T12:30:00Z":"2026-01-01T12:00:00Z";
  const meal={id:mid,workspace:"simulation",source_session_id:flow.source,name:"Timing regression lunch",state,revision:1,
   recorded_at:"2026-01-01T12:00:00Z",consumed_at:state==="logged"?at:null,meal_type:"lunch",calories:200,carbs_g:30,
   protein_g:10,fat_g:5,fiber_g:2,nutrition_provenance:{food_snapshots:[]}};
  await page.route("**/api/v1/**",async route=>{
   const p=new URL(route.request().url()).pathname;
   if(p===`/api/v1/meals/${mid}`)return route.fulfill({json:[meal]});
   if(p==="/api/v1/forecast-selections/resolve")return route.fulfill({json:{meals:[meal]}});
   if(p===`/api/v1/simulation/sources/${flow.source}`)return route.fulfill({json:{id:flow.source,clock_at:"2026-01-01T13:00:00Z",mode:"simulation"}});
   if(p==="/api/v1/forecast-selections/preview"){
    expect(route.request().postDataJSON().source_policy).toBe("original_simulation");
    return route.fulfill({json:{digest:"a".repeat(64),groups:[{ordinal:0,origin:at,meals:[meal],totals:{calories:200,carbs_g:30,protein_g:10,fat_g:5,fiber_g:2}}]}});
   }
   if(p==="/api/v1/forecasts"&&route.request().method()==="POST"){directRuns++;return route.fulfill({status:500,json:{detail:"Unexpected direct computation"}});}
   return route.fallback();
  });
  await page.goto(`/demo/meals/${mid}`);
  await expect(page.getByRole("button",{name:"Review forecast for this meal",exact:true})).toBeVisible();
  await expect(page.getByRole("button",{name:"Run selected forecast",exact:true})).toHaveCount(0);
  await expect(page.getByText(/Forecast time for this meal:/)).toContainText(state==="logged"?"12:30":"12:00");
  await page.getByRole("button",{name:"Review forecast for this meal",exact:true}).click();
  const review=page.getByRole("dialog",{name:"Review selected meals for forecasting"});
  await review.getByLabel(/I confirm these entries/).check();
  await expect(review.getByText(/Forecast starts at:/)).toContainText(state==="logged"?"12:30":"12:00");
  expect(directRuns).toBe(0);expect(flow.created()).toBe(0);
 });
 test(`GL23 quick add ${state} meal saves before opening shared forecast review`,async({page})=>{
  const f=await selections(page,1);const calls:string[]=[];
  page.on("request",r=>{if(r.method()==="POST")calls.push(new URL(r.url()).pathname);});
  await page.getByRole("button",{name:"Add breakfast",exact:true}).click();
  const quick=page.getByRole("dialog",{name:"Quick add meal"});
  await quick.getByRole("button",{name:"Add to log",exact:true}).first().click();
  await quick.getByLabel("Status",{exact:true}).selectOption(state);
  await expect(quick.getByRole("button",{name:"Save reviewed meal"})).toBeDisabled();
  await quick.getByLabel("Review forecast options after saving").check();
  await expect(quick.locator("dd").filter({hasText:/^200 kcal/})).toBeVisible();
  await quick.getByRole("checkbox",{name:/I reviewed the food matches/}).check();
  await quick.getByRole("button",{name:"Save reviewed meal"}).click();
  await expect(quick).not.toBeVisible();
  const review=page.getByRole("dialog",{name:"Review selected meals for forecasting"});
  await expect(review).toBeVisible();await expect(review.locator(".forecast-selected-list li")).toHaveCount(1);
  expect(f.saved()?.state).toBe(state);expect(f.created()).toBe(0);expect(f.executions).toEqual([]);
  expect(calls.indexOf("/api/v1/meals")).toBeLessThan(calls.indexOf("/api/v1/forecast-selections/resolve"));
  await page.keyboard.press("Escape");await expect(review).not.toBeVisible();
 });
}
