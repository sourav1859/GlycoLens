import { expect,test } from "@playwright/test";
import { comparisonFixture } from "./context-comparison-fixture";
import { authoredComparison,succeededComparison } from "../src/features/context-comparison/authored-fixture";

const id="91000000-0000-4000-8000-000000000001";
const summary={kind:"comparison",id,created_at:"2026-12-06T17:00:00Z",state:"SUCCEEDED",source:"virtual",source_label:"Virtual simulation",food_workspace:"personal",grouping:"combined_meal",task:"Input comparison",meals:[{name:"Lunch",revision:2,items:[{name:"Chicken a La Impress Me",amount:1,unit:"servings"}],more_items:0}],meal_count:1,group_count:1,models:[{option:"chronos",context:"C0",model_id:"amazon/chronos-2",model_version:"authored-v1"}],completed:1,total:1,blocked:0,origin:"2026-01-02T12:00:00Z",last_origin:"2026-01-02T12:00:00Z",captured_at:null,meal_inputs_used:null,href:`/demo/context-comparisons/${id}`};

test("Forecasts offers both sources and starts reviewed virtual comparisons",async({page})=>{
 const flow=await comparisonFixture(page,true);await page.goto("/forecasts");
 await expect(page.getByRole("heading",{name:"Forecasts",exact:true})).toBeVisible();await expect(page.getByRole("button",{name:/^Dexcom sandbox/})).toBeVisible();
 await page.getByRole("radio",{name:"Compare C0–C3 inputs",exact:true}).check();await page.getByRole("checkbox",{name:/Authored dinner/}).check();await page.getByRole("button",{name:"Review input comparison",exact:true}).click();
 const dialog=page.getByRole("dialog");await dialog.getByLabel("Virtual source",{exact:true}).selectOption(flow.source);await dialog.getByLabel(/I confirm these entries/).check();await dialog.getByRole("button",{name:"Review comparison inputs",exact:true}).click();await dialog.getByLabel(/I reviewed these saved portions, recorded source events/).check();await dialog.getByRole("button",{name:"Save and open comparison",exact:true}).click();
 await expect(page).toHaveURL(/\/demo\/context-comparisons\//);expect(flow.executed()).toBe(0);await expect(page.getByRole("navigation",{name:"Main navigation",exact:true})).toBeVisible({visible:test.info().project.name!=="mobile"});
 await page.getByRole("button",{name:"Run or resume comparison",exact:true}).click();await expect(page.getByRole("region",{name:"Forecast progress",exact:true})).toBeVisible();await expect(page.getByText("Comparison status: SUCCEEDED.",{exact:true})).toBeVisible();expect(flow.executed()).toBe(4);
});

test("history shows frozen recipe details and opens saved results without computing",async({page})=>{
 const flow=await comparisonFixture(page);
 await page.route("**/api/v1/forecast-activity?**",route=>route.fulfill({json:{schema_version:"forecast-activity-1",activities:[summary],has_more:false,next_cursor:null}}));
 await page.route(`**/api/v1/research/context-comparisons/${id}`,route=>route.fulfill({json:{...succeededComparison(),id}}));
 await page.goto("/forecasts?view=history");await expect(page.getByText(/Chicken a La Impress Me · 1 servings/)).toBeVisible();await expect(page.getByText("Combined meal",{exact:true})).toBeVisible();await page.getByRole("link",{name:"View result",exact:true}).click();await expect(page).toHaveURL(new RegExp(id));expect(flow.executed()).toBe(0);
 await expect(page.getByRole("link",{name:"Open saved comparison",exact:true})).toHaveCount(0);
 await page.screenshot({path:`../.cache/forecast-workspace/comparison-${test.info().project.name}.png`,fullPage:true});
});

test("simulation uses shared frame at narrow widths with no personal add action",async({page})=>{
 await comparisonFixture(page);await page.route(`**/api/v1/research/context-comparisons/${id}`,route=>route.fulfill({json:{...authoredComparison(),id}}));await page.goto(`/demo/context-comparisons/${id}`);
 await expect(page.getByRole("region",{name:"Virtual simulation workspace",exact:true})).toBeVisible();await expect(page.getByRole("heading",{name:"Saved input comparison",exact:true,level:1})).toBeVisible();
 expect(await page.locator("main").count()).toBe(1);expect(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth)).toBe(true);
 if(test.info().project.name==="mobile")await page.getByRole("button",{name:"Add a simulation meal",exact:true}).click();else await page.getByRole("button",{name:"Add simulation meal",exact:true}).click();
 await expect(page.getByRole("dialog",{name:"Choose a simulation session",exact:true})).toBeVisible();await page.keyboard.press("Escape");await page.getByRole("link",{name:"Exit simulation",exact:true}).click();await expect(page).toHaveURL(/\/home$/);
});

test("slow client history has meaningful loading and retry",async({page})=>{
 await comparisonFixture(page);let release!:()=>void;const gate=new Promise<void>(r=>{release=r;});
 await page.route("**/api/v1/forecast-activity?**",async route=>{await gate;await route.fulfill({status:503,json:{detail:"Authored history degradation"}});});await page.goto("/forecasts?view=history");await expect(page.getByText("Loading saved activity…",{exact:true})).toBeVisible();release();await expect(page.getByText("Activity unavailable",{exact:true})).toBeVisible();await expect(page.getByRole("button",{name:"Try again",exact:true})).toBeVisible();
});
