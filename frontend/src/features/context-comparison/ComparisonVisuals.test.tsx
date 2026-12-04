import { fireEvent, render, screen, within } from "@testing-library/react";
import { expect, test } from "vitest";
import { ComparisonChart } from "./ComparisonChart";
import { succeededComparison } from "./authored-fixture";

test("band and history views change axes, never the saved median predictions", () => {
  const variants = succeededComparison().variants.slice(0, 3);
  for (const [i,v] of variants.entries()) for (const [j,p] of v.response!.forecast.entries()) {
    p.q50_mg_dl = 120 + i * 3 + j / 4;
    p.q10_mg_dl = p.q50_mg_dl - j * 2 - 2;
    p.q90_mg_dl = p.q50_mg_dl + j * 2 + 2;
  }
  const snapshot = JSON.stringify(variants);
  render(<ComparisonChart variants={variants} zone="UTC" />);
  function assertSavedPoints() {
    const input = (name:string) => Number((screen.getByLabelText(name) as HTMLInputElement).value);
    const low = input("Glucose lower (mg/dL)"), high = input("Glucose upper (mg/dL)");
    const start = input("Time start (min)"), end = input("Time end (min)");
    for (const v of variants) {
      const line = document.querySelector(`polyline[data-context="${v.definition.context}"]`)!;
      const points = line.getAttribute("points")!.split(" ").map(pair=>pair.split(",").map(Number));
      expect(points).toHaveLength(24);
      points.forEach(([x,y],i)=>{
        expect(start + (x - 65) / 640 * (end - start)).toBeCloseTo(v.response!.forecast[i].minute,8);
        expect(high - (y - 25) / 250 * (high - low)).toBeCloseTo(v.response!.forecast[i].q50_mg_dl,8);
      });
    }
  }
  const originalGeometry = document.querySelector("polyline[data-context]")!.getAttribute("points");
  assertSavedPoints();
  for (const focus of ["forecast","overview"]) for (const band of ["hidden","compare"]) {
    fireEvent.change(screen.getByLabelText("Time focus"),{target:{value:focus}});
    fireEvent.change(screen.getByLabelText("Uncertainty bands"),{target:{value:band}});
    assertSavedPoints();
  }
  expect(document.querySelector("polyline[data-context]")!.getAttribute("points")).not.toBe(originalGeometry);
  expect(JSON.stringify(variants)).toBe(snapshot);
});

test("locking glucose scale preserves median heights through band and overview changes", () => {
  render(<ComparisonChart variants={succeededComparison().variants} zone="UTC" />);
  const limits = () => ["Glucose lower (mg/dL)","Glucose upper (mg/dL)"].map(name=>(screen.getByLabelText(name) as HTMLInputElement).value);
  const original = limits();
  fireEvent.click(screen.getByLabelText("Keep glucose scale fixed"));
  fireEvent.change(screen.getByLabelText("Uncertainty bands"),{target:{value:"compare"}});
  expect(limits()).toEqual(original);
  expect(screen.getByText(/values extend beyond/)).toBeVisible();
  fireEvent.change(screen.getByLabelText("Time focus"),{target:{value:"overview"}});
  expect(limits()).toEqual(original);
  expect(screen.getByText(/Time -115 to \+120/)).toBeVisible();
  fireEvent.click(screen.getByLabelText("Keep glucose scale fixed"));
  expect(limits()).not.toEqual(original);
  fireEvent.click(screen.getByLabelText("Keep glucose scale fixed"));
  fireEvent.click(screen.getByRole("button",{name:"Fit forecast"}));
  expect(screen.getByLabelText("Keep glucose scale fixed")).not.toBeChecked();
});

test("offers zoom, difference, matrix and numeric views without changing saved data", () => {
  const variants = succeededComparison().variants;
  const before = JSON.stringify(variants);
  render(<ComparisonChart variants={variants} zone="America/New_York" />);
  fireEvent.click(screen.getByRole("button", { name: "Zoom in" }));
  expect(screen.getByRole("status", { name: "Chart range" })).toHaveTextContent("Zoomed view");
  fireEvent.click(screen.getByRole("button", { name: "Matrix" }));
  expect(screen.getByRole("table", { name: /checkpoint matrix/i })).toBeVisible();
  fireEvent.click(screen.getByRole("button", { name: "C2, +60 minutes, 100 mg/dL" }));
  expect(screen.getByRole("region", { name: "Selected forecast point" })).toHaveTextContent("+60 minutes");
  fireEvent.click(screen.getByRole("button", { name: "Differences" }));
  expect(screen.getByText(/Higher or lower prediction/)).toBeVisible();
  fireEvent.click(screen.getByRole("button", { name: "Values" }));
  expect(within(screen.getByRole("table", { name: /all saved median values/i })).getAllByRole("row")).toHaveLength(25);
  expect(JSON.stringify(variants)).toBe(before);
});
test("matches enabled band hues to medians and isolates without altering domain", () => {
  render(<ComparisonChart variants={succeededComparison().variants} zone="UTC" />);
  fireEvent.change(screen.getByLabelText("Uncertainty bands"), { target: { value: "compare" } });
  expect(document.querySelectorAll("polygon[data-band]")).toHaveLength(4);
  expect(screen.getByRole("group", { name: "Band color key" })).toHaveTextContent("C0 · Teal");
  expect(screen.getByRole("group", { name: "Band color key" })).toHaveTextContent("C1 · Orange");
  expect(screen.getByRole("group", { name: "Band color key" })).toHaveTextContent("C2 · Blue");
  expect(screen.getByRole("group", { name: "Band color key" })).toHaveTextContent("C3 · Purple");
  expect(document.querySelectorAll("polygon[data-band-pattern]")).toHaveLength(4);
  for (const polygon of document.querySelectorAll("polygon[data-band]")) {
    const line = document.querySelector(`polyline[data-context="${polygon.getAttribute("data-band")}"]`)!;
    expect(polygon.getAttribute("fill")).toBe(line.getAttribute("stroke"));
  }
  const geometry = document.querySelector("polygon[data-band]")!.getAttribute("points")!.split(" ").map(p => p.split(",").map(Number));
  expect(geometry).toHaveLength(48);
  expect(geometry[0][0]).toBe(65);
  expect(geometry[0][1]).toBeCloseTo(250.8064516129, 8);
  expect(geometry[23][0]).toBe(705);
  expect(geometry[47][1]).toBeCloseTo(49.1935483871, 8);
  fireEvent.click(screen.getByRole("button", { name: "Zoom in" }));
  const range = screen.getByRole("status", { name: "Chart range" }).textContent;
  fireEvent.click(screen.getByRole("button", { name: "Isolate C2 band" }));
  expect(document.querySelectorAll("polygon[data-band]")).toHaveLength(1);
  expect(screen.getByRole("status", { name: "Chart range" })).toHaveTextContent(range!);
  fireEvent.click(screen.getByRole("button", { name: "Show enabled bands" }));
  expect(document.querySelectorAll("polygon[data-band]")).toHaveLength(4);
});

test("hidden intervals do not fit axes; enabled bounds fit unless manual zoom is frozen", () => {
  const variants = succeededComparison().variants;
  for (const v of variants) for (const p of v.response!.forecast) { p.q10_mg_dl = 10; p.q90_mg_dl = 500; }
  render(<ComparisonChart variants={variants} zone="UTC" />);
  expect(screen.getByRole("status", { name: "Chart range" })).toHaveTextContent("99.5 to 100.5");
  fireEvent.click(screen.getByRole("button", { name: "Zoom in" }));
  const fixed = screen.getByRole("status", { name: "Chart range" }).textContent;
  fireEvent.change(screen.getByLabelText("Uncertainty bands"), { target: { value: "compare" } });
  expect(screen.getByRole("status", { name: "Chart range" })).toHaveTextContent(fixed!);
  expect(screen.getByText(/values extend beyond/)).toBeVisible();
  fireEvent.click(screen.getByRole("button", { name: "Fit forecast" }));
  expect(screen.getByRole("status", { name: "Chart range" })).toHaveTextContent("-48.8 to 558.8");
  const polygons = [...document.querySelectorAll("polygon[data-band]")];
  expect(polygons[0].getAttribute("points")).toBe(polygons[3].getAttribute("points"));
  expect(document.querySelector("clipPath rect")).toHaveAttribute("width", "640");
});

test("matrix and exact inspector preserve signed sub-display differences and missingness", () => {
  const variants = succeededComparison().variants;
  variants[1].response!.forecast[5].q50_mg_dl = 100.0005;
  variants[2].response = null; variants[2].state = "FAILED";
  render(<ComparisonChart variants={variants} zone="America/New_York" />);
  fireEvent.click(screen.getByRole("button", { name: "Matrix" }));
  fireEvent.change(screen.getByLabelText("Matrix values"), { target: { value: "difference" } });
  fireEvent.click(screen.getByRole("button", { name: /C1, \+30 minutes, 0.0005/ }));
  expect(screen.getByRole("button", { name: "C2, +30 minutes, Not available" })).toHaveTextContent("N/A");
  fireEvent.click(screen.getByText("Exact selected values and individual intervals"));
  expect(screen.getByRole("region", { name: "Selected forecast point" })).toHaveTextContent("100.0005");
  expect(screen.getByRole("region", { name: "Selected forecast point" })).toHaveTextContent("+30 minutes");
});

test("missing C0 disables differences rather than choosing another baseline", () => {
  const variants = succeededComparison().variants;
  variants[0].response = null; variants[0].state = "READY";
  render(<ComparisonChart variants={variants} zone="UTC" />);
  expect(screen.getByRole("button", { name: "Differences" })).toBeDisabled();
  expect(screen.getByText(/C0 baseline unavailable/)).toBeVisible();
  fireEvent.click(screen.getByRole("button", { name: "Matrix" }));
  expect(screen.getByRole("button", { name: "C0, +30 minutes, Not available" })).toHaveTextContent("N/A");
});

test("all-hidden curves retain finite empty state and restore without changing source", () => {
  render(<ComparisonChart variants={succeededComparison().variants} zone="UTC" />);
  const boxes = screen.getAllByRole("checkbox");
  boxes.forEach(box => fireEvent.click(box));
  fireEvent.click(screen.getByRole("button", { name: "Reset view" }));
  expect(screen.getByText("Select a context to show its curve.")).toBeVisible();
  expect(document.querySelector("svg.interactive-comparison")!.outerHTML).not.toMatch(/NaN|Infinity/);
  fireEvent.click(boxes[0]);
  expect(document.querySelectorAll("polyline[data-context]")).toHaveLength(1);
});

test("separates two model/history experiments and resets view state on scenario change", () => {
  const chronos = succeededComparison().variants;
  const native = structuredClone(chronos);
  for (const v of native) {
    v.id = "native-" + v.id; v.definition.option = "lightgbm_withholding";
    v.definition.identity = { ...v.definition.identity, experiment: "frozen_information_withholding", history_samples: 288 };
    v.response!.history = Array.from({ length: 288 }, (_, i) => ({ at: new Date(Date.parse(v.response!.origin) - (287 - i) * 300000).toISOString(), value: 120 }));
    v.response!.interval_kind = "legacy_calibration";
  }
  const fixture = [...chronos, ...native], snapshot = JSON.stringify(fixture);
  const rendered = render(<ComparisonChart variants={fixture} zone="America/New_York" />);
  const panels = screen.getAllByRole("region", { name: /comparison visualizations/ });
  expect(panels).toHaveLength(2);
  fireEvent.click(within(panels[0]).getByRole("button", { name: "Zoom in" }));
  expect(within(panels[1]).getByRole("status", { name: "Chart range" })).toHaveTextContent("Fitted view");
  fireEvent.change(within(panels[1]).getByLabelText("Uncertainty bands"), { target: { value: "single" } });
  expect(within(panels[1]).getByText(/Legacy calibration bands/)).toBeVisible();
  fireEvent.change(within(panels[1]).getByLabelText("Zoom axis"), { target: { value: "glucose" } });
  fireEvent.click(within(panels[1]).getByRole("button", { name: "Zoom in" }));
  expect(within(panels[1]).getByText(/values extend beyond/)).toBeVisible();
  expect(JSON.stringify(fixture)).toBe(snapshot);
  rendered.rerender(<ComparisonChart variants={chronos.map(v => ({ ...v, id: "next-" + v.id }))} zone="UTC" />);
  expect(screen.getByRole("status", { name: "Chart range" })).toHaveTextContent("Fitted view");
  expect(screen.getByLabelText("Uncertainty bands")).toHaveValue("hidden");
});

test("time-grid inputs and glucose limits validate, clip and reset", () => {
  render(<ComparisonChart variants={succeededComparison().variants} zone="UTC" />);
  fireEvent.click(screen.getByText("Set exact axis limits"));
  fireEvent.change(screen.getByLabelText("Time start (min)"), { target: { value: "7" } });
  fireEvent.submit(screen.getByLabelText("Time start (min)").closest("form")!);
  expect(screen.getByRole("alert")).toHaveTextContent("five-minute boundaries");
  fireEvent.change(screen.getByLabelText("Time start (min)"), { target: { value: "30" } });
  fireEvent.change(screen.getByLabelText("Time end (min)"), { target: { value: "60" } });
  fireEvent.submit(screen.getByLabelText("Time start (min)").closest("form")!);
  expect(screen.getByRole("status", { name: "Chart range" })).toHaveTextContent("Time 30 to +60");
  fireEvent.change(screen.getByLabelText("Glucose lower (mg/dL)"), { target: { value: "90" } });
  fireEvent.change(screen.getByLabelText("Glucose upper (mg/dL)"), { target: { value: "95" } });
  fireEvent.submit(screen.getByLabelText("Glucose lower (mg/dL)").closest("form")!);
  expect(screen.getByText(/values extend beyond/)).toBeVisible();
  fireEvent.click(screen.getByRole("button", { name: "Reset view" }));
  expect(screen.getByRole("status", { name: "Chart range" })).toHaveTextContent("Time 5 to +120");
});

test("hiding the chosen single band clears its selector instead of mislabelling another curve", () => {
  render(<ComparisonChart variants={succeededComparison().variants} zone="UTC" />);
  fireEvent.change(screen.getByLabelText("Uncertainty bands"), { target: { value: "single" } });
  fireEvent.change(screen.getByLabelText("Band for curve"), { target: { value: "variant-1" } });
  fireEvent.click(screen.getByRole("checkbox", { name: /C1 · Add recorded insulin/ }));
  expect(screen.getByLabelText("Band for curve")).toHaveValue("");
  expect(document.querySelectorAll("polygon[data-band]")).toHaveLength(0);
});

test("account-local inspector distinguishes the repeated DST hour without changing horizons", () => {
  const variants = succeededComparison().variants, origin = "2026-11-01T05:00:00Z";
  for (const v of variants) {
    v.definition.origin = origin; v.response!.origin = origin;
    v.response!.history = Array.from({ length: 24 }, (_, i) => ({ at: new Date(Date.parse(origin) - (23 - i) * 300000).toISOString(), value: 120 }));
  }
  render(<ComparisonChart variants={variants} zone="America/New_York" />);
  expect(screen.getByText(/Forecast start:.*(?:EDT|GMT-4)/)).toBeVisible();
  fireEvent.change(screen.getByRole("slider"), { target: { value: "60" } });
  expect(screen.getByRole("region", { name: "Selected forecast point" })).toHaveTextContent(/1:00:00.*(?:EST|GMT-5)/);
});
