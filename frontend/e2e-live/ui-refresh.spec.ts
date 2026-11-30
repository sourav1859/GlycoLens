import {test,expect} from "@playwright/test";
import {readFileSync} from "node:fs";
import {resolve} from "node:path";
test("UI22 real production Home, search, detail, calendar, nutrition and logout",async({page})=>{
 const path=process.env.GLYCOLENS_UI22_BROWSER_FIXTURE;if(!path||!resolve(path).startsWith(resolve("../.cache/ui-refresh/")))throw Error("Guarded private fixture required");
 const fixture=JSON.parse(readFileSync(path,"utf8"));expect(fixture.project_ref).toBe("ecynkzptuslkuhjikzfc");
 await page.goto("/auth/sign-in");await page.getByLabel("Email address").fill(fixture.email);await page.getByLabel("Password",{exact:true}).fill(fixture.password);await page.getByRole("button",{name:"Sign in",exact:true}).click();await expect(page).toHaveURL(/\/home$/);
 await expect(page.locator(".recipe-card")).toHaveCount(50,{timeout:30000});await expect(page.getByRole("heading",{name:"Food scanner"})).toBeVisible();await page.screenshot({path:"../.cache/ui-refresh/nov30/production-home.png",fullPage:true});
 await page.goto("/search");await expect(page.getByRole("tab",{name:/Recipes/})).toBeVisible();await page.getByLabel("Food name, brand or keyword").fill("paneer");await page.getByRole("button",{name:"Search catalog",exact:true}).click();await expect(page.locator(".recipe-card").first()).toBeVisible();await page.locator(".recipe-card").first().getByRole("link",{name:"View details"}).click();await expect(page.getByRole("heading",{name:"At a glance"})).toBeVisible();await expect(page.getByRole("heading",{name:"Preparation"})).toBeVisible();
 await page.goto("/meals");await page.getByRole("button",{name:"monthly",exact:true}).click();await expect(page.locator(".meal-calendar>button")).toHaveCount(42,{timeout:20000});await page.screenshot({path:"../.cache/ui-refresh/nov30/production-calendar.png",fullPage:true});
 await page.goto("/nutrition");await expect(page.getByRole("heading",{name:"Seven-day intake"})).toBeVisible();await expect(page.getByText("No calorie target set")).toBeVisible();await page.screenshot({path:"../.cache/ui-refresh/nov30/production-nutrition.png",fullPage:true});await page.getByRole("button",{name:"Sign out",exact:true}).click();await expect(page).toHaveURL(/\/auth\/sign-in/,{timeout:30000});
});
