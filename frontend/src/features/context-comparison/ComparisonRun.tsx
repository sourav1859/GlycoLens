"use client";
import { useEffect, useRef, useState } from "react";
import { api } from "../../lib/application-api";
import { COMPARISON_BASE, isSavedComparison, type SavedComparison } from "./contracts";
import { ForecastProgress } from "../forecast/ForecastProgress";

export async function readComparison(id:string,signal?:AbortSignal):Promise<SavedComparison>{
 const value:unknown=await api(`${COMPARISON_BASE}/${id}`,{signal});
 if(!isSavedComparison(value))throw new Error("Saved comparison failed validation. No results were displayed.");
 return value;
}
export function ComparisonRun({request,onChange}:{request:SavedComparison;onChange:(value:SavedComparison)=>void}){
 const [busy,setBusy]=useState(false),[error,setError]=useState(""),[confirmClose,setConfirmClose]=useState(false);
 const alive=useRef(true),lock=useRef(false),stop=useRef(false);
 useEffect(()=>{alive.current=true;return()=>{alive.current=false;stop.current=true;};},[]);
 const unfinished=request.variants.some(v=>["READY","FAILED_RETRYABLE","RUNNING"].includes(v.state));
 const completed=request.variants.filter(v=>v.state==="SUCCEEDED").length,total=request.variants.filter(v=>v.state!=="BLOCKED").length;
 async function reconcile(){if(lock.current)return;lock.current=true;setBusy(true);setError("");try{const value=await readComparison(request.id);if(alive.current)onChange(value);}catch(e){if(alive.current)setError(e instanceof Error?e.message:"Saved status unavailable");}finally{lock.current=false;if(alive.current)setBusy(false);}}
 async function closeRequest(){if(lock.current||!confirmClose)return;lock.current=true;setBusy(true);setError("");try{await api(`${COMPARISON_BASE}/${request.id}/invalidate`,{method:"POST",body:JSON.stringify({confirmed:true})});const value=await readComparison(request.id);if(alive.current)onChange(value);}catch(e){if(alive.current)setError(e instanceof Error?e.message:"Could not close this saved comparison");}finally{lock.current=false;if(alive.current)setBusy(false);}}
 async function run(){
  if(lock.current)return;lock.current=true;stop.current=false;setBusy(true);setError("");let current=request;
  try{for(let i=0;i<8&&alive.current&&!stop.current;i++){
   const before=JSON.stringify(current.variants.map(v=>[v.id,v.state,v.attempt_count]));
   const next:unknown=await api(`${COMPARISON_BASE}/${request.id}/execute-next`,{method:"POST",body:"{}"});
   if(!isSavedComparison(next))throw new Error("Saved comparison failed validation. Reconcile its status before retrying.");
   if(!alive.current)return;current=next;onChange(next);
   if(!next.variants.some(v=>["READY","FAILED_RETRYABLE","RUNNING"].includes(v.state)))break;
   if(before===JSON.stringify(next.variants.map(v=>[v.id,v.state,v.attempt_count])))break;
  }}catch(e){if(alive.current){setError(`${e instanceof Error?e.message:"Computation interrupted"} Reconcile this saved request before retrying.`);try{const value=await readComparison(request.id);if(alive.current)onChange(value);}catch{/* Keep the saved request and its recovery controls. */}}}
  finally{lock.current=false;if(alive.current)setBusy(false);}
 }
 return <section aria-label="Comparison execution">
  <h2>Run comparison</h2>
  {busy&&<ForecastProgress stage="Computing or checking saved comparison…" completed={completed} total={total}/>}
  {unfinished&&request.variants.every(v=>["READY","BLOCKED"].includes(v.state))&&<p className="notice-panel">Comparison saved. The curves have not been generated yet. Choose Run or resume comparison to start.</p>}
  <p role="status">{completed} of {total} results saved. Results appear below as each context finishes.</p>
  <div className="intro-actions"><button className="button" disabled={busy||!unfinished} onClick={()=>void run()}>{busy?"Computing next context…":"Run or resume comparison"}</button><button className="button secondary" disabled={busy} onClick={()=>void reconcile()}>Refresh saved comparison status</button>{busy&&<button className="button secondary" onClick={()=>{stop.current=true;}}>Stop scheduling next contexts</button>}</div>
  <p className="small">Each context is saved separately. Leaving this page or closing the review stops scheduling further contexts; a computation already running can still finish. Reopen this saved comparison to resume.</p>
  {unfinished&&<details><summary>Close this unfinished comparison</summary><label className="filter-check"><input type="checkbox" checked={confirmClose} disabled={busy} onChange={e=>setConfirmClose(e.target.checked)}/>I want to stop future runs for this saved comparison. Completed results remain saved.</label><button className="button secondary" disabled={busy||!confirmClose} onClick={()=>void closeRequest()}>Close unfinished comparison</button></details>}{error&&<p role="alert">{error}</p>}
 </section>;
}
