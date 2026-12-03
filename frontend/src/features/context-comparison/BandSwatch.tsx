import { useId } from "react";
import { levels, type Level } from "./contracts";
import { contextColors, patterns } from "./comparison-visuals";

export function BandPattern({ context, id }: { context: Level; id: string }) {
  const { color } = contextColors[context];
  return <pattern id={id} patternUnits="userSpaceOnUse" width="16" height="16">
    {context === "C0" && <path d="M-4 4 L4 -4 M0 16 L16 0 M12 20 L20 12" fill="none" stroke={color} strokeWidth="1.2" />}
    {context === "C1" && <path d="M-4 12 L4 20 M0 0 L16 16 M12 -4 L20 4" fill="none" stroke={color} strokeWidth="1.2" />}
    {context === "C2" && <><circle cx="4" cy="4" r="1.2" fill={color} /><circle cx="12" cy="12" r="1.2" fill={color} /></>}
    {context === "C3" && <path d="M0 4 H16 M0 12 H16" fill="none" stroke={color} strokeWidth="1.2" />}
  </pattern>;
}

export function BandSwatch({ context }: { context: Level }) {
  const id = useId(), color = contextColors[context].color;
  return <svg className="band-swatch" width="48" height="24" viewBox="0 0 48 24" aria-hidden="true">
    <defs><BandPattern context={context} id={id} /></defs>
    <rect x="1" y="1" width="46" height="22" rx="3" fill={color} fillOpacity="0.16" />
    <rect x="1" y="1" width="46" height="22" rx="3" fill={`url(#${id})`} fillOpacity="0.65" />
    <line x1="2" x2="46" y1="12" y2="12" stroke={color} strokeWidth="2.5" strokeDasharray={patterns[levels.indexOf(context)]} />
  </svg>;
}
