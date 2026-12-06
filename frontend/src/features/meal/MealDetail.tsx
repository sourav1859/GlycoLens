"use client";
import Link from "next/link";
import { useEffect, useRef, useState } from "react";
import { useResource } from "../../lib/use-resource";
import { api } from "../../lib/application-api";
import { displayNutrient, isMeal, nutrientFields, type Meal } from "../../lib/meal-facts";
import { AsyncState } from "../../components/ui/AsyncState";
import { AdaptiveDialog } from "../../components/ui/AdaptiveDialog";
import { PageIntro } from "../../components/layout/PageIntro";
import { useAccount } from "../auth/AccountProvider";
import { useRouter } from "next/navigation";
import { ForecastModelPicker, type ModelKey } from "../forecast/ForecastModelPicker";

import { useWorkspace } from "../simulation/Workspace";
import { useForecastSelection } from "../forecast/MealForecastSelection";
import { ForecastProgress } from "../forecast/ForecastProgress";
import { formatAccountTime } from "../../lib/account-time";

function valid(value:unknown):value is Meal[] {return Array.isArray(value)&&value.every(isMeal);}
export function MealDetail({id}:{id:string}) {
  const selection=useForecastSelection();
  const {data,error,reload}=useResource(`/meals/${id}`,valid); const [dialog,setDialog]=useState(false),[busy,setBusy]=useState(false),[failure,setFailure]=useState("");
  const [modelKey,setModelKey]=useState<ModelKey>("chronos");
  const {account}=useAccount();const zone=account?.preferences.timezone??"UTC";
  const cancelKey=useRef(""), forecastKey=useRef(""),router=useRouter();
  const {simulation,base}=useWorkspace();
  const alive=useRef(true),forecastLock=useRef(false),operation=useRef(0);
  useEffect(()=>{alive.current=true;const token=++operation.current;return()=>{alive.current=false;operation.current=token+1;};},[id]);
  const moveToDemo=!!data?.[0]&&data[0].workspace!=="personal"&&!simulation;
  const moveToPersonal=!!data?.[0]&&data[0].workspace==="personal"&&simulation;
  useEffect(()=>{if(moveToDemo||moveToPersonal)router.replace(`${moveToDemo?"/demo":""}/meals/${id}`);},[moveToDemo,moveToPersonal,router,id]);
  if(moveToDemo||moveToPersonal)return <AsyncState title="Opening the meal’s workspace…"/>;
  if(error)return <AsyncState title="Meal unavailable" message={error} error retry={reload}/>;
  if(!data)return <AsyncState title="Loading meal…"/>;
  const meal=data[0]; if(!meal)return <AsyncState title="Meal not found"/>;
  const eventTime=meal.state==="logged"?meal.consumed_at:meal.recorded_at;
  const legacyTimeSupported=meal.state!=="logged"||!!meal.consumed_at&&Date.parse(meal.consumed_at)===Date.parse(meal.recorded_at);
  return <><PageIntro eyebrow={`Revision ${meal.revision} · ${meal.state}`} title={meal.name} description={`${new Date(meal.recorded_at).toLocaleString(undefined,{timeZone:zone})} · reviewed food facts`}>
    {meal.state!=="cancelled"&&meal.workspace!=="legacy_unclassified"&&<Link href={`${base}/meals/${id}/edit`} className="button secondary">Edit meal</Link>}{meal.workspace!=="legacy_unclassified"&&<Link href={`${base}/meals/new?copy=${id}`} className="button secondary">Copy as new draft</Link>}</PageIntro>
    {busy&&<ForecastProgress stage="Processing meal request…"/>}{failure&&<p role="alert" className="error-message">{failure}</p>}<section className="surface"><h2>Reviewed nutrition</h2><dl className="nutrition-totals">{nutrientFields.map(f=><div key={f}><dt>{f.replace("_g","")}</dt><dd>{displayNutrient(meal[f])} {f==="calories"?"kcal":"g"}</dd></div>)}</dl>
    {meal.nutrition_provenance.food_snapshots.map((f,i)=><p key={i}>{f.name??"Saved food"} · {f.grams} g · {f.source} · facts per {f.nutrient_basis_g} g</p>)}
    {(meal.nutrition_provenance.catalog_snapshots??[]).map((s,i)=><p key={`catalog:${i}`}>{s.entry.name} · {s.amount} {s.unit} · source catalog · {s.entry.basis} · saved release {s.release_id.slice(0,8)}</p>)}
    {(meal.nutrition_provenance.customization_snapshots??[]).map((s,i)=><p key={`custom:${i}`}>{s.parent_entry.name} (customized) · {s.consumed_servings} servings from a {s.batch_yield}-serving batch · nutrition recalculated from the included ingredients.</p>)}
    <p className="muted small">{meal.state==="logged"?"This revision contributes to its workspace’s eaten totals.":"This meal is excluded from eaten totals."} Earlier forecasts retain their original meal revision.</p>
    {meal.workspace==="simulation"&&meal.state!=="cancelled"&&<p className="notice-panel">Forecast time for this meal: {formatAccountTime(eventTime??"",zone)}. {meal.state==="logged"?"Uses the eaten time.":"Uses the planned meal time."}</p>}
    {meal.workspace==="simulation"&&!selection.enabled&&<><ForecastModelPicker value={modelKey} onChange={value=>{setModelKey(value);forecastKey.current="";}} disabled={busy}/>
    {modelKey==="lightgbm"&&<Link href="/demo">Prepare a 48-hour research source and save a new meal</Link>}
    {!legacyTimeSupported&&<p role="status">Forecast review is currently unavailable. Try again when forecast options are available to use this meal’s eaten time.</p>}
    </>}
    {meal.workspace!=="simulation"&&<p className="notice-panel">{meal.workspace==="personal"?"Real personal CGM is not enabled. This meal contributes to your personal log; review forecast options for virtual-patient or sandbox research when available.":"Legacy record with unverified origin. Read-only; excluded from personal totals."}</p>}
    <div className="intro-actions">{selection.enabled&&meal.workspace!=="legacy_unclassified"&&<button className="button" disabled={busy||meal.state==="cancelled"} onClick={()=>void selection.addIds([id],true).catch(e=>setFailure(e.message))}>Review forecast for this meal</button>}{meal.workspace==="simulation"&&!selection.enabled&&<button className="button" disabled={busy||!legacyTimeSupported||meal.state==="cancelled"||!meal.source_session_id||nutrientFields.filter(f=>f!=="calories").some(f=>meal[f]===null)} onClick={()=>{
      if(forecastLock.current)return;forecastLock.current=true;const ticket=operation.current;setBusy(true);setFailure("");if(!forecastKey.current)forecastKey.current=crypto.randomUUID();void api("/forecasts",{method:"POST",body:JSON.stringify({meal_id:id,idempotency_key:forecastKey.current,model_key:modelKey})}).then(result=>{if(alive.current&&ticket===operation.current&&typeof result.forecast_id==="string")router.push(`/demo/forecasts/${result.forecast_id}`);}).catch(e=>{if(alive.current&&ticket===operation.current)setFailure(e instanceof Error?e.message:"Forecast unavailable");}).finally(()=>{forecastLock.current=false;if(alive.current&&ticket===operation.current)setBusy(false);});
    }}>{busy?"Working…":"Run selected forecast"}</button>}{meal.state!=="cancelled"&&meal.workspace!=="legacy_unclassified"&&<button className="button secondary" onClick={()=>setDialog(true)}>Cancel meal</button>}</div><p className="small muted">Forecasting requires a source session and complete macro/fiber facts. Research estimates must not guide dosing or treatment.</p></section>
    <AdaptiveDialog open={dialog} onClose={()=>setDialog(false)} title="Cancel this meal?"><p>It will be removed from eaten totals. Revision history and any forecasts remain available.</p><button className="button" disabled={busy} onClick={()=>{setBusy(true);setFailure("");if(!cancelKey.current)cancelKey.current=crypto.randomUUID();void api(`/meals/${id}`,{method:"DELETE",body:JSON.stringify({revision:meal.revision,idempotency_key:cancelKey.current})}).then(()=>{setDialog(false);window.dispatchEvent(new Event("glycolens:meals-changed"));reload();}).catch(e=>setFailure(e instanceof Error?e.message:"Cancellation failed")).finally(()=>setBusy(false));}}>Confirm cancellation</button></AdaptiveDialog>
  </>;
}
