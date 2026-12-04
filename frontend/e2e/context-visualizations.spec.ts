import { expect, test, type Page } from "@playwright/test";
import { cpus, platform } from "node:os";
import { login, mockAccount } from "./account-fixture";
import { succeededComparison } from "../src/features/context-comparison/authored-fixture";

function visualFixture(twoModels = false) {
  const value = succeededComparison();
  for (const [i, v] of value.variants.entries()) for (const p of v.response!.forecast) {
    p.q50_mg_dl = 100 + p.minute / 60 + i * p.minute / 300;
    p.q10_mg_dl = p.q50_mg_dl - 2 - i;
    p.q90_mg_dl = p.q50_mg_dl + 2 + i;
  }
  if (twoModels) {
    const native = structuredClone(value.variants);
    for (const v of native) {
      v.id = "native-" + v.id; v.definition.option = "lightgbm_withholding";
      v.definition.identity = { ...v.definition.identity, experiment: "frozen_information_withholding", history_samples: 288 };
      v.response!.history = Array.from({ length: 288 }, (_, i) => ({ at: new Date(Date.parse(v.response!.origin) - (287 - i) * 300000).toISOString(), value: 120 }));
      v.response!.interval_kind = "legacy_calibration";
    }
    value.variants.push(...native);
    value.links.push(...native.map(v => ({ group_id: "group-0", variant_id: v.id })));
  }
  return value;
}
async function open(page: Page, twoModels = false) {
  const account = await mockAccount(page); account.preferences.timezone = "America/New_York";
  const value = visualFixture(twoModels);
  await page.route("**/api/v1/research/context-comparisons/**", route => route.fulfill({ json: value }));
  await login(page);
  await page.goto("/demo/context-comparisons/authored-request");
  await expect(page.getByText("Comparison status: SUCCEEDED.")).toBeVisible();
}

test("VIS locked glucose scale survives band and history switches without computation", async ({page}) => {
  await open(page);
  const panel=page.getByRole("region",{name:"Chronos comparison visualizations"});
  const writes:string[]=[];
  page.on("request",r=>{if(new URL(r.url()).pathname.startsWith("/api/v1/")&&r.method()!=="GET")writes.push(r.url());});
  await panel.getByText("Set exact axis limits").click();
  const lower=panel.getByLabel("Glucose lower (mg/dL)"),upper=panel.getByLabel("Glucose upper (mg/dL)");
  const original=[await lower.inputValue(),await upper.inputValue()];
  await panel.getByLabel("Keep glucose scale fixed").check();
  await panel.getByLabel("Uncertainty bands").selectOption("compare");
  expect([await lower.inputValue(),await upper.inputValue()]).toEqual(original);
  await expect(panel.getByText(/values extend beyond/)).toBeVisible();
  await panel.getByLabel("Time focus").selectOption("overview");
  expect([await lower.inputValue(),await upper.inputValue()]).toEqual(original);
  await expect(panel.getByRole("status",{name:"Chart range"})).toContainText("Time -115 to +120");
  await panel.getByLabel("Keep glucose scale fixed").uncheck();
  expect([await lower.inputValue(),await upper.inputValue()]).not.toEqual(original);
  await expect(panel.getByText(/Forecast values stay unchanged/)).toBeVisible();
  expect(writes).toEqual([]);
});

test("VIS zoom, shared cursor, matched bands and linked views are read-only", async ({ page }, info) => {
  await open(page);
  const writes: string[] = [];
  page.on("request", request => { if (new URL(request.url()).pathname.startsWith("/api/v1/") && request.method() !== "GET") writes.push(request.url()); });
  const panel = page.getByRole("region", { name: "Chronos comparison visualizations" });
  await panel.getByLabel("Zoom axis").selectOption("time");
  await panel.getByRole("button", { name: "Zoom in", exact: true }).focus(); await page.keyboard.press("Enter");
  await expect(panel.getByRole("status", { name: "Chart range" })).toContainText("Time 35 to +95");
  await panel.getByRole("button", { name: "Reset view" }).click();
  await panel.getByLabel("Uncertainty bands").selectOption("compare");
  const key = panel.getByRole("group", { name: "Band color key" });
  for (const label of ["C0 · Teal", "C1 · Orange", "C2 · Blue", "C3 · Purple"]) await expect(key).toContainText(label);
  await key.screenshot({ path: `../.cache/context-comparison/band-color-key-${info.project.name}.png` });
  await expect(panel.locator("polygon[data-band]")).toHaveCount(4);
  await expect(panel.locator("polygon[data-band-pattern]")).toHaveCount(4);
  expect(await panel.locator("polygon[data-band]").evaluateAll(polygons => polygons.every(p => p.getAttribute("fill") === p.closest("svg")!.querySelector(`polyline[data-context="${p.getAttribute("data-band")}"]`)!.getAttribute("stroke")))).toBe(true);
  await panel.getByRole("button", { name: "Isolate C2 band" }).click();
  await expect(panel.locator("polygon[data-band]")).toHaveCount(1);
  await panel.getByRole("button", { name: "Show enabled bands" }).click();
  const slider = panel.getByRole("slider"); await slider.focus(); await page.keyboard.press("End");
  await expect(slider).toHaveValue("120");
  const graph = panel.locator("svg.interactive-comparison"), box = (await graph.boundingBox())!;
  const svgWidth = Number((await graph.getAttribute("viewBox"))!.split(" ")[2]);
  const client = { x: box.x + (65 + (60 - 5) / 115 * (svgWidth - 110)) / svgWidth * box.width, y: box.y + box.height / 2 };
  if (info.project.name === "mobile") await page.touchscreen.tap(client.x, client.y); else await page.mouse.click(client.x, client.y);
  await expect(slider).toHaveValue("60");
  await page.screenshot({ path: `../.cache/context-comparison/visual-bands-${info.project.name}.png`, fullPage: true });
  await graph.screenshot({ path: `../.cache/context-comparison/visual-plot-${info.project.name}.png` });
  await panel.getByRole("button", { name: "Differences", exact: true }).click();
  await expect(panel.locator("polygon[data-band]")).toHaveCount(0);
  await expect(panel.getByText(/Higher or lower prediction relative/)).toBeVisible();
  await panel.getByRole("button", { name: "Matrix", exact: true }).click();
  await expect(slider).toHaveValue("60");
  await panel.getByRole("button", { name: /C1, \+90 minutes/ }).click();
  await expect(slider).toHaveValue("90");
  await panel.getByRole("button", { name: "Values", exact: true }).click();
  await expect(panel.getByRole("table", { name: /All saved median values/ }).getByRole("row")).toHaveCount(25);
  expect(writes).toEqual([]);
  await page.reload(); await expect(page.getByText("Comparison status: SUCCEEDED.")).toBeVisible();
  // Account bootstrapping on full reload is separate from read-only chart actions.
  expect(writes.filter(url => !url.endsWith("/me/bootstrap"))).toEqual([]);
});

test("VIS matrix reaches every reading at small widths and retains readable alternatives", async ({ page }, info) => {
  await open(page);
  const panel = page.getByRole("region", { name: "Chronos comparison visualizations" });
  await panel.getByRole("button", { name: "Matrix", exact: true }).click();
  await panel.getByLabel("Matrix horizons").selectOption("all");
  for (const width of [320, 390, 768, 1440]) {
    await page.setViewportSize({ width, height: 900 });
    expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(true);
    const table = panel.getByRole("table", { name: /Saved reading matrix/ });
    await expect(table.getByRole("columnheader")).toHaveCount(width <= 700 ? 7 : 25);
    if (width <= 700) {
      for (let p = 0; p < 4; p++) {
        await expect(panel.getByText(`Showing readings ${p * 6 + 1}–${p * 6 + 6} of 24`, { exact: false })).toBeVisible();
        if (p < 3) await panel.getByRole("button", { name: "Next readings" }).click();
      }
      await expect(panel.getByRole("button", { name: /C3, \+120 minutes/ })).toBeVisible();
      for (let p = 0; p < 3; p++) await panel.getByRole("button", { name: "Previous readings" }).click();
    }
  }
  await page.setViewportSize({ width: 640, height: 900 });
  await page.emulateMedia({ forcedColors: "active" });
  await panel.getByRole("button", { name: "Curves", exact: true }).click();
  await panel.getByLabel("Uncertainty bands").selectOption("compare");
  await expect(panel.getByRole("button", { name: "Isolate C1 band" })).toBeVisible();
  await expect(panel.locator("polygon[data-band]").first()).toHaveCSS("fill", "none");
  await page.emulateMedia({ forcedColors: "none" });
  await page.screenshot({ path: `../.cache/context-comparison/visual-narrow-${info.project.name}.png`, fullPage: true });
});

test("VIS eight-curve fixture has isolated model panels and measured interaction latency", async ({ page, browser, browserName }, info) => {
  await open(page, true);
  const writes: string[] = [];
  page.on("request", request => { if (new URL(request.url()).pathname.startsWith("/api/v1/") && request.method() !== "GET") writes.push(request.url()); });
  await expect(page.getByRole("region", { name: /comparison visualizations/ })).toHaveCount(2);
  const panels = page.getByRole("region", { name: /comparison visualizations/ });
  for (const panel of await panels.all()) await panel.getByLabel("Uncertainty bands").selectOption("compare");
  await expect(page.locator("polygon[data-band]")).toHaveCount(8);
  const samples = await panels.first().evaluate(async el => {
    const buttons = [...el.querySelectorAll("button")];
    const zoom = buttons.find(b => b.textContent === "Zoom in")!, reset = buttons.find(b => b.textContent === "Reset view")!;
    const values: number[] = [];
    for (let i = 0; i < 30; i++) {
      const start = performance.now(); (i % 2 ? reset : zoom).click();
      await new Promise<void>(resolve => requestAnimationFrame(() => requestAnimationFrame(() => resolve())));
      values.push(performance.now() - start);
    }
    return values.sort((a, b) => a - b);
  });
  const p95 = samples[Math.ceil(samples.length * 0.95) - 1];
  await info.attach("visualization-performance", { body: JSON.stringify({ p95_ms: p95, samples, forecast_points: 192, browser: browserName, browser_version: browser.version(), channel: info.project.use.channel ?? "playwright-engine", project: info.project.name, platform: platform(), cpu: cpus()[0].model, logical_cpus: cpus().length }), contentType: "application/json" });
  expect(p95).toBeLessThanOrEqual(100);
  expect(writes).toEqual([]);
  await expect(panels.nth(1).getByRole("status", { name: "Chart range" })).toContainText("Fitted view");
});
