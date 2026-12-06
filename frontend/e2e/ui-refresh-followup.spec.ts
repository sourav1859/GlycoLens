import {test,expect,type Page} from "@playwright/test";
import {login} from "./account-fixture";
import {fixture,rid,sid} from "./ui-refresh-fixture";

const modal=(page:Page)=>page.getByRole("dialog",{name:"Log this meal?"});
async function openFirst(page:Page){await page.getByRole("button",{name:"Add to log",exact:true}).first().click();await expect(modal(page)).toBeVisible();}

test("UI22F Home and Search stage once in place, cancel and restore focus",async({page})=>{
 const f=await fixture(page);await login(page);await expect(page.locator(".recipe-card")).toHaveCount(50);
 const add=page.getByRole("button",{name:"Add to log",exact:true}).first();await add.focus();await add.press("Enter");
 await expect(modal(page).getByLabel("Amount in this meal (servings)")).toHaveCount(1);await expect(modal(page).locator("dd").filter({hasText:/^200 kcal/})).toBeVisible();await expect(page).toHaveURL(/\/home$/);
 await expect(modal(page).getByRole("button",{name:"Add to meal draft"})).toHaveCount(0);await expect(modal(page).getByLabel("Recipe yield in servings")).toHaveCount(0);
 await page.keyboard.press("Escape");await expect(modal(page)).not.toBeVisible();await expect(add).toBeFocused();expect(f.saved()).toBeUndefined();
 await openFirst(page);await expect(modal(page).getByLabel("Amount in this meal (servings)")).toHaveCount(1);await modal(page).getByRole("button",{name:"Cancel",exact:true}).click();
 await page.goto("/search?kind=recipe&q=paneer&sort=name_asc");await expect(page.locator(".recipe-card")).toHaveCount(25);const url=page.url();await page.evaluate(()=>scrollTo(0,300));const y=await page.evaluate(()=>scrollY);
 await openFirst(page);await modal(page).getByRole("button",{name:"Cancel",exact:true}).click();expect(page.url()).toBe(url);expect(await page.evaluate(()=>scrollY)).toBe(y);expect(f.saved()).toBeUndefined();
});

test("UI22F picker is single-row at every viewport and retains selected date/slot",async({page},info)=>{
 await fixture(page,{longTitles:true});await login(page);await page.goto("/meals");await page.getByRole("button",{name:"Add breakfast",exact:true}).click();const dialog=page.getByRole("dialog",{name:"Quick add meal"});await expect(dialog.locator(".recipe-card")).toHaveCount(25);
 for(const width of [320,390,768,1440]){
  await page.setViewportSize({width,height:900});
  const geometry=await dialog.locator(".recipe-grid").evaluate(el=>({columns:getComputedStyle(el).gridTemplateColumns.split(" ").length,overflow:el.scrollWidth>el.clientWidth}));expect(geometry).toEqual({columns:1,overflow:false});
  expect(await dialog.evaluate(el=>el.scrollWidth<=el.clientWidth)).toBe(true);
 }
 await page.screenshot({path:`../.cache/ui-refresh/followup/${info.project.name}-picker.png`});
 await dialog.getByRole("button",{name:"Add to log",exact:true}).first().click();await expect(dialog.getByLabel("Meal slot")).toHaveValue("breakfast");await expect(dialog.getByLabel("Meal time with timezone")).toHaveValue("2026-11-30T12:00");await expect(dialog.locator("dd").filter({hasText:/^200 kcal/})).toBeVisible();
 for(const width of [320,390,768,1440]){await page.setViewportSize({width,height:900});expect(await dialog.evaluate(el=>el.scrollWidth<=el.clientWidth)).toBe(true);}
 await page.screenshot({path:`../.cache/ui-refresh/followup/${info.project.name}-review.png`});
 await page.keyboard.press("Escape");await page.getByLabel("Local day",{exact:true}).fill("2026-11-01");await page.getByRole("button",{name:"Add dinner",exact:true}).click();await dialog.getByRole("button",{name:"Add to log",exact:true}).first().click();await expect(dialog.getByLabel("Meal slot")).toHaveValue("dinner");await expect(dialog.getByLabel("Meal time with timezone")).toHaveValue("2026-11-01T12:00");
});

test("UI22F picker controls, nested filters, empty results and search failure recover",async({page})=>{
 await fixture(page);let fail=true;await page.route("**/catalog/browse?**",route=>{if(new URL(route.request().url()).searchParams.get("q")==="outage"&&fail){fail=false;return route.fulfill({status:503,json:{detail:"Synthetic picker outage"}});}return route.fallback();});
 await login(page);await page.goto("/meals");await page.getByRole("button",{name:"Add breakfast",exact:true}).click();const dialog=page.getByRole("dialog",{name:"Quick add meal"});await expect(dialog.locator(".recipe-card")).toHaveCount(25);
 await dialog.getByRole("tab",{name:/Recipes/}).press("ArrowRight");await expect(dialog.getByRole("tab",{name:/Products/})).toBeFocused();await expect(dialog.locator(".product-card")).toHaveCount(2);
 await dialog.getByRole("button",{name:"Filters",exact:true}).click();const filters=page.getByRole("dialog",{name:"Filters",exact:true});await expect(filters.getByLabel("Product category")).toBeVisible();await filters.getByRole("button",{name:"Apply filters"}).click();await expect(filters).not.toBeVisible();
 await dialog.getByRole("tab",{name:/Ingredients/}).click();await expect(dialog.locator(".ingredient-card")).toHaveCount(2);await dialog.getByRole("tab",{name:/Recipes/}).click();
 await dialog.getByLabel("Food name, brand or keyword").fill("zznomatch");await dialog.getByRole("button",{name:"Search catalog",exact:true}).click();await expect(dialog.getByText(/No matching foods/)).toBeVisible();
 await dialog.getByLabel("Food name, brand or keyword").fill("outage");await dialog.getByRole("button",{name:"Search catalog",exact:true}).click();await expect(dialog.getByRole("alert")).toContainText("Synthetic picker outage");await dialog.getByRole("button",{name:"Retry",exact:true}).click();await expect(dialog.locator(".recipe-card")).toHaveCount(25);await page.keyboard.press("Escape");
});

test("UI22F failed save retains review and retry uses the same identity once",async({page})=>{
 const f=await fixture(page);const payloads:Record<string,unknown>[]=[];await page.route("**/api/v1/meals",route=>{if(route.request().method()!=="POST")return route.fallback();payloads.push(route.request().postDataJSON());if(payloads.length===1)return route.fulfill({status:503,json:{detail:"Synthetic save retry"}});return route.fallback();});
 await login(page);await openFirst(page);const dialog=modal(page);await expect(dialog.locator("dd").filter({hasText:/^200 kcal/})).toBeVisible();await dialog.getByRole("checkbox",{name:/I reviewed/}).check();const save=dialog.getByRole("button",{name:"Save reviewed meal"});await save.click();await expect(dialog.getByRole("alert")).toContainText("Synthetic save retry");await expect(dialog.getByLabel("Amount in this meal (servings)")).toHaveValue("1");await expect(save).toBeEnabled();await save.evaluate(el=>{(el as HTMLButtonElement).click();(el as HTMLButtonElement).click();});await expect(dialog).not.toBeVisible();expect(payloads).toHaveLength(2);expect(payloads[1].idempotency_key).toBe(payloads[0].idempotency_key);expect(f.saved()?.idempotency_key).toBe(payloads[0].idempotency_key);
});

test("UI22F closing before clock lookup completes restores a usable draft",async({page})=>{
 await fixture(page);let hold=true,release!:()=>void;const gate=new Promise<void>(r=>{release=r;});await page.route("**/api/v1/nutrition",async route=>{if(hold)await gate;await route.fallback();});
 await login(page);await openFirst(page);let dialog=modal(page);await expect(dialog.locator("dd").filter({hasText:/^200 kcal/})).toBeVisible();await expect(dialog.getByLabel("Meal time with timezone")).toHaveValue("");await dialog.getByRole("button",{name:"Cancel",exact:true}).click();hold=false;
 await openFirst(page);dialog=modal(page);await expect(dialog.getByLabel("Meal time with timezone")).toHaveValue(/2026-11-30T/);await expect(dialog.getByLabel("Amount in this meal (servings)")).toHaveCount(1);release();await dialog.getByRole("button",{name:"Cancel",exact:true}).click();
});

test("UI22F Pantry Raid portions preview automatically and save reviewed Eaten once",async({page})=>{
 const f=await fixture(page);await page.route("**/catalog/discovery/**",async route=>{
  if(new URL(route.request().url()).pathname.endsWith("components"))return route.fulfill({json:{entries:[],next_cursor:null}});
  const nutrients={calories:"1933.5",carbs_g:"196.15",protein_g:"147.79",fat_g:"47.91",fiber_g:"60.62"};
  const entry={kind:"recipe",source_id:sid,name:'"Pantry Raid" Chicken Enchilada Casserole',basis:"per_recipe",basis_grams:null,yield_servings:"4",fingerprint:"a".repeat(64),nutrients};
  return route.fulfill({json:{kind:"recipe",source_id:sid,name:entry.name,can_log:true,can_customize_draft:false,can_lookup_barcode:false,reason_codes:[],discovery_release_id:rid,snapshot_id:rid,reported_nutrition:nutrients,reported_basis:"per_recipe",servings:"4",canonical:{release_id:rid,kind:"recipe",source_id:sid,entry}}});
 });
 await page.route("**/meals/preview",route=>{const amount=Number(route.request().postDataJSON().items[0].amount);return route.fulfill({json:{totals:{calories:483.375*amount,carbs_g:49.0375*amount,protein_g:36.9475*amount,fat_g:11.9775*amount,fiber_g:15.155*amount}}});});
 await login(page);await openFirst(page);const dialog=modal(page),amount=dialog.getByLabel("Amount in this meal (servings)"),confirm=dialog.getByRole("checkbox",{name:/I reviewed/});
 for(const [value,calories] of [["1","483.4"],["1.5","725.1"],["2","966.8"]]){await amount.fill(value);await expect(dialog.locator("dd").filter({hasText:`${calories} kcal`})).toBeVisible();}
 await confirm.check();await amount.fill("");await expect(confirm).not.toBeChecked();await expect(dialog.getByRole("button",{name:"Save reviewed meal"})).toBeDisabled();await amount.fill("1.5");await expect(dialog.locator("dd").filter({hasText:"725.1 kcal"})).toBeVisible();
 await dialog.getByLabel("Status",{exact:true}).selectOption("logged");await confirm.check();await dialog.getByRole("button",{name:"Save reviewed meal"}).click();await expect(dialog).not.toBeVisible();expect(f.saved()?.state).toBe("logged");for(const [key,value] of Object.entries({calories:725.0625,carbs_g:73.55625,protein_g:55.42125,fat_g:17.96625,fiber_g:22.7325}))expect((f.saved()?.expected_totals as Record<string,number>)[key]).toBeCloseTo(value,8);expect(f.saved()?.items).toMatchObject([{amount:"1.5",unit:"servings"}]);expect(f.saved()?.consumed_at).toBeTruthy();
});

test("UI22F pending preview and retry never show false unknown source facts",async({page})=>{
 await fixture(page);let attempts=0;await page.route("**/meals/preview",async route=>{attempts++;if(attempts===1)return route.fulfill({status:503,json:{detail:"Synthetic temporary failure"}});return route.fulfill({json:{totals:{calories:0,carbs_g:0,protein_g:1,fat_g:2,fiber_g:null}}});});
 await login(page);await openFirst(page);const dialog=modal(page);await expect(dialog.getByRole("alert")).toContainText("Nutrition calculation failed");await expect(dialog.getByRole("button",{name:"Save reviewed meal"})).toBeDisabled();await expect(dialog.locator("dd").filter({hasText:"Unknown"})).toHaveCount(0);
 await dialog.getByRole("button",{name:"Retry calculation"}).click();await expect(dialog.locator("dd").filter({hasText:/^0 kcal/})).toBeVisible();await expect(dialog.locator("dd").filter({hasText:/^Unknown g/})).toHaveCount(1);await expect(dialog.getByRole("checkbox",{name:/I reviewed/})).not.toBeChecked();
});

test("UI22F source-only recipe shows qualified 620 kcal per serving and stays blocked",async({page},info)=>{
 await fixture(page,{unknown:true});await page.route("**/catalog/discovery/**",route=>{
  if(new URL(route.request().url()).pathname.endsWith("components"))return route.fulfill({json:{entries:[],next_cursor:null}});
  return route.fulfill({json:{kind:"recipe",source_id:sid,name:'"Antipasto" Pasta With Sausage, Artichoke Hearts, and Sun-Dried Tomatoes',can_log:false,can_customize_draft:false,can_lookup_barcode:false,reason_codes:["SOURCE_REQUIRES_REVIEW"],discovery_release_id:rid,snapshot_id:rid,reported_nutrition:{calories:"620",carbs_g:"66",protein_g:"26.5",fat_g:"27.4",fiber_g:"7"},reported_basis:"per_serving",servings:"1",canonical:null}});
 });
 await login(page);await page.goto(`/recipes/${sid}?release=${rid}&target=discovery`);await expect(page.locator(".at-glance")).toContainText("620 kcal per serving");await expect(page.locator(".at-glance")).toContainText("Source-reported; requires review");await expect(page.locator(".at-glance")).toContainText("1 serving");await expect(page.getByRole("button",{name:"Meal logging unavailable"})).toBeDisabled();await expect(page.locator(".nutrition-calories dd")).toHaveText("620 kcal");
 await page.setViewportSize({width:320,height:900});expect(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth)).toBe(true);await page.screenshot({path:`../.cache/ui-refresh/followup/${info.project.name}-source-calories.png`,fullPage:true});
});


test("UI27 invalid eaten time stays invalid and cannot silently use the planned time",async({page})=>{
 await fixture(page);await login(page);await page.goto("/meals");await page.getByRole("button",{name:"Add dinner",exact:true}).click();const dialog=page.getByRole("dialog",{name:"Quick add meal"});await dialog.getByRole("button",{name:"Add to log",exact:true}).first().click();await dialog.getByLabel("Status",{exact:true}).selectOption("logged");await dialog.getByLabel("Eaten time with timezone").fill("");await expect(dialog.getByLabel("Eaten time with timezone")).toHaveValue("");await expect(dialog.getByRole("alert")).toContainText("Choose a complete local date and time");await dialog.getByRole("checkbox",{name:/I reviewed the food matches/}).check();await expect(dialog.getByRole("button",{name:"Save reviewed meal",exact:true})).toBeDisabled();const save=dialog.getByRole("button",{name:"Save reviewed meal",exact:true});await save.scrollIntoViewIfNeeded();const labelBox=await dialog.getByRole("checkbox",{name:/I reviewed the food matches/}).locator("..").boundingBox();const saveBox=await save.boundingBox();expect(labelBox!.y+labelBox!.height).toBeLessThanOrEqual(saveBox!.y);await page.keyboard.press("Escape");
});
