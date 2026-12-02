import { act, fireEvent, render, screen, waitFor, within } from "@testing-library/react";
import { beforeEach, describe, expect, it, vi } from "vitest";
import { MealForecastSelectionProvider, useForecastSelection } from "./MealForecastSelection";
import { api } from "../../lib/application-api";
import type { Meal } from "../../lib/meal-facts";
vi.mock("../../lib/application-api",()=>({api:vi.fn()}));
const workspaceState=vi.hoisted(()=>({workspace:"personal",source:null as null|{id:string}}));
vi.mock("../simulation/Workspace",()=>({useWorkspace:()=>workspaceState}));
const meal:Meal={id:"one",name:"Rice",workspace:"personal",source_session_id:null,meal_type:"lunch",state:"logged",revision:1,recorded_at:"2026-01-01T12:00:00Z",consumed_at:"2026-01-01T12:30:00Z",calories:190,carbs_g:40,protein_g:4,fat_g:1,fiber_g:1,nutrition_provenance:{food_snapshots:[]}};
function Harness(){const s=useForecastSelection();return <><button disabled={!s.enabled} onClick={()=>s.toggle(meal)}>Toggle rice</button><button onClick={()=>void s.addIds(["one"],true)}>Open saved rice</button><button onClick={()=>void s.selectDay("2026-01-01","lunch")}>Select lunch</button><span data-testid="count">{s.meals.length}</span></>;}
function mount(owner="a"){return render(<MealForecastSelectionProvider owner={owner} zone="UTC"><Harness/></MealForecastSelectionProvider>);}
beforeEach(()=>{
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
describe("saved-meal forecast selection",()=>{
 it("toggles unique membership without running inference",async()=>{mount();await waitFor(()=>expect(screen.getByText("Toggle rice")).toBeEnabled());fireEvent.click(screen.getByText("Toggle rice"));expect(screen.getByTestId("count")).toHaveTextContent("1");fireEvent.click(screen.getByText("Toggle rice"));expect(screen.getByTestId("count")).toHaveTextContent("0");expect(vi.mocked(api).mock.calls.every(c=>!c[0].includes("execute"))).toBe(true);});
 it("resolves complete slot selection using server filters",async()=>{mount();fireEvent.click(screen.getByText("Select lunch"));await waitFor(()=>expect(screen.getByTestId("count")).toHaveTextContent("1"));expect(api).toHaveBeenCalledWith("/forecast-selections/resolve",expect.objectContaining({body:JSON.stringify({workspace:"personal",day:"2026-01-01",slot:"lunch"})}));});
 it("requires explicit combined interpretation and fresh review",async()=>{mount();fireEvent.click(screen.getByText("Open saved rice"));const dialog=await screen.findByRole("dialog");await waitFor(()=>expect(within(dialog).getByRole("option",{name:/simulation/})).toBeInTheDocument());fireEvent.change(within(dialog).getByLabelText("Virtual source"),{target:{value:"source"}});expect(within(dialog).getByRole("button",{name:"Run selected forecasts"})).toBeDisabled();fireEvent.click(within(dialog).getByLabelText(/I confirm these entries/));await within(dialog).findByRole("heading",{name:"1 forecast group(s)"});expect(within(within(dialog).getByRole("region",{name:"Authoritative forecast input"})).getByText("40 g")).toBeVisible();expect(within(dialog).getByRole("button",{name:"Run selected forecasts"})).toBeDisabled();fireEvent.click(within(dialog).getByLabelText(/I reviewed these exact/));expect(within(dialog).getByRole("button",{name:"Run selected forecasts"})).toBeEnabled();expect(api).not.toHaveBeenCalledWith("/forecast-requests",expect.anything());});
 it("clears private selection when owner changes",async()=>{const view=mount();await waitFor(()=>expect(screen.getByText("Toggle rice")).toBeEnabled());fireEvent.click(screen.getByText("Toggle rice"));await act(async()=>{view.rerender(<MealForecastSelectionProvider owner="b" zone="UTC"><Harness/></MealForecastSelectionProvider>);});expect(screen.getByTestId("count")).toHaveTextContent("0");});
 it("invalidates review when a saved meal changes",async()=>{mount();fireEvent.click(screen.getByText("Open saved rice"));const d=await screen.findByRole("dialog");await waitFor(()=>expect(within(d).getByRole("option",{name:/simulation/})).toBeInTheDocument());fireEvent.change(within(d).getByLabelText("Virtual source"),{target:{value:"source"}});fireEvent.click(within(d).getByLabelText(/I confirm these entries/));await within(d).findByRole("heading",{name:"1 forecast group(s)"});act(()=>window.dispatchEvent(new Event("glycolens:meals-changed")));expect(within(d).getByRole("button",{name:"Run selected forecasts"})).toBeDisabled();expect(within(d).getByLabelText(/I confirm these entries/)).not.toBeChecked();});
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
