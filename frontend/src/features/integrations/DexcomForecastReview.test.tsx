import { act,fireEvent, render, screen, waitFor } from "@testing-library/react";
import { beforeEach, expect, test, vi } from "vitest";
import { api } from "../../lib/application-api";
import type { Meal } from "../../lib/meal-facts";
import { DexcomForecastReview, isTrendRequest } from "./DexcomForecastReview";
import { SandboxChart } from "./DexcomSandbox";
vi.mock("../../lib/application-api",()=>({api:vi.fn()}));
// Keep C0 workflow oracles independent of the separately tested read-only assessment.
vi.mock("./DexcomContextReadiness",()=>({DexcomContextReadiness:()=>null}));
const mocked=vi.mocked(api);
const meal={id:"00000000-0000-4000-8000-000000000001",revision:1,name:"Authored dinner",state:"logged",workspace:"personal",source_session_id:null,recorded_at:"2026-10-12T19:00:00Z",consumed_at:"2026-10-12T19:00:00Z",carbs_g:15.4,calories:null,protein_g:null,fat_g:null,fiber_g:null,nutrition_provenance:{food_snapshots:[]}} as unknown as Meal;
const caps={origin:"2026-10-12T18:50:00Z",captured_at:"2026-10-12T19:00:00Z",lag_seconds:600,history_ready:true,usable_samples:24,required_samples:24,options:[{key:"chronos_dexcom_trend_v1",label:"Chronos · CGM-only trend",available:true,reasons:[]},{key:"lightgbm_cgm",label:"LightGBM · CGM-only trend",available:false,reasons:["NO_COMPATIBLE_CGM_ONLY_ARTIFACT"]}]};
const preview={context_id:"authored-context",digest:"a".repeat(64),review:{origin:caps.origin,captured_at:caps.captured_at,source_age_seconds:600,groups:[{ordinal:0,meals:[meal],totals:{carbs_g:15.4,protein_g:null,calories:null,fat_g:null,fiber_g:null}}]}};
const ready={id:"authored-request",state:"READY",error_code:null,lease_until:null,review:{groups:preview.review.groups},result:null};
function authoredSavedResult(){
 const origin=Date.parse(caps.origin),capture=Date.parse(caps.captured_at);
 return {schema_version:"3.0",provider:"dexcom",environment:"sandbox",data_kind:"synthetic",purpose:"glucose_trend",context_configuration:"cgm_only",meal_inputs_used:false,retrospective:true,unit:"mg/dL",origin:caps.origin,captured_at:caps.captured_at,source_age_seconds:(capture-origin)/1000,
 source:{id:"00000000-0000-4000-8000-000000000002",generation:"00000000-0000-4000-8000-000000000003",revision:1,provider:"dexcom",environment:"sandbox",data_kind:"synthetic"},
 model_identity:{option:"chronos_dexcom_trend_v1",model_id:"amazon/chronos-2",model_version:"authored-contract-fixture",feature_version:"dexcom_cgm_only_v1",context_configuration:"cgm_only",history_samples:24,frequency_minutes:5,prediction_length:24,meal_inputs_used:false},
 preprocessing:{id:"dexcom_cgm_alignment_v1",samples:24,frequency_seconds:300,tolerance_seconds:30,max_source_age_seconds:172800},input_digest:"a".repeat(64),
 history:Array.from({length:24},(_,i)=>({model_time:new Date(origin-(23-i)*300000).toISOString(),raw_time:new Date(origin-(23-i)*300000).toISOString(),offset_seconds:0,quality:"exact",glucose_mg_dl:110})),
 forecast:Array.from({length:24},(_,i)=>({minute:(i+1)*5,q10_mg_dl:90,q50_mg_dl:110,q90_mg_dl:130})),limitations:["Independently authored software fixture"]};
}
beforeEach(()=>{mocked.mockReset();mocked.mockImplementation(async path=>path.endsWith("/forecast-capabilities")?caps:path.endsWith("/forecast-previews")?preview:path.endsWith("/forecast-requests")?{request_id:ready.id}:ready);});

test("validated success hands off the existing saved request to navigation",async()=>{
 const complete=vi.fn();mocked.mockImplementation(async path=>path.endsWith("/execute")?{...ready,state:"SUCCEEDED",result:authoredSavedResult()}:path.endsWith("/forecast-capabilities")?caps:path.endsWith("/forecast-previews")?preview:path.endsWith("/forecast-requests")?{request_id:ready.id}:ready);
 render(<DexcomForecastReview meals={[meal]} mode="combined_meal" combined onCompleted={complete}/>);
 await waitFor(()=>expect(screen.getByRole("button",{name:"Review glucose trend inputs"})).toBeEnabled());fireEvent.click(screen.getByRole("button",{name:"Review glucose trend inputs"}));await screen.findByLabelText(/I reviewed these saved portions/);fireEvent.click(screen.getByLabelText(/I reviewed these saved portions/));fireEvent.click(screen.getByRole("button",{name:"Run glucose trend"}));await waitFor(()=>expect(complete).toHaveBeenCalledWith(ready.id));expect(complete).toHaveBeenCalledTimes(1);
});
test("leaving a slow Dexcom execution withdraws completion navigation",async()=>{
 let finish!:(value:unknown)=>void;const complete=vi.fn();mocked.mockImplementation(async path=>path.endsWith("/execute")?new Promise(r=>{finish=r;}):path.endsWith("/forecast-capabilities")?caps:path.endsWith("/forecast-previews")?preview:path.endsWith("/forecast-requests")?{request_id:ready.id}:ready);
 const view=render(<DexcomForecastReview meals={[meal]} mode="combined_meal" combined onCompleted={complete}/>);await waitFor(()=>expect(screen.getByRole("button",{name:"Review glucose trend inputs"})).toBeEnabled());fireEvent.click(screen.getByRole("button",{name:"Review glucose trend inputs"}));await screen.findByLabelText(/I reviewed these saved portions/);fireEvent.click(screen.getByLabelText(/I reviewed these saved portions/));fireEvent.click(screen.getByRole("button",{name:"Run glucose trend"}));await waitFor(()=>expect(finish).toBeDefined());view.unmount();await act(async()=>finish({...ready,state:"SUCCEEDED",result:authoredSavedResult()}));expect(complete).not.toHaveBeenCalled();
});

test("source/model limits are visible before preview and no personal effect is claimed",async()=>{
 render(<DexcomForecastReview meals={[meal]} mode="combined_meal" combined/>);
 expect(await screen.findByText("24/24 usable aligned readings. Required history is ready.")).toBeVisible();
 expect(screen.getByText(/does not estimate meal effects/)).toBeVisible();
 expect(screen.getByRole("button",{name:"Review glucose trend inputs"})).toBeEnabled();
 expect(mocked.mock.calls.some(([p])=>p.endsWith("/forecast-previews"))).toBe(false);
});

test("complete but stale history explains freshness and never suggests missing samples",async()=>{
 mocked.mockResolvedValue({...caps,history_ready:false,usable_samples:24,lag_seconds:3137*60,
  options:[{...caps.options[0],available:false,reasons:["SOURCE_TOO_OLD"]}]});
 render(<DexcomForecastReview meals={[meal]} mode="combined_meal" combined zone="Asia/Kolkata"/>);
 expect(await screen.findByText(/History is complete, but its latest reading is too old/)).toBeVisible();
 expect(screen.queryByText(/Required history is incomplete/)).not.toBeInTheDocument();
 expect(screen.getByText(/52h 17m/)).toBeVisible();
 expect(screen.getByRole("link",{name:"Sync newer glucose history"})).toHaveAttribute("href","/settings/connections");
 expect(screen.getByRole("button",{name:"Review glucose trend inputs"})).toBeDisabled();
 expect(mocked.mock.calls.every(([path])=>!path.endsWith("/sync")&&!path.endsWith("/execute"))).toBe(true);
});

test("source and capture times follow the supplied account timezone",async()=>{
 render(<DexcomForecastReview meals={[meal]} mode="combined_meal" combined zone="Asia/Kolkata"/>);
 expect(await screen.findByText(/Latest source origin:/)).toHaveTextContent("(Asia/Kolkata)");
 expect(screen.getByText(/2 hours after the latest glucose reading/)).toBeVisible();
 expect(screen.getByText(/Account timezone: Asia\/Kolkata/)).toBeVisible();
});

test("blocked LightGBM has a reason and never silently runs Chronos",async()=>{
 render(<DexcomForecastReview meals={[meal]} mode="combined_meal" combined/>);
 fireEvent.change(await screen.findByRole("combobox"),{target:{value:"lightgbm_cgm"}});
 expect(screen.getByText(/compatible CGM-only LightGBM artifact has not been admitted/)).toBeVisible();
 expect(screen.getByRole("button",{name:"Review glucose trend inputs"})).toBeDisabled();
 expect(mocked.mock.calls.length).toBe(1);
});

test("flag-off retains an honest disabled review",async()=>{
 mocked.mockResolvedValue({...caps,options:[{...caps.options[0],available:false,reasons:["FORECAST_EXECUTION_DISABLED"]}]});
 render(<DexcomForecastReview meals={[meal]} mode="combined_meal" combined/>);
 expect(await screen.findByText(/execution is disabled/)).toBeVisible();
 expect(screen.getByRole("button",{name:"Review glucose trend inputs"})).toBeDisabled();
});

test("authoritative preview requires explicit confirmation and sends IDs not nutrition/history",async()=>{
 render(<DexcomForecastReview meals={[meal]} mode="combined_meal" combined/>);
 fireEvent.click(await screen.findByRole("button",{name:"Review glucose trend inputs"}));
 const run=await screen.findByRole("button",{name:"Run glucose trend"});
 expect(run).toBeDisabled();
 fireEvent.click(screen.getByRole("checkbox"));fireEvent.click(run);
 await screen.findByText(/Saved trend: READY/);
 const body=JSON.parse(String(mocked.mock.calls.find(([p])=>p.endsWith("/forecast-requests"))?.[1]?.body));
 expect(body).toMatchObject({meals:[{meal_id:meal.id,expected_revision:1}],context_id:preview.context_id,expected_digest:preview.digest,confirmed_hypothetical:true});
 expect(body.history).toBeUndefined();expect(body.carbs_g).toBeUndefined();
 expect(mocked.mock.calls.filter(([p])=>p.endsWith("/execute"))).toHaveLength(1);
});

test("meal revisions reset the exact preview and confirmation",async()=>{
 const {rerender}=render(<DexcomForecastReview meals={[meal]} mode="combined_meal" combined/>);
 fireEvent.click(await screen.findByRole("button",{name:"Review glucose trend inputs"}));
 fireEvent.click(await screen.findByRole("checkbox"));
 rerender(<DexcomForecastReview meals={[{...meal,revision:2,carbs_g:30}]} mode="combined_meal" combined/>);
 expect(screen.queryByRole("checkbox")).not.toBeInTheDocument();
 expect(screen.queryByRole("button",{name:"Run glucose trend"})).not.toBeInTheDocument();
});

test("a timed-out execute reconciles status without a blind second compute",async()=>{
 mocked.mockImplementation(async path=>path.endsWith("/forecast-capabilities")?caps:path.endsWith("/forecast-previews")?preview:path.endsWith("/forecast-requests")?{request_id:ready.id}:path.endsWith("/execute")?Promise.reject(new Error("client timeout")):{...ready,state:mocked.mock.calls.some(([p])=>p.endsWith("/execute"))?"RUNNING":"READY",lease_until:new Date(Date.now()+60000).toISOString()});
 render(<DexcomForecastReview meals={[meal]} mode="combined_meal" combined/>);
 fireEvent.click(await screen.findByRole("button",{name:"Review glucose trend inputs"}));fireEvent.click(await screen.findByRole("checkbox"));fireEvent.click(screen.getByRole("button",{name:"Run glucose trend"}));
 expect(await screen.findByRole("alert")).toHaveTextContent("client timeout");
 expect(screen.getByText(/Saved trend: RUNNING/)).toBeVisible();
 fireEvent.click(screen.getByRole("button",{name:"Reconcile saved status"}));
 await waitFor(()=>expect(mocked.mock.calls.filter(([p])=>p.endsWith("/execute"))).toHaveLength(1));
});

test("unmount ignores a delayed capability response",async()=>{
 let deliver:(v:unknown)=>void=()=>{};mocked.mockImplementation(()=>new Promise(resolve=>{deliver=resolve;}));
 const {unmount}=render(<DexcomForecastReview meals={[meal]} mode="combined_meal" combined/>);unmount();deliver(caps);
 await Promise.resolve();expect(mocked.mock.calls).toHaveLength(1);
});

test("v3 malformed or cross-source results are rejected",()=>{
 expect(isTrendRequest(ready)).toBe(true);
 expect(isTrendRequest({...ready,state:"SUCCEEDED"})).toBe(false);
 expect(isTrendRequest({...ready,state:"SUCCEEDED",result:{schema_version:"2.0"}})).toBe(false);
});

test.each(["model","feature","policy","origin","history_time","history_value","history_offset","source"])("saved result rejects contradictory %s provenance",change=>{
 const result=authoredSavedResult();
 expect(isTrendRequest({...ready,state:"SUCCEEDED",result})).toBe(true);
 if(change==="model")result.model_identity.model_id="unrelated-events-model";
 if(change==="feature")result.model_identity.feature_version="events_24h";
 if(change==="policy")result.preprocessing.tolerance_seconds=300;
 if(change==="origin")result.origin="2026-10-12T18:50:00";
 if(change==="history_time")result.history[0].model_time=result.origin;
 if(change==="history_value")result.history[0].glucose_mg_dl=Number.NaN;
 if(change==="history_offset")result.history[0].offset_seconds=31;
 if(change==="source")result.source.data_kind="personal";
 expect(isTrendRequest({...ready,state:"SUCCEEDED",result})).toBe(false);
});

test.each([329999,330000,330001,3600000])("raw chart connects only bounded positive intervals: %s",delta=>{
 const start=Date.parse("2026-10-12T18:00:00Z");
 const points=[0,delta].map((offset,i)=>({record_id:String(i),recorded_at:new Date(start+offset).toISOString(),quality:"exact",glucose_mg_dl:110+i,display_value:String(110+i)}));
 const {container}=render(<SandboxChart points={points}/>);
 expect(container.querySelectorAll("circle")).toHaveLength(2);
 expect(container.querySelectorAll("svg line")).toHaveLength(delta<=330000?2:1);
});

test("censored points break the glucose line",()=>{
 const {container}=render(<SandboxChart points={[{record_id:"a",recorded_at:"2026-10-12T18:00:00Z",quality:"censored_low",glucose_mg_dl:null,display_value:"Low"}]}/>);
 expect(container.querySelectorAll("circle")).toHaveLength(0);expect(container.querySelectorAll("svg line")).toHaveLength(1);
 expect(screen.getByText("Low")).toBeInTheDocument();
});

test.each([
 ["MISSING_SLOT","missing slots"],
 ["AMBIGUOUS_SLOT","Multiple readings conflict"],
 ["QUALITY_OR_IDENTITY_CONFLICT","quality or identity conflict"],
 ["SOURCE_TOO_OLD","48-hour retrospective limit"],
 ["PINNED_LOCAL_MODEL_UNAVAILABLE","pinned local Chronos model is unavailable"],
])("unready history or loader explains %s and prevents preview",async(code,copy)=>{
 mocked.mockResolvedValue({...caps,history_ready:false,usable_samples:23,options:[{...caps.options[0],available:false,reasons:[code]}]});
 render(<DexcomForecastReview meals={[meal]} mode="combined_meal" combined/>);
 expect(await screen.findByText(new RegExp(copy))).toBeVisible();
 expect(screen.getByRole("button",{name:"Review glucose trend inputs"})).toBeDisabled();
 expect(mocked.mock.calls).toHaveLength(1);
});

test("a late preview for an older meal revision cannot restore confirmation",async()=>{
 let resolvePreview!:(value:typeof preview)=>void;
 const pending=new Promise<typeof preview>(resolve=>{resolvePreview=resolve;});
 mocked.mockImplementation(async path=>path.endsWith("/forecast-previews")?pending:caps);
 const view=render(<DexcomForecastReview meals={[meal]} mode="combined_meal" combined/>);
 fireEvent.click(await screen.findByRole("button",{name:"Review glucose trend inputs"}));
 view.rerender(<DexcomForecastReview meals={[{...meal,revision:2}]} mode="combined_meal" combined/>);
 resolvePreview(preview);
 await waitFor(()=>expect(screen.getByRole("button",{name:"Review glucose trend inputs"})).toBeEnabled());
 expect(screen.queryByRole("checkbox")).not.toBeInTheDocument();
 expect(screen.queryByRole("button",{name:"Run glucose trend"})).not.toBeInTheDocument();
});

test("changing model or refreshing source clears reviewed input and consent",async()=>{
 render(<DexcomForecastReview meals={[meal]} mode="combined_meal" combined/>);
 fireEvent.click(await screen.findByRole("button",{name:"Review glucose trend inputs"}));
 fireEvent.click(await screen.findByRole("checkbox"));
 fireEvent.change(screen.getByRole("combobox"),{target:{value:"lightgbm_cgm"}});
 expect(screen.queryByRole("checkbox")).not.toBeInTheDocument();
 expect(screen.queryByRole("button",{name:"Run glucose trend"})).not.toBeInTheDocument();
 expect(mocked.mock.calls.some(([p])=>p.endsWith("/forecast-requests"))).toBe(false);
});

test("a lost create response reuses the same idempotency key on retry",async()=>{
 let creates=0;
 mocked.mockImplementation(async(path,options)=>{
  if(path.endsWith("/forecast-capabilities"))return caps;
  if(path.endsWith("/forecast-previews"))return preview;
  if(path.endsWith("/forecast-requests")&&options?.method==="POST"){
   creates++;if(creates===1)throw new Error("Authored lost create response");
   return {request_id:ready.id};
  }
  return ready;
 });
 render(<DexcomForecastReview meals={[meal]} mode="combined_meal" combined/>);
 fireEvent.click(await screen.findByRole("button",{name:"Review glucose trend inputs"}));
 fireEvent.click(await screen.findByRole("checkbox"));
 fireEvent.click(screen.getByRole("button",{name:"Run glucose trend"}));
 await screen.findByRole("alert");
 fireEvent.click(screen.getByRole("button",{name:"Run glucose trend"}));
 await screen.findByText(/Saved trend: READY/);
 const bodies=mocked.mock.calls.filter(([path,options])=>path.endsWith("/forecast-requests")&&options?.method==="POST").map(([,options])=>JSON.parse(String(options?.body)));
 expect(bodies).toHaveLength(2);expect(bodies[0].idempotency_key).toBe(bodies[1].idempotency_key);
 expect(mocked.mock.calls.filter(([path])=>path.endsWith("/execute"))).toHaveLength(1);
});

test("double-click during a slow create sends only one request",async()=>{
 let finishCreate!:(value:{request_id:string})=>void;
 const pending=new Promise<{request_id:string}>(resolve=>{finishCreate=resolve;});
 mocked.mockImplementation(async path=>path.endsWith("/forecast-capabilities")?caps:path.endsWith("/forecast-previews")?preview:path.endsWith("/forecast-requests")?pending:ready);
 render(<DexcomForecastReview meals={[meal]} mode="combined_meal" combined/>);
 fireEvent.click(await screen.findByRole("button",{name:"Review glucose trend inputs"}));
 fireEvent.click(await screen.findByRole("checkbox"));
 const run=screen.getByRole("button",{name:"Run glucose trend"});
 fireEvent.click(run);fireEvent.click(run);
 expect(mocked.mock.calls.filter(([path])=>path.endsWith("/forecast-requests"))).toHaveLength(1);
 finishCreate({request_id:ready.id});
 await screen.findByText(/Saved trend: READY/);
 expect(mocked.mock.calls.filter(([path])=>path.endsWith("/execute"))).toHaveLength(1);
});
