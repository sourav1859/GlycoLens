import { fireEvent, render, screen, waitFor } from "@testing-library/react";
import { beforeEach, expect, test, vi } from "vitest";
import { MealDetail } from "./MealDetail";
import { api } from "../../lib/application-api";
import { formatAccountTime } from "../../lib/account-time";
import type { Meal } from "../../lib/meal-facts";

const mocks=vi.hoisted(()=>({data:[] as Meal[],enabled:true,addIds:vi.fn(),push:vi.fn(),replace:vi.fn()}));
vi.mock("../../lib/use-resource",()=>({useResource:()=>({data:mocks.data,reload:vi.fn()})}));
vi.mock("../../lib/application-api",()=>({api:vi.fn()}));
vi.mock("next/navigation",()=>({useRouter:()=>({push:mocks.push,replace:mocks.replace})}));
vi.mock("../auth/AccountProvider",()=>({useAccount:()=>({account:{preferences:{timezone:"America/New_York"}}})}));
vi.mock("../simulation/Workspace",()=>({useWorkspace:()=>({simulation:true,base:"/demo"})}));
vi.mock("../forecast/MealForecastSelection",()=>({useForecastSelection:()=>({enabled:mocks.enabled,addIds:mocks.addIds})}));
vi.mock("../forecast/ForecastModelPicker",()=>({ForecastModelPicker:()=> <span>Direct model picker</span>}));

beforeEach(()=>{
 vi.clearAllMocks();mocks.enabled=true;mocks.addIds.mockResolvedValue(undefined);
 mocks.data=[{id:"meal",workspace:"simulation",name:"Authored lunch",state:"logged",revision:1,
  source_session_id:"source",recorded_at:"2026-01-01T12:00:00Z",consumed_at:"2026-01-01T12:30:00Z",
  meal_type:"lunch",calories:200,carbs_g:30,protein_g:10,fat_g:5,fiber_g:2,nutrition_provenance:{food_snapshots:[]}}];
 vi.mocked(api).mockResolvedValue({forecast_id:"saved"});
});

test("simulation meal uses one shared review instead of a second direct run",async()=>{
 render(<MealDetail id="meal"/>);
 expect(screen.queryByRole("button",{name:"Run selected forecast"})).not.toBeInTheDocument();
 expect(screen.queryByText("Direct model picker")).not.toBeInTheDocument();
 fireEvent.click(screen.getByRole("button",{name:"Review forecast for this meal"}));
 await waitFor(()=>expect(mocks.addIds).toHaveBeenCalledWith(["meal"],true));
 expect(api).not.toHaveBeenCalled();
});

test.each(["planned","logged"] as const)("shows the %s event time in the account timezone",state=>{
 mocks.data[0].state=state;if(state==="planned")mocks.data[0].consumed_at=null;
 render(<MealDetail id="meal"/>);
 const expected=state==="logged"?mocks.data[0].consumed_at!:mocks.data[0].recorded_at;
 expect(screen.getByText(/Forecast time for this meal:/)).toHaveTextContent(formatAccountTime(expected,"America/New_York"));
});

test("disabled shared review cannot fall back to the wrong eaten time",()=>{
 mocks.enabled=false;render(<MealDetail id="meal"/>);
 expect(screen.getByRole("button",{name:"Run selected forecast"})).toBeDisabled();
 expect(screen.getByText(/Forecast review is currently unavailable/)).toBeVisible();
 expect(api).not.toHaveBeenCalled();
});

test("compatible legacy fallback still runs and opens its saved result",async()=>{
 mocks.enabled=false;mocks.data[0].consumed_at="2026-01-01T07:00:00-05:00";
 render(<MealDetail id="meal"/>);
 fireEvent.click(screen.getByRole("button",{name:"Run selected forecast"}));
 await waitFor(()=>expect(mocks.push).toHaveBeenCalledWith("/demo/forecasts/saved"));
 expect(api).toHaveBeenCalledWith("/forecasts",expect.objectContaining({method:"POST"}));
});
