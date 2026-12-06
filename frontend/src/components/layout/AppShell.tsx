"use client";
import type { ReactNode } from "react";
import { UiRefreshProvider } from "../../lib/ui-refresh";
import { AppFrame } from "./AppFrame";
export { Brand } from "./AppFrame";
export function AppShell({children}:{children:ReactNode}) {
  return <UiRefreshProvider><AppFrame>{children}</AppFrame></UiRefreshProvider>;
}
