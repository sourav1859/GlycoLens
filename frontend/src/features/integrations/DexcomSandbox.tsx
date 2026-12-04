"use client";
import { formatAccountTime } from "../../lib/account-time";
import { useCallback, useEffect, useRef, useState } from "react";
import Link from "next/link";
import { api } from "../../lib/application-api";
import { useAccount } from "../auth/AccountProvider";
import type { Meal } from "../../lib/meal-facts";
import { displayNutrient, nutrientFields } from "../../lib/meal-facts";
import { SandboxTrendAvailability } from "./DexcomForecastReview";

const BASE="/integrations/dexcom/sandbox";
type Eligibility={history_ready:boolean;usable_samples:number;required_samples:number;executable:false;reasons:string[]};
type Status={enabled:boolean;connected:boolean;source?:{id:string;state:string;last_sync_at:string|null};origin?:string;lag_seconds?:number;eligibility?:Record<string,Eligibility>};
type Point={record_id:string;recorded_at:string;quality:string;glucose_mg_dl:number|null;display_value:string};
type SavedReview={digest:string;review:{origin:string;groups:{ordinal:number;totals:Record<string,number|null>}[];eligibility:Record<string,Eligibility>}};
function errorText(e:unknown){const message=e instanceof Error?e.message:"Sandbox connection unavailable";return message.includes("REAUTH")?"Reconnect Dexcom sandbox to renew authorization.":message.includes("BACKFILL_OUTSIDE")?"Changed records extend beyond this window. Try 48 hours. If 48 hours also fails, reconnect the same sandbox user and sync a fresh window. Earlier connection history stays saved; older missing changes are not imported. The sync checkpoint was preserved.":message.includes("PROVIDER_UNAVAILABLE")?"Dexcom could not return newer readings. Retry sync; if it keeps failing, reconnect Dexcom sandbox. Previously saved history is unchanged.":message.includes("CAPACITY")?"The development storage or pilot limit was reached. Existing saved records are preserved.":message.includes("ORIGIN")?"Open this connection from the configured local app address: http://localhost:3001/settings/connections.":message;}
function EligibilityPanel({values}:{values?:Record<string,Eligibility>}){
 return <section aria-label="Sandbox forecast eligibility"><h3>Forecast availability</h3><p>Connecting glucose data does not enable a meal-response model. Chronos has not demonstrated useful meal sensitivity; LightGBM requires a separately reviewed source adapter.</p>{Object.entries(values??{}).map(([name,v])=><div key={name}><strong>{name==="chronos"?"Chronos":"LightGBM"}</strong><p>{v.usable_samples}/{v.required_samples} usable regular readings. {v.history_ready?"Glucose history available.":"Glucose history is incomplete or contains quality conflicts."} Insulin delivery coverage is unverified. Source adapter unavailable.</p></div>)}</section>;
}

export function SandboxChart({points,zone="UTC"}:{points:Point[];zone?:string}){
 const sorted=[...points].sort((a,b)=>a.recorded_at.localeCompare(b.recorded_at));
 const start=sorted.length?Date.parse(sorted[0].recorded_at):0;
 const span=Math.max(300000,(sorted.length?Date.parse(sorted[sorted.length-1].recorded_at):0)-start);
 const xy=(p:Point)=>[45+(Date.parse(p.recorded_at)-start)/span*610,190-(Math.max(40,Math.min(400,p.glucose_mg_dl??40))-40)/360*160];
 return <section aria-label="Dexcom sandbox glucose history"><h3>Simulated glucose history</h3><svg viewBox="0 0 680 230" role="img" aria-label="Dexcom sandbox glucose in mg/dL; gaps and censored readings are omitted from the line. Values are also available in the table.">
 <text x="5" y="18">mg/dL</text><text x="6" y="40">400</text><text x="12" y="190">40</text><line x1="45" y1="195" x2="660" y2="195" stroke="currentColor"/>
 {sorted.map((p,i)=>{const previous=sorted[i-1],delta=previous?Date.parse(p.recorded_at)-Date.parse(previous.recorded_at):0;if(!previous||p.quality!=="exact"||previous.quality!=="exact"||delta<=0||delta>330000)return null;const [x1,y1]=xy(previous),[x2,y2]=xy(p);return <line key={`${p.record_id}:${p.recorded_at}`} x1={x1} y1={y1} x2={x2} y2={y2} stroke="var(--teal, #176f62)" strokeWidth="2"/>;})}
 {sorted.filter(p=>p.quality==="exact"&&p.glucose_mg_dl!==null).map(p=>{const [cx,cy]=xy(p);return <circle key={`point:${p.record_id}:${p.recorded_at}`} cx={cx} cy={cy} r="2.5" fill="var(--teal, #176f62)"><title>{formatAccountTime(p.recorded_at,zone)}: {p.display_value} mg/dL</title></circle>;})}
 {sorted.filter(p=>p.quality!=="exact").map(p=>{const [x]=xy(p);return <rect key={`quality:${p.record_id}`} x={x-3} y={204} width="6" height="6" fill="#946000"><title>{formatAccountTime(p.recorded_at,zone)}: {p.quality.replaceAll("_"," ")}</title></rect>;})}
 </svg><p className="small">Dots show exact values. Squares below the axis mark missing or censored observations; long gaps break the line.</p><details><summary>Read glucose values and quality as a table ({points.length})</summary><div className="dexcom-table"><table><thead><tr><th>Source time</th><th>Glucose (mg/dL)</th><th>Quality</th></tr></thead><tbody>{sorted.map(p=><tr key={`${p.record_id}:${p.recorded_at}`}><td>{formatAccountTime(p.recorded_at,zone)}</td><td>{p.display_value}</td><td>{p.quality.replaceAll("_"," ")}</td></tr>)}</tbody></table></div></details></section>;
}

export function DexcomSandbox(){
 const {session,account}=useAccount();
 const owner=session?.user.id;
 return <ConnectionPanel key={owner??"signed-out"} zone={account?.preferences.timezone??"UTC"}/>;
}

function ConnectionPanel({zone}:{zone:string}){
 const [status,setStatus]=useState<Status>(),[points,setPoints]=useState<Point[]>([]),[cursor,setCursor]=useState<string|null>(null),[error,setError]=useState(""),[message,setMessage]=useState(""),[busy,setBusy]=useState(false),[pending,setPending]=useState(false),[hours,setHours]=useState(24);
 const active=useRef(true),syncKey=useRef<string|undefined>(undefined);
 const load=useCallback(async()=>{
  const value=await api(BASE+"/status") as Status;
  if(!active.current)return;
  setStatus(value);
  if(value.connected){const result=await api(BASE+"/timeline");if(active.current){setPoints(result.points);setCursor(result.next_cursor);}}
  else {setPoints([]);setCursor(null);}
 },[]);
 useEffect(()=>{active.current=true;const state=new URLSearchParams(window.location.search).get("dexcom");void api(BASE+"/status").then(async value=>{if(!active.current)return;setStatus(value);setPending(state==="pending");if(state==="failed")setError("Dexcom authorization was cancelled, expired or could not complete. Connect again.");if(value.connected){const result=await api(BASE+"/timeline");if(active.current){setPoints(result.points);setCursor(result.next_cursor);}}}).catch(e=>{if(active.current)setError(errorText(e));});return()=>{active.current=false;};},[]);
 async function action(task:()=>Promise<void>){if(busy)return;setBusy(true);setError("");try{await task();}catch(e){if(active.current)setError(errorText(e));}finally{if(active.current)setBusy(false);}}
 return <section className="surface"><h2>Dexcom sandbox</h2><p className="notice-panel">Simulated glucose for research and education. These are not your personal glucose readings.</p>
 {!status&&!error&&<p role="status">Checking sandbox availability…</p>}
 {status?.enabled===false&&<p>This developer connection is disabled or unavailable for this account. Personal meal logging works without it.</p>}
 {error&&<p role="alert">{error}</p>}{message&&<p role="status">{message}</p>}
 {status?.enabled&&<><p>Connection: {status.source?.state??"not connected"}</p>
 <button className="button" disabled={busy} onClick={()=>void action(async()=>{const value=await api(BASE+"/connect",{method:"POST",body:"{}"});if(active.current)window.location.assign(value.authorization_url);})}>{status.connected?"Reconnect Dexcom sandbox":"Connect Dexcom sandbox"}</button>
 {pending&&<><p>Dexcom authorization received. Finish with the same signed-in test account within two minutes.</p><button className="button" disabled={busy} onClick={()=>void action(async()=>{await api(BASE+"/complete",{method:"POST",body:"{}"});if(active.current){setPending(false);window.history.replaceState(null,"",window.location.pathname);setMessage("Sandbox connected. Sync a bounded history window to view simulated glucose.");await load();}})}>Finish sandbox connection</button></>}
 {status.connected&&<><label>History window<select value={hours} disabled={busy} onChange={e=>{setHours(Number(e.target.value));syncKey.current=undefined;}}><option value={24}>24 hours</option><option value={48}>48 hours</option></select></label><div className="dexcom-actions"><button className="button" disabled={busy} onClick={()=>void action(async()=>{syncKey.current??=crypto.randomUUID();const receipt=await api(BASE+"/sync",{method:"POST",body:JSON.stringify({idempotency_key:syncKey.current,hours})});if(receipt.state!=="succeeded"){if(receipt.state==="failed")syncKey.current=undefined;throw new Error(receipt.state==="running"?"Sync is still running. Refresh or retry to retrieve its saved receipt.":"Previous sync failed. Retry to start a new bounded sync; the existing chart is preserved.");}syncKey.current=undefined;if(active.current){setMessage("Saved sandbox history synchronized.");await load();}})}>{busy?"Working…":`Sync latest ${hours} hours`}</button>
 <button className="button secondary" disabled={busy} onClick={()=>void action(async()=>{await api(BASE+"/disconnect",{method:"POST",body:JSON.stringify({connection_id:status.source?.id})});if(active.current){setMessage("Disconnected locally. Imported research copies remain in your account export until account deletion.");await load();}})}>Disconnect sandbox</button></div>
 {status.origin?<p>Latest source reading: {formatAccountTime(status.origin,zone)}. Source lag: {Math.round((status.lag_seconds??0)/60)} minutes. Last successful sync: {status.source?.last_sync_at?formatAccountTime(status.source.last_sync_at,zone):"None"}.</p>:<p>No glucose history imported yet.</p>}
 <p className="small">Account timezone: {zone}. Glucose readings and sync times use this timezone.</p><SandboxChart points={points} zone={zone}/>{cursor&&<button className="button secondary" disabled={busy} onClick={()=>void action(async()=>{const next=await api(BASE+"/timeline?cursor="+encodeURIComponent(cursor));if(active.current){setPoints(old=>[...old,...next.points]);setCursor(next.next_cursor);}})}>Load more readings</button>}
 <SandboxTrendAvailability key={JSON.stringify([status.source?.id,status.source?.state,status.source?.last_sync_at])} zone={zone}/><Link className="button secondary" href="/meals">Review saved meals</Link></>}
 </>}
 <button className="button secondary" disabled={busy} onClick={()=>void action(load)}>Refresh connection status</button>
 </section>;
}

type ReviewProps={meals:Meal[];mode:"combined_meal"|"independent";combined:boolean;zone?:string};
export function SandboxMealReview(props:ReviewProps){return <SandboxReviewContent key={JSON.stringify([props.meals.map(m=>[m.id,m.revision]),props.mode,props.combined])} {...props}/>;}
function SandboxReviewContent({meals,mode,combined,zone="UTC"}:ReviewProps){
 const [preview,setPreview]=useState<SavedReview>(),[error,setError]=useState(""),[confirmed,setConfirmed]=useState(false),[saved,setSaved]=useState(""),[busy,setBusy]=useState(false),[refresh,setRefresh]=useState(0);
 const signature=JSON.stringify({meals:meals.map(m=>({meal_id:m.id,expected_revision:m.revision})),mode,confirmed_combined:combined});
 const current=useRef(signature);
 useEffect(()=>{current.current=signature;if(!meals.length||(mode==="combined_meal"&&!combined))return;let active=true;const abort=new AbortController();const timer=setTimeout(()=>{void api(BASE+"/review",{method:"POST",body:signature,signal:abort.signal}).then(v=>{if(active)setPreview(v);}).catch(e=>{if(active)setError(errorText(e));});},300);return()=>{active=false;current.current="";clearTimeout(timer);abort.abort();};},[signature,meals.length,mode,combined,refresh]);
 async function save(){if(!preview||!confirmed||busy)return;setBusy(true);const before=signature;try{const value=await api(BASE+"/snapshots",{method:"POST",body:JSON.stringify({...JSON.parse(signature),confirmed_hypothetical:true,expected_digest:preview.digest})});if(current.current===before)setSaved(`Research review saved: ${value.snapshot_id}`);}catch(e){if(current.current===before){if(e instanceof Error&&"status" in e&&e.status===409){setPreview(undefined);setConfirmed(false);setError("The saved meal or source changed. Refresh sandbox review before confirming again.");}else setError(errorText(e));}}finally{setBusy(false);}}
 return <section aria-label="Selected meals with Dexcom sandbox"><p className="notice-panel">Dexcom sandbox — simulated glucose, not your readings. Reusing logged food here is a hypothetical scenario; original meal dates and personal totals stay unchanged.</p><Link href="/settings/connections">Manage sandbox connection</Link>
 {error&&<p role="alert">{error}</p>}{!combined&&mode==="combined_meal"&&<p>Confirm the combined meal interpretation above to review these saved portions.</p>}
 <button className="button secondary" disabled={busy||!meals.length||(mode==="combined_meal"&&!combined)} onClick={()=>{setPreview(undefined);setConfirmed(false);setSaved("");setError("");setRefresh(v=>v+1);}}>Refresh sandbox review</button>
 {preview&&<><p>Retrospective source origin: {formatAccountTime(preview.review.origin,zone)}. This is not a forecast from the current time.</p>{preview.review.groups.map(g=><div key={g.ordinal}><h3>Research group {g.ordinal+1}</h3><dl className="nutrition-totals">{nutrientFields.map(n=><div key={n}><dt>{n}</dt><dd>{displayNutrient(g.totals[n])} {n==="calories"?"kcal":"g"}</dd></div>)}</dl></div>)}<EligibilityPanel values={preview.review.eligibility}/>
 <p>Forecast unavailable for this context. Source-specific model execution is not enabled.</p><label className="filter-check"><input type="checkbox" checked={confirmed} onChange={e=>setConfirmed(e.target.checked)}/>I reviewed these exact saved portions and agree to reuse them in this hypothetical sandbox context.</label><button className="button secondary" disabled={!confirmed||busy} onClick={()=>void save()}>Save sandbox research review</button>{saved&&<p role="status">{saved}</p>}</>}
 </section>;
}
