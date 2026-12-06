import { act, fireEvent, render, screen, waitFor, within } from "@testing-library/react";
import { beforeEach, describe, expect, it, vi } from "vitest";
import { MealForecastSelectionProvider, useForecastSelection } from "./MealForecastSelection";
import { api } from "../../lib/application-api";
import type { Meal } from "../../lib/meal-facts";
import { authoredComparison, authoredPreview } from "../context-comparison/authored-fixture";
import { COMPARISON_BASE } from "../context-comparison/contracts";
vi.mock("../../lib/application-api",()=>({api:vi.fn()}));
const navigation=vi.hoisted(()=>({push:vi.fn()}));
vi.mock("next/navigation",()=>({useRouter:()=>navigation}));
const workspaceState=vi.hoisted(()=>({workspace:"personal",source:null as null|{id:string}}));
vi.mock("../simulation/Workspace",()=>({useWorkspace:()=>workspaceState}));
const meal:Meal={id:"one",name:"Rice",workspace:"personal",source_session_id:null,meal_type:"lunch",state:"logged",revision:1,recorded_at:"2026-01-01T12:00:00Z",consumed_at:"2026-01-01T12:30:00Z",calories:190,carbs_g:40,protein_g:4,fat_g:1,fiber_g:1,nutrition_provenance:{food_snapshots:[]}};
function Harness(){const s=useForecastSelection();return <><button disabled={!s.enabled} onClick={()=>s.toggle(meal)}>Toggle rice</button><button onClick={()=>void s.addIds(["one"],true)}>Open saved rice</button><button onClick={()=>void s.selectDay("2026-01-01","lunch")}>Select lunch</button><span data-testid="count">{s.meals.length}</span></>;}
function mount(owner="a"){return render(<MealForecastSelectionProvider owner={owner} zone="UTC"><Harness/></MealForecastSelectionProvider>);}

it("a route change closes review without losing selected meal membership",async()=>{
 const view=mount();fireEvent.click(screen.getByText("Open saved rice"));const dialog=await screen.findByRole("dialog");view.rerender(<MealForecastSelectionProvider owner="a" zone="UTC" routeKey="/forecasts"><Harness/></MealForecastSelectionProvider>);await waitFor(()=>expect(dialog).not.toHaveAttribute("open"));expect(screen.getByTestId("count")).toHaveTextContent("1");
});
it("closing a slow simulation preparation cannot select its late source",async()=>{
 const original=vi.mocked(api).getMockImplementation()!;let finish!:(value:unknown)=>void;vi.mocked(api).mockImplementation((path,options)=>path==="/simulation/scenario"?new Promise(r=>{finish=r;}):original(path,options));
 mount();fireEvent.click(screen.getByText("Open saved rice"));const d=await screen.findByRole("dialog");await waitFor(()=>expect(within(d).getByRole("button",{name:"Prepare a new virtual patient"})).toBeEnabled());fireEvent.click(within(d).getByRole("button",{name:"Prepare a new virtual patient"}));await waitFor(()=>expect(finish).toBeDefined());fireEvent.click(within(d).getByRole("button",{name:"Close dialog"}));await act(async()=>finish({source_session_id:"late-source",forecast_origin:"2026-01-02T12:00:00Z"}));fireEvent.click(screen.getByText("Open saved rice"));const reopened=await screen.findByRole("dialog");expect(within(reopened).queryByRole("option",{name:/late-source/})).not.toBeInTheDocument();expect(navigation.push).not.toHaveBeenCalled();
});

it("preparing a long source preserves comparison choices but invalidates the old review",async()=>{
 const original=vi.mocked(api).getMockImplementation()!;
 vi.mocked(api).mockImplementation(async(path,options)=>{
  if(path===`${COMPARISON_BASE}/capabilities`)return {enabled:true,models:[{key:"chronos",label:"Chronos",available:true},{key:"lightgbm_withholding",label:"LightGBM diagnostic",available:true}]};
  if(path===`${COMPARISON_BASE}/previews`)return authoredPreview();
  if(path==="/simulation/scenario")return {source_session_id:"long-source",forecast_origin:"2026-01-02T12:10:00Z"};
  return original(path,options);
 });
 mount();fireEvent.click(screen.getByText("Open saved rice"));const d=await screen.findByRole("dialog");
 await waitFor(()=>expect(within(d).getByRole("option",{name:/simulation/})).toBeInTheDocument());
 fireEvent.change(within(d).getByLabelText("Virtual source"),{target:{value:"source"}});
 fireEvent.click(within(d).getByLabelText(/I confirm these entries/));
 fireEvent.click(within(d).getByRole("radio",{name:"Compare C0–C3 inputs"}));
 fireEvent.click(await within(d).findByLabelText("LightGBM diagnostic"));
 fireEvent.click(within(d).getByLabelText("Chronos"));
 fireEvent.click(within(d).getByLabelText(/C3 · Add protein/));
 fireEvent.click(within(d).getByRole("button",{name:"Review comparison inputs"}));
 fireEvent.click(await within(d).findByLabelText(/I reviewed these saved portions/));
 expect(within(d).getByRole("button",{name:"Save and open comparison"})).toBeEnabled();
 fireEvent.click(within(d).getByRole("button",{name:"Prepare 48-hour source for comparison"}));
 await waitFor(()=>expect(within(d).getByLabelText("Virtual source")).toHaveValue("long-source"));
 expect(await within(d).findByLabelText("LightGBM diagnostic")).toBeChecked();
 expect(within(d).getByLabelText("Chronos")).not.toBeChecked();
 expect(within(d).getByLabelText(/C3 · Add protein/)).not.toBeChecked();
 for(const level of ["C0","C1","C2"])expect(within(d).getByLabelText(new RegExp(`${level} ·`))).toBeChecked();
 expect(within(d).queryByRole("button",{name:"Save and open comparison"})).not.toBeInTheDocument();
 expect(within(d).getByLabelText(/I confirm these entries/)).toBeChecked();
 expect(within(d).getByLabelText("Simulation forecast start time")).toHaveValue("2026-01-02T12:10");
 fireEvent.click(within(d).getByRole("button",{name:"Review comparison inputs"}));
 expect(await within(d).findByLabelText(/I reviewed these saved portions/)).not.toBeChecked();
 const body=JSON.parse(String(vi.mocked(api).mock.calls.filter(([p])=>p.endsWith("/previews")).at(-1)![1]?.body));
 expect(body).toMatchObject({execution_source_id:"long-source",contexts:["C0","C1","C2"],models:["lightgbm_withholding"],meals:[{meal_id:"one",expected_revision:1}]});
 expect(meal.consumed_at).toBe("2026-01-01T12:30:00Z");
 expect(vi.mocked(api).mock.calls.some(([p])=>p.endsWith("/execute-next"))).toBe(false);
});
beforeEach(()=>{
 navigation.push.mockReset();
 workspaceState.workspace="personal";workspaceState.source=null;
 Object.defineProperty(HTMLDialogElement.prototype,"showModal",{configurable:true,value:function(){this.setAttribute("open","");}});
 Object.defineProperty(HTMLDialogElement.prototype,"close",{configurable:true,value:function(){this.removeAttribute("open");this.dispatchEvent(new Event("close"));}});
 vi.mocked(api).mockReset().mockImplementation(async(path)=>{
  if(path==="/forecast-selections/capabilities")return {enabled:true};
  if(path==="/forecast-selections/resolve")return {meals:[meal]};
  if(path.startsWith("/simulation/sources?"))return {sources:[{id:"source",mode:"simulation",clock_at:"2026-01-01T12:00:00Z"}],has_more:false};
  if(path.startsWith("/simulation/sources/"))return {clock_at:"2026-01-01T12:00:00Z",mode:"simulation"};
  if(path==="/forecasts/models")return {models:[{key:"chronos",label:"Chronos",available:true}]};
  if(path==="/forecast-selections/preview")return {digest:"a".repeat(64),groups:[{ordinal:0,origin:"2026-01-01T12:00:00Z",meals:[meal],totals:{calories:190,carbs_g:40,protein_g:4,fat_g:1,fiber_g:1}}]};
  throw new Error("Unexpected request "+path);
 });
});

it("comparison task hides the single-forecast action and opens the saved comparison without inference",async()=>{
 const original=vi.mocked(api).getMockImplementation()!;
 vi.mocked(api).mockImplementation(async(path,options)=>{
  if(path===`${COMPARISON_BASE}/capabilities`)return {enabled:true,models:[{key:"chronos",label:"Chronos",available:true}]};
  if(path===`${COMPARISON_BASE}/previews`)return authoredPreview();
  if(path===COMPARISON_BASE)return {request_id:"authored-request"};
  if(path===`${COMPARISON_BASE}/authored-request`)return authoredComparison();
  return original(path,options);
 });
 mount();fireEvent.click(screen.getByText("Open saved rice"));const d=await screen.findByRole("dialog");
 await waitFor(()=>expect(within(d).getByRole("option",{name:/simulation/})).toBeInTheDocument());
 fireEvent.change(within(d).getByLabelText("Virtual source"),{target:{value:"source"}});
 fireEvent.click(within(d).getByLabelText(/I confirm these entries/));
 fireEvent.click(within(d).getByRole("radio",{name:"Compare C0–C3 inputs"}));
 expect(within(d).queryByRole("button",{name:"Run single forecast"})).not.toBeInTheDocument();
 fireEvent.click(await within(d).findByRole("button",{name:"Review comparison inputs"}));
 fireEvent.click(await within(d).findByLabelText(/I reviewed these saved portions/));
 fireEvent.click(within(d).getByRole("button",{name:"Save and open comparison"}));
 await waitFor(()=>expect(navigation.push).toHaveBeenCalledWith("/demo/context-comparisons/authored-request"));
 expect(d).not.toHaveAttribute("open");
 expect(vi.mocked(api).mock.calls.some(([path])=>path==="/forecast-requests"||path.endsWith("/execute-next"))).toBe(false);
});

it("a completed single forecast opens its result page",async()=>{
 const original=vi.mocked(api).getMockImplementation()!;let done=false;
 const status=()=>({id:"saved-single",selection:{mode:"combined_meal",source_policy:"virtual_scenario",input_workspace:"personal",execution_source_id:"source"},groups:[{id:"group",ordinal:0,origin:"2026-01-01T12:00:00Z",state:done?"SUCCEEDED":"READY",error_code:null,forecast_id:done?"single-result":null}]});
 vi.mocked(api).mockImplementation(async(path,options)=>{
  if(path==="/forecast-requests")return {request_id:"saved-single"};
  if(path==="/forecast-requests/saved-single")return status();
  if(path.endsWith("/execute")){done=true;return {};}
  return original(path,options);
 });
 mount();fireEvent.click(screen.getByText("Open saved rice"));const d=await screen.findByRole("dialog");
 await waitFor(()=>expect(within(d).getByRole("option",{name:/simulation/})).toBeInTheDocument());
 fireEvent.change(within(d).getByLabelText("Virtual source"),{target:{value:"source"}});
 fireEvent.click(within(d).getByLabelText(/I confirm these entries/));
 await within(d).findByRole("heading",{name:"1 forecast group(s)"});
 fireEvent.click(within(d).getByLabelText(/I reviewed these exact/));
 fireEvent.click(within(d).getByRole("button",{name:"Run single forecast"}));
 await waitFor(()=>expect(navigation.push).toHaveBeenCalledWith("/demo/forecasts/single-result"));
 await waitFor(()=>expect(d).not.toHaveAttribute("open"));
});

it.each(["conflict","closed"])("single-forecast %s cannot redirect to a result that is not ready",async scenario=>{
 const original=vi.mocked(api).getMockImplementation()!;let finish!:(value:unknown)=>void;
 vi.mocked(api).mockImplementation(async(path,options)=>{
  if(path==="/forecast-requests"){
   if(scenario==="conflict")throw new Error("The write was rejected; review the record and retry");
   return {request_id:"saved-single"};
  }
  if(path==="/forecast-requests/saved-single")return {id:"saved-single",selection:{mode:"combined_meal"},groups:[{id:"group",state:"READY"}]};
  if(path.endsWith("/execute"))return new Promise(resolve=>{finish=resolve;});
  return original(path,options);
 });
 mount();fireEvent.click(screen.getByText("Open saved rice"));const d=await screen.findByRole("dialog");
 await waitFor(()=>expect(within(d).getByRole("option",{name:/simulation/})).toBeInTheDocument());
 fireEvent.change(within(d).getByLabelText("Virtual source"),{target:{value:"source"}});
 fireEvent.click(within(d).getByLabelText(/I confirm these entries/));await within(d).findByRole("heading",{name:"1 forecast group(s)"});
 fireEvent.click(within(d).getByLabelText(/I reviewed these exact/));fireEvent.click(within(d).getByRole("button",{name:"Run single forecast"}));
 if(scenario==="conflict"){
  expect(await within(d).findByRole("alert")).toHaveTextContent("review the record");expect(d).toHaveAttribute("open");
 }else{
  await waitFor(()=>expect(finish).toBeDefined());fireEvent.click(within(d).getByRole("button",{name:"Close dialog"}));
  await act(async()=>finish({}));
 }
 expect(navigation.push).not.toHaveBeenCalled();
});
describe("saved-meal forecast selection",()=>{
 it("toggles unique membership without running inference",async()=>{mount();await waitFor(()=>expect(screen.getByText("Toggle rice")).toBeEnabled());fireEvent.click(screen.getByText("Toggle rice"));expect(screen.getByTestId("count")).toHaveTextContent("1");fireEvent.click(screen.getByText("Toggle rice"));expect(screen.getByTestId("count")).toHaveTextContent("0");expect(vi.mocked(api).mock.calls.every(c=>!c[0].includes("execute"))).toBe(true);});
 it("resolves complete slot selection using server filters",async()=>{mount();fireEvent.click(screen.getByText("Select lunch"));await waitFor(()=>expect(screen.getByTestId("count")).toHaveTextContent("1"));expect(api).toHaveBeenCalledWith("/forecast-selections/resolve",expect.objectContaining({body:JSON.stringify({workspace:"personal",day:"2026-01-01",slot:"lunch"})}));});
 it("requires explicit combined interpretation and fresh review",async()=>{mount();fireEvent.click(screen.getByText("Open saved rice"));const dialog=await screen.findByRole("dialog");await waitFor(()=>expect(within(dialog).getByRole("option",{name:/simulation/})).toBeInTheDocument());fireEvent.change(within(dialog).getByLabelText("Virtual source"),{target:{value:"source"}});expect(within(dialog).getByRole("button",{name:"Run single forecast"})).toBeDisabled();fireEvent.click(within(dialog).getByLabelText(/I confirm these entries/));await within(dialog).findByRole("heading",{name:"1 forecast group(s)"});expect(within(within(dialog).getByRole("region",{name:"Authoritative forecast input"})).getByText("40 g")).toBeVisible();expect(within(dialog).getByRole("button",{name:"Run single forecast"})).toBeDisabled();fireEvent.click(within(dialog).getByLabelText(/I reviewed these exact/));expect(within(dialog).getByRole("button",{name:"Run single forecast"})).toBeEnabled();expect(api).not.toHaveBeenCalledWith("/forecast-requests",expect.anything());});
 it("clears private selection when owner changes",async()=>{const view=mount();await waitFor(()=>expect(screen.getByText("Toggle rice")).toBeEnabled());fireEvent.click(screen.getByText("Toggle rice"));await act(async()=>{view.rerender(<MealForecastSelectionProvider owner="b" zone="UTC"><Harness/></MealForecastSelectionProvider>);});expect(screen.getByTestId("count")).toHaveTextContent("0");});
 it("invalidates review when a saved meal changes",async()=>{mount();fireEvent.click(screen.getByText("Open saved rice"));const d=await screen.findByRole("dialog");await waitFor(()=>expect(within(d).getByRole("option",{name:/simulation/})).toBeInTheDocument());fireEvent.change(within(d).getByLabelText("Virtual source"),{target:{value:"source"}});fireEvent.click(within(d).getByLabelText(/I confirm these entries/));await within(d).findByRole("heading",{name:"1 forecast group(s)"});act(()=>window.dispatchEvent(new Event("glycolens:meals-changed")));expect(within(d).getByRole("button",{name:"Run single forecast"})).toBeDisabled();expect(within(d).getByLabelText(/I confirm these entries/)).not.toBeChecked();});
 it("never exposes actions when capability is off",async()=>{vi.mocked(api).mockResolvedValue({enabled:false});mount();await act(async()=>{});expect(screen.getByText("Toggle rice")).toBeDisabled();expect(screen.queryByRole("complementary",{name:"Forecast selection"})).not.toBeInTheDocument();});
});

it.each(["timezone","workspace","source"])("scope change clears the private selection: %s",async scope=>{
 const view=mount();
 await waitFor(()=>expect(screen.getByText("Toggle rice")).toBeEnabled());
 fireEvent.click(screen.getByText("Toggle rice"));
 if(scope!=="timezone"){workspaceState.workspace="simulation";workspaceState.source={id:"new-source"};}
 view.rerender(<MealForecastSelectionProvider owner="a" zone={scope==="timezone"?"America/New_York":"UTC"}><Harness/></MealForecastSelectionProvider>);
 expect(screen.getByTestId("count")).toHaveTextContent("0");
 if(scope==="source"){
  await waitFor(()=>expect(screen.getByText("Toggle rice")).toBeEnabled());fireEvent.click(screen.getByText("Toggle rice"));
  workspaceState.source={id:"second-source"};
  view.rerender(<MealForecastSelectionProvider owner="a" zone="UTC"><Harness/></MealForecastSelectionProvider>);
  expect(screen.getByTestId("count")).toHaveTextContent("0");
 }
});

it("a late selection response for the old account cannot populate the new account",async()=>{
 let resolveOld!:(value:{meals:Meal[]})=>void;
 const pending=new Promise<{meals:Meal[]}>(resolve=>{resolveOld=resolve;});
 const original=vi.mocked(api).getMockImplementation()!;
 vi.mocked(api).mockImplementation(async(path,options)=>path==="/forecast-selections/resolve"?pending:original(path,options));
 const view=mount();fireEvent.click(screen.getByText("Select lunch"));
 view.rerender(<MealForecastSelectionProvider owner="b" zone="UTC"><Harness/></MealForecastSelectionProvider>);
 await act(async()=>resolveOld({meals:[meal]}));
 expect(screen.getByTestId("count")).toHaveTextContent("0");
});

it("shows the virtual start in account local time and sends the original UTC instant",async()=>{
 render(<MealForecastSelectionProvider owner="a" zone="Asia/Kolkata"><Harness/></MealForecastSelectionProvider>);
 fireEvent.click(screen.getByText("Open saved rice"));
 const dialog=await screen.findByRole("dialog");
 await waitFor(()=>expect(within(dialog).getByRole("option",{name:/simulation/})).toBeInTheDocument());
 fireEvent.change(within(dialog).getByLabelText("Virtual source"),{target:{value:"source"}});
 const input=within(dialog).getByLabelText("Simulation forecast start time");
 await waitFor(()=>expect(input).toHaveValue("2026-01-01T17:30"));
 fireEvent.change(input,{target:{value:"2026-01-01T17:25"}});
 fireEvent.click(within(dialog).getByLabelText(/I confirm these entries/));
 await within(dialog).findByRole("heading",{name:"1 forecast group(s)"});
 const call=vi.mocked(api).mock.calls.filter(([path])=>path==="/forecast-selections/preview").at(-1)!;
 expect(JSON.parse(String(call[1]?.body)).origin).toBe("2026-01-01T11:55:00.000Z");
 expect(meal.consumed_at).toBe("2026-01-01T12:30:00Z");
});

it("an invalid local start blocks preview instead of silently using the source clock",async()=>{
 render(<MealForecastSelectionProvider owner="a" zone="America/New_York"><Harness/></MealForecastSelectionProvider>);
 fireEvent.click(screen.getByText("Open saved rice"));
 const dialog=await screen.findByRole("dialog");
 await waitFor(()=>expect(within(dialog).getByRole("option",{name:/simulation/})).toBeInTheDocument());
 fireEvent.change(within(dialog).getByLabelText("Virtual source"),{target:{value:"source"}});
 fireEvent.click(within(dialog).getByLabelText(/I confirm these entries/));
 await within(dialog).findByRole("heading",{name:"1 forecast group(s)"});
 const before=vi.mocked(api).mock.calls.filter(([p])=>p==="/forecast-selections/preview").length;
 fireEvent.change(within(dialog).getByLabelText("Simulation forecast start time"),{target:{value:"2026-03-08T02:30"}});
 expect(within(dialog).getByRole("alert")).toHaveTextContent("does not exist");
 expect(within(dialog).getByRole("button",{name:"Run single forecast"})).toBeDisabled();
 await act(async()=>{await new Promise(resolve=>setTimeout(resolve,400));});
 expect(vi.mocked(api).mock.calls.filter(([p])=>p==="/forecast-selections/preview")).toHaveLength(before);
 fireEvent.click(within(dialog).getByRole("button",{name:"Close dialog"}));
 fireEvent.click(screen.getByRole("button",{name:"Clear forecast selection"}));
 fireEvent.click(screen.getByText("Open saved rice"));
 const reopened=await screen.findByRole("dialog");
 await waitFor(()=>expect(within(reopened).getByLabelText("Simulation forecast start time")).toHaveValue("2026-01-01T07:00"));
 expect(within(reopened).queryByRole("alert")).not.toBeInTheDocument();
});
