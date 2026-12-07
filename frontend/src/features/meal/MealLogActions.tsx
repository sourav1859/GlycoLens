"use client";
import { createContext, useCallback, useContext, useEffect, useRef, useState, type ReactNode } from "react";
import type { Meal } from "../../lib/meal-facts";
import { MealDeleteDialog } from "./MealDeleteDialog";
import { isMealChange, mealChangeEvent, mealChangeOrigin } from "./meal-changes";

const Context=createContext<{inLog:boolean;version:number;refresh:()=>void;requestDelete:(meal:Meal)=>void}>({inLog:false,version:0,refresh:()=>{},requestDelete:()=>{}});
export const useMealLogActions=()=>useContext(Context);
export function MealLogActions({owner,workspace,children}:{owner:string;workspace:string;children:ReactNode}){
 const [version,setVersion]=useState(0),[notice,setNotice]=useState(""),[intent,setIntent]=useState<Meal|null>(null),[focus,setFocus]=useState(0);
 const feedback=useRef<HTMLParagraphElement>(null);
 const refresh=useCallback(()=>setVersion(v=>v+1),[]);
 useEffect(()=>{
  let channel:BroadcastChannel|null=null;
  function changed(event:Event){const detail=(event as CustomEvent).detail;if(detail&&(!isMealChange(detail)||detail.owner!==owner||detail.workspace!==workspace))return;
   refresh();setNotice(detail?.action==="deleted"?`Meal removed from log. Previous forecasts remain available.`:detail?.action==="saved"?"Meal updated. Nutrition totals have been refreshed.":"");
   if(detail?.action==="deleted")setFocus(n=>n+1);
  }
  window.addEventListener(mealChangeEvent,changed);
  try{if(typeof BroadcastChannel==="function"){channel=new BroadcastChannel(`glycolens-meal-log:${owner}`);channel.onmessage=e=>{if(isMealChange(e.data)&&e.data.owner===owner&&e.data.workspace===workspace&&e.data.origin!==mealChangeOrigin()){refresh();setNotice("Meal log changed in another tab. The latest saved entries are shown.");}};}}catch{/* Local invalidation remains available. */}
  const navigate=()=>setIntent(null);window.addEventListener("popstate",navigate);
  return()=>{channel?.close();window.removeEventListener(mealChangeEvent,changed);window.removeEventListener("popstate",navigate);};
 },[owner,workspace,refresh]);
 useEffect(()=>{if(focus)queueMicrotask(()=>feedback.current?.focus());},[focus]);
 return <Context.Provider value={{inLog:true,version,refresh,requestDelete:meal=>{if(meal.workspace===workspace&&meal.state!=="cancelled"&&workspace!=="legacy_unclassified")setIntent(meal);}}}>
  <p role="status" ref={feedback} tabIndex={-1} className="meal-log-feedback">{notice}</p>{children}
  {intent&&<MealDeleteDialog key={intent.id} owner={owner} meal={intent} onClose={()=>setIntent(null)} onDeleted={()=>setIntent(null)}/>}
 </Context.Provider>;
}
