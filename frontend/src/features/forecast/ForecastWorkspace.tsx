"use client";
import Link from "next/link";
import { Suspense,useState } from "react";
import { useRouter,useSearchParams } from "next/navigation";
import { PageIntro } from "../../components/layout/PageIntro";
import { AsyncState } from "../../components/ui/AsyncState";
import { useAccount } from "../auth/AccountProvider";
import { useWorkspace } from "../simulation/Workspace";
import { useForecastSelection } from "./MealForecastSelection";
import { ForecastActivity } from "./ForecastActivity";
import { ForecastLoading } from "./ForecastLoading";
import { SandboxTrendAvailability } from "../integrations/DexcomForecastReview";
import { useResource } from "../../lib/use-resource";
import { isMeal,type Meal } from "../../lib/meal-facts";
import { formatAccountTime } from "../../lib/account-time";
import { usePersonalClock } from "../../lib/personal-clock";
import { ForecastHistory } from "./ForecastHistory";

export function ForecastWorkspace(){return process.env.NEXT_PUBLIC_UNIFIED_FORECASTS_ENABLED==="false"?<ForecastHistory/>:<Suspense fallback={<ForecastLoading/>}><Workspace/></Suspense>;}
function Workspace(){
 const params=useSearchParams(),router=useRouter(),{simulation,base}=useWorkspace(),{session,account}=useAccount(),selection=useForecastSelection();
 const view=["new","history","comparisons"].includes(params.get("view")??"")?params.get("view")!:"new";
 const source=params.get("source")==="dexcom"?"dexcom":"virtual";
 const [task,setTask]=useState<"single"|"comparison">("single");
 function navigate(name:string,value:string){const next=new URLSearchParams(params.toString());next.set(name,value);router.replace(`${base}/forecasts?${next}`,{scroll:false});}
 return <><PageIntro eyebrow={simulation?"Virtual research workspace":"Research workspace"} title="Forecasts" description="Choose a research source, review saved food and run an eligible model. Saved results stay linked to their original inputs."/>
 <nav className="forecast-tabs" aria-label="Forecast views">{[["new","New run"],["history","History"],["comparisons","Input comparisons"]].map(([key,label])=><button key={key} className={`button ${view===key?"":"secondary"}`} aria-current={view===key?"page":undefined} onClick={()=>navigate("view",key)}>{label}</button>)}</nav>
 {!session?<section className="surface"><h2>Sign in to review saved research</h2><p>Your saved meals and results are private to your account.</p><Link className="button" href="/auth/sign-in">Sign in</Link><Link className="button secondary" href="/demo">Open simulation setup</Link></section>:view!=="new"?<ForecastActivity kind={view==="comparisons"?"comparison":undefined} initialSource={params.get("historySource")??""} initialState={params.get("historyState")??""} initialModel={params.get("historyModel")??""} initialTask={params.get("historyTask")??""} onFiltersChange={filters=>{const next=new URLSearchParams(params.toString());for(const [field,value] of Object.entries(filters)){const name=`history${field[0].toUpperCase()}${field.slice(1)}`;if(value)next.set(name,value);else next.delete(name);}router.replace(`${base}/forecasts?${next}`,{scroll:false});}}/>:<>
 <section className="surface"><h2>1. Choose your glucose source</h2><div className="source-choices"><button className={`source-choice${source==="virtual"?" selected":""}`} aria-pressed={source==="virtual"} onClick={()=>navigate("source","virtual")}><strong>Virtual simulation</strong><span>Synthetic patient · independent virtual clock</span><small>Single forecasts and eligible C0–C3 input comparisons.</small></button><button className={`source-choice${source==="dexcom"?" selected":""}`} aria-pressed={source==="dexcom"} onClick={()=>navigate("source","dexcom")}><strong>Dexcom sandbox</strong><span>Simulated CGM · latest saved source time</span><small>CGM-only trend. Selected food does not change the curve.</small></button></div><p className="small muted">Personal CGM forecasting is not enabled. Research source selection does not change your food log or consumption totals.</p>
 {source==="virtual"?<><div className="intro-actions"><Link className="button secondary compact" href="/demo/sessions">Manage saved simulation sessions</Link><Link className="button secondary compact" href="/demo">Prepare or replay a simulation</Link></div><p className="small">You can also choose or prepare a virtual patient inside review. LightGBM needs the reviewed 48-hour protocol.</p>{selection.virtualState==="loading"?<p role="status">Checking virtual forecast availability…</p>:selection.virtualState==="error"?<p role="alert">Virtual forecast availability could not be checked. <button className="button secondary compact" onClick={selection.refreshAvailability}>Retry availability</button></p>:!selection.virtualEnabled&&<p role="status">Virtual meal forecasting is disabled for this account. Saved history remains readable.</p>}</>:<><Link className="button secondary compact" href="/settings/connections">Manage Dexcom connection / manual sync</Link>{simulation?<p className="notice-panel">Dexcom associates personal saved food with sandbox glucose. <Link href="/forecasts?source=dexcom">Continue with personal food snapshots</Link>. Simulation meals remain in this workspace.</p>:<SandboxTrendAvailability zone={account?.preferences.timezone??"UTC"}/>}</>}
 </section>
 <section className="surface"><h2>2. Choose a task and saved meals</h2>{source==="virtual"?<fieldset className="task-choices"><legend>Forecast task</legend><label className="filter-check"><input type="radio" name="hub-task" checked={task==="single"} onChange={()=>setTask("single")}/>Single forecast</label><label className="filter-check"><input type="radio" name="hub-task" checked={task==="comparison"} onChange={()=>setTask("comparison")}/>Compare C0–C3 inputs</label></fieldset>:<p>Glucose-only trend. C1–C3 readiness is assessment only; richer-context execution remains unavailable.</p>}
 <p className="small muted">{simulation?"Original simulation meals retain their owned session and origin.":"Personal food portions become associated research snapshots. Their original dates and eaten totals stay unchanged."}</p>
 {(source==="virtual"||!simulation)&&<><SavedMealPicker/><div className="forecast-launch"><span>{selection.meals.length} saved meal entries selected</span><button className="button" disabled={!selection.meals.length||(source==="virtual"?!selection.virtualEnabled:!selection.dexcomEnabled)} onClick={()=>selection.begin(source,source==="virtual"?task:"single")}>Review {source==="dexcom"?"glucose trend":task==="comparison"?"input comparison":"forecast"}</button></div></>}
 <p className="small">Review shows the exact source, grouping, portions, time and model limitations before you confirm any computation.</p></section>
 <section className="surface"><h2>Saved research</h2><div className="intro-actions"><button className="button secondary" onClick={()=>navigate("view","history")}>All saved activity</button><Link className="button secondary" href="/demo/context-comparisons">Input comparison history</Link><Link className="button secondary" href="/research/dexcom/forecast-requests">Saved sandbox trends</Link><Link className="button secondary" href="/demo/research-results">Historical research evaluations</Link></div></section>
 </>}
 </>;
}
function mealPage(v:unknown):v is {meals:Meal[];has_more:boolean}{const r=v as {meals:unknown[];has_more:boolean};return !!r&&typeof r.has_more==="boolean"&&Array.isArray(r.meals)&&r.meals.every(isMeal);}
function SavedMealPicker(){
 const {workspace,source,simulation,base}=useWorkspace(),{account}=useAccount(),selection=useForecastSelection();const zone=account?.preferences.timezone??"UTC",clock=usePersonalClock(zone);
 const [day,setDay]=useState(""),[offset,setOffset]=useState(0);const selectedDay=day||(simulation?"":clock.day);
 const query=new URLSearchParams({workspace,include_cancelled:"false",offset:String(offset)});if(selectedDay)query.set("day",selectedDay);if(simulation&&source)query.set("source_session_id",source.id);
 const {data,error,reload}=useResource(`/meals?${query}`,mealPage);
 return <div className="forecast-meal-picker"><div className="surface-heading"><label>Meal date<input type="date" value={selectedDay} onChange={e=>{setDay(e.target.value);setOffset(0);}}/></label><Link className="button secondary compact" href={`${base}/meals`}>Open {simulation?"simulation":"personal"} meal log</Link></div>{error?<AsyncState title="Saved meals unavailable" message={error} error retry={reload}/>:!data?<AsyncState title="Loading saved meals…"/>:!data.meals.length?<p>No meals match this date. Save a meal or choose another date.</p>:<div className="forecast-picker-list">{data.meals.map(m=><label key={m.id}><input type="checkbox" disabled={!selection.enabled||m.state==="cancelled"||selection.meals.length>=50&&!selection.meals.some(v=>v.id===m.id)} checked={selection.meals.some(v=>v.id===m.id)} onChange={()=>selection.toggle(m)}/><span><strong>{m.name}</strong><small>{formatAccountTime(m.consumed_at??m.recorded_at,zone)} · revision {m.revision}</small></span></label>)}</div>}<div className="intro-actions"><button className="button secondary compact" disabled={!offset} onClick={()=>setOffset(n=>Math.max(0,n-20))}>Previous meals</button><button className="button secondary compact" disabled={!data?.has_more} onClick={()=>setOffset(n=>n+20)}>Next meals</button></div></div>;
}
