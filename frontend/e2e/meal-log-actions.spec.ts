import { expect,test,type Page } from "@playwright/test";
import { fixture,mid } from "./ui-refresh-fixture";
import { login } from "./account-fixture";

function state(workspace="personal",status="logged"){
 const food={id:"20000000-0000-4000-8000-000000000001",food_id:"20000000-0000-4000-8000-000000000001",name:"Authored food",source:"fixture",source_food_id:"authored",nutrient_basis_g:100,grams:100,calories:200,carbs_g:30,protein_g:10,fat_g:5,fiber_g:2};
 return {meal:{id:mid,workspace,name:"Chicken and Broccoli",state:status,recorded_at:"2026-11-30T12:00:00Z",consumed_at:status==="logged"?"2026-11-30T12:30:00Z":null,revision:1,meal_type:"lunch",source_session_id:workspace==="simulation"?"84000000-0000-4000-8000-000000000001":null,calories:200,carbs_g:30,protein_g:10,fat_g:5,fiber_g:2,nutrition_provenance:{food_snapshots:[food]}},writes:[] as {method:string;body:Record<string,unknown>}[],receipts:new Map<string,object>(),deleteFailures:0};
}
async function setup(page:Page,shared=state()){
 await fixture(page);
 const {meal}=shared,names=["calories","carbs_g","protein_g","fat_g","fiber_g"] as const;
 const eventDay=()=>String(meal.state==="logged"?meal.consumed_at:meal.recorded_at).slice(0,10);
 const count=(day:string)=>meal.state==="logged"&&eventDay()===day?1:0;
 const nutrients=(day:string)=>Object.fromEntries(names.map(n=>[n,{total:count(day)?meal[n]:0,known_total:count(day)?meal[n]:0,known_meals:count(day),missing_meals:0}]));
 await page.route("**/api/v1/**",async route=>{
  const url=new URL(route.request().url()),p=url.pathname,method=route.request().method();
  if(p==="/api/v1/forecast-selections/capabilities")return route.fulfill({json:{enabled:true}});
  if(p==="/api/v1/integrations/dexcom/sandbox/status")return route.fulfill({json:{enabled:false}});
  if(p==="/api/v1/forecast-selections/resolve")return route.fulfill({json:{meals:[meal]}});
  if(p==="/api/v1/forecasts/models")return route.fulfill({json:{models:[{key:"chronos",available:true,label:"Chronos"}]}});
  if(p==="/api/v1/nutrition"){const day=url.searchParams.get("day")??"2026-11-30";return route.fulfill({json:{workspace:meal.workspace,available:true,timezone:"UTC",day,source:null,days:[{day,meal_count:count(day),nutrients:nutrients(day)}],goals:[],meals:[],latest_glucose:[],forecasts:[]}});}
  if(p==="/api/v1/meal-calendar"){
   const start=Date.parse(url.searchParams.get("start_day")+"T12:00:00Z"),end=Date.parse(url.searchParams.get("end_day")+"T12:00:00Z");
   const days=Array.from({length:Math.round((end-start)/86400000)},(_,i)=>new Date(start+i*86400000).toISOString().slice(0,10));
   return route.fulfill({json:{days:days.map(day=>({day,eaten:count(day),planned:meal.state==="planned"&&eventDay()===day?1:0,cancelled:meal.state==="cancelled"&&eventDay()===day?1:0})),nutrition:days.map(day=>({day,meal_count:count(day),nutrients:nutrients(day)}))}});
  }
  if(p==="/api/v1/meals"){const visible=(meal.state!=="cancelled"||url.searchParams.get("include_cancelled")==="true")&&(!url.searchParams.has("day")||url.searchParams.get("day")===eventDay())&&(!url.searchParams.has("start_day")||(eventDay()>=url.searchParams.get("start_day")!&&eventDay()<url.searchParams.get("end_day")!))&&(!url.searchParams.has("slot")||url.searchParams.get("slot")===meal.meal_type);return route.fulfill({json:{meals:visible?[meal]:[],has_more:false}});}
  if(p==="/api/v1/meals/preview"){const body=route.request().postDataJSON();const grams=Number(body.items[0]?.grams??100);return route.fulfill({json:{totals:Object.fromEntries(names.map(n=>[n,meal.nutrition_provenance.food_snapshots[0][n]*grams/100]))}});}
  if(p===`/api/v1/meals/${mid}`){
   if(method==="GET")return route.fulfill({json:[meal]});
   const body=route.request().postDataJSON();shared.writes.push({method,body});
   if(shared.receipts.has(body.idempotency_key))return route.fulfill({json:shared.receipts.get(body.idempotency_key)});
   if(body.revision!==meal.revision)return route.fulfill({status:409,json:{detail:"Changed by another editor"}});
   if(method==="DELETE"){
    if(shared.deleteFailures-->0)return route.fulfill({status:503,json:{detail:"Authored temporary failure"}});
    meal.state="cancelled";meal.consumed_at=null;
   }else if(method==="PATCH"){
    const facts=body.expected_totals;Object.assign(meal,{name:body.name,recorded_at:body.recorded_at,consumed_at:body.consumed_at,state:body.state,meal_type:body.meal_type},facts);
    meal.nutrition_provenance.food_snapshots[0].grams=Number(body.items[0].grams);
   }
   meal.revision++;const result={meal_id:mid,revision:meal.revision};shared.receipts.set(body.idempotency_key,result);return route.fulfill({json:result});
  }
  return route.fallback();
 });
 await login(page);await page.goto(meal.workspace==="simulation"?"/demo/meals":"/meals?day=2026-11-30&view=daily");return shared;
}

test("edit reuses the saved meal and returns to the chosen date and view",async({page})=>{
 const shared=await setup(page);await page.getByRole("button",{name:"weekly",exact:true}).click();
 await page.getByRole("link",{name:"Edit Chicken and Broccoli",exact:true}).first().click();
 await expect(page.getByLabel("Meal name",{exact:true})).toHaveValue("Chicken and Broccoli");
 await page.getByLabel("Meal name",{exact:true}).fill("Updated chicken meal");
 await page.getByLabel("Ingredient grams in recipe",{exact:true}).fill("150");
 await expect(page.locator("dd").filter({hasText:/^300 kcal/})).toBeVisible();
 await page.getByRole("checkbox",{name:/I reviewed the food matches/}).check();await page.getByRole("button",{name:"Save new revision",exact:true}).click();
 await expect(page).toHaveURL(/\/meals\?day=2026-11-30&view=weekly/);await expect(page.getByRole("button",{name:"weekly",exact:true})).toHaveAttribute("aria-pressed","true");
 await expect(page.getByText("Updated chicken meal",{exact:true}).first()).toBeVisible();expect(shared.meal.revision).toBe(2);expect(shared.meal.calories).toBe(300);
 expect(shared.writes.map(w=>w.method)).toEqual(["PATCH"]);
});

test("cancelling edit returns to the meal log without saving",async({page})=>{
 const shared=await setup(page);await page.getByRole("link",{name:"Edit Chicken and Broccoli"}).first().click();await page.getByLabel("Meal name",{exact:true}).fill("Discard this draft");
 await page.getByRole("button",{name:"Cancel editing",exact:true}).click();await expect(page).toHaveURL(/\/meals\?day=2026-11-30/);expect(shared.writes).toEqual([]);
 await page.getByRole("link",{name:"Edit Chicken and Broccoli"}).first().click();await expect(page.getByLabel("Meal name",{exact:true})).toHaveValue("Chicken and Broccoli");
});

for(const status of ["planned","logged"]){
 test(`delete ${status} refreshes totals, selection and cancelled history`,async({page})=>{
  await setup(page,state("personal",status));const trigger=page.getByRole("button",{name:"Delete Chicken and Broccoli from log"}).first();
  await page.getByRole("checkbox",{name:"Select Chicken and Broccoli for forecasting"}).first().check();await trigger.click();
  const dialog=page.getByRole("dialog",{name:"Delete meal from log?"});await expect(dialog.getByRole("button",{name:"Keep meal",exact:true})).toBeFocused();await dialog.getByRole("button",{name:"Keep meal"}).click();await expect(trigger).toBeFocused();
  await trigger.click();await dialog.getByRole("button",{name:"Delete from log",exact:true}).click();await expect(dialog).not.toBeVisible();
  await expect(page.getByRole("button",{name:"Delete Chicken and Broccoli from log"})).toHaveCount(0);await expect(page.locator(".consumption-card .intake-ring strong")).toHaveText("0");
  await expect(page.getByRole("complementary",{name:"Forecast selection"})).toHaveCount(0);await expect(page.locator(".meal-log-feedback")).toBeFocused();
  await page.getByLabel("Show cancelled history",{exact:true}).check();await expect(page.getByText("Chicken and Broccoli",{exact:true}).first()).toBeVisible();
  await expect(page.getByRole("link",{name:"Edit Chicken and Broccoli"})).toHaveCount(0);
 });
}

test("stale edits reload the current saved revision before another save",async({page})=>{
 const shared=await setup(page);await page.getByRole("link",{name:"Edit Chicken and Broccoli"}).first().click();await expect(page.getByLabel("Meal name",{exact:true})).toHaveValue(shared.meal.name);
 shared.meal.name="Changed elsewhere";shared.meal.revision=2;await page.getByLabel("Meal name",{exact:true}).fill("Stale overwrite");
 await page.getByRole("checkbox",{name:/I reviewed the food matches/}).check();await page.getByRole("button",{name:"Save new revision"}).click();
 await page.getByRole("button",{name:"Reload saved meal"}).click();await expect(page.getByLabel("Meal name",{exact:true})).toHaveValue("Changed elsewhere");
 await page.getByRole("checkbox",{name:/I reviewed the food matches/}).check();await page.getByRole("button",{name:"Save new revision"}).click();await expect(page).toHaveURL(/\/meals\?/);expect(shared.meal.revision).toBe(3);
});

test("simulation deletion uses its saved source and refreshes its own history",async({page})=>{
 const shared=await setup(page,state("simulation"));await page.getByRole("button",{name:"Delete Chicken and Broccoli from log"}).click();await page.getByRole("dialog").getByRole("button",{name:"Delete from log",exact:true}).click();
 await expect(page.getByRole("button",{name:"Delete Chicken and Broccoli from log"})).toHaveCount(0);await page.getByLabel("Show cancelled history").check();await expect(page.getByText("Chicken and Broccoli",{exact:true})).toBeVisible();expect(shared.meal.source_session_id).toBeTruthy();
});

test("failed deletion keeps the row and reuses its receipt key on retry",async({page})=>{
 const shared=state();shared.deleteFailures=1;await setup(page,shared);await page.getByRole("button",{name:"Delete Chicken and Broccoli from log"}).first().click();const dialog=page.getByRole("dialog");await dialog.getByRole("button",{name:"Delete from log",exact:true}).click();
 await expect(dialog.getByRole("alert")).toBeVisible();expect(shared.meal.state).toBe("logged");await dialog.getByRole("button",{name:"Delete from log",exact:true}).click();await expect(dialog).not.toBeVisible();
 expect(shared.writes[0].body.idempotency_key).toBe(shared.writes[1].body.idempotency_key);
});

test("deletion in another tab refreshes this meal log",async({page,context})=>{
 const shared=await setup(page),other=await context.newPage();await setup(other,shared);
 await page.getByRole("button",{name:"Delete Chicken and Broccoli from log"}).first().click();await page.getByRole("dialog").getByRole("button",{name:"Delete from log",exact:true}).click();
 await expect(other.getByRole("button",{name:"Delete Chicken and Broccoli from log"})).toHaveCount(0);await expect(other.getByText(/Meal log changed in another tab/)).toBeVisible();await other.close();
});

test("cancelled history uses original meal day when eaten on another day",async({page})=>{
 const shared=state();shared.meal.recorded_at="2026-11-29T12:00:00Z";await setup(page,shared);
 await page.getByRole("button",{name:"Delete Chicken and Broccoli from log"}).first().click();await page.getByRole("dialog").getByRole("button",{name:"Delete from log",exact:true}).click();await page.getByLabel("Show cancelled history").check();
 await expect(page.getByText("Chicken and Broccoli",{exact:true})).toHaveCount(0);await page.getByLabel("Local day",{exact:true}).fill("2026-11-29");await expect(page.getByText("Chicken and Broccoli",{exact:true}).first()).toBeVisible();
});

test("editing planned to eaten updates its slot, eaten time and nutrition",async({page})=>{
 test.setTimeout(20000);
 const shared=await setup(page,state("personal","planned"));await page.getByRole("link",{name:"Edit Chicken and Broccoli"}).first().click();
 await page.getByLabel("Status",{exact:true}).selectOption("logged");await page.getByLabel(/^Eaten time with timezone/).fill("2026-11-30T13:45");await page.getByRole("combobox",{name:"Meal slot",exact:true}).selectOption("dinner");
 await page.getByRole("checkbox",{name:/I reviewed the food matches/}).check();await page.getByRole("button",{name:"Save new revision"}).click();await expect(page).toHaveURL(/\/meals\?/);
 await expect(page.locator(".consumption-card .intake-ring strong")).toHaveText("200");expect(shared.meal.state).toBe("logged");expect(shared.meal.consumed_at).toBe("2026-11-30T13:45:00.000Z");expect(shared.meal.meal_type).toBe("dinner");
});

test("simulation editing keeps the saved source and returns to simulation history",async({page})=>{
 const shared=await setup(page,state("simulation")),source=shared.meal.source_session_id;
 await page.getByRole("link",{name:"Edit Chicken and Broccoli"}).click();await page.getByLabel("Meal name",{exact:true}).fill("Updated virtual lunch");
 await page.getByRole("checkbox",{name:/I reviewed the food matches/}).check();await page.getByRole("button",{name:"Save new revision"}).click();await expect(page).toHaveURL(/\/demo\/meals\?/);await expect(page.getByText("Updated virtual lunch",{exact:true})).toBeVisible();
 expect(shared.writes[0].body.workspace).toBe("simulation");expect(shared.writes[0].body.source_session_id).toBe(source);
});

test("row actions and confirmation fit narrow screens",async({page},info)=>{
 await setup(page);for(const width of [320,390,768,1280]){await page.setViewportSize({width,height:900});await expect(page.getByRole("link",{name:"Edit Chicken and Broccoli"}).first()).toBeVisible();await expect(page.getByRole("button",{name:"Delete Chicken and Broccoli from log"}).first()).toBeVisible();expect(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth)).toBe(true);}
 await page.setViewportSize({width:390,height:844});await page.screenshot({path:`../.cache/forecast-workspace/meal-actions-${info.project.name}.png`,fullPage:true});
 await page.getByRole("button",{name:"Delete Chicken and Broccoli from log"}).first().click();await page.screenshot({path:`../.cache/forecast-workspace/meal-delete-dialog-${info.project.name}.png`});
});
