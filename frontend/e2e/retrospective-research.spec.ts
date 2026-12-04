import { expect, test } from "@playwright/test";
import { mockAccount, login } from "./account-fixture";

test("retrospective study is discoverable, read-only and usable at narrow widths", async({page}) => {
  await mockAccount(page);
  await login(page);
  const computations:string[]=[];
  page.on("request",r=>{if(/execute|forecast.*previews/.test(new URL(r.url()).pathname))computations.push(r.url());});
  await page.goto("/demo/research-results");
  await page.getByRole("link",{name:"View retrospective Manchester evaluation"}).click();
  await expect(page).toHaveURL(/\/demo\/research-results\/retrospective$/);
  await expect(page.getByRole("heading",{name:"Manchester C0–C3 evaluation",level:1})).toBeVisible();
  await expect(page.getByText(/not fresh independent confirmation/)).toBeVisible();
  await expect(page.getByRole("img",{name:/Chronos mean absolute/})).toBeVisible();
  await expect(page.getByRole("table",{name:/LightGBM participant-average/})).toBeVisible();
  for(const width of [320,390,768,1440]) {
    await page.setViewportSize({width,height:900});
    expect(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth)).toBe(true);
  }
  await page.getByText("Exclusions and frozen protocol",{exact:true}).click();
  await expect(page.getByText(/Protocol SHA-256:/)).toBeVisible();
  await page.reload();
  await expect(page.getByRole("heading",{name:"What was evaluated"})).toBeVisible();
  expect(computations).toHaveLength(0);
});

test("missing-input results switch context without model computation", async({page})=>{
  await mockAccount(page);await login(page);
  const computations:string[]=[];
  page.on("request",r=>{if(/execute|forecast.*previews/.test(new URL(r.url()).pathname))computations.push(r.url());});
  await page.goto("/demo/research-results/retrospective");
  await page.getByRole("link",{name:"View missing-input evaluation"}).click();
  await expect(page.getByRole("heading",{name:"Missing-input evaluation",level:1})).toBeVisible();
  await page.getByLabel("Research model").selectOption("lightgbm");
  await page.getByLabel("Input context").selectOption("C0");
  await expect(page.getByText(/C0 control: all conditions have identical/)).toBeVisible();
  await page.getByLabel("Input context").selectOption("C3");
  await expect(page.getByText(/not recalibrated for missing inputs/)).toBeVisible();
  await expect(page.getByRole("table",{name:/Selected model and context/})).toBeVisible();
  for(const width of [320,390,768,1440]){await page.setViewportSize({width,height:900});expect(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth)).toBe(true);}
  await page.getByText("Horizon errors and paired exploratory intervals",{exact:true}).click();
  await expect(page.getByRole("table",{name:"Horizon errors and matched-cohort uncertainty"})).toBeVisible();
  expect(computations).toHaveLength(0);
});
