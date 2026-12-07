"use client";
import { useEffect, useId, useRef, useState } from "react";
import { api } from "../../lib/application-api";
import { isMeal, type Meal } from "../../lib/meal-facts";
import { AdaptiveDialog } from "../../components/ui/AdaptiveDialog";
import { announceMealChange } from "./meal-changes";

export function MealDeleteDialog({meal,owner,onClose,onDeleted}:{meal:Meal;owner:string;onClose:()=>void;onDeleted:()=>void}){
 const [current,setCurrent]=useState(meal),[busy,setBusy]=useState(false),[error,setError]=useState(""),[stale,setStale]=useState(false);
 const key=useRef(""),lock=useRef(false),alive=useRef(true),keep=useRef<HTMLButtonElement>(null),description=useId();
 useEffect(()=>{alive.current=true;return()=>{alive.current=false;};},[]);
 function completed(){announceMealChange({owner,workspace:current.workspace,action:"deleted",id:current.id,name:current.name});if(alive.current)onDeleted();}
 async function remove(){
  if(lock.current||stale||current.state==="cancelled"||current.workspace==="legacy_unclassified")return;
  lock.current=true;setBusy(true);setError("");if(!key.current)key.current=crypto.randomUUID();
  try{
   const result=await api(`/meals/${current.id}`,{method:"DELETE",body:JSON.stringify({revision:current.revision,idempotency_key:key.current})});
   if(!result||result.meal_id!==current.id||!Number.isInteger(result.revision))throw new Error("Removal could not be confirmed. Retry to reconcile the same request.");
   completed();
  }catch(e){if(alive.current){setStale((e as {status?:number}).status===409);setError(e instanceof Error?e.message:"Meal could not be removed. Retry when available.");}}
  finally{lock.current=false;if(alive.current)setBusy(false);}
 }
 async function reload(){
  if(lock.current)return;lock.current=true;setBusy(true);setError("");
  try{const rows=await api(`/meals/${current.id}`);if(!Array.isArray(rows)||!isMeal(rows[0])||rows[0].id!==current.id||rows[0].workspace!==current.workspace)throw new Error("The saved meal is unavailable. Close this dialog and refresh the log.");
   if(!alive.current)return;
   if(rows[0].state==="cancelled"){completed();return;}
   setCurrent(rows[0]);key.current="";setStale(false);
  }catch(e){if(alive.current)setError(e instanceof Error?e.message:"Unable to reload the saved meal.");}
  finally{lock.current=false;if(alive.current)setBusy(false);}
 }
 return <AdaptiveDialog open title="Delete meal from log?" onClose={()=>{if(!lock.current)onClose();}} closeDisabled={busy} initialFocusRef={keep} describedBy={description}>
  <p id={description}>Remove <strong>{current.name}</strong> from your meal log? It will stop contributing to eaten nutrition totals. Previous forecasts and revision history remain available.</p>
  <p className="small muted">You can view it using Show cancelled history. It cannot be restored in place; Copy as new draft creates a separate meal. Cancelled history uses the original meal date.</p>
  <p className="small">Meal revision {current.revision} · {current.state==="logged"?"Eaten":"Planned"}</p>
  {error&&<p role="alert">{error}</p>}{stale&&<p>The meal changed. Reload its saved details and review them before deleting.</p>}
  {busy&&<p role="status">Updating your meal log…</p>}
  <div className="intro-actions"><button ref={keep} className="button secondary" disabled={busy} onClick={onClose}>Keep meal</button>
   {stale&&<button className="button secondary" disabled={busy} onClick={()=>void reload()}>Reload saved meal</button>}
   <button className="button danger" disabled={busy||stale} onClick={()=>void remove()}>Delete from log</button></div>
 </AdaptiveDialog>;
}
