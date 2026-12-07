"use client";
import Link from "next/link";
import { useState } from "react";
import { useAccount } from "../auth/AccountProvider";
import { useUiRefresh } from "../../lib/ui-refresh";
import { useResource } from "../../lib/use-resource";
import { usePersonalClock } from "../../lib/personal-clock";
import { isNutritionSummary, type Summary } from "../../lib/nutrition";
import { DailyConsumption } from "../../components/ui/NutritionVisuals";
import { Icon } from "../../components/ui/Icon";
import { PageIntro } from "../../components/layout/PageIntro";
import { AsyncState } from "../../components/ui/AsyncState";
import { RefreshCatalog } from "../catalog/RefreshCatalog";
import { NutritionDashboard } from "../nutrition/NutritionDashboard";
import { useTargetVersion } from "../nutrition/target-changes";
function personal(v:unknown):v is Summary{return isNutritionSummary(v)&&v.workspace==="personal"&&v.source===null&&v.meals.every(m=>m.workspace==="personal");}
function HomeContent(){
 const targetVersion=useTargetVersion();
 const {account}=useAccount(),{status}=useUiRefresh(),clock=usePersonalClock(account?.preferences.timezone??"UTC"),[day,setDay]=useState("");
 const {data,error,reload}=useResource(`/home${day?`?day=${day}`:""}`,personal,`${clock.day}:${targetVersion}`),selected=data?.days.find(d=>d.day===(day||data.day));
 return <><PageIntro eyebrow="Your daily overview" title={`Hello, ${account?.display_name??"there"}`} description="A clearer view of your meals and daily nutrition."><Link className="button" href="/meals/new">Add a meal</Link></PageIntro><div className="surface-heading"><h2>Daily consumption</h2><label>Local day<input type="date" value={day||data?.day||clock.day||""} onChange={e=>setDay(e.target.value)}/></label></div>
 <div className="home-overview">{error?<AsyncState title="Daily summary unavailable" message={error} error retry={reload}/>:selected&&data?<DailyConsumption day={selected} goals={data.goals}/>:<AsyncState title="Loading daily summary…"/>}<div className="home-actions"><Link className="action-card scanner-action" href="/scan"><span className="icon-tile"><Icon name="scan"/></span><h2>Food scanner</h2><p>Scan a product barcode or enter its number to review food facts.</p><span aria-hidden="true">→</span></Link><Link className="action-card" href="/forecasts"><span className="icon-tile"><Icon name="chart"/></span><h2>Forecast</h2><p>Review forecast availability. Personal forecasts need a connected glucose source.</p><span aria-hidden="true">→</span></Link></div></div>
 <div className="surface-heading recipe-feed-heading"><div><h2>Explore recipes</h2><p className="small muted">Browse the catalog and review portions before logging.</p></div><Link className="button secondary" href="/search">View all recipes ↗</Link></div>{status?.enabled?<RefreshCatalog options={status} home/>:<p>Full catalog unavailable.</p>}</>;
}
export function HomeDashboard(){const {status,error}=useUiRefresh();return status?.ui_refresh_enabled?<HomeContent/>:status||error?<NutritionDashboard home/>:<AsyncState title="Loading your overview…"/>;}
