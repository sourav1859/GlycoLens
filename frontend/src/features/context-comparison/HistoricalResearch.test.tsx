import { render, screen, within } from "@testing-library/react";
import { readFileSync } from "node:fs";
import { resolve } from "node:path";
import { expect, test } from "vitest";
import { HistoricalResearch } from "./HistoricalResearch";

test("historical aggregates agree with the retained research reports and label their populations", () => {
  const source = readFileSync(resolve("../docs/reports/metabonet-phase6-independent-2026-10-16.md"), "utf8");
  expect(source).toContain("| lightgbm_direct | 29.91 | 34.68 | 28.20%");
  expect(source).toContain("| lightgbm_direct | 40.92 | 46.99 | 19.57%");
  expect(source).toContain("| primary_test | 104 | 102 | 10,180 | 3,533 |");
  expect(source).toContain("| source_test | 65 | 64 | 6,332 | 2,177 |");
  render(<HistoricalResearch/>);
  expect(screen.getByText(/102 eligible.*3,533 matched meals/)).toBeVisible();
  expect(screen.getByText(/64 eligible.*2,177 matched meals/)).toBeVisible();
  expect(screen.getByText("29.91 mg/dL")).toBeVisible();
  expect(screen.getByText("40.92 mg/dL")).toBeVisible();
  expect(screen.getByText(/already reviewed.*untouched confirmation/)).toBeVisible();
  expect(screen.getByText(/do not validate the newly masked/)).toBeVisible();
});

test("the matched development table cannot be mistaken for current per-meal accuracy", () => {
  const source = readFileSync(resolve("../docs/reports/metabonet-phase3-inference-2026-10-16.md"), "utf8");
  expect(source).toContain("**1,509 matched meal events** from **48 source-qualified identities**");
  expect(source).toContain("| chronos_c2_6h | 37.61 | 25.98%");
  render(<HistoricalResearch/>);
  const table = screen.getByRole("table");
  expect(within(table).getAllByRole("row")).toHaveLength(4);
  expect(table).toHaveTextContent("37.61");
  expect(screen.getByText(/do not measure the accuracy of your selected meal/)).toBeVisible();
  expect(screen.getByText(/No historical C3 score/)).toBeVisible();
  expect(screen.getByRole("link", { name: /Read LightGBM/ })).toHaveAttribute("href", expect.stringContaining("metabonet-phase6-independent-2026-10-16.md"));
});
