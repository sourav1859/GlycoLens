import { expect, test, type Page } from "@playwright/test";
import { fixture, mid } from "./ui-refresh-fixture";
import { login } from "./account-fixture";
import { readinessFixture } from "./dexcom-context-fixture";

async function setup(page: Page) {
  await fixture(page);
  const readiness = readinessFixture();
  let reads = 0, fail = false;
  const mutations: string[] = [];
  await page.route("**/api/v1/**", async route => {
    const path = new URL(route.request().url()).pathname;
    if (path.endsWith("/forecast-selections/capabilities")) return route.fulfill({ json: { enabled: true } });
    if (path.endsWith("/forecast-selections/resolve")) return route.fulfill({ json: { meals: [{ id: mid, name: "Authored snack", revision: 1, state: "logged", workspace: "personal", source_session_id: null, meal_type: "snack", recorded_at: readiness.origin, consumed_at: readiness.origin, carbs_g: 15, calories: 100, protein_g: 1, fat_g: 1, fiber_g: 1, nutrition_provenance: { food_snapshots: [] } }] } });
    if (!path.includes("/integrations/dexcom/sandbox/")) return route.fallback();
    if (route.request().method() !== "GET") mutations.push(path);
    if (path.endsWith("/context-readiness")) {
      reads++;
      return fail ? route.fulfill({ status: 409, json: { detail: "SOURCE_CHANGED_RECHECK_READINESS" } }) : route.fulfill({ json: readiness });
    }
    if (path.endsWith("/status")) return route.fulfill({ json: { enabled: true, connected: true, source: { id: "authored-source", state: "active", last_sync_at: readiness.captured_at }, origin: readiness.origin, lag_seconds: 3600 } });
    if (path.endsWith("/timeline")) return route.fulfill({ json: { points: [], next_cursor: null } });
    if (path.endsWith("/forecast-capabilities")) return route.fulfill({ json: { origin: readiness.origin, captured_at: readiness.captured_at, lag_seconds: 3600, history_ready: true, usable_samples: 24, required_samples: 24, options: [{ key: "chronos_dexcom_trend_v1", label: "Chronos · CGM-only trend", available: true, reasons: [] }] } });
    return route.fulfill({ status: 422, json: { detail: "Unexpected assessment operation" } });
  });
  await login(page);
  return { reads: () => reads, mutations, fail: () => { fail = true; } };
}

test("connections show scoped source blockers and refresh without compute or sync", async ({ page }) => {
  const f = await setup(page);
  await page.goto("/settings/connections");
  const panel = page.getByRole("region", { name: "Dexcom C1–C3 readiness" });
  await expect(panel.getByText("C1 · Recorded insulin · unavailable")).toBeVisible();
  await panel.getByText("Review C1–C3 source requirements").click();
  await expect(panel.getByText(/252\/288 aligned readings/)).toBeVisible();
  await expect(panel.getByText(/does not prove complete delivery/).first()).toBeVisible();
  await expect(panel.getByText(/Personal saved meals are not verified/)).toBeVisible();
  await panel.getByRole("button", { name: "Refresh C1–C3 assessment" }).click();
  await expect(panel.getByText("C3 · Add protein, fat and fibre · unavailable")).toBeVisible();
  expect(f.reads()).toBe(2);
  expect(f.mutations).toEqual([]);
  expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(true);
  await panel.getByText("Review C1–C3 source requirements").click();
  await panel.screenshot({ path: `../.cache/dexcom-readiness/${test.info().project.name}-panel.png` });
  await page.getByRole("button", { name: "Sign out", exact: true }).click();
  await expect(panel).toHaveCount(0);
});

test("changed-source response clears evidence and meal review preserves the C0 action", async ({ page }) => {
  const f = await setup(page);
  await page.goto("/meals");
  await page.getByRole("button", { name: "Select meals for this day" }).click();
  await page.getByRole("button", { name: "Review forecast (1)" }).click();
  const dialog = page.getByRole("dialog", { name: "Review selected meals for forecasting" });
  await dialog.getByRole("combobox", { name: "Glucose context", exact: true }).selectOption("dexcom");
  await dialog.getByLabel(/I confirm these entries/).check();
  const panel = dialog.getByRole("region", { name: "Dexcom C1–C3 readiness" });
  await expect(panel.getByText("C2 · Add carbohydrates · unavailable")).toBeVisible();
  await expect(dialog.getByRole("button", { name: "Review glucose trend inputs" })).toBeEnabled();
  f.fail();
  await panel.getByRole("button", { name: "Refresh C1–C3 assessment" }).click();
  await expect(panel.getByRole("alert")).toContainText("could not be checked");
  await expect(panel.getByText(/252\/288/)).toHaveCount(0);
  await expect(dialog.getByRole("button", { name: "Review glucose trend inputs" })).toBeEnabled();
  expect(f.mutations).toEqual([]);
});
