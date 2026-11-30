"use client";
import {useEffect,useMemo,useState} from "react";
import {api} from "../../lib/application-api";
import {nutrientFields,type Nutrient} from "../../lib/meal-facts";
type Totals=Record<Nutrient,number|null>;

/** Request identity invalidates review immediately, before an effect can run. */
export function useMealPreview(items:unknown[],valid:boolean,mealId?:string,revision=0) {
 const key=JSON.stringify({items,meal_id:mealId??null,revision});
 const [retry,setRetry]=useState(0);
 const request=useMemo(()=>({key,valid,retry}),[key,valid,retry]);
 const [result,setResult]=useState<{request:typeof request;totals?:Totals;error?:string}>();
 useEffect(()=>{
  let active=true;
  if(!valid)return;
  const timer=setTimeout(()=>{
   void api("/meals/preview",{method:"POST",body:key}).then(facts=>{
    if(!facts.totals||!nutrientFields.every(n=>facts.totals[n]===null||typeof facts.totals[n]==="number"&&Number.isFinite(facts.totals[n])&&facts.totals[n]>=0))throw new Error("Meal totals failed validation");
    if(active)setResult({request,totals:facts.totals});
   }).catch(e=>{if(active)setResult({request,error:e instanceof Error?e.message:"Calculation failed"});});
  },250);
  return()=>{clearTimeout(timer);active=false;};
 },[request,key,valid]);
 const current=valid&&result?.request===request?result:undefined;
 return {totals:current?.totals??null,error:current?.error??"",pending:valid&&!current,key,
  retry:()=>{setResult(undefined);setRetry(n=>n+1);}};
}
