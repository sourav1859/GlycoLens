import { fireEvent, render, screen, waitFor } from "@testing-library/react";
import { vi } from "vitest";
import { DexcomSandbox, SandboxChart, SandboxMealReview } from "./DexcomSandbox";
import { api } from "../../lib/application-api";
import type { Meal } from "../../lib/meal-facts";

const state=vi.hoisted(()=>({owner:"authored-owner-a"}));
vi.mock("../auth/AccountProvider",()=>({useAccount:()=>({session:{user:{id:state.owner}}})}));
vi.mock("../../lib/application-api",()=>({api:vi.fn()}));
// This suite isolates connection lifecycle; readiness has its own tests and browser journey.
vi.mock("./DexcomContextReadiness",()=>({DexcomContextReadiness:()=>null}));
const mocked=vi.mocked(api);

beforeEach(()=>{mocked.mockReset();state.owner="authored-owner-a";window.history.replaceState(null,"","/");});

test("disabled test account sees honest availability without a connect action",async()=>{
 mocked.mockResolvedValue({enabled:false,connected:false});
 render(<DexcomSandbox/>);
 expect(await screen.findByText(/disabled or unavailable for this account/)).toBeVisible();
 expect(screen.queryByRole("button",{name:"Connect Dexcom sandbox"})).not.toBeInTheDocument();
});

test("enabled empty connection shows a developer action and synthetic provenance",async()=>{
 mocked.mockResolvedValue({enabled:true,connected:false});
 render(<DexcomSandbox/>);
 expect(await screen.findByRole("button",{name:"Connect Dexcom sandbox"})).toBeVisible();
 expect(screen.getByText(/not your personal glucose readings/)).toBeVisible();
 expect(screen.queryByRole("button",{name:"Sync latest 24 hours"})).not.toBeInTheDocument();
});

test("connected source with no readings explains its empty chart",async()=>{
 mocked.mockImplementation(async path=>path.endsWith("/status")?{enabled:true,connected:true,origin:null,record_count:0,source:{id:"authored-empty-source",state:"active",generation:"authored-generation",revision:1}}:path.endsWith("/forecast-capabilities")?{options:[],usable_samples:0,required_samples:24}:{points:[],next_cursor:null});
 const view=render(<DexcomSandbox/>);
 expect(await screen.findByText("No glucose history imported yet.")).toBeVisible();
 expect(await screen.findByText("Read glucose values and quality as a table (0)")).toBeVisible();
 expect(view.container.querySelectorAll("circle")).toHaveLength(0);
});

test("callback failure has an accessible recovery message",async()=>{
 window.history.replaceState(null,"","/?dexcom=failed");
 mocked.mockResolvedValue({enabled:true,connected:false});
 render(<DexcomSandbox/>);
 expect(await screen.findByRole("alert")).toHaveTextContent(/cancelled, expired/);
});

test.each([
 ["BACKFILL_OUTSIDE_SELECTED_WINDOW", /reconnect the same sandbox user and sync a fresh window/],
 ["PROVIDER_UNAVAILABLE", /Dexcom could not return newer readings/],
])("failed sync %s gives recovery steps and preserves the visible chart",async(code,expected)=>{
 mocked.mockImplementation(async path=>{
  if(path.endsWith("/sync"))throw new Error(code);
  if(path.endsWith("/status"))return {enabled:true,connected:true,source:{id:"authored-source",state:"active"}};
  if(path.endsWith("/forecast-capabilities"))return {options:[],usable_samples:0,required_samples:24};
  return {points:[{record_id:"authored-point",recorded_at:"2026-01-02T12:00:00Z",quality:"exact",glucose_mg_dl:110,display_value:"110"}],next_cursor:null};
 });
 const view=render(<DexcomSandbox/>);
 await screen.findByText("Read glucose values and quality as a table (1)");
 fireEvent.click(screen.getByRole("button",{name:"Sync latest 24 hours"}));
 expect(await screen.findByRole("alert")).toHaveTextContent(expected);
 expect(view.container.querySelectorAll("circle")).toHaveLength(1);
 expect(screen.getByRole("button",{name:"Reconnect Dexcom sandbox"})).toBeEnabled();
 expect(mocked.mock.calls.filter(([path])=>path.endsWith("/sync"))).toHaveLength(1);
 expect(mocked.mock.calls.some(([path])=>path.endsWith("/connect"))).toBe(false);
});

test("timeline preserves censoring and does not connect across missing history",()=>{
 const p=(minute:number,value:number|null,quality:string,display:string)=>({record_id:String(minute),recorded_at:`2026-01-02T12:${String(minute).padStart(2,"0")}:55Z`,glucose_mg_dl:value,quality,display_value:display});
 const {container}=render(<SandboxChart points={[p(0,110,"exact","110"),p(5,null,"missing","Unavailable"),p(10,39,"censored_low","<40"),p(20,120,"exact","120")]}/>);
 expect(screen.getByRole("img")).toHaveAccessibleName(/gaps and censored readings/);
 expect(container.querySelectorAll("svg line")).toHaveLength(1);
 expect(screen.getByText("<40")).toBeInTheDocument();
 expect(screen.getByText("Unavailable")).toBeInTheDocument();
});

test("glucose table and chart tooltips use the supplied account timezone",()=>{
 render(<SandboxChart zone="Asia/Kolkata" points={[{record_id:"authored-time",recorded_at:"2026-10-12T20:00:00Z",quality:"exact",glucose_mg_dl:110,display_value:"110"}]}/>);
 fireEvent.click(screen.getByText(/Read glucose values and quality as a table/));
 expect(screen.getByRole("cell",{name:/Asia\/Kolkata/})).toBeVisible();
 expect(screen.getAllByText(/Asia\/Kolkata/).length).toBeGreaterThanOrEqual(2);
});

test("old owner response is discarded after account switching",async()=>{
 let deliver:(value:unknown)=>void=()=>{};
 mocked.mockImplementationOnce(()=>new Promise(resolve=>{deliver=resolve;}));
 const {rerender}=render(<DexcomSandbox/>);
 state.owner="authored-owner-b";
 mocked.mockResolvedValue({enabled:false,connected:false});
 rerender(<DexcomSandbox/>);
 expect(await screen.findByText(/disabled or unavailable/)).toBeVisible();
 deliver({enabled:true,connected:true,source:{id:"old-owner",state:"active"}});
 await waitFor(()=>expect(screen.queryByText("Connection: active")).not.toBeInTheDocument());
});

const meals=[{id:"a",revision:1,name:"Authored portion A"},{id:"b",revision:1,name:"Authored portion B"}] as Meal[];
function preview(carbs:number){return {digest:`authored-${carbs}`,review:{origin:"2026-01-02T12:10:55Z",groups:[{ordinal:0,totals:{calories:100,carbs_g:carbs,protein_g:1,fat_g:1,fiber_g:1}}],eligibility:{chronos:{history_ready:true,usable_samples:24,required_samples:24,executable:false,reasons:["ADAPTER_NOT_ENABLED"]}}}};}

test("meal selection refreshes authoritative totals and resets confirmation",async()=>{
 mocked.mockImplementation(async(path)=>path.endsWith("/review")?preview(mocked.mock.calls.filter(([p])=>p.endsWith("/review")).length===1?45.4:30):{snapshot_id:"authored-snapshot"});
 const {rerender}=render(<SandboxMealReview meals={meals} mode="combined_meal" combined/>);
 expect(await screen.findByText("45.4 g")).toBeVisible();
 const save=screen.getByRole("button",{name:"Save sandbox research review"});
 expect(save).toBeDisabled();
 fireEvent.click(screen.getByRole("checkbox"));
 expect(save).toBeEnabled();
 rerender(<SandboxMealReview meals={[meals[1]]} mode="combined_meal" combined/>);
 expect(await screen.findByText("30 g")).toBeVisible();
 expect(screen.getByRole("checkbox")).not.toBeChecked();
 expect(screen.getByText(/Forecast unavailable for this context/)).toBeVisible();
 expect(screen.queryByRole("button",{name:/Run.*forecast/})).not.toBeInTheDocument();
});

test("saving requires explicit hypothetical review and the exact preview digest",async()=>{
 mocked.mockImplementation(async(path)=>path.endsWith("/review")?preview(45.4):{snapshot_id:"authored-snapshot"});
 render(<SandboxMealReview meals={meals} mode="combined_meal" combined/>);
 await screen.findByText("45.4 g");
 fireEvent.click(screen.getByRole("checkbox"));
 fireEvent.click(screen.getByRole("button",{name:"Save sandbox research review"}));
 expect(await screen.findByRole("status")).toHaveTextContent("authored-snapshot");
 const saved=mocked.mock.calls.find(([path])=>path.endsWith("/snapshots"));
 expect(JSON.parse(String(saved?.[1]?.body))).toMatchObject({confirmed_hypothetical:true,expected_digest:"authored-45.4",meals:[{meal_id:"a",expected_revision:1},{meal_id:"b",expected_revision:1}]});
});

test("unconfirmed combined mode does not issue an authoritative preview",()=>{
 render(<SandboxMealReview meals={meals} mode="combined_meal" combined={false}/>);
 expect(screen.getByText(/Confirm the combined meal interpretation above/)).toBeVisible();
 expect(mocked).not.toHaveBeenCalled();
});

test("a stale saved context clears confirmation and requires a new preview",async()=>{
 mocked.mockImplementation(async(path)=>{if(path.endsWith("/review"))return preview(45.4);throw Object.assign(new Error("changed"),{status:409});});
 render(<SandboxMealReview meals={meals} mode="combined_meal" combined/>);
 await screen.findByText("45.4 g");
 fireEvent.click(screen.getByRole("checkbox"));
 fireEvent.click(screen.getByRole("button",{name:"Save sandbox research review"}));
 expect(await screen.findByRole("alert")).toHaveTextContent(/Refresh sandbox review/);
 expect(screen.queryByRole("checkbox")).not.toBeInTheDocument();
 expect(screen.getByRole("button",{name:"Refresh sandbox review"})).toBeEnabled();
});
