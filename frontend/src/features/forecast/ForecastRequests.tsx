"use client";
import Link from "next/link";
import { useEffect,useRef,useState } from "react";
import { formatAccountTime } from "../../lib/account-time";
import { useAccount } from "../auth/AccountProvider";
import { useResource } from "../../lib/use-resource";
import { api } from "../../lib/application-api";
import { AsyncState } from "../../components/ui/AsyncState";
import { isRequest,RequestGroups,type RequestStatus } from "./MealForecastSelection";
import { ForecastProgress } from "./ForecastProgress";
import { ForecastActivity } from "./ForecastActivity";
export function ForecastRequests({id}:{id?:string}){return id?<RequestDetail key={id} id={id}/>:<><h1>Selected-meal research forecasts</h1><ForecastActivity kind="selection"/></>;}
function RequestDetail({id}:{id:string}) {
 const {account}=useAccount(),zone=account?.preferences.timezone??"UTC";
 const {data,error,reload}=useResource(`/forecast-requests/${id}`,isRequest);
 const [updated,setUpdated]=useState<RequestStatus>(),[busy,setBusy]=useState(false),[failure,setFailure]=useState("");
 const alive=useRef(true),lock=useRef(false),stop=useRef(false);
 useEffect(()=>{alive.current=true;return()=>{alive.current=false;stop.current=true;};},[]);
 const request=updated??data;
 async function run(){
  if(lock.current)return;lock.current=true;stop.current=false;setBusy(true);setFailure("");
  try{
   let status=await api(`/forecast-requests/${id}`);if(!isRequest(status))throw new Error("Saved request failed validation");
   for(const group of status.groups){
    if(!alive.current||stop.current)break;
    if(!["READY","RUNNING","FAILED_RETRYABLE"].includes(group.state))continue;
    try{await api(`/forecast-requests/${id}/groups/${group.id}/execute`,{method:"POST",body:"{}"});}catch(e){if(alive.current)setFailure(e instanceof Error?e.message:"Group unavailable. Check saved progress before retrying.");}
    if(!alive.current)break;
    status=await api(`/forecast-requests/${id}`);if(!isRequest(status))throw new Error("Saved progress failed validation");
    setUpdated(status);
   }
  }catch(e){if(alive.current)setFailure(e instanceof Error?e.message:"Saved progress unavailable");}
  finally{lock.current=false;if(alive.current)setBusy(false);}
 }
 return <section className="surface"><h1>Saved meal forecast request</h1><Link className="button secondary compact" href="/forecasts?view=history">Back to Forecasts</Link><p>Each group uses frozen virtual-patient context. Successful groups remain saved during retries. Original food logs and consumption totals stay separate.</p>
 {error?<AsyncState title="Request unavailable" message={error} error retry={reload}/>:!request?<AsyncState title="Loading saved progress…"/>:<><p>Interpretation: {request.selection.mode} · source policy: {request.selection.source_policy} · {formatAccountTime(request.groups[0]?.origin??"",zone)}</p>{busy&&<ForecastProgress stage="Running unfinished groups…" completed={request.groups.filter(g=>g.state==="SUCCEEDED").length} total={request.groups.length}/>}
 <RequestGroups request={request} zone={zone}/><div className="intro-actions"><button className="button" disabled={busy||!request.groups.some(g=>["READY","RUNNING","FAILED_RETRYABLE"].includes(g.state))} onClick={()=>void run()}>{busy?"Running unfinished groups…":"Retry unfinished groups"}</button><button className="button secondary" disabled={busy} onClick={()=>{setUpdated(undefined);reload();}}>Refresh progress</button>{busy&&<button className="button secondary" onClick={()=>{stop.current=true;}}>Stop scheduling next groups</button>}</div></>}{failure&&<p role="alert">{failure}</p>}</section>;
}
