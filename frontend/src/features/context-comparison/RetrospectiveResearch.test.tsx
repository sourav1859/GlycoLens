import { render, screen, within } from "@testing-library/react";
import { readFileSync } from "node:fs";
import { resolve } from "node:path";
import { expect, test } from "vitest";
import data from "./uom-retrospective-results.json";
import { RetrospectiveResearch } from "./RetrospectiveResearch";

test("the published study preserves failures, errors and non-promotion boundaries", () => {
  render(<RetrospectiveResearch/>);
  expect(data.independent_confirmation).toBe(false);
  expect(data.app_promotion).toBe(false);
  expect(data.subjects).toBe(15);
  expect(data.meals).toBe(233);
  expect(screen.getByText(/not fresh independent confirmation/)).toBeVisible();
  expect(screen.getByText(/not enabled in app forecasting/)).toBeVisible();
  expect(screen.getByText(/Missing insulin records are not zero doses/)).toBeVisible();
  expect(screen.getByText(/Targets are resampled references/)).toBeVisible();
  expect(screen.getAllByRole("img")).toHaveLength(2);
  for (const model of ["Chronos", "LightGBM"]) {
    const table = screen.getByRole("table", {name: `${model} participant-average errors; mg/dL except within ±10`});
    expect(within(table).getAllByRole("row")).toHaveLength(5);
  }
  const contrasts = screen.getByRole("table", {name:/Added-context MAE/});
  expect(within(contrasts).getAllByRole("row")).toHaveLength(7);
  expect(screen.getByRole("link",{name:"Saved input comparisons"})).toHaveAttribute("href","/demo/context-comparisons");
});

test("aggregate results have no event identities, private weights or observed trajectories", () => {
  const content = JSON.stringify(data);
  for (const key of ["participant_id", "event_id", "prediction", "truth", "model_sha256", "feature_names", "target_cgm"]) {
    expect(content).not.toContain(`"${key}"`);
  }
  const report = readFileSync(resolve("../docs/reports/uom-retrospective-context-study-2026-12-04.md"), "utf8");
  expect(report).toContain(data.protocol_sha256);
  expect(report).toContain(data.private_summary_sha256);
  expect(data.folds.reduce((sum,f) => sum+f.test_meals, 0)).toBe(data.meals);
  for (const run of Object.values(data.runs)) expect(run.success_count+run.failure_count).toBe(data.meals);
});
