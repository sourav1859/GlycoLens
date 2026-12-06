"use client";
import Link from "next/link";
import { usePathname } from "next/navigation";
import { useState, type ReactNode } from "react";
import { accountNavigation, primaryNavigation, simulationNavigation, primaryRouteFor, routeTitle } from "../../lib/navigation";
import { Icon } from "../ui/Icon";
import { AdaptiveDialog } from "../ui/AdaptiveDialog";
import { SignOutButton } from "../../features/auth/SignOutButton";
import { useUiRefresh } from "../../lib/ui-refresh";
import { QuickAddMeal } from "../../features/meal/QuickAddMeal";
import { useWorkspace } from "../../features/simulation/Workspace";
import { useAccount } from "../../features/auth/AccountProvider";
import { formatAccountTime } from "../../lib/account-time";

export function Brand() { return <span className="brand"><span className="brand-mark" aria-hidden="true"><Icon name="chart" /></span><span>Glyco<span className="brand-light">Lens</span></span></span>; }
export function AppFrame({children,simulation=false}:{children:ReactNode;simulation?:boolean}) {
  const path=usePathname(), {status}=useUiRefresh(), {source,exit}=useWorkspace(), {session,account}=useAccount();
  const [quickAdd,setQuickAdd]=useState(false);
  const nav=simulation?simulationNavigation:primaryNavigation, active=primaryRouteFor(path);
  const home=simulation?"/demo":"/home", addLabel=simulation?"Add simulation meal":"Add meal";
  return <div className={`app-shell${simulation?" simulation-shell":""}`}>
    <a href="#app-main" className="skip-link">Skip to content</a>
    <aside className="desktop-sidebar"><Link href={home} className="brand-link" aria-label={simulation?"GlycoLens simulation":"GlycoLens Home"}><Brand/></Link>
      <p className="nav-section-label">{simulation?"VIRTUAL RESEARCH":"YOUR EVERYDAY"}</p>
      <nav aria-label="Main navigation">{nav.map(item=><Link key={item.href} href={item.href} title={item.label} aria-label={item.label} aria-current={active===item.href?"page":undefined}><Icon name={item.icon}/><span className="nav-label">{item.label}</span></Link>)}</nav>
      <div className="sidebar-bottom"><p className="nav-section-label">{simulation?"RESEARCH & ACCOUNT":"YOUR SPACE"}</p><nav aria-label="Account navigation">{simulation&&<><Link aria-label="Input comparisons" title="Input comparisons" href="/demo/context-comparisons"><Icon name="chart"/><span className="nav-label">Input comparisons</span></Link><Link aria-label="Favorites" title="Favorites" href="/demo/favorites"><Icon name="heart"/><span className="nav-label">Favorites</span></Link><Link aria-label="Research evaluations" title="Research evaluations" href="/demo/research-results"><Icon name="chart"/><span className="nav-label">Research evaluations</span></Link><Link aria-label="Legacy history" title="Legacy history" href="/demo/legacy"><Icon name="help"/><span className="nav-label">Legacy history</span></Link></>}{accountNavigation.filter(item=>!simulation||item.href!=="/favorites").map(item=><Link key={item.href} href={item.href} title={item.label} aria-label={item.label} aria-current={path===item.href||path.startsWith(item.href+"/")?"page":undefined}><Icon name={item.icon}/><span className="nav-label">{item.label}</span></Link>)}</nav><p className="sidebar-notice">A clearer view.<br/>Research, not treatment advice.</p></div>
    </aside>
    <div className="app-body"><header className="app-header"><div className="header-location"><span className="mobile-brand"><Brand/></span><span className="desktop-location">{simulation?"Virtual research":"Your space"} <span aria-hidden="true">/</span> <strong>{routeTitle(path)}</strong></span></div><div className="header-actions">{session&&<button className="button compact header-add" onClick={()=>setQuickAdd(true)}><Icon name="plus"/><span>{addLabel}</span></button>}{session?<><Link className="icon-button" href="/notifications" aria-label="Notifications"><Icon name="bell"/></Link><Link className="account-button" href="/profile" aria-label="Profile and settings"><Icon name="profile"/></Link><SignOutButton/></>:<Link className="button secondary compact" href="/auth/sign-in">Sign in</Link>}</div></header>
      <main id="app-main" className="app-main" tabIndex={-1}>{simulation&&<section className="workspace-strip" aria-label="Virtual simulation workspace"><div><strong><span className="status-dot"/> Virtual simulation</strong><p className="small muted">{source?`Session ${source.id.slice(0,8)} · Virtual clock: ${formatAccountTime(source.clock_at,account?.preferences.timezone??"UTC")}`:"Synthetic research data with an independent virtual clock. Select or prepare a session."}</p></div><Link className="button secondary compact" href="/home" onClick={exit}>Exit simulation</Link></section>}{children}<footer className="app-footer"><span>Made for understanding. Research and education only.</span><span><Link href="/privacy">Privacy</Link><Link href="/help">Help</Link></span></footer></main>
    </div>
    <nav className="mobile-navigation" aria-label="Mobile navigation">{nav.map(item=><Link key={item.href} href={item.href} title={item.label} aria-label={item.label} aria-current={active===item.href?"page":undefined}><Icon name={item.icon}/><span>{item.label}</span></Link>)}</nav>
    {session&&<button className="floating-add" type="button" aria-label={simulation?"Add a simulation meal":"Add a meal"} onClick={()=>setQuickAdd(true)}><Icon name="plus"/></button>}
    {quickAdd&&(simulation&&!source?<AdaptiveDialog open title="Choose a simulation session" onClose={()=>setQuickAdd(false)}><p>Simulation meals need an owned session and its virtual clock.</p><div className="intro-actions"><Link className="button" href="/demo" onClick={()=>setQuickAdd(false)}>Prepare simulation</Link><Link className="button secondary" href="/demo/sessions" onClick={()=>setQuickAdd(false)}>Saved sessions</Link></div></AdaptiveDialog>:status?.ui_refresh_enabled?<QuickAddMeal open onClose={()=>setQuickAdd(false)}/>:<AdaptiveDialog open title="How would you like to add a meal?" onClose={()=>setQuickAdd(false)}><Link className="button" href={simulation?"/demo/meals/new":"/meals/new"} onClick={()=>setQuickAdd(false)}>Search or enter food</Link>{!simulation&&<div className="intro-actions"><Link href="/scan" onClick={()=>setQuickAdd(false)}>Scan a barcode</Link><Link href="/recipes/analyze" onClick={()=>setQuickAdd(false)}>Enter a recipe</Link></div>}</AdaptiveDialog>)}
  </div>;
}
