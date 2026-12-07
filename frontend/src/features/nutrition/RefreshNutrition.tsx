"use client";
import Link from "next/link";
import { useEffect, useState } from "react";
import { useAccount } from "../auth/AccountProvider";
import { usePersonalClock } from "../../lib/personal-clock";
import { useResource } from "../../lib/use-resource";
import { isNutritionSummary,type Summary } from "../../lib/nutrition";
import { DailyConsumption,MacroChart,WeeklyChart } from "../../components/ui/NutritionVisuals";
import { TargetEditor } from "./TargetEditor";
import { PageIntro } from "../../components/layout/PageIntro";
import { AsyncState } from "../../components/ui/AsyncState";
import { MealRows } from "../meal/MealHistory";
import { useTargetVersion } from "./target-changes";
function personal(v:unknown):v is Summary{return isNutritionSummary(v)&&v.workspace==="personal"&&v.source===null&&v.meals.every(m=>m.workspace==="personal");}
export function RefreshNutrition(){
 const targetVersion=useTargetVersion();
 const {account}=useAccount(),clock=usePersonalClock(account?.preferences.timezone??"UTC"),[day,setDay]=useState(""),[view,setView]=useState("daily"),[version,setVersion]=useState(0);
 const {data,error,reload}=useResource(`/nutrition${day?`?day=${day}`:""}`,personal,`${clock.day}:${version}:${targetVersion}`),selected=data?.days.find(d=>d.day===(day||data.day));
 useEffect(()=>{const changed=()=>setVersion(v=>v+1);window.addEventListener("glycolens:meals-changed",changed);return()=>window.removeEventListener("glycolens:meals-changed",changed);},[]);
 return <><PageIntro eyebrow="Your nutrition" title="How is my nutrition looking?" description="Your logged intake, with the facts and targets you have reviewed."><Link className="button" href="/meals/new">Add a meal</Link></PageIntro><div className="surface-heading"><div className="segmented-control" role="group" aria-label="Nutrition view">{["daily","weekly"].map(v=><button key={v} aria-pressed={view===v} onClick={()=>setView(v)}>{v==="daily"?"Daily":"Seven days"}</button>)}</div><label>Local day<input type="date" value={day||data?.day||clock.day||""} onChange={e=>setDay(e.target.value)}/></label></div>
 {error?<AsyncState title="Nutrition unavailable" message={error} error retry={reload}/>:!data||!selected?<AsyncState title="Loading nutrition…"/>:<>{view==="daily"&&<div className="nutrition-dashboard-grid"><DailyConsumption day={selected} goals={data.goals}/><MacroChart day={selected}/></div>}<WeeklyChart days={data.days} timezone={data.timezone}/><section className="surface"><div className="surface-heading"><h2>Eaten meals · {data.day}</h2><Link className="button secondary" href="/meals">Meal log</Link></div>{data.meals.length?<MealRows meals={data.meals}/>:<p>No eaten meals on this local day.</p>}{data.meals.length>=100&&<p className="small muted">Showing the first 100 meals. Open Meal log for paginated history; nutrition totals include every eaten meal.</p>}</section></>}
 <TargetEditor/></>;
}
