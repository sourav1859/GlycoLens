"use client";
import { accountInputToUtc, accountTimeInput, formatAccountTime } from "../../lib/account-time";
import { createContext, useCallback, useContext, useEffect, useRef, useState, type ReactNode } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { FrozenMealFacts } from "./FrozenMealFacts";
import { DexcomForecastReview } from "../integrations/DexcomForecastReview";
import { api } from "../../lib/application-api";
import { isMeal, displayNutrient, nutrientFields, type Meal } from "../../lib/meal-facts";
import { AdaptiveDialog } from "../../components/ui/AdaptiveDialog";
import { useWorkspace } from "../simulation/Workspace";
import { ForecastModelPicker, type ModelKey } from "./ForecastModelPicker";
import { ComparisonReview, type ComparisonChoices } from "../context-comparison/ComparisonReview";

type SelectionContext = {enabled:boolean;meals:Meal[];toggle:(meal:Meal)=>void;clear:()=>void;open:()=>void;addIds:(ids:string[],review?:boolean)=>Promise<void>;selectDay:(day:string,slot?:string)=>Promise<void>};
const noop=()=>{};
const Context=createContext<SelectionContext>({enabled:false,meals:[],toggle:noop,clear:noop,open:noop,addIds:async()=>{},selectDay:async()=>{}});
export const useForecastSelection=()=>useContext(Context);
type Source={id:string;clock_at:string;mode:string};
type Preview={digest:string;groups:{ordinal:number;origin:string;meals:Meal[];totals:Record<string,number|null>;known_totals?:Record<string,number>}[]};
export type RequestStatus={id:string;selection:{mode:string;source_policy:string;input_workspace:string;execution_source_id:string};groups:{id:string;ordinal:number;origin:string;state:string;error_code:string|null;forecast_id:string|null}[]};
export function isRequest(v:unknown):v is RequestStatus {const r=v as RequestStatus;return !!r&&typeof r.id==="string"&&!!r.selection&&Array.isArray(r.groups)&&r.groups.every(g=>typeof g.id==="string"&&typeof g.state==="string");}

export function MealForecastSelectionProvider({owner,zone,children}:{owner:string;zone:string;children:ReactNode}){
 const {workspace,source}=useWorkspace();
 return <SelectionContent key={`${owner}:${zone}:${workspace}:${workspace==="simulation"?source?.id??"":""}`} owner={owner} zone={zone}>{children}</SelectionContent>;
}
function SelectionContent({owner,zone,children}:{owner:string;zone:string;children:ReactNode}){
 const router=useRouter();
 const [task,setTask]=useState<"single"|"comparison">("single");
 const [comparisonBusy,setComparisonBusy]=useState(false);
 // Preferences survive a new virtual source; its keyed review/acknowledgement must not.
 const [comparisonChoices,setComparisonChoices]=useState<ComparisonChoices>({contexts:["C0","C1","C2","C3"],models:["chronos"]});
 const alive=useRef(true);
 useEffect(()=>{alive.current=true;return()=>{alive.current=false;};},[]);
 const {workspace,source}=useWorkspace();const [enabled,setEnabled]=useState(false),[meals,setMeals]=useState<Meal[]>([]),[opened,setOpened]=useState(false),[error,setError]=useState("");
 const [sources,setSources]=useState<Source[]>([]),[sourceOffset,setSourceOffset]=useState(0),[sourceMore,setSourceMore]=useState(false),[sourceId,setSourceId]=useState(""),[origin,setOrigin]=useState("");
 const [mode,setMode]=useState<"combined_meal"|"independent">("combined_meal"),[combined,setCombined]=useState(false),[ack,setAck]=useState(false),[model,setModel]=useState<ModelKey>("chronos");
 const [preview,setPreview]=useState<{signature:string;value:Preview}>(),[previewError,setPreviewError]=useState(""),[retry,setRetry]=useState(0),[busy,setBusy]=useState(false),[request,setRequest]=useState<{signature:string;value:RequestStatus}>();
 const generation=useRef(0),key=useRef(""),runLock=useRef(false),keySignature=useRef("");
 const [originDraft,setOriginDraft]=useState<string|null>(null),[originError,setOriginError]=useState("");
 const [contextKind,setContextKind]=useState<"virtual"|"dexcom">("virtual"),[sandboxEnabled,setSandboxEnabled]=useState(false);
 useEffect(()=>{if(!opened)return;let active=true;void api("/integrations/dexcom/sandbox/status").then(v=>{if(active)setSandboxEnabled(v.enabled===true);}).catch(()=>{});return()=>{active=false;};},[opened]);
 const policy=workspace==="personal"?"virtual_scenario":"original_simulation";
 const body={selection_schema_version:"1.0",meals:meals.map(m=>({meal_id:m.id,expected_revision:m.revision})),input_workspace:workspace,source_policy:policy,execution_source_id:sourceId,mode,model_key:model,confirmed_combined:combined,...(policy==="virtual_scenario"&&origin?{origin}:{})};
 const signature=JSON.stringify(body),current=useRef(signature);
 useEffect(()=>{current.current=signature;},[signature]);
 const activePreview=!originError&&preview?.signature===signature?preview.value:undefined,activeRequest=request?.signature===signature?request.value:undefined;
 useEffect(()=>{if(!owner)return;let active=true;void api("/forecast-selections/capabilities").then(v=>{if(active)setEnabled(v.enabled===true);}).catch(()=>{});return()=>{active=false;};},[owner]);
 const clear=useCallback(()=>{generation.current++;setMeals([]);setOpened(false);setPreview(undefined);setRequest(undefined);setCombined(false);setAck(false);setOriginDraft(null);setOriginError("");key.current="";},[]);
 const addIds=useCallback(async(ids:string[],review=false)=>{const ticket=++generation.current;setError("");const result=await api("/forecast-selections/resolve",{method:"POST",body:JSON.stringify({workspace,meal_ids:ids})}).catch(e=>{if(ticket===generation.current)setError(e instanceof Error?e.message:"Selection unavailable");throw e;});if(ticket!==generation.current)return;if(!Array.isArray(result.meals)||!result.meals.every(isMeal))throw new Error("Saved meal selection is unavailable");const values=new Map(meals.map(m=>[m.id,m]));for(const m of result.meals)values.set(m.id,m);if(values.size>50){setError("Choose at most 50 saved meals.");if(review)setOpened(true);return;}setMeals([...values.values()]);setPreview(undefined);setRequest(undefined);setCombined(false);setAck(false);if(workspace==="simulation"&&result.meals[0]?.source_session_id)setSourceId(result.meals[0].source_session_id);if(review)setOpened(true);},[workspace,meals]);
 async function selectDay(day:string,slot?:string){const ticket=++generation.current;try{setError("");const result=await api("/forecast-selections/resolve",{method:"POST",body:JSON.stringify({workspace,day,...(slot!==undefined?{slot}:{}),...(source?.id?{source_session_id:source.id}:{})})});if(ticket!==generation.current)return;if(!Array.isArray(result.meals)||!result.meals.every(isMeal))throw new Error("Meal selection unavailable");setMeals(result.meals);setPreview(undefined);setRequest(undefined);setCombined(false);setAck(false);if(workspace==="simulation"&&source)setSourceId(source.id);}catch(e){if(ticket===generation.current)setError(e instanceof Error?e.message:"Selection unavailable");}}
 function toggle(meal:Meal){if(!meals.some(m=>m.id===meal.id)&&meals.length>=50){setError("Choose at most 50 saved meals.");return;}generation.current++;setPreview(undefined);setRequest(undefined);setMeals(old=>old.some(m=>m.id===meal.id)?old.filter(m=>m.id!==meal.id):old.length<50?[...old,meal]:old);setPreview(undefined);setRequest(undefined);setCombined(false);setAck(false);if(workspace==="simulation"&&meal.source_session_id)setSourceId(meal.source_session_id);}
 useEffect(()=>{if(!opened)return;let active=true;void api("/simulation/sources?offset=0").then(r=>{if(active&&Array.isArray(r.sources)){setSources(old=>[...r.sources,...old.filter(s=>s.id===sourceId&&!r.sources.some((v:Source)=>v.id===s.id))]);setSourceOffset(0);setSourceMore(r.has_more===true);}}).catch(()=>{if(active)setError("Saved virtual sources could not be loaded. Retry by reopening review.");});return()=>{active=false;};},[opened,sourceId]);
 useEffect(()=>{if(!opened||!sourceId)return;let active=true;void api(`/simulation/sources/${sourceId}`).then(r=>{if(active){setOrigin(old=>old||r.clock_at);setSources(old=>old.some(s=>s.id===sourceId)?old:[{id:sourceId,clock_at:r.clock_at,mode:r.mode},...old]);}}).catch(()=>{if(active)setError("Virtual source unavailable.");});return()=>{active=false;};},[opened,sourceId]);
 useEffect(()=>{if(task!=="single"||contextKind!=="virtual"||originError||!opened||!sourceId||!meals.length||(mode==="combined_meal"&&!combined)||(mode==="independent"&&meals.length>10))return;let active=true;const abort=new AbortController();const timer=setTimeout(()=>{void api("/forecast-selections/preview",{method:"POST",body:signature,signal:abort.signal}).then(value=>{if(active){setPreview({signature,value});setPreviewError("");}}).catch(e=>{if(active)setPreviewError(e instanceof Error?e.message:"Preview unavailable");});},300);return()=>{active=false;clearTimeout(timer);abort.abort();};},[signature,opened,sourceId,meals.length,mode,combined,retry,contextKind,originError,task]);
 useEffect(()=>{const channel=typeof window.BroadcastChannel==="function"?new BroadcastChannel(`glycolens-meals:${owner}`):null;function changed(event:Event){generation.current++;setRetry(n=>n+1);setPreview(undefined);setRequest(undefined);setCombined(false);setAck(false);setPreviewError("");key.current="";if(event.type!=="message")channel?.postMessage("changed");}window.addEventListener("glycolens:meals-changed",changed);if(channel)channel.onmessage=changed;return()=>{window.removeEventListener("glycolens:meals-changed",changed);channel?.close();};},[owner]);
 function prepareSource(protocol:string){if(busy)return;setBusy(true);void api("/simulation/scenario",{method:"POST",body:JSON.stringify({replay:false,protocol})}).then(r=>{setSources(old=>[{id:r.source_session_id,clock_at:r.forecast_origin,mode:"simulation"},...old]);setSourceId(r.source_session_id);setOrigin(r.forecast_origin);setOriginDraft(null);setOriginError("");setAck(false);}).catch(e=>setError(e.message)).finally(()=>setBusy(false));}
 function closeReview(){setOpened(false);generation.current++;}
 function openComparison(id:string){closeReview();router.push(`/demo/context-comparisons/${id}`);}
 async function run(){
  if(runLock.current||!activePreview||!ack||task!=="single")return;
  runLock.current=true;setBusy(true);setError("");const runSignature=signature,runGeneration=generation.current;
  try{
   let id=activeRequest?.id;
   if(!id){
    if(!key.current||keySignature.current!==`${runSignature}:${activePreview.digest}`){key.current=crypto.randomUUID();keySignature.current=`${runSignature}:${activePreview.digest}`;}
    const saved=await api("/forecast-requests",{method:"POST",body:JSON.stringify({...body,expected_digest:activePreview.digest,idempotency_key:key.current})});id=saved.request_id;
   }
   let status=await api(`/forecast-requests/${id}`);if(!isRequest(status))throw new Error("Saved request failed validation");
   if(current.current===runSignature)setRequest({signature:runSignature,value:status});
   for(const group of status.groups){
    if(!alive.current||generation.current!==runGeneration||current.current!==runSignature)break;
    if(!["READY","FAILED_RETRYABLE","RUNNING"].includes(group.state))continue;
    try{await api(`/forecast-requests/${id}/groups/${group.id}/execute`,{method:"POST",body:"{}"});}
    catch(e){if(current.current===runSignature)setError(e instanceof Error?e.message:"This group could not finish");}
    status=await api(`/forecast-requests/${id}`);if(!isRequest(status))throw new Error("Request status unavailable");
    if(current.current===runSignature)setRequest({signature:runSignature,value:status});
   }
   if(alive.current&&generation.current===runGeneration&&current.current===runSignature){
    const group=status.groups.length===1?status.groups[0]:undefined;
    closeReview();router.push(group?.state==="SUCCEEDED"&&group.forecast_id?`/demo/forecasts/${group.forecast_id}`:`/demo/forecast-requests/${id}`);
   }
  }catch(e){if(current.current===runSignature)setError(e instanceof Error?e.message:"Forecast unavailable");}
  finally{runLock.current=false;if(alive.current)setBusy(false);}
 }
 return <Context.Provider value={{enabled,meals,toggle,clear,open:()=>setOpened(true),addIds,selectDay}}>{children}{enabled&&meals.length>0&&<aside className="forecast-selection-bar" aria-label="Forecast selection"><span>{meals.length} saved meal entries selected</span><button className="button" onClick={()=>setOpened(true)}>Review forecast ({meals.length})</button><button className="button secondary" disabled={busy||comparisonBusy} onClick={clear}>Clear forecast selection</button></aside>}{error&&!opened&&<p role="alert">{error}</p>}
 <AdaptiveDialog open={enabled&&opened} title="Review selected meals for forecasting" onClose={closeReview}>
 <p className="notice-panel">{contextKind==="virtual"?"Virtual-patient research scenario. These are your saved food portions; the glucose belongs to a virtual patient. This does not predict your personal glucose or a continuous day.":"Dexcom sandbox research scenario. These are your saved food portions with simulated glucose from a Dexcom test account. This does not predict your personal glucose or a continuous day."}</p>
 <p className="small">Account timezone: {zone}. Meal times and research start times use this timezone.</p>
 <button className="button secondary" disabled={busy||comparisonBusy||!meals.length} onClick={()=>void addIds(meals.map(m=>m.id)).catch(()=>{})}>Refresh saved revisions</button><ul className="forecast-selected-list">{meals.map(m=><li key={m.id}><div><strong>{m.name}</strong><p className="small">{m.state} · revision {m.revision} · {formatAccountTime(m.consumed_at??m.recorded_at,zone)}</p><span>{displayNutrient(m.carbs_g)} g carbohydrate</span><FrozenMealFacts meal={m}/></div><button className="button secondary compact" disabled={busy||comparisonBusy} aria-label={`Remove ${m.name} from forecast`} onClick={()=>toggle(m)}>Remove</button></li>)}</ul>
 <div className="forecast-review-fields"><label>Forecast interpretation<select value={mode} disabled={busy||comparisonBusy} onChange={e=>{setPreview(undefined);setRequest(undefined);setMode(e.target.value as typeof mode);setCombined(false);setAck(false);}}><option value="combined_meal">One combined meal event</option><option value="independent">{contextKind==="dexcom"?"Separate food groups · one shared trend":"Independent forecasts for each entry"}</option></select></label>
 {mode==="combined_meal"?<label className="filter-check"><input type="checkbox" checked={combined} disabled={busy||comparisonBusy} onChange={e=>{setPreview(undefined);setAck(false);setCombined(e.target.checked);}}/>I confirm these entries form one meal scenario at the chosen origin.</label>:<p className="small">At most 10 independent groups. Food comparisons share the chosen research context; they do not form a daily glucose curve.</p>}
 {workspace==="personal"&&sandboxEnabled&&<label>Glucose context<select value={contextKind} disabled={busy||comparisonBusy} onChange={e=>{setContextKind(e.target.value as "virtual"|"dexcom");setPreview(undefined);setRequest(undefined);setAck(false);}}><option value="virtual">Virtual patient</option><option value="dexcom">Dexcom sandbox · simulated glucose</option></select></label>}
 {contextKind==="virtual"?<>
 <fieldset disabled={busy||comparisonBusy}><legend>Choose forecast task</legend><label className="filter-check"><input type="radio" name="forecast-task" checked={task==="single"} onChange={()=>{setTask("single");setPreview(undefined);setAck(false);setError("");}}/>Single forecast</label><label className="filter-check"><input type="radio" name="forecast-task" checked={task==="comparison"} onChange={()=>{setTask("comparison");setPreview(undefined);setAck(false);setError("");}}/>Compare C0–C3 inputs</label></fieldset>
 <label>Owned virtual-patient source<select aria-label="Virtual source" value={sourceId} disabled={busy||comparisonBusy} onChange={e=>{setPreview(undefined);setRequest(undefined);setSourceId(e.target.value);setOrigin("");setOriginDraft(null);setOriginError("");setAck(false);}}><option value="">Choose a virtual source</option>{sources.map(s=><option key={s.id} value={s.id}>{s.mode} · {formatAccountTime(s.clock_at,zone)} · {s.id.slice(0,8)}</option>)}</select></label>
 {sourceMore&&<button className="button secondary" onClick={()=>void api(`/simulation/sources?offset=${sourceOffset+20}`).then(r=>{setSources(old=>[...old,...r.sources]);setSourceOffset(n=>n+20);setSourceMore(r.has_more===true);}).catch(()=>setError("Sources unavailable"))}>Load more virtual sources</button>}
 <button className="button secondary" disabled={busy||comparisonBusy} onClick={()=>prepareSource(model==="lightgbm"?"lightgbm_warmup_48h_v1":"m1_fixed_meal_day")}>Prepare a new {model==="lightgbm"?"48-hour ":""}virtual patient</button>
 {policy==="virtual_scenario"&&<><label>Simulation forecast start time<input type="datetime-local" step={300} value={originDraft??accountTimeInput(origin,zone)} disabled={busy||comparisonBusy||!sourceId} aria-invalid={!!originError} aria-describedby="virtual-start-help" onChange={e=>{setPreview(undefined);setRequest(undefined);setOriginDraft(e.target.value);setAck(false);try{setOrigin(accountInputToUtc(e.target.value,zone));setOriginError("");}catch(error){setOrigin("");setOriginError(error instanceof Error?error.message:"Choose a valid local time.");}}}/></label><p id="virtual-start-help" className="small">Filled from the selected simulation. Edit in {zone}; the start must remain within that simulation’s available history and on a five-minute boundary.</p>{originError&&<p role="alert">{originError}</p>}</>}
 {task==="comparison"?<>{error&&<p role="alert">{error}</p>}{opened&&<ComparisonReview key={signature} choices={comparisonChoices} onChoicesChange={setComparisonChoices} alwaysOpen zone={zone} onBusyChange={setComparisonBusy} onSaved={openComparison} onNavigate={closeReview} prepareLongSource={policy==="virtual_scenario"?()=>prepareSource("lightgbm_warmup_48h_v1"):undefined} disabled={busy||!!originError||!sourceId||!meals.length||(mode==="combined_meal"&&!combined)} selection={{meals:body.meals,input_workspace:workspace,source_policy:policy,execution_source_id:sourceId,mode,confirmed_combined:combined,...(policy==="virtual_scenario"&&origin?{origin}:{})}}/>}</>:<section aria-label="Single forecast"><h3>Single forecast</h3><p>Run the selected model with one input configuration. To compare C0–C3 curves, choose Compare C0–C3 inputs above.</p>
 <ForecastModelPicker value={model} onChange={v=>{setPreview(undefined);setRequest(undefined);setModel(v);setAck(false);}} disabled={busy||comparisonBusy}/>
 {activePreview?<section aria-label="Authoritative forecast input"><h3>{activePreview.groups.length} forecast group(s)</h3>{activePreview.groups.map(g=><div key={g.ordinal}><p>Simulation start: {formatAccountTime(g.origin,zone)}</p><dl className="nutrition-totals">{nutrientFields.map(n=><div key={n}><dt>{n}</dt><dd>{displayNutrient(g.totals[n])}{g.totals[n]===null&&g.known_totals?.[n]!==undefined?` (known subtotal ${displayNutrient(g.known_totals[n])})`:""} {n==="calories"?"kcal":"g"}</dd></div>)}</dl></div>)}</section>:<p role="status">{mode==="combined_meal"&&!combined?"Confirm the combined meal interpretation to calculate inputs.":!sourceId?"Choose or prepare a virtual source.":"Waiting for a fresh authoritative preview."}</p>}
 {previewError&&!activePreview&&<p role="alert">{previewError}<button className="button secondary" onClick={()=>setRetry(n=>n+1)}>Retry preview</button></p>}
 <label className="filter-check"><input type="checkbox" checked={ack} disabled={busy||!activePreview} onChange={e=>setAck(e.target.checked)}/>I reviewed these exact portions, virtual source, origins and model limitations.</label>
 {error&&<p role="alert">{error}</p>}<button className="button" disabled={busy||!ack||!activePreview||!meals.length} onClick={()=>void run()}>{busy?"Forecasting selected groups…":activeRequest?"Retry unfinished groups":"Run single forecast"}</button>
 <p className="small">When the run finishes, the result or saved request status opens automatically.</p>
 {activeRequest&&<RequestGroups request={activeRequest} zone={zone}/>}</section>}</>:<DexcomForecastReview key={retry} meals={meals} mode={mode} combined={combined} zone={zone}/>}</div>
 </AdaptiveDialog></Context.Provider>;
}

export function RequestGroups({request,zone="UTC"}:{request:RequestStatus;zone?:string}){return <section aria-live="polite"><h3>Saved research request</h3><Link href={`/demo/forecast-requests/${request.id}`}>Open saved progress</Link><ul>{request.groups.map(g=><li key={g.id}>Group {g.ordinal+1}: {g.state} · {formatAccountTime(g.origin,zone)} {g.error_code&&` · ${g.error_code}`} {g.forecast_id&&<Link href={`/demo/forecasts/${g.forecast_id}`}>View forecast</Link>}</li>)}</ul></section>;}
