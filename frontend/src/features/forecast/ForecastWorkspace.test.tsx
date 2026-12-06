import { act,fireEvent,render,screen,waitFor } from "@testing-library/react";
import { beforeEach,expect,test,vi } from "vitest";
import { ForecastWorkspace } from "./ForecastWorkspace";
import { ForecastActivityRow,ForecastActivity } from "./ForecastActivity";
import { ForecastProgress } from "./ForecastProgress";
import { isActivityPage,type Activity } from "./activity";
import { api } from "../../lib/application-api";
const state=vi.hoisted(()=>({query:"",owner:"a",virtual:true,dexcom:true,meals:[] as unknown[],begin:vi.fn(),toggle:vi.fn(),replace:vi.fn()}));
vi.mock("next/navigation",()=>({useRouter:()=>({replace:state.replace}),useSearchParams:()=>new URLSearchParams(state.query)}));
vi.mock("../auth/AccountProvider",()=>({useAccount:()=>({session:{user:{id:state.owner}},account:{user_id:state.owner,preferences:{timezone:"America/New_York"}}})}));
vi.mock("../simulation/Workspace",()=>({useWorkspace:()=>({workspace:"personal",simulation:false,base:"",source:null})}));
vi.mock("./MealForecastSelection",()=>({useForecastSelection:()=>({enabled:state.virtual||state.dexcom,virtualEnabled:state.virtual,dexcomEnabled:state.dexcom,meals:state.meals,begin:state.begin,toggle:state.toggle})}));
vi.mock("../integrations/DexcomForecastReview",()=>({SandboxTrendAvailability:()=> <p>Authored sandbox readiness</p>}));
vi.mock("../../lib/application-api",()=>({api:vi.fn()}));
const row:Activity={kind:"comparison",id:"00000000-0000-4000-8000-000000000001",created_at:"2026-12-06T17:00:00Z",state:"SUCCEEDED",source:"virtual",source_label:"Virtual simulation",food_workspace:"personal",grouping:"combined_meal",task:"Input comparison",meals:[{name:"Lunch",revision:2,items:[{name:"Chicken a La Impress Me",amount:1,unit:"servings"}],more_items:0}],meal_count:1,group_count:1,models:[{option:"chronos",context:"C0",model_id:"amazon/chronos-2",model_version:"authored-v1"}],completed:1,total:1,blocked:0,origin:"2026-01-02T12:00:00Z",last_origin:"2026-01-02T12:00:00Z",captured_at:null,meal_inputs_used:null,href:"/demo/context-comparisons/00000000-0000-4000-8000-000000000001"};
const page={schema_version:"forecast-activity-1",activities:[row],has_more:false,next_cursor:null};
beforeEach(()=>{state.query="";state.owner="a";state.virtual=true;state.dexcom=true;state.meals=[];vi.clearAllMocks();vi.mocked(api).mockResolvedValue({meals:[],has_more:false});});
test("Forecasts starts the shared review for selected meals and the chosen task",async()=>{
 state.meals=[{id:"meal"}];render(<ForecastWorkspace/>);await screen.findByText("No meals match this date. Save a meal or choose another date.");
 fireEvent.click(screen.getByLabelText("Compare C0–C3 inputs"));fireEvent.click(screen.getByRole("button",{name:"Review input comparison"}));
 expect(state.begin).toHaveBeenCalledWith("virtual","comparison");expect(vi.mocked(api).mock.calls.every(([path])=>!path.includes("execute"))).toBe(true);
});
test("Dexcom entry remains usable when the virtual workflow flag is off",()=>{
 state.query="source=dexcom";state.virtual=false;state.meals=[{}];render(<ForecastWorkspace/>);
 fireEvent.click(screen.getByRole("button",{name:"Review glucose trend"}));expect(state.begin).toHaveBeenCalledWith("dexcom","single");
 expect(screen.getByText(/C1–C3 readiness is assessment only/)).toBeVisible();
});
test("view and source navigation use nonprivate URL state",()=>{
 render(<ForecastWorkspace/>);fireEvent.click(screen.getByRole("button",{name:/Dexcom sandbox/}));expect(state.replace).toHaveBeenCalledWith("/forecasts?source=dexcom",{scroll:false});
 fireEvent.click(screen.getByRole("button",{name:"History"}));expect(state.replace).toHaveBeenCalledWith("/forecasts?view=history",{scroll:false});
});
test("frozen history shows recipe, grouping, model, source and separate origin time",()=>{
 render(<ForecastActivityRow row={row} zone="America/New_York"/>);
 expect(screen.getByRole("heading",{name:"Lunch"})).toBeVisible();expect(screen.getByText(/Chicken a La Impress Me · 1 servings/)).toBeVisible();expect(screen.getByText("Combined meal")).toBeVisible();
 expect(screen.getByText("chronos · C0")).toBeVisible();expect(screen.getByText(/Created:.*12:00:00.*Source origin:.*7:00:00/)).toBeVisible();expect(screen.getByRole("link",{name:/View result/})).toHaveAttribute("href",row.href);
});
test("legacy unknown details and shared Dexcom trend are explicit",()=>{
 render(<ForecastActivityRow row={{...row,kind:"dexcom",source:"dexcom",source_label:"Dexcom sandbox",meals:[],meal_inputs_used:false,href:"/research/dexcom/forecast-requests/"+row.id}} zone="UTC"/>);
 expect(screen.getByText(/Recipe\/portion details not recorded/)).toBeVisible();expect(screen.getByText(/Associated foods do not change this trend/)).toBeVisible();
});
test.each(["READY","RUNNING","PARTIAL","FAILED","INVALIDATED"])("history %s is never presented as completed success",stateName=>{
 render(<ForecastActivityRow row={{...row,state:stateName,completed:0}} zone="UTC"/>);expect(screen.queryByRole("link",{name:/View result/})).not.toBeInTheDocument();
});
test("activity list uses only read requests, filters reset cursor",async()=>{
 vi.mocked(api).mockResolvedValue({...page,has_more:true,next_cursor:"next-authored"});render(<ForecastActivity/>);
 await screen.findByRole("heading",{name:"Lunch"});fireEvent.click(screen.getByRole("button",{name:"Next"}));await waitFor(()=>expect(vi.mocked(api).mock.calls.at(-1)?.[0]).toContain("cursor=next-authored"));
 fireEvent.change(screen.getByLabelText("Model"),{target:{value:"chronos"}});await waitFor(()=>expect(vi.mocked(api).mock.calls.at(-1)?.[0]).toBe("/forecast-activity?model=chronos"));expect(vi.mocked(api).mock.calls.every(([,options])=>!options?.method)).toBe(true);
});
test("late private activity is discarded after account change",async()=>{
 let resolve!:(value:unknown)=>void;vi.mocked(api).mockImplementation(()=>state.owner==="a"?new Promise(r=>{resolve=r;}):Promise.resolve({...page,activities:[]}));
 const view=render(<ForecastActivity/>);await waitFor(()=>expect(api).toHaveBeenCalled());state.owner="b";view.rerender(<ForecastActivity/>);await screen.findByText("No matching saved activity");await act(async()=>resolve(page));expect(screen.queryByText("Lunch")).not.toBeInTheDocument();
});
test.each([{...page,schema_version:"wrong"},{...page,activities:[{...row,href:"https://foreign.invalid"}]},{...page,activities:[{...row,completed:2}]},{...page,activities:[{...row,origin:"not-a-time"}]},{...page,next_cursor:"x"}])("strict activity validator rejects invalid contract",value=>expect(isActivityPage(value)).toBe(false));
test("valid activity contract is accepted",()=>expect(isActivityPage(page)).toBe(true));
test("progress exposes actual counts, delayed recovery and no invented percentage",async()=>{
 vi.useFakeTimers();try{render(<ForecastProgress stage="Computing input context…" completed={2} total={4} savedHref={row.href}/>);expect(screen.getByRole("status")).toHaveTextContent("Computing input context");expect(screen.getByText("2 of 4 results saved.")).toBeVisible();await act(async()=>vi.advanceTimersByTime(10000));expect(screen.getByText(/taking a little longer/)).toBeVisible();expect(screen.queryByText(/\d+%/)).not.toBeInTheDocument();}finally{vi.useRealTimers();}
});
