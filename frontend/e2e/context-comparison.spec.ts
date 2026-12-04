import { expect,test } from "@playwright/test";
import { comparisonFixture } from "./context-comparison-fixture";
import { succeededComparison } from "../src/features/context-comparison/authored-fixture";
import { mockAccount } from "./account-fixture";

test("CA sign-in retains both fields before the first authenticated navigation",async({page})=>{
 await mockAccount(page);
 await page.goto("/auth/sign-in");
 const email=page.getByLabel("Email address"),password=page.getByLabel("Password",{exact:true});
 await email.fill("synthetic@example.invalid");
 await password.fill("synthetic passphrase only");
 await expect(email).toHaveValue("synthetic@example.invalid");
 await expect(password).toHaveValue("synthetic passphrase only");
 const token=page.waitForRequest(r=>new URL(r.url()).pathname.endsWith("/auth/v1/token"));
 await page.getByRole("button",{name:"Sign in",exact:true}).click();
 expect((await token).postDataJSON().email).toBe("synthetic@example.invalid");
 await expect(page).not.toHaveURL(/\/auth\/sign-in/);
});

test("CA source preparation retains model choices and requires a new review",async({page})=>{
 const f=await comparisonFixture(page);
 const newSource="84000000-0000-4000-8000-000000000002";
 await page.route("**/api/v1/research/context-comparisons/capabilities",r=>r.fulfill({json:{enabled:true,models:[{key:"chronos",label:"Chronos",available:true},{key:"lightgbm_withholding",label:"LightGBM diagnostic",available:true}]}}));
 await page.route("**/api/v1/simulation/scenario",r=>r.fulfill({json:{source_session_id:newSource,forecast_origin:"2026-01-02T12:10:00Z"}}));
 await page.getByRole("button",{name:"Select meals for this day"}).click();
 await page.getByRole("button",{name:"Review forecast (1)"}).click();
 const modal=page.getByRole("dialog");
 await modal.getByLabel("Virtual source",{exact:true}).selectOption(f.source);
 await modal.getByLabel(/I confirm these entries/).check();
 await modal.getByRole("radio",{name:"Compare C0–C3 inputs"}).check();
 await modal.getByLabel("LightGBM diagnostic",{exact:true}).check();
 await modal.getByLabel("Chronos",{exact:true}).uncheck();
 await modal.getByLabel(/C3 · Add protein/).uncheck();
 await modal.getByRole("button",{name:"Review comparison inputs"}).click();
 await modal.getByLabel(/I reviewed these saved portions/).check();
 await modal.getByRole("button",{name:"Prepare 48-hour source for comparison"}).click();
 await expect(modal.getByLabel("Virtual source",{exact:true})).toHaveValue(newSource);
 await expect(modal.getByLabel("LightGBM diagnostic",{exact:true})).toBeChecked();
 await expect(modal.getByLabel("Chronos",{exact:true})).not.toBeChecked();
 await expect(modal.getByLabel(/C3 · Add protein/)).not.toBeChecked();
 await expect(modal.getByRole("button",{name:"Save and open comparison"})).toHaveCount(0);
 const preview=page.waitForRequest("**/research/context-comparisons/previews");
 await modal.getByRole("button",{name:"Review comparison inputs"}).click();
 expect((await preview).postDataJSON()).toMatchObject({execution_source_id:newSource,contexts:["C0","C1","C2"],models:["lightgbm_withholding"]});
 await expect(modal.getByLabel(/I reviewed these saved portions/)).not.toBeChecked();
 expect(f.created()).toBe(0);expect(f.executed()).toBe(0);
});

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
