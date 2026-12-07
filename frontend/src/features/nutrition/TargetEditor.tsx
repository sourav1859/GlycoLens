"use client";
import { useEffect, useRef, useState } from "react";
import { api } from "../../lib/application-api";
import { nutrientFields,type Nutrient } from "../../lib/meal-facts";
import { nutrientNames } from "../../lib/ui-nutrition";
import { useAccount } from "../auth/AccountProvider";
import { usePersonalClock } from "../../lib/personal-clock";
import { useResource } from "../../lib/use-resource";
import { AsyncState } from "../../components/ui/AsyncState";
import { announceTargetChange,useTargetVersion } from "./target-changes";
import { macroReference,macroReferenceSource } from "./macro-reference";

type Value={nutrient:Nutrient;target:number;unit:string};
type Active=Value&{effective_date:string};
type Targets={values:Value[];active?:Active[]};
function validValues(value:unknown):value is Value[]{
 return Array.isArray(value)&&value.length<=5&&new Set(value.map(v=>v?.nutrient)).size===value.length&&value.every(v=>v&&nutrientFields.includes(v.nutrient)&&Number.isFinite(v.target)&&v.target>0&&v.target<=10000&&v.unit===(v.nutrient==="calories"?"kcal":"g"));
}
function isTargets(value:unknown):value is Targets{
 const v=value as Targets;return !!v&&validValues(v.values)&&(v.active===undefined||(validValues(v.active)&&v.active.every(g=>/^\d{4}-\d{2}-\d{2}$/.test(g.effective_date))));
}
type Props={onSaved?:()=>void;caloriesOnly?:boolean;profile?:boolean};
export function TargetEditor(props:Props){
 const {account,session}=useAccount(),owner=session?.user.id??"",zone=account?.preferences.timezone??"UTC";
 const clock=usePersonalClock(zone);
 return owner?(clock.day?<DatedEditor key={`${owner}:${zone}`} {...props} owner={owner} zone={zone} today={clock.day}/>:<p role="status">Loading your local date…</p>):null;
}
function DatedEditor({owner,zone,today,caloriesOnly=false,profile=false,onSaved}:Props&{owner:string;zone:string;today:string}){
 const [date,setDate]=useState(""),day=date||today,[reload,setReload]=useState(0),[saving,setSaving]=useState(false);
 const remoteVersion=useTargetVersion(true);
 const {data,error,reload:retry}=useResource(`/nutrition/targets?day=${day}`,isTargets,String(reload));
 const historical=day<today;
 return <section className="surface target-editor" id={caloriesOnly||profile?"calorie-target":undefined}>
  <h2>{profile?"Daily calorie and macro targets":caloriesOnly?"Daily calorie target":"Your optional nutrition targets"}</h2>
  <p className="muted">Choose your own target. The 2,000 kcal/day reference is a general guide, not a personalised recommendation. A reference value is saved only when you choose Save.</p>
  <p className="small"><a href="https://www.fda.gov/food/nutrition-facts-label/calories-nutrition-facts-label" target="_blank" rel="noreferrer">About the 2,000 kcal reference (FDA)</a></p>
  {!caloriesOnly&&<p className="small muted">Missing macro targets follow your calories using an adult reference example: 50% carbohydrate, 20% protein, 30% fat; fibre 14 g per 1,000 kcal. Adult reference ranges are 45–65%, 10–35% and 20–35% respectively. This example is not a personalised or diabetes meal plan. <a href={macroReferenceSource} target="_blank" rel="noreferrer">Reference ranges (Health Canada)</a></p>}
  <label className="field">Effective local date<input type="date" min="1970-01-01" max="2100-12-31" value={day} disabled={saving} onChange={event=>setDate(event.target.value)}/><small>Account timezone: {zone}. Changes apply from this date; earlier days retain their targets.</small></label>
  {historical&&<p>Historical targets are read-only. Select today or a future date to enter targets.</p>}
  {error?<AsyncState title="Targets unavailable" message={error} error retry={retry}/>:!data?<p role="status">Loading targets…</p>:<TargetForm key={`${day}:${reload}`} owner={owner} day={day} data={data} historical={historical} caloriesOnly={caloriesOnly} profile={profile} remoteVersion={remoteVersion} reload={()=>setReload(v=>v+1)} onSaved={onSaved} onBusy={setSaving}/>}
 </section>;
}
function TargetForm({owner,day,data,historical,caloriesOnly,profile,remoteVersion,reload,onSaved,onBusy}:Props&{owner:string;day:string;data:Targets;historical:boolean;remoteVersion:number;reload:()=>void;onBusy:(busy:boolean)=>void}){
 const inherited=data.active??data.values.map(v=>({...v,effective_date:day}));
 const [baseline,setBaseline]=useState(data.values),[active,setActive]=useState(inherited);
 const [values,setValues]=useState<Partial<Record<Nutrient,string>>>(()=>Object.fromEntries(inherited.map(v=>[v.nutrient,String(v.target)])));
 const [dirty,setDirty]=useState<Nutrient[]>([]),[busy,setBusy]=useState(false),[error,setError]=useState(""),[notice,setNotice]=useState(""),[conflict,setConflict]=useState(false);
 const [initialVersion]=useState(remoteVersion),stale=initialVersion!==remoteVersion;
 const key=useRef(""),pending=useRef(false),alive=useRef(true);
 useEffect(()=>{alive.current=true;return()=>{alive.current=false;onBusy(false);};},[onBusy]);
 useEffect(()=>{if(stale&&!dirty.length&&!busy)reload();},[stale,dirty.length,busy,reload]);
 const fields=caloriesOnly?(["calories"] as Nutrient[]):nutrientFields;
 const references=macroReference(values.calories?.trim()?Number(values.calories):undefined);
 function fieldValue(n:Nutrient){return n==="calories"||dirty.includes(n)?values[n]??"":active.find(g=>g.nutrient===n)?.target??references?.[n]??"";}
 function change(n:Nutrient,value:string){setValues(old=>({...old,[n]:value}));setDirty(old=>old.includes(n)?old:[...old,n]);key.current="";setNotice("");}
 async function save(){
  if(pending.current||historical||conflict||stale)return;
  const rows=fields.flatMap(n=>dirty.includes(n)&&values[n]?.trim()?[{nutrient:n,target:Number(values[n]),unit:n==="calories"?"kcal":"g"}]:[]);
  if(!rows.length||!validValues(rows)){setError("Enter at least one target greater than 0 and at most 10,000.");return;}
  key.current||=crypto.randomUUID();pending.current=true;setBusy(true);onBusy(true);setError("");setNotice("");
  try{
   const result=await api("/nutrition/targets",{method:"POST",body:JSON.stringify({effective_date:day,idempotency_key:key.current,values:rows,expected:baseline})});
   if(!isTargets(result)||rows.some(row=>!result.values.some(saved=>saved.nutrient===row.nutrient&&saved.target===row.target)))throw new Error("The saved targets could not be confirmed. Retry the same request or reload targets.");
   announceTargetChange(owner);
   if(!alive.current)return;
   setBaseline(result.values);setActive(old=>[...old.filter(g=>!result.values.some(v=>v.nutrient===g.nutrient)),...result.values.map(v=>({...v,effective_date:day}))]);
   setDirty([]);setNotice("Your targets have been saved.");key.current="";onSaved?.();
  }catch(reason){if(alive.current){const failure=reason as Error&{status?:number};setConflict(failure.status===409);setError(failure.status===409?"Targets changed elsewhere. Reload targets and review them before saving again.":`${failure.message}. Retry keeps the same request key.`);}}
  finally{pending.current=false;if(alive.current){setBusy(false);onBusy(false);}}
 }
 const calorie=active.find(g=>g.nutrient==="calories");
 return <form onSubmit={event=>{event.preventDefault();void save();}} aria-busy={busy}>
  {(caloriesOnly||profile)&&<p>{calorie?`Saved target for ${day}: ${calorie.target.toLocaleString("en-US")} kcal/day · effective ${calorie.effective_date}`:"No calorie target set. Choose a value below to start tracking progress."}</p>}
  <p className="small muted">Blank fields leave that nutrient unchanged. Targets cannot be removed here.</p>
  {!caloriesOnly&&<p className="small muted">Calculated references update with calories. Editing a gram value and saving creates a custom target that stays fixed when calories change. Existing custom targets are kept; clearing a field does not remove one.</p>}
  {stale&&<p role="status">Targets may have changed in another tab. Reload targets to see the latest values before saving. Your unsaved entries remain here until you reload.</p>}
  <div className="target-fields">{fields.map(n=><label className="field" key={n}>{(caloriesOnly||profile)&&n==="calories"?"Daily calorie target (kcal/day)":`${nutrientNames[n]} (${n==="calories"?"kcal":"g"})`}<input aria-label={(caloriesOnly||profile)&&n==="calories"?"Daily calorie target (kcal/day)":`${nutrientNames[n]} (${n==="calories"?"kcal":"g"})`} aria-describedby={n==="calories"?undefined:`target-source-${n}`} type="number" min="0.001" max="10000" step="0.001" value={fieldValue(n)} disabled={busy||historical||conflict||stale} onChange={event=>change(n,event.target.value)}/>{n!=="calories"&&<small id={`target-source-${n}`}>{dirty.includes(n)&&values[n]?.trim()?"Custom value · unsaved":active.some(g=>g.nutrient===n)?`Custom target · effective ${active.find(g=>g.nutrient===n)!.effective_date}`:references?"Calculated reference · follows calorie target":"Set a calorie target for a calculated reference, or enter your own grams."}</small>}</label>)}</div>
  <div className="intro-actions"><button type="button" className="button secondary" disabled={busy||historical||conflict||stale} onClick={()=>change("calories","2000")}>Use 2,000 kcal reference</button><button className="button" disabled={busy||historical||conflict||stale||!dirty.length}>{busy?"Saving…":caloriesOnly||profile?"Save target":"Save optional targets"}</button><button type="button" className="button secondary" disabled={busy} onClick={reload}>Reload targets</button></div>
  {error&&<p role="alert">{error}</p>}<p role="status">{notice}</p>
 </form>;
}
