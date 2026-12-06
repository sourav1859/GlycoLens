import {expect,test,type Page} from "@playwright/test";
import {fixture,mid} from "./ui-refresh-fixture";
import {login} from "./account-fixture";
import {readinessFixture} from "./dexcom-context-fixture";

test.use({timezoneId:"America/Los_Angeles"});

// Authored transport fixtures, never captures from the live sandbox account.
async function setup(page:Page,ready=true){
 const shared=await fixture(page);
 const origin="2026-10-12T18:50:00Z",captured="2026-10-12T19:00:00Z";
 const meals=[15.4,30].map((carbs_g,i)=>({id:i?"83000000-0000-4000-8000-000000000002":mid,name:`Authored dinner ${i+1}`,revision:1,state:"logged",workspace:"personal",source_session_id:null,meal_type:"dinner",recorded_at:captured,consumed_at:captured,calories:null,carbs_g,protein_g:null,fat_g:null,fiber_g:null,nutrition_provenance:{food_snapshots:[]}}));
 let calls=0;
 const request={id:"83000000-0000-4000-8000-000000002501",state:"READY",created_at:captured,error_code:null,lease_until:null,review:{groups:[] as object[]},result:null as object|null};
 await page.route("**/api/v1/**",async route=>{
  const path=new URL(route.request().url()).pathname;
  if(path.endsWith("/forecast-selections/capabilities"))return route.fulfill({json:{enabled:true}});
  if(path.endsWith("/forecast-selections/resolve")){
   const saved=shared.saved();
   if(saved)Object.assign(meals[0],{state:saved.state,meal_type:saved.meal_type,recorded_at:saved.recorded_at,consumed_at:saved.consumed_at,...(saved.expected_totals as object)});
   const selected=route.request().postDataJSON()?.meal_ids as string[]|undefined;
   return route.fulfill({json:{meals:selected?meals.filter(m=>selected.includes(m.id)):meals}});
  }
  if(!path.includes("/integrations/dexcom/sandbox/"))return route.fallback();
  if(path.endsWith("/context-readiness"))return route.fulfill({json:readinessFixture()});
  if(path.endsWith("/status"))return route.fulfill({json:{enabled:true,connected:true}});
  if(path.endsWith("/forecast-capabilities"))return route.fulfill({json:{origin,captured_at:captured,lag_seconds:600,history_ready:ready,usable_samples:ready?24:23,required_samples:24,options:[{key:"chronos_dexcom_trend_v1",label:"Chronos · CGM-only trend",available:ready,reasons:ready?[]:["MISSING_SLOT"]},{key:"lightgbm_cgm",label:"LightGBM · CGM-only trend",available:false,reasons:["NO_COMPATIBLE_CGM_ONLY_ARTIFACT"]}]}});
  if(path.endsWith("/forecast-previews")){
   const body=route.request().postDataJSON();
   const chosen=meals.filter(m=>body.meals.some((r:{meal_id:string})=>r.meal_id===m.id));
   if(chosen.some(m=>m.state==="cancelled"))return route.fulfill({status:422,json:{detail:"ACTIVE_PERSONAL_MEAL_REQUIRED"}});
   const groups=(body.mode==="independent"?chosen.map(m=>[m]):[chosen]).map((ms,i)=>({ordinal:i,meals:ms,totals:{calories:null,carbs_g:ms.reduce((n,m)=>n+m.carbs_g,0),protein_g:null,fat_g:null,fiber_g:null}}));
   request.review={groups};
   return route.fulfill({json:{context_id:"authored-context",digest:"a".repeat(64),review:{origin,captured_at:captured,source_age_seconds:600,groups}}});
  }
  if(path.endsWith("/forecast-requests")&&route.request().method()==="POST"){
   const body=route.request().postDataJSON();expect(body.confirmed_hypothetical).toBe(true);expect(body.history).toBeUndefined();return route.fulfill({json:{request_id:request.id,reused:false}});
  }
  if(path.endsWith("/execute")){
   calls++;request.state="SUCCEEDED";request.result={schema_version:"3.0",provider:"dexcom",environment:"sandbox",data_kind:"synthetic",purpose:"glucose_trend",context_configuration:"cgm_only",retrospective:true,unit:"mg/dL",meal_inputs_used:false,origin,captured_at:captured,source_age_seconds:600,
    source:{id:"83000000-0000-4000-8000-000000002502",generation:"83000000-0000-4000-8000-000000002503",revision:1,provider:"dexcom",environment:"sandbox",data_kind:"synthetic"},
    model_identity:{option:"chronos_dexcom_trend_v1",model_id:"amazon/chronos-2",model_version:"authored-software-fixture",feature_version:"dexcom_cgm_only_v1",frequency_minutes:5,prediction_length:24,context_configuration:"cgm_only",history_samples:24,meal_inputs_used:false},
    preprocessing:{id:"dexcom_cgm_alignment_v1",samples:24,frequency_seconds:300,tolerance_seconds:30,max_source_age_seconds:172800},input_digest:"b".repeat(64),history:Array.from({length:24},(_,i)=>({model_time:new Date(Date.parse(origin)-(23-i)*300000).toISOString(),raw_time:new Date(Date.parse(origin)-(23-i)*300000).toISOString(),offset_seconds:0,quality:"exact",glucose_mg_dl:110})),forecast:Array.from({length:24},(_,i)=>({minute:5*(i+1),q10_mg_dl:90+i,q50_mg_dl:110+i,q90_mg_dl:130+i})),limitations:["Authored software fixture. No clinical or meal-effect validation."]};return route.fulfill({json:request});
  }
  if(path.endsWith("/forecast-requests"))return route.fulfill({json:{requests:request.state==="SUCCEEDED"?[request]:[],has_more:false}});
  return route.fulfill({json:request});
 });
 await login(page);await page.goto("/meals");
 await page.getByRole("button",{name:"Select meals for this day"}).click();
 await page.getByRole("button",{name:"Review forecast (2)"}).click();
 const dialog=page.getByRole("dialog",{name:"Review selected meals for forecasting"});
 await dialog.getByRole("combobox",{name:"Glucose context",exact:true}).selectOption("dexcom");
 await dialog.getByLabel(/I confirm these entries/).check();
 return {dialog,calls:()=>calls,request,meals,saved:shared.saved};
}

test("saved dinner selection produces one shared CGM trend with durable separate history",async({page})=>{
 const f=await setup(page);
 await f.dialog.getByRole("button",{name:"Review glucose trend inputs"}).click();
 await expect(f.dialog.getByText("45.4 g",{exact:true})).toBeVisible();
 await expect(f.dialog.getByText(/does not estimate meal effects/)).toBeVisible();
 await expect(f.dialog.getByText(/Latest source origin:/)).toContainText("(UTC)");
 await f.dialog.getByRole("checkbox",{name:/I reviewed these saved portions/}).check();
 await f.dialog.getByRole("button",{name:"Run glucose trend"}).click();
 await expect(page.getByRole("heading",{name:"Simulated CGM-only glucose trend"})).toBeVisible();
 expect(f.calls()).toBe(1);
 await expect(f.dialog).not.toBeVisible();
 await expect(page).toHaveURL(/\/research\/dexcom\/forecast-requests\//);
 await page.reload();await expect(page.getByText(/Request state: SUCCEEDED/)).toBeVisible();
 await page.getByText("Read forecast values as a table",{exact:true}).click();
 await expect(page.getByRole("cell",{name:"+120",exact:true})).toBeVisible();
 await expect(page.getByRole("region",{name:"Frozen associated meals"}).getByText("Authored dinner 1",{exact:true})).toBeVisible();
 await page.getByRole("link",{name:"All sandbox trends",exact:true}).click();
 await expect(page).toHaveURL(/\/research\/dexcom\/forecast-requests$/);
 const savedResult=page.getByRole("link",{name:/^View result/});
 await expect(savedResult).toBeVisible();
 await expect(page.getByText("Status: SUCCEEDED",{exact:true})).toBeVisible();
 await savedResult.click();
 await expect(page.getByRole("heading",{name:"Simulated CGM-only glucose trend"})).toBeVisible();
 expect(f.calls()).toBe(1);
 expect(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth)).toBe(true);
 await page.screenshot({path:`../.cache/gl25-${test.info().project.name}-result.png`,fullPage:true});
});

test("Forecasts launches the Dexcom workflow and opens its saved result",async({page})=>{
 const f=await setup(page);await page.keyboard.press("Escape");await page.goto("/forecasts?source=dexcom");
 await page.getByRole("checkbox",{name:/Synthetic dinner/}).check();await page.getByRole("button",{name:"Review glucose trend",exact:true}).click();
 const dialog=page.getByRole("dialog",{name:"Review selected meals for forecasting"});await dialog.getByLabel(/I confirm these entries/).check();await dialog.getByRole("button",{name:"Review glucose trend inputs"}).click();await dialog.getByRole("checkbox",{name:/I reviewed these saved portions/}).check();await dialog.getByRole("button",{name:"Run glucose trend",exact:true}).click();
 await expect(page).toHaveURL(/\/research\/dexcom\/forecast-requests\//);await expect(dialog).not.toBeVisible();await expect(page.getByRole("heading",{name:"Simulated CGM-only glucose trend"})).toBeVisible();expect(f.calls()).toBe(1);
});

test("dinner removal refreshes totals and clears exact-input confirmation",async({page})=>{
 const f=await setup(page);
 await f.dialog.getByRole("button",{name:"Review glucose trend inputs"}).click();
 await f.dialog.getByRole("checkbox",{name:/I reviewed these saved portions/}).check();
 await f.dialog.getByRole("button",{name:/Remove Authored dinner 1 from forecast/}).click();
 await f.dialog.getByLabel(/I confirm these entries/).check();
 await expect(f.dialog.getByRole("button",{name:"Run glucose trend"})).toHaveCount(0);
 await f.dialog.getByRole("button",{name:"Review glucose trend inputs"}).click();
 await expect(f.dialog.getByRole("region",{name:"Dexcom glucose trend review"}).getByText("30 g",{exact:true})).toBeVisible();
 await expect(f.dialog.getByRole("checkbox",{name:/I reviewed these saved portions/})).not.toBeChecked();
 expect(f.calls()).toBe(0);await page.keyboard.press("Escape");await expect(f.dialog).not.toBeVisible();
});

test("missing history and unsupported native option stay blocked with precise reasons",async({page})=>{
 const f=await setup(page,false);
 await expect(f.dialog.getByText(/23\/24 usable aligned readings/)).toBeVisible();
 await expect(f.dialog.getByRole("button",{name:"Review glucose trend inputs"})).toBeDisabled();
 await f.dialog.getByRole("combobox",{name:"Sandbox forecast model"}).selectOption("lightgbm_cgm");
 await expect(f.dialog.getByText(/compatible CGM-only LightGBM artifact has not been admitted/)).toBeVisible();
 expect(f.calls()).toBe(0);
});

test("a real second-tab change invalidates review before refreshed edits or cancellation",async({page})=>{
 const f=await setup(page);
 await f.dialog.getByRole("button",{name:"Review glucose trend inputs"}).click();
 await f.dialog.getByRole("checkbox",{name:/I reviewed these saved portions/}).check();
 const other=await page.context().newPage();await fixture(other);await other.goto("/meals");
 const changed=async()=>other.evaluate(()=>{const channel=new BroadcastChannel("glycolens-meals:10000000-0000-4000-8000-000000000001");channel.postMessage("changed");channel.close();});
 f.meals[0].revision=2;f.meals[0].carbs_g=30;
 await changed();
 await expect(f.dialog.getByLabel(/I confirm these entries/)).not.toBeChecked();
 await expect(f.dialog.getByRole("button",{name:"Run glucose trend"})).toHaveCount(0);
 await f.dialog.getByRole("button",{name:"Refresh saved revisions"}).click();
 await expect(f.dialog.getByText(/revision 2/)).toBeVisible();
 await f.dialog.getByLabel(/I confirm these entries/).check();
 await f.dialog.getByRole("button",{name:"Review glucose trend inputs"}).click();
 await expect(f.dialog.getByText("60 g",{exact:true})).toBeVisible();
 f.meals[0].revision=3;f.meals[0].state="cancelled";
 await changed();await expect(f.dialog.getByLabel(/I confirm these entries/)).not.toBeChecked();
 await f.dialog.getByRole("button",{name:"Refresh saved revisions"}).click();
 await expect(f.dialog.getByText(/cancelled.*revision 3/)).toBeVisible();
 await f.dialog.getByLabel(/I confirm these entries/).check();
 await f.dialog.getByRole("button",{name:"Review glucose trend inputs"}).click();
 await expect(f.dialog.getByRole("alert")).toContainText("ACTIVE_PERSONAL_MEAL_REQUIRED");
 expect(f.calls()).toBe(0);await other.close();
});

for(const state of ["planned","logged"]){
 test(`saved ${state} dinner opens Dexcom review after authoritative meal save`,async({page})=>{
  const f=await setup(page);await page.keyboard.press("Escape");
  await page.getByRole("button",{name:"Clear forecast selection"}).click();
  const writes:string[]=[];page.on("request",r=>{if(r.method()==="POST")writes.push(new URL(r.url()).pathname);});
  await page.getByRole("button",{name:"Add dinner",exact:true}).click();
  const quick=page.getByRole("dialog",{name:"Quick add meal"});
  await quick.getByRole("button",{name:"Add to log",exact:true}).first().click();
  await quick.getByLabel("Status",{exact:true}).selectOption(state);
  await quick.getByLabel("Review forecast options after saving").check();
  await expect(quick.locator("dd").filter({hasText:/^200 kcal/})).toBeVisible();
  await quick.getByRole("checkbox",{name:/I reviewed the food matches/}).check();
  await quick.getByRole("button",{name:"Save reviewed meal"}).click();
  await expect(quick).not.toBeVisible();
  await expect(f.dialog.locator(".forecast-selected-list li")).toHaveCount(1);
  await f.dialog.getByRole("combobox",{name:"Glucose context",exact:true}).selectOption("dexcom");
  await f.dialog.getByLabel(/I confirm these entries/).check();
  await f.dialog.getByRole("button",{name:"Review glucose trend inputs"}).click();
  await expect(f.dialog.getByRole("checkbox",{name:/I reviewed these saved portions/})).not.toBeChecked();
  expect(f.saved()?.state).toBe(state);expect(f.saved()?.meal_type).toBe("dinner");expect(f.calls()).toBe(0);
  expect(writes.indexOf("/api/v1/meals")).toBeLessThan(writes.indexOf("/api/v1/forecast-selections/resolve"));
 });
}
