import { expect, test } from "vitest";
import { succeededComparison } from "./authored-fixture";
import { boundTime, colorFor, differenceAt, fitValues, matrixColor, panelProblem, predictionSummary, zoomTime } from "./comparison-visuals";

test("context colors stay pinned across model, ordering and visible subset", () => {
  const rows = succeededComparison().variants;
  const expected = ["#176b5f", "#a24c08", "#3c5ba7", "#85449b"];
  for (const [i, row] of rows.entries()) {
    expect(colorFor(row)).toBe(expected[i]);
    expect(colorFor({ ...row, definition: { ...row.definition, option: "lightgbm_withholding" } })).toBe(expected[i]);
  }
  expect(colorFor(rows.slice().reverse()[1])).toBe("#3c5ba7");
});

test("fit uses only supplied values, keeps flat and empty domains finite", () => {
  expect(fitValues([100, 101])).toEqual([99.88, 101.12]);
  expect(fitValues([100, 100])).toEqual([99.5, 100.5]);
  expect(fitValues([])).toEqual([40, 200]);
  expect(fitValues([-2, 1], true)).toEqual([-2.24, 2.24]);
});
test("bounded five-minute zoom and pan never invent support or collapse", () => {
  expect(boundTime([118, 150], [5, 120])).toEqual([115, 120]);
  expect(boundTime([-50, 10], [5, 120])).toEqual([5, 10]);
  expect(zoomTime([5, 120], 0.5, [5, 120])).toEqual([35, 95]);
  expect(zoomTime([5, 10], 0.5, [5, 120])).toEqual([5, 10]);
});
test("prediction differences use exact paired horizons and missing is never zero", () => {
  const [base, row] = succeededComparison().variants;
  row.response!.forecast[0].q50_mg_dl = 100.0005;
  row.response!.forecast[1].q50_mg_dl = 98;
  expect(differenceAt(row, base, 5)).toBeCloseTo(0.0005, 10);
  expect(differenceAt(row, base, 10)).toBe(-2);
  expect(differenceAt(row, undefined, 5)).toBeNull();
  expect(differenceAt(row, base, 7)).toBeNull();
  expect(predictionSummary(row, base)).toMatchObject({ count: 24, max: 2, minute: 10 });
  expect(predictionSummary(row, base)!.mean).toBeCloseTo(2.0005 / 24, 10);
  expect(matrixColor(null, 2, true)).toBe("transparent");
  expect(matrixColor(0, 2, true)).toBe("#f4f7f6");
});
test("reject incompatible history, origin, checkpoint and invalid output before plotting", () => {
  const rows = succeededComparison().variants;
  expect(panelProblem(rows)).toBeNull();
  rows[1].response!.origin = "2026-01-03T12:00:00Z";
  expect(panelProblem(rows)).toMatch(/different origins/);
  rows[1].response!.origin = rows[0].response!.origin;
  rows[1].response!.history[0].value++;
  expect(panelProblem(rows)).toMatch(/history/);
  rows[1].response!.history[0].value--;
  rows[1].definition.identity.model_version = "another";
  expect(panelProblem(rows)).toMatch(/checkpoint/);
});
