import { describe, expect, it } from "vitest";
import { accountNavigation, primaryNavigation, primaryRouteFor,routeTitle } from "./navigation";

describe("shared route identity", () => {
  it("groups simulation and sandbox research routes under Forecasts with descriptive titles",()=>{
    expect(primaryRouteFor("/demo/context-comparisons/saved")).toBe("/demo/forecasts");expect(primaryRouteFor("/demo/recipes/id")).toBe("/demo/search");expect(primaryRouteFor("/research/dexcom/forecast-requests/id")).toBe("/forecasts");expect(routeTitle("/research/dexcom/forecast-requests/id")).toBe("Dexcom sandbox trends");expect(routeTitle("/demo/context-comparisons/id")).toBe("Input comparisons");
  });
  it("has the same five primary destinations and unique accessible names", () => {
    expect(primaryNavigation.map(item => item.label)).toEqual(["Home", "Search", "Meal log", "Forecasts", "Nutrition"]);
    expect(new Set([...primaryNavigation, ...accountNavigation].map(item => item.href)).size).toBe(10);
  });
  it("groups details and entry methods without matching unrelated prefixes", () => {
    expect(primaryRouteFor("/meals/new")).toBe("/meals");
    expect(primaryRouteFor("/recipes/analyze")).toBe("/meals");
    expect(primaryRouteFor("/recipes/catalog-id")).toBe("/search");
    expect(primaryRouteFor("/products/catalog-id")).toBe("/search");
    expect(primaryRouteFor("/forecasts/id/compare")).toBe("/forecasts");
    expect(primaryRouteFor("/home-made")).toBeUndefined();
  });
});
