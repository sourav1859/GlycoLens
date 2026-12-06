"use client";
import Link from "next/link";
import { useEffect,useState } from "react";
export function ForecastProgress({stage,completed,total,savedHref}:{stage:string;completed?:number;total?:number;savedHref?:string}) {
  const [longWait,setLongWait]=useState(false);
  useEffect(()=>{const timer=setTimeout(()=>setLongWait(true),10000);return()=>clearTimeout(timer);},[]);
  return <section className="forecast-progress" aria-label="Forecast progress" aria-busy="true"><div className="progress-spinner" aria-hidden="true"/><div><strong role="status" aria-live="polite">{stage}</strong>{total!==undefined&&<p>{completed??0} of {total} results saved.</p>}<p className="small muted">Your request is being processed. Leaving this view stops scheduling further work; computation already started may still finish.</p>{longWait&&<p className="small">This is taking a little longer. Check the saved status before starting another request.</p>}{savedHref&&<Link className="button secondary compact" href={savedHref}>Open saved progress</Link>}</div></section>;
}
