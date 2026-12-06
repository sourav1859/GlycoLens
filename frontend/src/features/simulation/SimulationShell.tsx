"use client";
import type { ReactNode } from "react";
import { AppFrame } from "../../components/layout/AppFrame";
import { UiRefreshProvider } from "../../lib/ui-refresh";
import Link from "next/link";
import { useWorkspace } from "./Workspace";
import { SignOutButton } from "../auth/SignOutButton";
export function SimulationShell({children}:{children:ReactNode}) {
  const {exit}=useWorkspace();
  if(process.env.NEXT_PUBLIC_UNIFIED_FORECASTS_ENABLED==="false")return <main className="public-main"><section className="surface simulation-banner"><div className="surface-heading"><strong>Virtual simulation</strong><Link className="button secondary" href="/home" onClick={exit}>Exit simulation</Link></div><nav className="intro-actions" aria-label="Simulation navigation">{[["/demo","Run simulation"],["/demo/sessions","Saved sessions"],["/demo/meals","Simulation meals"],["/demo/search","Search catalog"],["/demo/favorites","Favorites"],["/demo/forecasts","Simulation forecasts"],["/demo/context-comparisons","Input comparisons"],["/demo/legacy","Legacy history"]].map(([href,label])=><Link href={href} key={href}>{label}</Link>)}<SignOutButton/></nav></section>{children}</main>;
  return <UiRefreshProvider><AppFrame simulation>{children}</AppFrame></UiRefreshProvider>;
}
