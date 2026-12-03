import { expect, test, type Page } from "@playwright/test";
import { login, mockAccount } from "./account-fixture";
import { comparisonFixture } from "./context-comparison-fixture";
import { authoredComparison, succeededComparison } from "../src/features/context-comparison/authored-fixture";

for (const slot of ["breakfast", "lunch", "dinner", "snack"]) test(`CA all-slot entry: ${slot}`, async ({ page }) => {
  const f = await comparisonFixture(page, false, slot);
  await page.getByRole("button", { name: `Select ${slot}`, exact: true }).click();
  await page.getByRole("button", { name: "Review forecast (1)" }).click();
  const modal = page.getByRole("dialog");
  await expect(modal.getByText(`Authored ${slot}`, { exact: true })).toBeVisible();
  await modal.getByLabel("Virtual source", { exact: true }).selectOption(f.source);
  await modal.getByLabel(/I confirm these entries/).check();
  await modal.getByRole("radio", { name: "Compare C0–C3 inputs" }).check();
  await modal.getByRole("button", { name: "Review comparison inputs" }).click();
  await modal.getByLabel(/I reviewed these saved portions/).check();
  await modal.getByRole("button", { name: "Save and open comparison" }).click();
  await expect(page).toHaveURL(/demo\/context-comparisons\/authored-request$/);
  expect(f.created()).toBe(1); expect(f.executed()).toBe(0);
  await page.getByRole("button", { name: "Run or resume comparison" }).click();
  await expect(page.getByText("Comparison status: SUCCEEDED.")).toBeVisible();
  expect(f.executed()).toBe(4);
});

async function savedPage(page: Page, value = succeededComparison()) {
  const account = await mockAccount(page); account.preferences.timezone = "America/New_York";
  let writes = 0;
  await page.route("**/api/v1/research/context-comparisons**", route => {
    if (route.request().method() !== "GET") writes++;
    return route.fulfill({ json: value });
  });
  await login(page); await page.goto("/demo/context-comparisons/authored-request");
  await expect(page.getByText("Comparison status: SUCCEEDED.")).toBeVisible();
  return { writes: () => writes };
}

test("CA historical evaluation stays separate from the unmatched saved scenario", async ({ page }) => {
  const f = await savedPage(page);
  await expect(page.getByText(/No matching observed outcome is attached/)).toBeVisible();
  await page.getByRole("link", { name: "View historical research evaluation" }).click();
  await expect(page).toHaveURL(/demo\/research-results$/);
  await expect(page.getByRole("heading", { name: "Research evaluation results" })).toBeVisible();
  await expect(page.getByText(/102 eligible.*3,533 matched meals/)).toBeVisible();
  await expect(page.getByText(/do not measure the accuracy of your selected meal/)).toBeVisible();
  expect(await page.evaluate(() => document.documentElement.scrollWidth <= window.innerWidth)).toBe(true);
  expect(f.writes()).toBe(0);
});

for (const view of ["Curves", "Differences", "Matrix", "Values"]) test(`CA saved ${view}: logout, Back and next-owner isolation`, async ({ page }) => {
  const value = succeededComparison(); value.groups[0].input.meals[0].name = "OWNER-A-PRIVATE-FIXTURE";
  const f = await savedPage(page, value);
  await page.getByRole("button", { name: view, exact: true }).click();
  await page.getByRole("button", { name: "Sign out", exact: true }).click();
  await expect(page).toHaveURL(/auth\/sign-in/);
  await page.goBack();
  await expect(page.getByRole("region", { name: "Chronos comparison visualizations" })).toHaveCount(0);
  await mockAccount(page, true, "10000000-0000-4000-8000-000000000002");
  await page.route("**/api/v1/research/context-comparisons**", route => route.fulfill({ status: 404, json: { detail: "COMPARISON_NOT_FOUND" } }));
  await login(page); await page.goto("/demo/context-comparisons/authored-request");
  await expect(page.getByText("Comparison history unavailable")).toBeVisible();
  await expect(page.getByText("OWNER-A-PRIVATE-FIXTURE")).toHaveCount(0);
  expect(f.writes()).toBe(0);
});

for (const view of ["Curves", "Differences", "Matrix", "Values"]) test(`CA saved ${view}: sign-out in another tab clears the private view`, async ({ page, context }) => {
  const f = await savedPage(page);
  await page.getByRole("button", { name: view, exact: true }).click();
  const other = await context.newPage();
  await mockAccount(other);
  await other.goto("/settings");
  await other.getByRole("button", { name: "Sign out", exact: true }).click();
  await expect(other).toHaveURL(/auth\/sign-in/);
  await expect(page.getByText("Sign in to continue", { exact: true })).toBeVisible();
  await expect(page.getByRole("region", { name: "Chronos comparison visualizations" })).toHaveCount(0);
  expect(f.writes()).toBe(0);
});

test("CA saved history handles pagination, empty results and a recoverable read error", async ({ page }) => {
  await mockAccount(page);
  let error = true, writes = 0;
  await page.route("**/api/v1/research/context-comparisons**", route => {
    if (route.request().method() !== "GET") writes++;
    if (error) return route.fulfill({ status: 503, json: { detail: "Authored temporary read failure" } });
    const offset = new URL(route.request().url()).searchParams.get("offset");
    return route.fulfill({ json: offset === "20" ? { requests: [], has_more: false } : { requests: [{ id: "authored-request", created_at: "2026-01-02T12:00:00Z", state: "SUCCEEDED" }], has_more: true } });
  });
  await login(page); await page.goto("/demo/context-comparisons");
  await expect(page.getByText("Comparison history unavailable")).toBeVisible();
  error = false; await page.getByRole("button", { name: "Refresh saved history" }).click();
  await expect(page.getByRole("link", { name: "View comparison result" })).toBeVisible();
  await page.getByRole("button", { name: "Next comparisons" }).click();
  await expect(page.getByText("No saved input comparisons yet.")).toBeVisible();
  await expect(page.getByRole("button", { name: "Next comparisons" })).toBeDisabled();
  await page.getByRole("button", { name: "Previous comparisons" }).click();
  await expect(page.getByRole("link", { name: "View comparison result" })).toBeVisible();
  expect(writes).toBe(0);
});

for (const [origin, expected] of [["2026-03-08T06:30:00Z", /EDT/], ["2026-11-01T05:30:00Z", /EST/]] as const) test(`CA account-local DST across a saved two-hour grid: ${origin}`, async ({ page }) => {
  const value = succeededComparison();
  value.groups[0].input.origin = origin;
  for (const variant of value.variants) {
    variant.definition.origin = origin; variant.response!.origin = origin;
    variant.response!.history = variant.response!.history.map((p, i) => ({ ...p, at: new Date(Date.parse(origin) - (23 - i) * 300000).toISOString() }));
  }
  const f = await savedPage(page, value);
  await page.getByRole("button", { name: "Values", exact: true }).click();
  await expect(page.getByRole("table", { name: /All saved median values/ })).toContainText(expected);
  await expect(page.getByRole("table", { name: /All saved median values/ }).getByRole("row")).toHaveCount(25);
  expect(f.writes()).toBe(0);
});

test("CA retry reconciles a failed request and resumes only unfinished contexts", async ({ page }) => {
  await mockAccount(page); const value = authoredComparison(); let calls = 0, fail = true;
  value.variants[0] = succeededComparison().variants[0];
  await page.route("**/api/v1/research/context-comparisons**", route => {
    if (route.request().url().endsWith("/execute-next")) {
      calls++;
      if (fail) { fail = false; return route.fulfill({ status: 503, json: { detail: "Authored interrupted response" } }); }
      const index = value.variants.findIndex(v => v.state === "READY");
      value.variants[index] = succeededComparison().variants[index];
      if (value.variants.every(v => v.state === "SUCCEEDED")) value.state = "SUCCEEDED";
    }
    return route.fulfill({ json: value });
  });
  await login(page); await page.goto("/demo/context-comparisons/authored-request");
  await page.getByRole("button", { name: "Run or resume comparison" }).click();
  await expect(page.getByRole("alert").filter({ hasText: "Reconcile" })).toBeVisible();
  await expect(page.getByRole("status").filter({ hasText: "1 of 4 results saved" })).toBeVisible();
  await page.getByRole("button", { name: "Run or resume comparison" }).click();
  await expect(page.getByText("Comparison status: SUCCEEDED.")).toBeVisible();
  expect(calls).toBe(4); expect(value.variants[0].attempt_count).toBe(1);
});
