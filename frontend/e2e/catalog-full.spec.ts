import { expect,test,type Page } from "@playwright/test";
import { login,mockAccount } from "./account-fixture";
const rid="81000000-0000-4000-8000-000000000001",sid="82000000-0000-4000-8000-000000000001",iid="83000000-0000-4000-8000-000000000001",mid="84000000-0000-4000-8000-000000000001";
const nutrients={calories:"800",carbs_g:"100",protein_g:"40",fat_g:"20",fiber_g:"10"};
const entry={kind:"recipe",source_id:sid,name:"Synthetic full catalog recipe",basis:"per_recipe",basis_grams:null,yield_servings:"4",fingerprint:"a".repeat(64),nutrients,components:[{source_id:iid,grams:"40",is_optional:true}]};
const summary={kind:"recipe",source_id:sid,name:entry.name,can_log:true,can_customize_draft:true,can_lookup_barcode:false,reason_codes:[]};
const detail={...summary,discovery_release_id:rid,snapshot_id:rid,brand:null,description:"Synthetic full-catalog test data",instructions:["Review the ingredients and batch yield."],source_url:"https://example.invalid/source",source_label:"Synthetic fixture",reported_nutrition:nutrients,reported_basis:"per_recipe",servings:"4",serving_size_g:null,canonical:{release_id:rid,kind:"recipe",source_id:sid,entry}};
async function fixture(page:Page){
 await mockAccount(page);let saved:Record<string,unknown>|undefined;let favorite=false;let providerCalls=0;let latestUnknown=false;
 const meal={workspace:"personal",id:mid,name:"Synthetic customized recipe",recorded_at:"2026-11-24T12:00:00Z",consumed_at:null,state:"planned",revision:1,source_session_id:null,meal_type:null,calories:60,carbs_g:6,protein_g:3,fat_g:1.5,fiber_g:.6,nutrition_provenance:{food_snapshots:[],catalog_snapshots:[],customization_snapshots:[{kind:"customized_recipe",release_id:rid,source_id:sid,entry_fingerprint:entry.fingerprint,batch_yield:4,consumed_servings:1.5,parent_entry:entry,components:[{line:0,source_id:iid,name:"Synthetic ingredient",grams:80,included:true}]}]}};
 await page.route("**/api/v1/**",async route=>{
  const url=new URL(route.request().url()),path=url.pathname;
  if(path==="/api/v1/catalog/status"){await route.fulfill({json:{enabled:true,counts:{recipe:33194,product:11397,ingredient:5429},cuisines:[],categories:[]}});return;}
  if(path==="/api/v1/catalog/browse"){latestUnknown=url.searchParams.get("q")==="unknown";await route.fulfill({json:{release_id:rid,entries:[latestUnknown?{...summary,can_log:false,can_customize_draft:false,reason_codes:["NUTRIENT_MISSING"]}:summary],next_cursor:null}});return;}
  if(path.endsWith("/components")){await route.fulfill({json:{entries:[{id:iid,ingredient_id:iid,name:"Synthetic ingredient",quantity:"40",unit:"g",grams:"40",is_optional:true}],next_cursor:null}});return;}
  if(path.startsWith("/api/v1/catalog/discovery/")){await route.fulfill({json:latestUnknown?{...detail,can_log:false,can_customize_draft:false,reason_codes:["NUTRIENT_MISSING"],reported_nutrition:{...nutrients,fiber_g:null},canonical:null}:detail});return;}
  if(path===`/api/v1/catalog/${rid}/recipe/${sid}`){await route.fulfill({json:{release_id:rid,entry}});return;}
  if(path==="/api/v1/catalog/favorites/v2"){if(route.request().method()==="POST"){favorite=route.request().postDataJSON().enabled;await route.fulfill({json:{enabled:favorite}});}else await route.fulfill({json:{favorites:favorite?[{target:"discovery",release_id:rid,kind:"recipe",source_id:sid,name:entry.name,available:true,can_log:!latestUnknown}]:[],next_cursor:null}});return;}
  if(path==="/api/v1/catalog/favorites"){await route.fulfill({json:{favorites:[]}});return;}
  if(path==="/api/v1/nutrition"){await route.fulfill({json:{available:true,days:[],goals:[]}});return;}
  if(path==="/api/v1/meals/preview"){const item=route.request().postDataJSON().items[0];const grams=Number(item.components[0].grams)*Number(item.consumed_servings)/Number(item.batch_yield);await route.fulfill({json:{totals:{calories:grams*2,carbs_g:grams*.2,protein_g:grams*.1,fat_g:grams*.05,fiber_g:grams*.02}}});return;}
  if(path==="/api/v1/meals"&&route.request().method()==="POST"){saved=route.request().postDataJSON();await route.fulfill({json:{meal_id:mid,revision:1}});return;}
  if(path===`/api/v1/meals/${mid}`){await route.fulfill({json:[meal]});return;}
  if(path.startsWith("/api/v1/catalog/lookup/")){if(path.endsWith("00000000000017")){await route.fulfill({status:404,json:{detail:"No catalog match"}});return;}await route.fulfill({json:{...detail,kind:"product",name:"Synthetic catalog product",can_customize_draft:false,can_lookup_barcode:true,reported_basis:"per_serving",canonical:{release_id:rid,kind:"product",source_id:sid,entry:{...entry,kind:"product",name:"Synthetic catalog product",basis:"per_100g",basis_grams:"100",yield_servings:null,components:undefined}}}});return;}
  if(path.startsWith("/api/v1/foods/barcode/")){providerCalls++;await route.fulfill({json:{id:iid,name:"Synthetic provider product",source:"synthetic_provider",source_food_id:"fixture",nutrient_basis_g:100,calories:200,carbs_g:20,protein_g:10,fat_g:5,fiber_g:2}});return;}
  await route.fallback();
 });return {saved:()=>saved,providerCalls:()=>providerCalls};
}

test("complete catalog browsing preserves unknowns, favorites and responsive source details",async({page})=>{
 await fixture(page);await login(page);await page.goto("/search");await page.getByLabel("Food name, brand or keyword").fill("unknown");await page.getByRole("button",{name:"Search catalog",exact:true}).click();await page.getByRole("button",{name:"View details"}).click();
 await expect(page.getByRole("button",{name:"Meal logging unavailable"})).toBeDisabled();await expect(page.locator("dd").filter({hasText:/^Unknown/})).toBeVisible();
 await page.getByRole("button",{name:"View source ingredients"}).click();await expect(page.getByText(/Synthetic ingredient · 40/)).toBeVisible();await page.getByRole("button",{name:"Save favorite"}).click();await page.goto("/favorites");await page.getByRole("link",{name:"View source details"}).click();await expect(page.getByRole("button",{name:"Meal logging unavailable"})).toBeDisabled();
 for(const width of [320,390,1280]){await page.setViewportSize({width,height:900});expect(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth)).toBe(true);}
 await page.setViewportSize(test.info().project.name==="mobile"?{width:390,height:844}:{width:1280,height:900});await page.getByRole("button",{name:"Save favorite"}).focus();await expect(page.getByRole("button",{name:"Save favorite"})).toBeFocused();await page.screenshot({path:`../.cache/catalog-full-${test.info().project.name}.png`,fullPage:true});
});
test("customized batches keep whole-batch grams and invalidate reviewed totals after an edit",async({page})=>{
 const f=await fixture(page);await login(page);await page.goto(`/meals/new?catalog_target=discovery&catalog_release=${rid}&catalog_kind=recipe&catalog_source=${sid}`);await page.getByRole("button",{name:"Customize ingredient amounts"}).click();await expect(page.getByRole("checkbox",{name:"Include Synthetic ingredient"})).toBeChecked();
 await page.getByLabel("Customized servings in this meal").fill("1.5");await page.getByRole("button",{name:"Calculate totals for review"}).click();await expect(page.locator("dd").filter({hasText:/^30 kcal/})).toBeVisible();await page.getByRole("checkbox",{name:/I reviewed/}).check();
 await page.getByLabel("Whole-batch grams, ingredient 1").fill("80");await expect(page.getByRole("checkbox",{name:/I reviewed/})).not.toBeChecked();await expect(page.getByRole("button",{name:"Save reviewed meal"})).toBeDisabled();await page.getByRole("button",{name:"Calculate totals for review"}).click();await expect(page.locator("dd").filter({hasText:/^60 kcal/})).toBeVisible();await page.getByRole("checkbox",{name:/I reviewed/}).check();await page.getByRole("button",{name:"Save reviewed meal"}).click();await expect(page).toHaveURL(new RegExp(`/meals/${mid}$`));
 expect(f.saved()?.items).toMatchObject([{kind:"customized_recipe",batch_yield:"4",consumed_servings:"1.5",components:[{grams:"80",included:true}]}]);expect(f.saved()?.expected_totals).toMatchObject({calories:60});await expect(page.getByText(/nutrition recalculated from the included ingredients/)).toBeVisible();
});
test("simulation discovery keeps meal links in its own workspace",async({page})=>{
 await fixture(page);await login(page);await page.goto("/demo/search");await page.getByRole("button",{name:"Search catalog",exact:true}).click();await page.getByRole("button",{name:"View details"}).click();await expect(page.getByRole("link",{name:"Use in a meal"})).toHaveAttribute("href",new RegExp("^/demo/meals/new\\?catalog_target=discovery"));
});
test("product scan checks catalog first and requires explicit provider fallback",async({page})=>{
 const f=await fixture(page);await login(page);await page.goto("/meals/new");await page.getByRole("button",{name:"Product scan",exact:true}).click();await page.getByLabel("Barcode number").fill("00000000000000");await page.getByRole("button",{name:"Look up product",exact:true}).click();await expect(page.getByRole("heading",{name:"Synthetic catalog product"})).toBeVisible();expect(f.providerCalls()).toBe(0);await page.getByRole("button",{name:"Add catalog product"}).click();await expect(page.getByLabel("Amount in this meal (g)")).toHaveValue("100");
 await page.getByLabel("Barcode number").fill("00000000000017");await page.getByRole("button",{name:"Look up product",exact:true}).click();await expect(page.getByRole("button",{name:"Try external product provider"})).toBeVisible();expect(f.providerCalls()).toBe(0);await page.getByRole("button",{name:"Try external product provider"}).click();await expect(page.getByText("Synthetic provider product",{exact:true})).toBeVisible();expect(f.providerCalls()).toBe(1);
});

for(const failedPath of ["status","lookup"]){
 test(`catalog ${failedPath} outage offers explicit provider fallback without concealing the error`,async({page})=>{
  const f=await fixture(page);await login(page);await page.goto("/meals/new");await page.getByRole("button",{name:"Product scan",exact:true}).click();
  await page.route(failedPath==="status"?"**/api/v1/catalog/status":"**/api/v1/catalog/lookup/**",route=>route.fulfill({status:503,json:{detail:"Synthetic catalog outage"}}));
  await page.getByLabel("Barcode number").fill("00000000000000");await page.getByRole("button",{name:"Look up product",exact:true}).click();await expect(page.getByRole("alert").filter({hasText:"Synthetic catalog outage"})).toBeVisible();expect(f.providerCalls()).toBe(0);
  await page.getByRole("button",{name:"Try external product provider"}).click();await expect(page.getByText("Synthetic provider product",{exact:true})).toBeVisible();expect(f.providerCalls()).toBe(1);
 });
}

test("a browsing-only catalog barcode remains a catalog match",async({page})=>{
 const f=await fixture(page);await login(page);await page.goto("/meals/new");await page.getByRole("button",{name:"Product scan",exact:true}).click();
 await page.route("**/api/v1/catalog/lookup/**",route=>route.fulfill({json:{...detail,kind:"product",name:"Synthetic browsing product",can_log:false,can_customize_draft:false,can_lookup_barcode:true,canonical:null}}));
 await page.getByLabel("Barcode number").fill("00000000000000");await page.getByRole("button",{name:"Look up product",exact:true}).click();await expect(page.getByRole("heading",{name:"Synthetic browsing product"})).toBeVisible();await expect(page.getByText("Meal logging is unavailable for this source product.")).toBeVisible();await expect(page.getByRole("button",{name:"Try external product provider"})).toHaveCount(0);expect(f.providerCalls()).toBe(0);
});

test("simulation favorites retain discovery deep links and calculation availability",async({page})=>{
 await fixture(page);await login(page);await page.goto("/demo/search");await page.getByLabel("Food name, brand or keyword").fill("unknown");await page.getByRole("button",{name:"Search catalog",exact:true}).click();await page.getByRole("button",{name:"View details"}).click();await page.getByRole("button",{name:"Save favorite"}).click();await page.goto("/demo/favorites");
 const source=page.getByRole("link",{name:"View source details"});await expect(source).toHaveAttribute("href",new RegExp("^/demo/search\\?catalog_target=discovery"));await source.click();await expect(page.getByRole("button",{name:"Meal logging unavailable"})).toBeDisabled();await expect(page).toHaveURL(/\/demo\/search\?/);
});

test("copying a customized meal restores batch choices without duplicate expanded ingredients",async({page})=>{
 await fixture(page);await login(page);await page.goto(`/meals/new?copy=${mid}`);await expect(page.getByLabel("Whole-batch grams, ingredient 1")).toHaveValue("80");await expect(page.getByLabel("Customized servings in this meal")).toHaveValue("1.5");await expect(page.getByLabel("Amount in this meal (g)")).toHaveCount(0);await expect(page.getByLabel("Meal name")).toHaveValue("Copy of Synthetic customized recipe");await page.getByRole("button",{name:"Calculate totals for review"}).click();await expect(page.locator("dd").filter({hasText:/^60 kcal/})).toBeVisible();
});

test("logout and a different account cannot inherit customized drafts or favorite state",async({page})=>{
 await fixture(page);await login(page);await page.goto(`/meals/new?catalog_target=discovery&catalog_release=${rid}&catalog_kind=recipe&catalog_source=${sid}`);await page.getByRole("button",{name:"Customize ingredient amounts"}).click();await page.getByLabel("Whole-batch grams, ingredient 1").fill("80");
 page.on("dialog",dialog=>void dialog.accept());await page.getByRole("button",{name:"Sign out",exact:true}).click();await expect(page).toHaveURL(/\/auth\/sign-in/);
 await mockAccount(page,true,"10000000-0000-4000-8000-000000000099");await login(page);await page.goto("/meals/new");await expect(page.getByLabel("Meal name")).toHaveValue("My meal");await expect(page.getByLabel("Whole-batch grams, ingredient 1")).toHaveCount(0);
 await page.goto("/favorites");await expect(page.getByText(entry.name,{exact:true})).toHaveCount(0);await page.goto("/demo/meals/new");await expect(page.getByLabel("Whole-batch grams, ingredient 1")).toHaveCount(0);
});
