"use client";
import { formatAccountTime } from "../../lib/account-time";
import { useCallback, useEffect, useRef, useState } from "react";
import Link from "next/link";
import { api } from "../../lib/application-api";
import { useAccount } from "../auth/AccountProvider";
import { AssociatedMeals, isTrendRequest, TREND_BASE, TrendResultView, type TrendRequest } from "./DexcomForecastReview";
import { isActivity,type Activity } from "../forecast/activity";
import { ForecastActivityRow } from "../forecast/ForecastActivity";
import { ForecastProgress } from "../forecast/ForecastProgress";

export function DexcomForecastHistory({id}:{id?:string}){const {session,account}=useAccount();return <History zone={account?.preferences.timezone??"UTC"} key={`${session?.user.id}:${id??"list"}`} id={id}/>;}
function History({id,zone}:{id?:string;zone:string}){
 const [request,setRequest]=useState<TrendRequest>(),[rows,setRows]=useState<{id:string;state:string;created_at:string;summary?:Activity}[]>([]),[more,setMore]=useState(false),[error,setError]=useState(""),[busy,setBusy]=useState(false),[loaded,setLoaded]=useState(false);
 const active=useRef(true),lock=useRef(false);
 const load=useCallback(async(offset=0)=>{if(lock.current)return;lock.current=true;setBusy(true);setError("");try{
  if(id){const value=await api(TREND_BASE+`/forecast-requests/${id}`);if(!isTrendRequest(value))throw new Error("Saved sandbox result failed validation");if(active.current)setRequest(value);}
  else {const value=await api(TREND_BASE+`/forecast-requests?offset=${offset}`);if(!Array.isArray(value.requests))throw new Error("Sandbox history failed validation");if(active.current){setRows(old=>offset?[...old,...value.requests]:value.requests);setMore(value.has_more===true);}}
  if(active.current)setLoaded(true);
 }catch(e){if(active.current)setError(e instanceof Error?e.message:"Sandbox history unavailable");}finally{lock.current=false;if(active.current)setBusy(false);}},[id]);
 useEffect(()=>{active.current=true;void Promise.resolve().then(()=>{if(active.current)void load();});return()=>{active.current=false;};},[load]);
 async function resume(){if(!id||lock.current)return;lock.current=true;setBusy(true);setError("");try{let value=await api(TREND_BASE+`/forecast-requests/${id}`);if(!isTrendRequest(value))throw new Error("Saved trend failed validation");if(!active.current)return;if(value.state!=="SUCCEEDED"){value=await api(TREND_BASE+`/forecast-requests/${id}/execute`,{method:"POST",body:"{}"});if(!isTrendRequest(value))throw new Error("Saved result failed validation. Refresh status before retrying.");}if(active.current)setRequest(value);}catch(e){if(active.current)setError(e instanceof Error?e.message:"Trend unavailable. Refresh saved status before retrying.");}finally{lock.current=false;if(active.current)setBusy(false);}}
 return <section className="surface"><h1>Dexcom sandbox trends</h1><p className="notice-panel">Simulated CGM-only research trends. Meals are associated context; their composition does not change these curves. This history is separate from personal glucose and virtual-patient forecasts.</p><Link href="/meals">Select saved meals</Link>{" · "}<Link href="/research/dexcom/forecast-requests">All sandbox trends</Link>
  <p>Saved research copies remain readable after sandbox disconnection or pilot access ends. Reading history does not start computation.</p>{error&&<p role="alert">{error}</p>}{busy&&<p role="status">Loading saved status…</p>}<button className="button secondary" disabled={busy} onClick={()=>void load()}>Refresh saved status</button>
  <Link className="button secondary compact" href="/forecasts?view=history">Back to Forecasts</Link>
  {request&&<><p role="status">Request state: {request.state}. {request.error_code}</p>{busy&&<ForecastProgress stage="Checking or computing saved trend…"/>}{request.state==="RUNNING"&&<p>Computation may still be running. A client timeout does not cancel it. Refresh saved status before retrying.</p>}{["READY","FAILED_RETRYABLE","RUNNING"].includes(request.state)&&<button className="button" disabled={busy} onClick={()=>void resume()}>Resume saved trend</button>}{request.result&&<TrendResultView result={request.result} zone={zone}/>}<AssociatedMeals groups={request.review.groups} zone={zone}/></>}
  {!id&&<><ul className="meal-list sandbox-trend-list" role="list">{rows.map(r=>r.summary&&isActivity(r.summary)?<li className="activity-list-item" key={r.id}><ForecastActivityRow row={r.summary} zone={zone}/></li>:<li className="meal-row" key={r.id}>
   <div id={`saved-trend-${r.id}`}><strong>{formatAccountTime(r.created_at,zone)}</strong><p className="small muted">Status: {r.state}</p></div>
   <Link className="button" href={`/research/dexcom/forecast-requests/${r.id}`} aria-describedby={`saved-trend-${r.id}`}>{r.state==="SUCCEEDED"?"View result":"View status"}</Link>
  </li>)}</ul>{loaded&&!rows.length&&<p>No saved sandbox trends yet.</p>}{more&&<button className="button secondary" disabled={busy} onClick={()=>void load(rows.length)}>Load more saved trends</button>}</>}
 </section>;
}
