import {expect,test,type Page} from "@playwright/test";
import {login} from "./account-fixture";
import {fixture,mid} from "./ui-refresh-fixture";
import {readinessFixture} from "./dexcom-context-fixture";

// Independently authored fixtures; no captured provider data or real credentials.
async function sandbox(page:Page,connected=true){
 await fixture(page);
 const meals=[15.4,30].map((carbs_g,i)=>({id:i?"83000000-0000-4000-8000-000000000002":mid,revision:1,workspace:"personal",name:`Authored food ${i+1}`,state:"logged",recorded_at:"2026-11-30T12:00:00Z",consumed_at:"2026-11-30T12:00:00Z",source_session_id:null,calories:100,carbs_g,protein_g:1,fat_g:1,fiber_g:1,nutrition_provenance:{food_snapshots:[]}}));
 let syncs=0,saves=0;
 await page.route("**/api/v1/**",async route=>{
  const p=new URL(route.request().url()).pathname;
  if(p.endsWith("/forecast-selections/capabilities"))return route.fulfill({json:{enabled:true}});
  if(p.endsWith("/forecast-selections/resolve"))return route.fulfill({json:{meals}});
  if(!p.includes("/integrations/dexcom/sandbox/"))return route.fallback();
  if(p.endsWith("/context-readiness"))return route.fulfill({json:readinessFixture()});
  if(p.endsWith("/status"))return route.fulfill({json:{enabled:true,connected,source:{id:"authored-source",state:"active",last_sync_at:"2026-01-02T13:00:00Z"},origin:"2026-01-02T12:10:55Z",lag_seconds:7200,eligibility:{}}});
  if(p.endsWith("/forecast-capabilities"))return route.fulfill({json:{origin:"2026-01-02T12:10:55Z",captured_at:"2026-01-02T13:00:00Z",lag_seconds:2945,history_ready:true,usable_samples:24,required_samples:24,options:[{key:"chronos_dexcom_trend_v1",label:"Chronos · CGM-only trend",available:false,reasons:["FORECAST_EXECUTION_DISABLED"]}]}});
  if(p.endsWith("/timeline"))return route.fulfill({json:{points:[{record_id:"authored-1",recorded_at:"2026-01-02T12:05:55Z",quality:"exact",glucose_mg_dl:110,display_value:"110"},{record_id:"authored-2",recorded_at:"2026-01-02T12:10:55Z",quality:"censored_low",glucose_mg_dl:39,display_value:"<40"}],next_cursor:null}});
  if(p.endsWith("/sync")){syncs++;return route.fulfill({json:{state:syncs===1?"failed":"succeeded"}});}
  if(p.endsWith("/review")){
   const body=route.request().postDataJSON();const chosen=meals.filter(m=>body.meals.some((r:{meal_id:string})=>r.meal_id===m.id));
   const groups=body.mode==="independent"?chosen.map(m=>[m]):[chosen];
   return route.fulfill({json:{digest:"a".repeat(64),review:{origin:"2026-01-02T12:10:55Z",groups:groups.map((ms,i)=>({ordinal:i,totals:{calories:ms.length*100,carbs_g:ms.reduce((n,m)=>n+m.carbs_g,0),protein_g:ms.length,fat_g:ms.length,fiber_g:ms.length}})),eligibility:{}}}});
  }
  if(p.endsWith("/snapshots")){saves++;expect(route.request().postDataJSON().confirmed_hypothetical).toBe(true);return route.fulfill({json:{snapshot_id:"authored-saved-review"}});}
  return route.fulfill({status:422,json:{detail:"Authored unavailable operation"}});
 });
 await login(page);await expect(page).toHaveURL(/\/home$/);
 return {saves:()=>saves};
}

test("DX sandbox settings expose simulated provenance and preserve charts after a failed receipt",async({page})=>{
 await sandbox(page);await page.goto("/settings/connections");
 await expect(page.getByText(/not your personal glucose readings/)).toBeVisible();
 await page.getByText(/Read glucose values and quality as a table/).click();
 await expect(page.getByRole("cell",{name:"<40",exact:true})).toBeVisible();
 await page.getByRole("button",{name:"Sync latest 24 hours"}).click();
 await expect(page.getByRole("alert").filter({hasText:"Previous sync failed"})).toBeVisible();
 await expect(page.getByText("Saved sandbox history synchronized.")).toHaveCount(0);
 await expect(page.getByRole("cell",{name:"110",exact:true})).toBeVisible();
 await page.getByRole("button",{name:"Sync latest 24 hours"}).click();
 await expect(page.getByText("Saved sandbox history synchronized.")).toBeVisible();
 expect(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth)).toBe(true);
});

test("DX callback handoff has an explicit same-account completion action",async({page})=>{
 await sandbox(page,false);await page.goto("/settings/connections?dexcom=pending");
 await expect(page.getByRole("button",{name:"Finish sandbox connection"})).toBeVisible();
 await expect(page.getByText(/same signed-in test account within two minutes/)).toBeVisible();
});

test("DX saved meals expose the default-off trend boundary after selection and removal",async({page})=>{
 const f=await sandbox(page);await page.goto("/meals");
 await page.getByRole("button",{name:"Select meals for this day"}).click();
 await page.getByRole("button",{name:"Review forecast (2)"}).click();
 const dialog=page.getByRole("dialog",{name:"Review selected meals for forecasting"});
 await dialog.getByRole("combobox",{name:"Glucose context",exact:true}).selectOption("dexcom");
 await dialog.getByLabel(/I confirm these entries/).check();await page.clock.runFor(600);
 await expect(dialog.getByText(/execution is disabled for this development pilot/)).toBeVisible();
 await expect(dialog.getByRole("button",{name:"Run selected forecasts"})).toHaveCount(0);
 await expect(dialog.getByRole("button",{name:"Review glucose trend inputs"})).toBeDisabled();expect(f.saves()).toBe(0);
 await dialog.getByRole("button",{name:/Remove Authored food 1 from forecast/}).click();
 await dialog.getByLabel(/I confirm these entries/).check();await page.clock.runFor(600);
 await expect(dialog.getByRole("region",{name:"Dexcom glucose trend review"}).getByText(/does not estimate meal effects/)).toBeVisible();
 await expect(dialog.getByRole("button",{name:"Run glucose trend"})).toHaveCount(0);
 await page.keyboard.press("Escape");await expect(dialog).not.toBeVisible();
});
