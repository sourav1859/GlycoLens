"use client";
import Link from "next/link";
import { useEffect, useRef, useState } from "react";
import { api } from "../../lib/application-api";
import { formatAccountTime } from "../../lib/account-time";
import { COMPARISON_BASE,comparisonReason,contextLabels,isPreview,levels,type Capabilities,type Level,type Preview,type SavedComparison,type Selection } from "./contracts";
import { ComparisonRun,readComparison } from "./ComparisonRun";
import { ComparisonView } from "./ComparisonView";

export type ComparisonChoices={contexts:Level[];models:string[]};
export function ComparisonReview({selection,zone,disabled=false,prepareLongSource,onNavigate,onSaved,onBusyChange,alwaysOpen=false,choices,onChoicesChange}:{selection:Selection;zone:string;disabled?:boolean;prepareLongSource?:()=>void;onNavigate?:()=>void;onSaved?:(id:string)=>void;onBusyChange?:(busy:boolean)=>void;alwaysOpen?:boolean;choices?:ComparisonChoices;onChoicesChange?:(value:ComparisonChoices)=>void}){
 const [expanded,setExpanded]=useState(false),[caps,setCaps]=useState<Capabilities>();
 const [localChoices,setLocalChoices]=useState<ComparisonChoices>({contexts:[...levels],models:["chronos"]});
 const {contexts,models}=choices??localChoices;
 const open=alwaysOpen||expanded;
 const [preview,setPreview]=useState<Preview>(),[saved,setSaved]=useState<SavedComparison>(),[ack,setAck]=useState(false),[busy,setBusy]=useState(false),[error,setError]=useState("");
 const alive=useRef(true),lock=useRef(false),key=useRef<{digest:string;value:string}|undefined>(undefined);
 useEffect(()=>{alive.current=true;return()=>{alive.current=false;};},[]);
 useEffect(()=>{onBusyChange?.(busy);return()=>onBusyChange?.(false);},[busy,onBusyChange]);
 useEffect(()=>{if(!open)return;let active=true;const controller=new AbortController();void api(`${COMPARISON_BASE}/capabilities`,{signal:controller.signal}).then((value:Capabilities)=>{if(active&&Array.isArray(value.models)&&typeof value.enabled==="boolean")setCaps(value);}).catch(()=>{if(active)setError("Comparison availability could not be loaded.");});return()=>{active=false;controller.abort();};},[open]);
 function reset(){setPreview(undefined);setAck(false);setError("");}
 function changeChoices(value:ComparisonChoices){reset();if(!choices)setLocalChoices(value);onChoicesChange?.(value);}
 async function review(){if(lock.current)return;lock.current=true;setBusy(true);reset();try{const value:unknown=await api(`${COMPARISON_BASE}/previews`,{method:"POST",body:JSON.stringify({...selection,contexts,models})});if(!isPreview(value))throw new Error("Comparison inputs failed validation.");if(alive.current)setPreview(value);}catch(e){if(alive.current)setError(e instanceof Error?e.message:"Input review unavailable");}finally{lock.current=false;if(alive.current)setBusy(false);}}
 async function save(){if(lock.current||!preview||!ack)return;lock.current=true;setBusy(true);setError("");
  if(key.current?.digest!==preview.digest)key.current={digest:preview.digest,value:crypto.randomUUID()};
  try{const value=await api(COMPARISON_BASE,{method:"POST",body:JSON.stringify({...selection,contexts,models,expected_digest:preview.digest,idempotency_key:key.current.value,confirmed_research:true})});
   if(typeof value.request_id!=="string")throw new Error("Saved request confirmation is invalid. Retry saving with the same review.");
   const result=await readComparison(value.request_id);if(alive.current){setSaved(result);onSaved?.(result.id);}
  }catch(e){if(alive.current)setError(`${e instanceof Error?e.message:"Saving interrupted"} Retry this review with its existing save key; do not start a separate batch.`);}finally{lock.current=false;if(alive.current)setBusy(false);}
 }
 return <section className="comparison-review" aria-label="Compare forecasting inputs">{!alwaysOpen&&<button className="button secondary" disabled={disabled} onClick={()=>setExpanded(v=>!v)} aria-expanded={open}>Compare C0–C3 inputs</button>}{open&&<>
  <h3>Compare added forecasting inputs</h3><p className="notice-panel">Virtual-patient research only. This experiment measures how a frozen model reacts to different inputs. A changed curve does not prove improved accuracy or a meal effect. Calories are shown for nutrition review and are not predictors.</p>
  {onSaved&&<p>Step 1: review and save this comparison. Its saved page opens automatically. Step 2: choose Run or resume comparison on that page to generate the curves.</p>}
  {disabled&&<p role="status">Choose a virtual source, confirm the meal grouping and check the simulation start time before reviewing comparison inputs.</p>}
  <Link className="button secondary" href="/demo/context-comparisons" onClick={onNavigate}>Saved input comparisons</Link>
  {!caps?<p role="status">Checking comparison availability…</p>:!caps.enabled?<p role="status">The scoped comparison pilot is disabled for this account. Existing forecasts and saved comparison history remain available.</p>:<>
   <fieldset disabled={disabled||busy||!!saved}><legend>Input levels</legend>{levels.map(level=><label className="filter-check" key={level}><input type="checkbox" checked={contexts.includes(level)} onChange={e=>changeChoices({models,contexts:e.target.checked?[...contexts,level]:contexts.filter(v=>v!==level)})}/>{contextLabels[level]}</label>)}</fieldset>
   <fieldset disabled={disabled||busy||!!saved}><legend>Model experiment</legend>{caps.models.map(model=><label className="filter-check" key={model.key}><input type="checkbox" checked={models.includes(model.key)} disabled={!model.available} onChange={e=>changeChoices({contexts,models:e.target.checked?[...models,model.key]:models.filter(v=>v!==model.key)})}/>{model.label}{!model.available&&` · unavailable (${comparisonReason(model.reason??"not admitted")})`}</label>)}</fieldset>
   <p className="small">Chronos uses two hours of history; the frozen LightGBM diagnostic uses 24 hours. Compare input levels within each model. Their native-history comparison does not isolate the effect of model choice. LightGBM C3 is unsupported by the existing weights.</p>
   {prepareLongSource&&!saved&&<button className="button secondary" disabled={busy||disabled} onClick={prepareLongSource}>Prepare 48-hour source for comparison</button>}
   {selection.source_policy==="original_simulation"&&!saved&&<p className="small">Simulation meals stay with their original glucose source. To compare LightGBM, start the 48-hour protocol and log meals in that simulation. <Link href="/demo" className="button secondary" onClick={onNavigate}>Open simulation setup</Link></p>}
   {!saved&&<button className="button secondary" disabled={disabled||busy||!contexts.length||!models.length} onClick={()=>void review()}>Review comparison inputs</button>}
  </>}
  {preview&&!saved&&<section aria-label="Reviewed comparison inputs"><p>Account timezone: {zone}. {preview.review.groups.length} meal scenario(s); {preview.review.variants.length} unique variant(s).</p>{preview.review.groups.map(g=><p key={g.ordinal}>Scenario {g.ordinal+1}: {g.meals.map(m=>m.name).join(" + ")} · {formatAccountTime(g.origin,zone)}</p>)}<ul>{preview.review.variants.map(v=><li key={v.key}><strong>{v.option} · {v.context}</strong>: {v.reason?comparisonReason(v.reason):"Inputs eligible"}<p className="small">{v.feature_inputs.join(", ")} · {v.identity.history_samples??"unavailable"} history samples</p></li>)}</ul><label className="filter-check"><input type="checkbox" checked={ack} disabled={disabled||busy} onChange={e=>setAck(e.target.checked)}/>I reviewed these saved portions, recorded source events and model limitations. This is a sensitivity experiment, not an accuracy result.</label><button className="button" disabled={disabled||busy||!ack||preview.review.variants.every(v=>v.reason!==null)} onClick={()=>void save()}>{busy?"Saving comparison…":onSaved?"Save and open comparison":"Save comparison request"}</button></section>}
  {error&&<p role="alert">{comparisonReason(error)}</p>}{saved&&<><ComparisonRun request={saved} onChange={setSaved}/><ComparisonView request={saved} zone={zone} onNavigate={onNavigate}/></>}
 </>}</section>;
}
