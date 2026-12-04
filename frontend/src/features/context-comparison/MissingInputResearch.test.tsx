import { render, screen, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { expect, test } from "vitest";
import { MissingInputResearch } from "./MissingInputResearch";
import data from "./uom-missingness-results.json";

test("model and context selection show matching aggregates and C0 controls", async()=>{
  const user=userEvent.setup();
  render(<MissingInputResearch/>);
  const table=screen.getByRole("table",{name:/Selected model and context/});
  expect(within(table).getAllByRole("row")).toHaveLength(9);
  const observed=within(table).getByRole("row",{name:/Recorded context/});
  expect(observed).toHaveTextContent(data.runs.chronos_C3_observed.mae.toFixed(2));
  await user.selectOptions(screen.getByLabelText("Research model"),"lightgbm");
  await user.selectOptions(screen.getByLabelText("Input context"),"C0");
  expect(screen.getByText(/C0 control: all conditions have identical/)).toBeVisible();
  expect(screen.getByRole("img")).toHaveAccessibleName(/lightgbm C0/);
  for(const row of within(table).getAllByRole("row").slice(1)) expect(row).toHaveTextContent(data.runs.lightgbm_C0_observed.mae.toFixed(2));
  expect(screen.getByText(/not recalibrated for missing inputs/)).toBeVisible();
  expect(screen.getByText(/not establish personal meal accuracy/)).toBeVisible();
  expect(screen.getByText(/Missing records are unknown, not recorded zero/)).toBeVisible();
});

test("published stress results retain all conditions and exclude private rows",()=>{
  expect(Object.keys(data.runs)).toHaveLength(64);
  expect(Object.keys(data.paired)).toHaveLength(56);
  expect(data.executed_predictions+data.reused_predictions).toBe(14912);
  expect(data.promotion).toBe(false);
  for(const row of Object.values(data.runs)) expect(row.successes+row.failures).toBe(233);
  const content=JSON.stringify(data);
  for(const key of ["event_id","participant_id","truth","prediction","lower","upper","feature_names"]) expect(content).not.toContain(`"${key}"`);
});
