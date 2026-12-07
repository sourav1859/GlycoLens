"use client";
import Link from "next/link";
import { useResource } from "../../lib/use-resource";
import { displayNutrient, isMeal, type Meal } from "../../lib/meal-facts";
import { PageIntro } from "../../components/layout/PageIntro";
import { AsyncState } from "../../components/ui/AsyncState";
import { useCallback, useEffect, useState } from "react";
import { isNutritionSummary } from "../../lib/nutrition";
import { displayNutrient as nutrientValue, nutrientFields } from "../../lib/meal-facts";
import { useAccount } from "../auth/AccountProvider";

import { useWorkspace } from "../simulation/Workspace";
import { usePersonalClock } from "../../lib/personal-clock";
import { useUiRefresh } from "../../lib/ui-refresh";
import { MealCalendar } from "./MealCalendar";
import { useForecastSelection } from "../forecast/MealForecastSelection";
import { MealLogActions, useMealLogActions } from "./MealLogActions";
import { mealLogReturnPath } from "./meal-log-navigation";

function valid(value:unknown):value is {meals:Meal[];has_more:boolean} { const v=value as {meals?:unknown[];has_more?:boolean};return !!v&&Array.isArray(v.meals)&&v.meals.every(isMeal)&&typeof v.has_more==="boolean"; }
export function MealRows({meals,returnTo}:{meals:Meal[];returnTo?:string}) {
 const {account}=useAccount(),forecast=useForecastSelection();const zone=account?.preferences.timezone??"UTC";
 const actions=useMealLogActions();
 return <div className="meal-list">{meals.map(m=><div className="forecast-meal-row" key={m.id}>
 {forecast.enabled&&m.workspace!=="legacy_unclassified"&&<input type="checkbox" aria-label={`Select ${m.name} for forecasting`} checked={forecast.meals.some(x=>x.id===m.id)} disabled={m.state==="cancelled"||(!forecast.meals.some(x=>x.id===m.id)&&forecast.meals.length>=50)} onChange={()=>forecast.toggle(m)}/>}
 <Link href={`${m.workspace==="personal"?"":"/demo"}/meals/${m.id}`} className="meal-row"><div><strong>{m.name}</strong><p className="small muted">{m.workspace==="simulation"?`Virtual session ${m.source_session_id?.slice(0,8)} · `:m.workspace==="legacy_unclassified"?"Legacy / unclassified · ":""}{m.state} · {new Date(m.consumed_at??m.recorded_at).toLocaleString(undefined,{timeZone:zone})} ({zone}) · revision {m.revision}</p></div><span>{displayNutrient(m.calories)} kcal</span></Link>
 <div className="meal-row-actions">{actions.inLog&&m.state!=="cancelled"&&m.workspace!=="legacy_unclassified"&&<Link className="button secondary compact" aria-label={`Edit ${m.name}`} href={`${m.workspace==="personal"?"":"/demo"}/meals/${m.id}/edit?returnTo=${encodeURIComponent(mealLogReturnPath(returnTo??(m.workspace==="personal"?"/meals":"/demo/meals"),m.workspace)??(m.workspace==="personal"?"/meals":"/demo/meals"))}`}>Edit</Link>}
 {forecast.enabled&&m.workspace!=="legacy_unclassified"&&<button className="button secondary compact" disabled={m.state==="cancelled"} onClick={()=>void forecast.addIds([m.id],true).catch(()=>{})}>Forecast</button>}
 {actions.inLog&&m.state!=="cancelled"&&m.workspace!=="legacy_unclassified"&&<button className="button danger compact" aria-label={`Delete ${m.name} from log`} onClick={()=>actions.requestDelete(m)}>Delete from log</button>}</div>
 </div>)}</div>;
}
export function MealHistory({legacy=false}:{legacy?:boolean}){const {account,session}=useAccount(),{workspace}=useWorkspace();const owner=account?.user_id??session?.user.id??"guest",scope=legacy?"legacy_unclassified":workspace;return <MealLogActions key={`${owner}:${scope}:${account?.preferences.timezone??"UTC"}`} owner={owner} workspace={scope}><MealHistoryView legacy={legacy}/></MealLogActions>;}
function MealHistoryView({legacy}:{legacy:boolean}){const {status,error}=useUiRefresh(),{simulation}=useWorkspace();if(!legacy&&!simulation&&!status&&!error)return <AsyncState title="Loading meal log…"/>;return status?.ui_refresh_enabled&&!legacy&&!simulation?<MealCalendar/>:<LegacyMealHistory legacy={legacy}/>;}
function LegacyMealHistory({legacy=false}:{legacy?:boolean}) {
  const {workspace,simulation}=useWorkspace(),{account}=useAccount(); const clock=usePersonalClock(account?.preferences.timezone??"UTC");
  const scope=legacy?"legacy_unclassified":workspace;
  const scopedMeals=useCallback((value:unknown):value is {meals:Meal[];has_more:boolean}=>valid(value)&&value.meals.every(m=>m.workspace===scope),[scope]);
  const {version}=useMealLogActions();
  const [offset,setOffset]=useState(0),[day,setDay]=useState(""),[slot,setSlot]=useState(""),[cancelled,setCancelled]=useState(false); const {data,error,reload}=useResource(`/meals?workspace=${scope}&offset=${offset}&include_cancelled=${cancelled}${day?`&day=${day}`:""}${slot?`&slot=${slot}`:""}`,scopedMeals,String(version));
  const nutrition=useResource(`/nutrition${day?`?day=${day}`:""}`,isNutritionSummary,`${clock.day}:${version}`);const daily=nutrition.data?.days.at(-1);
  useEffect(()=>{const destination=mealLogReturnPath(window.location.pathname+window.location.search,scope),p=new URLSearchParams(destination?.split("?")[1]??"");queueMicrotask(()=>{setDay(p.get("day")??"");setSlot(p.get("slot")??"");setOffset(Number(p.get("offset")??0));setCancelled(p.get("include_cancelled")==="true");});},[scope]);
  useEffect(()=>{if(data&&!data.meals.length&&offset>0)queueMicrotask(()=>setOffset(0));},[data,offset]);
  const returnTo=`${simulation?"/demo":""}/meals?${new URLSearchParams({...(day?{day}:{}),...(slot?{slot}:{}),offset:String(offset),include_cancelled:String(cancelled)})}`;
  return <><PageIntro eyebrow="Your reviewed meals" title={legacy?"Legacy history":simulation?"Simulation meal history":"Meal log"} description={simulation?"Saved virtual meals across your sessions. These never count as personal consumption.":"Your planned, eaten and cancelled personal meals."}><Link className="button" href={simulation?"/demo":"/meals/new"}>{simulation?"Open simulation":"Add a meal"}</Link></PageIntro>
    {!simulation&&<section className="surface"><h2>Eaten totals {day||nutrition.data?.day||""}</h2>{nutrition.error?<AsyncState title="Daily totals unavailable" message={nutrition.error} error retry={nutrition.reload}/>:nutrition.data?.available?<dl className="nutrition-totals">{nutrientFields.map(f=><div key={f}><dt>{f.replace("_g","")}</dt><dd>{nutrientValue(daily?.nutrients[f].total)} {f==="calories"?"kcal":"g"}</dd></div>)}</dl>:<p className="muted">Loading personal daily totals.</p>}</section>}
    <section className="surface"><div className="form-grid"><label>Filter by local day<input type="date" value={day} onChange={e=>{setDay(e.target.value);setOffset(0);}}/></label><label>Meal slot<select value={slot} onChange={e=>{setSlot(e.target.value);setOffset(0);}}><option value="">All slots</option>{["breakfast","lunch","dinner","snack"].map(s=><option key={s} value={s}>{s}</option>)}</select></label></div><button className="button secondary compact" onClick={()=>{setDay("");setSlot("");setOffset(0);}}>Clear filters</button><label className="filter-check"><input type="checkbox" checked={cancelled} onChange={e=>{setCancelled(e.target.checked);setOffset(0);}}/>Show cancelled history</label>{error?<AsyncState title="Meal history unavailable" message={error} error retry={reload}/>:!data?<AsyncState title="Loading meals…"/>:data.meals.length?<MealRows meals={data.meals} returnTo={returnTo}/>:<AsyncState title="No meals found" message={simulation?"Try clearing filters or open a saved simulation session.":"Add a personal meal. Saved planned meals appear here too."}/>}
    <div className="intro-actions"><button className="button secondary" disabled={!offset} onClick={()=>setOffset(Math.max(0,offset-20))}>Previous</button><button className="button secondary" disabled={!data?.has_more} onClick={()=>setOffset(offset+20)}>Next</button></div></section></>;
}
