"use client";
import Link from "next/link";
import { useCallback,useState } from "react";
import { PageIntro } from "../../components/layout/PageIntro";
import { AsyncState } from "../../components/ui/AsyncState";
import { useAccount } from "../auth/AccountProvider";
import { useResource } from "../../lib/use-resource";
import { formatAccountTime } from "../../lib/account-time";
import { COMPARISON_BASE,isSavedComparison,type SavedComparison } from "./contracts";
import { ComparisonRun } from "./ComparisonRun";
import { ComparisonView } from "./ComparisonView";
import { isActivity,type Activity } from "../forecast/activity";
import { ForecastActivityRow } from "../forecast/ForecastActivity";
type History={requests:{id:string;created_at:string;state:string;summary?:Activity}[];has_more:boolean};
function isHistory(v:unknown):v is History{const x=v as History;return !!x&&typeof x.has_more==="boolean"&&Array.isArray(x.requests)&&x.requests.every(r=>typeof r.id==="string"&&typeof r.state==="string"&&typeof r.created_at==="string"&&Number.isFinite(Date.parse(r.created_at)));}
export function ComparisonHistory({id}:{id?:string}){const {account}=useAccount();return <HistoryContent key={`${account?.user_id}:${id??"list"}`} id={id} zone={account?.preferences.timezone??"UTC"}/>;}
function HistoryContent({id,zone}:{id?:string;zone:string}){
 const [offset,setOffset]=useState(0),[updated,setUpdated]=useState<SavedComparison>();
 const path=id?`${COMPARISON_BASE}/${id}`:`${COMPARISON_BASE}?offset=${offset}&compact=true`;
 const validate=useCallback((v:unknown):v is History|SavedComparison=>id?isSavedComparison(v):isHistory(v),[id]);
 const {data,error,reload}=useResource<History|SavedComparison>(path,validate);
 const detail=updated??(data&&"variants" in data?data:undefined),history=data&&"requests" in data?data:undefined;
 const summary=detail&&<section className="comparison-summary" aria-label="Frozen comparison summary"><h2>{detail.groups.flatMap(g=>g.input.meals.map(m=>m.name)).join(" + ")}</h2><dl><div><dt>Source</dt><dd>{detail.review.source.mode==="replay"?"Virtual replay":"Virtual simulation"} · {detail.review.source.id.slice(0,8)}</dd></div><div><dt>Method</dt><dd>{detail.review.selection?.mode==="combined_meal"?"Combined meal":detail.review.selection?.mode==="independent"?"Independent entries":"Saved meal scenarios"}</dd></div><div><dt>Models and inputs</dt><dd>{[...new Set(detail.variants.map(v=>`${v.definition.option} · ${v.definition.context}`))].join(" / ")}</dd></div><div><dt>Created</dt><dd>{formatAccountTime(detail.created_at,zone)}</dd></div></dl></section>;
 return <><PageIntro title={id?"Saved input comparison":"Input comparison history"} eyebrow="Virtual-patient research" description="C0–C3 model sensitivity experiments. Engineering completion and changed curves do not establish forecasting accuracy."/><section className="surface"><div className="intro-actions"><Link className="button secondary" href="/demo/meals">Select simulation meals</Link><Link className="button secondary" href="/demo/context-comparisons">All input comparisons</Link><button className="button secondary" onClick={()=>{setUpdated(undefined);reload();}}>Refresh saved history</button></div><p>Reading saved results does not start model computation. Saved copies remain readable when the comparison pilot is disabled.</p>
 {error?<AsyncState title="Comparison history unavailable" message={error} error retry={reload}/>:!data?<AsyncState title="Loading saved comparisons…"/>:detail?<>{summary}<ComparisonRun request={detail} onChange={setUpdated}/><ComparisonView request={detail} zone={zone}/></>:history?<>{!history.requests.length?<p>No saved input comparisons yet.</p>:<ul className="meal-list">{history.requests.map(row=>row.summary&&isActivity(row.summary)?<li className="activity-list-item" key={row.id}><ForecastActivityRow row={row.summary} zone={zone}/></li>:<li className="meal-row" key={row.id}><span>{formatAccountTime(row.created_at,zone)} · {row.state}</span><Link className="button secondary" href={`/demo/context-comparisons/${row.id}`}>{row.state==="READY"?"Open and run comparison":"View comparison result"}</Link></li>)}</ul>}<div className="intro-actions"><button className="button secondary" disabled={!offset} onClick={()=>setOffset(n=>Math.max(0,n-20))}>Previous comparisons</button><button className="button secondary" disabled={!history.has_more} onClick={()=>setOffset(n=>n+20)}>Next comparisons</button></div></>:null}
 <Link className="button secondary" href="/demo/research-results">View historical research evaluation</Link></section></>;
}
