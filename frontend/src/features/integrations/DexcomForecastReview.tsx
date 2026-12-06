"use client";
import { formatAccountTime, formatSourceAge } from "../../lib/account-time";

import { useEffect, useRef, useState } from "react";
import Link from "next/link";
import { api } from "../../lib/application-api";
import { displayNutrient, nutrientFields, type Meal } from "../../lib/meal-facts";
import { FrozenMealFacts } from "../forecast/FrozenMealFacts";
import { DexcomContextReadiness } from "./DexcomContextReadiness";
import { ForecastProgress } from "../forecast/ForecastProgress";

export const TREND_BASE = "/integrations/dexcom/sandbox";
type Option = {key:string;label:string;available:boolean;reasons:string[]};
export type TrendCapabilities = {origin:string|null;captured_at:string;lag_seconds:number|null;history_ready:boolean;usable_samples:number;required_samples:number;options:Option[]};
type Group = {ordinal:number;meals:Meal[];totals:Record<string,number|null>};
type Preview = {context_id:string;digest:string;review:{origin:string;captured_at:string;source_age_seconds:number;groups:Group[]}};
type Band = {minute:number;q10_mg_dl:number;q50_mg_dl:number;q90_mg_dl:number};
export type TrendResult = {schema_version:"3.0";provider:"dexcom";environment:"sandbox";data_kind:"synthetic";purpose:"glucose_trend";context_configuration:"cgm_only";retrospective:true;unit:"mg/dL";meal_inputs_used:false;origin:string;captured_at:string;source_age_seconds:number;source:Record<string,unknown>;model_identity:Record<string,unknown>;preprocessing:Record<string,unknown>;input_digest:string;history:{model_time:string;raw_time:string;glucose_mg_dl:number;offset_seconds:number;quality:"exact"}[];forecast:Band[];limitations:string[]};
export type TrendRequest = {id:string;state:string;error_code:string|null;lease_until:string|null;review:{groups:Group[]};result:TrendResult|null};
export function isTrendRequest(value:unknown):value is TrendRequest {
 if(!value||typeof value!=="object")return false;
 const v=value as TrendRequest;
 if(typeof v.id!=="string"||!["READY","RUNNING","SUCCEEDED","FAILED_RETRYABLE","FAILED_FINAL","INVALIDATED"].includes(v.state)||!Array.isArray(v.review?.groups))return false;
 if(v.result===null)return v.state!=="SUCCEEDED";
 const r=v.result;
 if(!r||r.model_identity?.option!=="chronos_dexcom_trend_v1"||r.model_identity.model_id!=="amazon/chronos-2"||r.model_identity.feature_version!=="dexcom_cgm_only_v1"||r.model_identity.context_configuration!=="cgm_only"||r.model_identity.history_samples!==24||r.model_identity.frequency_minutes!==5||r.model_identity.prediction_length!==24||r.model_identity.meal_inputs_used!==false||typeof r.model_identity.model_version!=="string"||!r.model_identity.model_version)return false;
 const policy=r.preprocessing;
 if(!policy||policy.id!=="dexcom_cgm_alignment_v1"||policy.samples!==24||policy.frequency_seconds!==300||policy.tolerance_seconds!==30||policy.max_source_age_seconds!==172800||!/^[a-f0-9]{64}$/.test(r.input_digest))return false;
 const uuid=(x:unknown)=>typeof x==="string"&&/^[a-f0-9]{8}-[a-f0-9]{4}-[a-f0-9]{4}-[a-f0-9]{4}-[a-f0-9]{12}$/i.test(x);
 const source=r.source;
 if(!source||!uuid(source.id)||!uuid(source.generation)||!Number.isInteger(source.revision)||Number(source.revision)<0||source.provider!=="dexcom"||source.environment!=="sandbox"||source.data_kind!=="synthetic")return false;
 const instant=(x:unknown)=>typeof x==="string"&&/(Z|[+-]\d{2}:\d{2})$/.test(x)&&Number.isFinite(Date.parse(x))?Date.parse(x):NaN;
 const origin=instant(r.origin),capture=instant(r.captured_at);
 if(!Number.isFinite(origin)||!Number.isFinite(capture)||capture<origin||!Number.isFinite(r.source_age_seconds)||r.source_age_seconds<0)return false;
 if(!Array.isArray(r.history)||r.history.length!==24||!r.history.every((p,i)=>{
  if(!p||typeof p!=="object")return false;
  const model=instant(p.model_time),raw=instant(p.raw_time),offset=(raw-model)/1000;
  return model===origin-(23-i)*300000&&raw<=origin&&Math.abs(offset)<=30&&Number.isFinite(p.offset_seconds)&&Math.abs(p.offset_seconds-offset)<=.002&&p.quality==="exact"&&Number.isFinite(p.glucose_mg_dl)&&p.glucose_mg_dl>=40&&p.glucose_mg_dl<=400;
 }))return false;
 return v.state==="SUCCEEDED"&&r.schema_version==="3.0"&&r.provider==="dexcom"&&r.environment==="sandbox"&&r.data_kind==="synthetic"&&r.purpose==="glucose_trend"&&r.context_configuration==="cgm_only"&&r.retrospective===true&&r.unit==="mg/dL"&&r.meal_inputs_used===false&&Array.isArray(r.forecast)&&r.forecast.length===24&&r.forecast.every((p,i)=>p&&p.minute===(i+1)*5&&[p.q10_mg_dl,p.q50_mg_dl,p.q90_mg_dl].every(Number.isFinite)&&p.q10_mg_dl<=p.q50_mg_dl&&p.q50_mg_dl<=p.q90_mg_dl)&&Array.isArray(r.limitations)&&r.limitations.every(x=>typeof x==="string");
}
function message(error:unknown){const value=error instanceof Error?error.message:"Sandbox trend unavailable";if(value.includes("MEAL_INPUT_BYTE_LIMIT"))return "Selected saved-food details exceed this pilot’s limit. Choose fewer entries; no meal was changed";if(value.includes("CAPACITY_OR_FORECAST_LIMIT"))return "The development forecast storage or request limit was reached. Existing meals and results are preserved";if(value.includes("STALE_")||value.includes("MODEL_IDENTITY_CHANGED"))return "Meals, source or model changed. Refresh saved revisions and trend availability, then review again";return value;}
function reason(code:string){return ({FORECAST_EXECUTION_DISABLED:"Glucose-trend execution is disabled for this development pilot.",ACTIVE_CONNECTION_REQUIRED:"Connect and sync the sandbox account first.",PINNED_LOCAL_MODEL_UNAVAILABLE:"The pinned local Chronos model is unavailable.",NO_COMPATIBLE_CGM_ONLY_ARTIFACT:"A compatible CGM-only LightGBM artifact has not been admitted.",EVENTS_MODEL_UNSUPPORTED_FOR_DEXCOM:"The existing LightGBM model needs verified event inputs that this source does not supply.",MISSING_SLOT:"Required five-minute history contains missing slots.",AMBIGUOUS_SLOT:"Multiple readings conflict in a required history slot.",QUALITY_OR_IDENTITY_CONFLICT:"Required history contains a quality or identity conflict.",SOURCE_TOO_OLD:"Source history is older than the 48-hour retrospective limit. Sync and review again.",NO_EXACT_SOURCE:"No eligible exact glucose history is available."} as Record<string,string>)[code]??code;}

export function SandboxTrendAvailability({zone="UTC"}:{zone?:string}){
 const [value,setValue]=useState<TrendCapabilities>(),[failed,setFailed]=useState(false);
 useEffect(()=>{let active=true;void api(TREND_BASE+"/forecast-capabilities").then(v=>{if(active){if(Array.isArray(v.options))setValue(v);else setFailed(true);}}).catch(()=>{if(active)setFailed(true);});return()=>{active=false;};},[]);
 return <section aria-label="Sandbox trend availability"><h3>Glucose-trend availability</h3><p>CGM-only trends associate your saved food with simulated glucose. They do not estimate meal effects.</p>{value&&<><p>{value.usable_samples}/{value.required_samples} usable aligned readings.</p>{value.options.map(o=><div key={o.key}><strong>{o.label}</strong><p>{o.available?"Available for source-time research.":o.reasons.map(reason).join(" ")}</p></div>)}</>}{failed&&<p>Trend availability could not be checked. Review saved meals to retry.</p>}<div className="intro-actions"><Link className="button" href="/research/dexcom/forecast-requests">Saved sandbox trends</Link></div><DexcomContextReadiness zone={zone} scopeKey="connections"/></section>;
}

type Props={meals:Meal[];mode:"combined_meal"|"independent";combined:boolean;zone?:string;onCompleted?:(id:string)=>void;onNavigate?:()=>void};
export function DexcomForecastReview(props:Props){return <TrendReview key={JSON.stringify([props.meals.map(m=>[m.id,m.revision]),props.mode,props.combined,props.zone])} {...props}/>;}

function TrendReview({meals,mode,combined,zone="UTC",onCompleted,onNavigate}:Props){
 const [stage,setStage]=useState("Checking saved trend status…");
 const [caps,setCaps]=useState<TrendCapabilities>(),[option,setOption]=useState("chronos_dexcom_trend_v1"),[preview,setPreview]=useState<Preview>(),[confirmed,setConfirmed]=useState(false),[busy,setBusy]=useState(false),[error,setError]=useState(""),[saved,setSaved]=useState<TrendRequest>(),[savedId,setSavedId]=useState(""),[checkedAt,setCheckedAt]=useState(0);
 const active=useRef(true),lock=useRef(false),key=useRef(""),requestId=useRef("");
 const selected=caps?.options.find(o=>o.key===option);
 const valid=meals.length>0&&(mode!=="combined_meal"||combined)&&!(mode==="independent"&&meals.length>10);
 useEffect(()=>{active.current=true;void api(TREND_BASE+"/forecast-capabilities").then(v=>{if(active.current)setCaps(v);}).catch(e=>{if(active.current)setError(message(e));});return()=>{active.current=false;};},[]);
 async function action(work:()=>Promise<void>){if(lock.current)return;lock.current=true;setBusy(true);setError("");try{await work();}catch(e){if(active.current)setError(message(e));}finally{lock.current=false;if(active.current)setBusy(false);}}
 async function refresh(){setPreview(undefined);setConfirmed(false);setSaved(undefined);setSavedId("");key.current="";requestId.current="";const value=await api(TREND_BASE+"/forecast-capabilities");if(active.current)setCaps(value);}
 const selection={meals:meals.map(m=>({meal_id:m.id,expected_revision:m.revision})),mode,confirmed_combined:combined,option,time_mode:"latest_available_source"};
 async function read(id:string){const value=await api(TREND_BASE+`/forecast-requests/${id}`);if(!isTrendRequest(value))throw new Error("Saved sandbox result failed validation");if(active.current){setSaved(value);setCheckedAt(Date.now());}return value;}
 async function run(){if(!preview||!confirmed||!selected?.available)return;
  try{
   if(!requestId.current){setStage("Saving reviewed glucose trend…");key.current||=crypto.randomUUID();const value=await api(TREND_BASE+"/forecast-requests",{method:"POST",body:JSON.stringify({...selection,context_id:preview.context_id,expected_digest:preview.digest,idempotency_key:key.current,confirmed_hypothetical:true})});if(typeof value.request_id!=="string")throw new Error("Saved request confirmation failed validation");requestId.current=value.request_id;if(active.current)setSavedId(value.request_id);}
   const current=await read(requestId.current);
   if(!active.current)return;
   if(["READY","FAILED_RETRYABLE"].includes(current.state)||(current.state==="RUNNING"&&current.lease_until&&Date.parse(current.lease_until)<Date.now())){
    setStage("Computing simulated CGM-only trend…");
    const value=await api(TREND_BASE+`/forecast-requests/${requestId.current}/execute`,{method:"POST",body:"{}"});
    if(!isTrendRequest(value))throw new Error("Saved sandbox result failed validation");
    if(active.current){setSaved(value);setCheckedAt(Date.now());if(value.state==="SUCCEEDED"){setStage("Opening saved result…");onCompleted?.(value.id);}}
   }
   else if(current.state==="SUCCEEDED"&&active.current)onCompleted?.(current.id);
  }catch(e){if(requestId.current&&active.current){try{await read(requestId.current);}catch{/* Keep the known request link for reconciliation. */}}throw e;}
 }
 return <section aria-label="Dexcom glucose trend review">
  {busy&&<ForecastProgress stage={stage} savedHref={savedId?`/research/dexcom/forecast-requests/${savedId}`:undefined}/>}
  <p className="notice-panel">Dexcom sandbox · simulated glucose. This CGM-only trend does not use meal composition or portions. It does not estimate meal effects on glucose. Research and education only; no treatment or dosing use.</p>
  <p className="small">Account timezone: {zone}. All times below use this timezone.</p>
  <p>Your selected food remains associated context. Its original dates and personal nutrition totals stay unchanged. All groups in this request share one glucose trend.</p>
  <Link href="/settings/connections" onClick={onNavigate}>Manage sandbox connection</Link>{" · "}<Link href="/research/dexcom/forecast-requests" onClick={onNavigate}>Saved sandbox trends</Link>
  {error&&<p role="alert">{error}. If a request was sent, check saved status before retrying.</p>}
  {!caps&&!error&&<p role="status">Checking source and model availability…</p>}
  <button className="button secondary" disabled={busy||saved?.state==="RUNNING"} onClick={()=>void action(refresh)}>Refresh trend availability</button>
  {caps&&<><label>Sandbox forecast model<select value={option} disabled={busy||!!saved} onChange={e=>{setOption(e.target.value);setPreview(undefined);setConfirmed(false);key.current="";requestId.current="";}}>{caps.options.map(o=><option key={o.key} value={o.key}>{o.label}{o.available?"":" · unavailable"}</option>)}</select></label>
   <p>{caps.usable_samples}/{caps.required_samples} usable aligned readings. {caps.history_ready?"Required history is ready.":caps.usable_samples===caps.required_samples&&caps.options.some(o=>o.reasons.includes("SOURCE_TOO_OLD"))?"History is complete, but its latest reading is too old for the 48-hour limit.":"Required history has missing, conflicting or unusable readings."}</p>
   {caps.origin&&<p>Latest source origin: {formatAccountTime(caps.origin,zone)}. Checked at: {formatAccountTime(caps.captured_at,zone)}. Source age: {formatSourceAge(caps.lag_seconds??0)}.</p>}
   {caps.options.some(o=>o.reasons.includes("SOURCE_TOO_OLD"))&&<p><Link href="/settings/connections">Sync newer glucose history</Link>, then refresh availability here. Refreshing availability only checks readings already saved in GlycoLens; it does not fetch new readings from Dexcom.</p>}
   {!!selected?.reasons.length&&<ul aria-label="Selected model availability">{selected.reasons.map(r=><li key={r}>{reason(r)}</li>)}</ul>}
  </>}
  {caps&&<DexcomContextReadiness zone={zone} scopeKey={caps.captured_at}/>}
  <p>This research forecast covers the 2 hours after the latest glucose reading shown above. It does not start at the selected meal time or at the current time. Selected foods do not change the curve.</p>
  <button className="button secondary" disabled={busy||!valid||!selected?.available||!!saved} onClick={()=>void action(async()=>{setPreview(undefined);setConfirmed(false);key.current="";requestId.current="";const value=await api(TREND_BASE+"/forecast-previews",{method:"POST",body:JSON.stringify(selection)});if(active.current)setPreview(value);})}>Review glucose trend inputs</button>
  {!valid&&<p>Choose saved meals and confirm their grouping above. At most 10 independent groups are supported.</p>}
  {preview&&<><p>Reviewed source origin: {formatAccountTime(preview.review.origin,zone)}. Capture: {formatAccountTime(preview.review.captured_at,zone)}. Source age at capture: {formatSourceAge(preview.review.source_age_seconds)}.</p>
   {preview.review.groups.map(g=><div key={g.ordinal}><h3>Associated food group {g.ordinal+1}</h3><dl className="nutrition-totals">{nutrientFields.map(n=><div key={n}><dt>{n}</dt><dd>{displayNutrient(g.totals[n])} {n==="calories"?"kcal":"g"}</dd></div>)}</dl></div>)}
   <label className="filter-check"><input type="checkbox" checked={confirmed} disabled={busy||!!saved} onChange={e=>setConfirmed(e.target.checked)}/>I reviewed these saved portions and the source time. I understand this is a simulated CGM-only trend and meal changes will not change its curve.</label>
   <button className="button" disabled={busy||!confirmed||!selected?.available||!!saved&&!["READY","FAILED_RETRYABLE"].includes(saved.state)&&!(saved.state==="RUNNING"&&!!saved.lease_until&&Date.parse(saved.lease_until)<checkedAt)} onClick={()=>void action(run)}>{busy?"Preparing glucose trend…":saved?.state==="RUNNING"?"Resume after expired lease":saved?"Retry saved trend":"Run glucose trend"}</button>
  </>}
  {savedId&&<p><Link href={`/research/dexcom/forecast-requests/${savedId}`} onClick={onNavigate}>Open saved request status</Link></p>}
  {saved&&<><p role="status">Saved trend: {saved.state}. {saved.error_code}</p><button className="button secondary" disabled={busy} onClick={()=>void action(async()=>{await read(saved.id);})}>Reconcile saved status</button><p className="small">A client timeout does not cancel model computation. Check this saved status; avoid starting a separate request.</p>{saved.result&&<TrendResultView result={saved.result} zone={zone}/>}</>}
 </section>;
}

export function TrendResultView({result,zone="UTC"}:{result:TrendResult;zone?:string}){
 const points=result.forecast;
 const values=points.flatMap(p=>[p.q10_mg_dl,p.q50_mg_dl,p.q90_mg_dl]);
 const low=Math.min(40,...values),high=Math.max(200,...values),span=Math.max(1,high-low);
 const xy=(minute:number,value:number)=>`${45+minute/120*600},${200-(value-low)/span*165}`;
 return <section aria-label="Saved simulated glucose trend"><h2>Simulated CGM-only glucose trend</h2><p className="small">Account timezone: {zone}.</p><p>Source origin: {formatAccountTime(result.origin,zone)}. Capture: {formatAccountTime(result.captured_at,zone)}. Source age at capture: {formatSourceAge(result.source_age_seconds)}.</p>
  <p>Meal inputs used: No. Associated meal groups share this prediction; their portions do not change it.</p>
  <svg className="sandbox-trend-chart" viewBox="0 0 680 240" role="img" aria-label="Simulated glucose trend with model 10th and 90th quantiles; table follows"><text x="4" y="18">mg/dL</text><text x="4" y="40">{high.toFixed(0)}</text><text x="4" y="200">{low.toFixed(0)}</text><text x="45" y="230">+5 minutes</text><text x="555" y="230">+120 minutes</text><polygon points={[...points.map(p=>xy(p.minute,p.q10_mg_dl)),...points.toReversed().map(p=>xy(p.minute,p.q90_mg_dl))].join(" ")} fill="var(--teal, #176f62)" opacity=".15"/><polyline points={points.map(p=>xy(p.minute,p.q50_mg_dl)).join(" ")} fill="none" stroke="var(--teal, #176f62)" strokeWidth="2"/></svg>
  <details><summary>Read forecast values as a table</summary><div className="dexcom-table"><table><thead><tr><th>Minutes after source origin</th><th>10th quantile</th><th>Median</th><th>90th quantile</th></tr></thead><tbody>{points.map(p=><tr key={p.minute}><td>+{p.minute}</td><td>{p.q10_mg_dl.toFixed(1)}</td><td>{p.q50_mg_dl.toFixed(1)}</td><td>{p.q90_mg_dl.toFixed(1)}</td></tr>)}</tbody></table></div></details>
  <ul>{result.limitations.map(v=><li key={v}>{v}</li>)}</ul><details><summary>Frozen glucose history and alignment</summary><div className="dexcom-table"><table><thead><tr><th>Raw source time</th><th>Model time</th><th>Offset (seconds)</th><th>Glucose (mg/dL)</th></tr></thead><tbody>{result.history.map(p=><tr key={p.model_time}><td>{formatAccountTime(p.raw_time,zone)}</td><td>{formatAccountTime(p.model_time,zone)}</td><td>{p.offset_seconds}</td><td>{p.glucose_mg_dl}</td></tr>)}</tbody></table></div></details><details><summary>Model and source provenance</summary><pre className="sandbox-provenance">{JSON.stringify({model:result.model_identity,preprocessing:result.preprocessing,input_digest:result.input_digest},null,2)}</pre><p>Raw timestamps and alignment offsets are retained in your account export.</p></details>
 </section>;
}

export function AssociatedMeals({groups,zone="UTC"}:{groups:Group[];zone?:string}){return <section aria-label="Frozen associated meals"><h2>Associated meals at capture</h2>{groups.map(g=><div key={g.ordinal}><h3>Food group {g.ordinal+1}</h3>{g.meals.map(m=><div key={m.id}><strong>{m.name}</strong><p>{m.state} · revision {m.revision} · original meal time: {formatAccountTime(m.consumed_at??m.recorded_at,zone)}</p><FrozenMealFacts meal={m}/></div>)}</div>)}</section>;}
