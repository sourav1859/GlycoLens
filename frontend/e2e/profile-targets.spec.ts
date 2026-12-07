import { expect,test,type Page } from "@playwright/test";
import { fixture } from "./ui-refresh-fixture";
import { login } from "./account-fixture";

type Goal={nutrient:string;target:number;unit:string;effective_date:string};
type Save={effective_date:string;idempotency_key:string;values:Omit<Goal,"effective_date">[];expected:Omit<Goal,"effective_date">[]};
function references(saved:Goal[]){
 const calorie=saved.find(g=>g.nutrient==="calories"),examples:Record<number,number[]>={2000:[250,100,66.7,28],2200:[275,110,73.3,30.8],2400:[300,120,80,33.6]};
 const grams=calorie&&examples[calorie.target];
 return grams?[...saved,...["carbs_g","protein_g","fat_g","fiber_g"].flatMap((nutrient,index)=>saved.some(g=>g.nutrient===nutrient)?[]:[{nutrient,target:grams[index],unit:"g",effective_date:calorie!.effective_date,source:"calorie_reference"}])]:saved;
}
function state(goals:Goal[]=[]){return {goals,writes:[] as Save[],failure:0};}
async function setup(page:Page,shared=state()){
 await fixture(page);
 const exact=(day:string)=>shared.goals.filter(g=>g.effective_date===day).map(({nutrient,target,unit})=>({nutrient,target,unit})).sort((a,b)=>a.nutrient.localeCompare(b.nutrient));
 const active=(day:string)=>Object.values(Object.fromEntries(shared.goals.filter(g=>g.effective_date<=day).sort((a,b)=>a.effective_date.localeCompare(b.effective_date)).map(g=>[g.nutrient,g])));
 await page.route("**/api/v1/**",async route=>{
  const url=new URL(route.request().url()),path=url.pathname,day=url.searchParams.get("day")??"2026-11-30";
  if(path==="/api/v1/nutrition/targets"){
   if(route.request().method()==="GET")return route.fulfill({json:{values:exact(day),active:active(day)}});
   const body=route.request().postDataJSON() as Save;shared.writes.push(body);
   if(shared.failure){const status=shared.failure;shared.failure=0;return route.fulfill({status,json:{detail:"Synthetic target save failure"}});}
   if(JSON.stringify(body.expected)!==JSON.stringify(exact(body.effective_date)))return route.fulfill({status:409,json:{detail:"Targets changed"}});
   for(const value of body.values){shared.goals=shared.goals.filter(g=>g.effective_date!==body.effective_date||g.nutrient!==value.nutrient);shared.goals.push({...value,effective_date:body.effective_date});}
   return route.fulfill({json:{values:exact(body.effective_date)}});
  }
  if(path==="/api/v1/home"||path==="/api/v1/nutrition"){
   const nutrients=Object.fromEntries(["calories","carbs_g","protein_g","fat_g","fiber_g"].map(n=>[n,{total:n==="calories"?200:10,known_total:n==="calories"?200:10,missing_meals:0,known_meals:1}]));
   return route.fulfill({json:{available:true,workspace:"personal",timezone:"UTC",clock_at:"2026-11-30T17:00:00Z",source:null,day,days:[{day,meal_count:1,nutrients}],goals:references(active(day)),meals:[]}});
  }
  return route.fallback();
 });
 return shared;
}
const input=(page:Page)=>page.getByRole("spinbutton",{name:"Daily calorie target (kcal/day)"});
const save=(page:Page)=>page.getByRole("button",{name:"Save target",exact:true});

test("Profile reference is opt-in and a saved custom goal appears across personal summaries",async({page},info)=>{
 const shared=await setup(page);await login(page);await page.goto("/profile");
 await expect(input(page)).toHaveValue("");expect(shared.writes).toHaveLength(0);
 await page.getByRole("button",{name:"Use 2,000 kcal reference"}).click();await expect(input(page)).toHaveValue("2000");expect(shared.writes).toHaveLength(0);
 await input(page).fill("2200");await save(page).click();await expect(page.getByText("Your targets have been saved.")).toBeVisible();
 expect(shared.writes[0].values).toEqual([{nutrient:"calories",target:2200,unit:"kcal"}]);
 await page.reload();await expect(input(page)).toHaveValue("2200");
 if(info.project.name==="mobile")await page.screenshot({path:"../.cache/forecast-workspace/profile-calorie-target-mobile.png",fullPage:true});
 for(const path of ["/meals","/home","/nutrition"]){await page.goto(path);await expect(page.getByText("of 2200 kcal target",{exact:true})).toBeVisible();}
});

test("inherited goals stay visible and calorie-only saving preserves other nutrients",async({page})=>{
 const shared=await setup(page,state([{nutrient:"calories",target:2000,unit:"kcal",effective_date:"2026-11-24"},{nutrient:"protein_g",target:90,unit:"g",effective_date:"2026-11-30"}]));
 await login(page);await page.goto("/profile");await expect(input(page)).toHaveValue("2000");
 await expect(page.getByText(/2,000 kcal\/day.*2026-11-24/)).toBeVisible();
 await input(page).fill("2200");await save(page).click();await expect(page.getByText("Your targets have been saved.")).toBeVisible();
 expect(shared.writes[0].expected).toEqual([{nutrient:"protein_g",target:90,unit:"g"}]);
 expect(shared.goals.filter(g=>g.nutrient==="protein_g")).toEqual([{nutrient:"protein_g",target:90,unit:"g",effective_date:"2026-11-30"}]);
 await page.goto("/meals?day=2026-11-29&view=daily");await expect(page.getByText("of 2000 kcal target",{exact:true})).toBeVisible();
});

test("future targets do not change today's target and history stays read-only",async({page})=>{
 await setup(page,state([{nutrient:"calories",target:2000,unit:"kcal",effective_date:"2026-11-24"}]));await login(page);await page.goto("/profile");
 await expect(input(page)).toHaveValue("2000");await page.getByLabel(/^Effective local date/).fill("2026-12-01");
 await expect(input(page)).toHaveValue("2000");await input(page).fill("2400");await save(page).click();await expect(page.getByText("Your targets have been saved.")).toBeVisible();
 await page.goto("/meals");await expect(page.getByText("of 2000 kcal target",{exact:true})).toBeVisible();
 await page.goto("/meals?day=2026-12-01&view=daily");await expect(page.getByText("of 2400 kcal target",{exact:true})).toBeVisible();
 await page.goto("/profile");await page.getByLabel(/^Effective local date/).fill("2026-11-29");await expect(input(page)).toBeDisabled();await expect(save(page)).toBeDisabled();
});

test("failed saves reuse the receipt and stale saves require reloading authoritative values",async({page})=>{
 const shared=await setup(page);await login(page);await page.goto("/profile");await input(page).fill("2200");shared.failure=503;
 await save(page).click();await expect(page.locator("#calorie-target").getByRole("alert")).toContainText("Retry keeps the same request key");
 await save(page).click();await expect(page.getByText("Your targets have been saved.")).toBeVisible();expect(shared.writes[0]).toEqual(shared.writes[1]);
 shared.goals=[{nutrient:"calories",target:2300,unit:"kcal",effective_date:"2026-11-30"}];await input(page).fill("2400");await save(page).click();
 await expect(page.locator("#calorie-target").getByRole("alert")).toContainText("Targets changed elsewhere");await expect(save(page)).toBeDisabled();
 await page.getByRole("button",{name:"Reload targets"}).click();await expect(input(page)).toHaveValue("2300");
});

test("saving in another tab refreshes a meal-log target",async({page,context})=>{
 const shared=await setup(page);await login(page);await page.goto("/meals");await expect(page.getByRole("link",{name:"Set calorie target in Profile"})).toBeVisible();
 const profile=await context.newPage();await setup(profile,shared);await profile.goto("/profile");await input(profile).fill("2200");await save(profile).click();
 await expect(profile.getByText("Your targets have been saved.")).toBeVisible();await expect(page.getByText("of 2200 kcal target",{exact:true})).toBeVisible();await profile.close();
});

test("another tab cannot overwrite unsaved Profile entries without a reload",async({page,context})=>{
 const shared=await setup(page);await login(page);await page.goto("/profile");await input(page).fill("2100");
 const other=await context.newPage();await setup(other,shared);await other.goto("/profile");await input(other).fill("2200");await save(other).click();
 await expect(other.getByText("Your targets have been saved.")).toBeVisible();
 await expect(page.getByText(/Your unsaved entries remain here/)).toBeVisible();await expect(input(page)).toHaveValue("2100");await expect(save(page)).toBeDisabled();
 await page.getByRole("button",{name:"Reload targets"}).click();await expect(input(page)).toHaveValue("2200");await other.close();
});

test("Profile card and controls fit small screens",async({page})=>{
 await setup(page);await login(page);await page.goto("/profile");await expect(input(page)).toBeVisible();
 for(const width of [320,390,768,1280]){await page.setViewportSize({width,height:900});expect(await page.evaluate(()=>document.documentElement.scrollWidth<=window.innerWidth)).toBe(true);}
});

test("calculated Profile macros follow calories and appear as labelled references in the meal log",async({page},info)=>{
 const shared=await setup(page,state([{nutrient:"calories",target:2200,unit:"kcal",effective_date:"2026-11-24"}]));await login(page);await page.goto("/profile");
 await expect(page.getByRole("spinbutton",{name:"Carbohydrate (g)",exact:true})).toHaveValue("275");
 await expect(page.getByRole("spinbutton",{name:"Protein (g)",exact:true})).toHaveValue("110");
 await expect(page.getByRole("spinbutton",{name:"Fat (g)",exact:true})).toHaveValue("73.3");
 await expect(page.getByRole("spinbutton",{name:"Fiber (g)",exact:true})).toHaveValue("30.8");
 await input(page).fill("2400");await expect(page.getByRole("spinbutton",{name:"Carbohydrate (g)",exact:true})).toHaveValue("300");await save(page).click();await expect(page.getByText("Your targets have been saved.")).toBeVisible();
 expect(shared.writes[0].values).toEqual([{nutrient:"calories",target:2400,unit:"kcal"}]);
 await page.reload();await expect(page.getByRole("spinbutton",{name:"Fat (g)",exact:true})).toHaveValue("80");
 await page.locator("#calorie-target").screenshot({path:`../.cache/forecast-workspace/profile-macro-targets-${info.project.name}.png`});
 await page.goto("/meals");await expect(page.getByText("Calculated adult reference",{exact:true})).toHaveCount(4);
 await expect(page.getByText("20 g / 300 g",{exact:true})).toBeVisible();await expect(page.getByRole("progressbar",{name:"Fiber target",exact:true})).toBeVisible();
 await page.goto("/meals?day=2026-11-29&view=daily");await expect(page.getByText("20 g / 275 g",{exact:true})).toBeVisible();
});

test("custom macro grams persist across calorie changes and show as custom in summaries",async({page})=>{
 const shared=await setup(page,state([{nutrient:"calories",target:2200,unit:"kcal",effective_date:"2026-11-24"}]));await login(page);await page.goto("/profile");
 for(const [name,value] of [["Carbohydrate","280"],["Protein","125"],["Fat","75"],["Fiber","35"]])await page.getByRole("spinbutton",{name:`${name} (g)`,exact:true}).fill(value);
 await save(page).click();await expect(page.getByText("Your targets have been saved.")).toBeVisible();expect(shared.writes[0].values).toHaveLength(4);
 await input(page).fill("2400");await expect(page.getByRole("spinbutton",{name:"Protein (g)",exact:true})).toHaveValue("125");await save(page).click();await expect(page.getByText("Your targets have been saved.")).toBeVisible();
 await page.reload();await expect(page.getByRole("spinbutton",{name:"Carbohydrate (g)",exact:true})).toHaveValue("280");
 await page.goto("/meals");await expect(page.getByText("Custom target",{exact:true})).toHaveCount(4);await expect(page.getByText("10 g / 125 g",{exact:true})).toBeVisible();
});
