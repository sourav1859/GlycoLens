import { useEffect, useId, useRef, useState } from "react";
import { levels, type Variant } from "./contracts";
import { colorFor, differenceAt, displayValue, patterns, pointAt, type Domain } from "./comparison-visuals";
import { BandPattern } from "./BandSwatch";

type Props = { visible: Variant[]; bands: Variant[]; baseline?: Variant; modelName: string;
  history: { minute: number; value: number }[]; overview: boolean; deltas: boolean;
  windowRange: Domain; yDomain: Domain; selected: number; onSelect: (minute: number) => void };

export function ComparisonPlot({ visible, bands, baseline, modelName, history, overview,
  deltas, windowRange, yDomain, selected, onSelect }: Props) {
  const id = useId();
  const svgRef = useRef<SVGSVGElement>(null), [width, setWidth] = useState(750);
  useEffect(() => {
    if (!svgRef.current || typeof ResizeObserver === "undefined") return;
    const observer = new ResizeObserver(entries => setWidth(Math.max(200, entries[0].contentRect.width)));
    observer.observe(svgRef.current.parentElement!); return () => observer.disconnect();
  }, []);
  const plotWidth = width - 110, right = width - 45;
  const x = (minute: number) => 65 + (minute - windowRange[0]) / (windowRange[1] - windowRange[0]) * plotWidth;
  const y = (value: number) => 25 + (yDomain[1] - value) / (yDomain[1] - yDomain[0]) * 250;
  const points = (row: Variant, field: "q10_mg_dl" | "q50_mg_dl" | "q90_mg_dl") => row.response!.forecast.map(p =>
    `${x(p.minute)},${y(deltas ? differenceAt(row, baseline, p.minute)! : p[field])}`).join(" ");
  const inspect = (element: SVGSVGElement, clientX: number) => {
    const box = element.getBoundingClientRect();
    if (box.width) onSelect(windowRange[0] + ((clientX - box.left) / box.width * width - 65) / plotWidth * (windowRange[1] - windowRange[0]));
  };
  return <div className="comparison-chart-scroll"><svg ref={svgRef} className="interactive-comparison" viewBox={`0 0 ${width} 330`} style={{ height: 330 }} role="img" aria-labelledby={`${id}-title ${id}-desc`}
    onPointerMove={e => inspect(e.currentTarget, e.clientX)} onPointerDown={e => inspect(e.currentTarget, e.clientX)}>
    <title id={`${id}-title`}>{modelName} · {deltas ? "Prediction differences from C0" : "Glucose history and selected C0–C3 research forecasts"}</title>
    <desc id={`${id}-desc`}>Saved five-minute predictions. Use zoom buttons and the selected-horizon control for keyboard or touch inspection. Exact values are in Values. Shading is each curve&apos;s individual model interval.</desc>
    <defs><clipPath id={`${id}-clip`}><rect x="65" y="25" width={plotWidth} height="250" /></clipPath>{bands.map(v => <BandPattern key={v.id} context={v.definition.context} id={`${id}-${v.definition.context}`} />)}</defs>
    {[0, 1, 2, 3, 4].map(i => { const value = yDomain[0] + (yDomain[1] - yDomain[0]) * i / 4; return <g key={i}><line x1="65" x2={right} y1={y(value)} y2={y(value)} stroke="#d8e4df" /><text x="3" y={y(value) + 4} fontSize="12">{displayValue(value, deltas)}</text></g>; })}
    <text x="3" y="14" fontSize="12">{deltas ? "Δ mg/dL" : "mg/dL"}</text>
    <g clipPath={`url(#${id}-clip)`}>
      {deltas && <line x1="65" x2={right} y1={y(0)} y2={y(0)} stroke="#54665f" strokeDasharray="4 3" />}
      {overview && <line x1={x(0)} x2={x(0)} y1="25" y2="275" stroke="#647b73" strokeDasharray="3 3" />}
      {bands.map(v => {
        const shape = points(v, "q10_mg_dl") + " " + v.response!.forecast.slice().reverse().map(p => `${x(p.minute)},${y(p.q90_mg_dl)}`).join(" ");
        return <g key={v.id} className="interval-layer"><polygon data-band={v.definition.context} points={shape} fill={colorFor(v)} fillOpacity={bands.length === 1 ? 0.18 : 0.1} /><polygon data-band-pattern={v.definition.context} points={shape} fill={`url(#${id}-${v.definition.context})`} fillOpacity="0.5" />{(["q10_mg_dl", "q90_mg_dl"] as const).map(field => <polyline key={field} points={points(v, field)} fill="none" stroke={colorFor(v)} strokeWidth="1.5" strokeDasharray={patterns[levels.indexOf(v.definition.context)] ?? "1 3"} />)}</g>;
      })}
      {overview && <polyline points={history.map(p => `${x(p.minute)},${y(p.value)}`).join(" ")} fill="none" stroke="#54665f" strokeWidth="2" strokeDasharray="3 3" />}
      {visible.map(v => <polyline key={v.id} data-context={v.definition.context} points={points(v, "q50_mg_dl")} fill="none" stroke={colorFor(v)} strokeWidth="2.5" strokeDasharray={patterns[levels.indexOf(v.definition.context)]} />)}
      <line x1={x(selected)} x2={x(selected)} y1="25" y2="275" stroke="#54665f" strokeDasharray="2 3" />
      {visible.map(v => { const p = pointAt(v, selected), value = deltas ? differenceAt(v, baseline, selected) : p?.q50_mg_dl; return value == null ? null : <circle key={v.id} cx={x(selected)} cy={y(value)} r="3" fill="white" stroke={colorFor(v)} strokeWidth="2" />; })}
    </g>
    {[...new Set(width < 400 ? [windowRange[0], windowRange[1]] : [windowRange[0], Math.round((windowRange[0] + windowRange[1]) / 10) * 5, windowRange[1]])].map(minute => <text key={minute} x={x(minute)} y="301" textAnchor={minute === windowRange[0] ? "start" : minute === windowRange[1] ? "end" : "middle"} fontSize="12">{minute > 0 ? "+" : ""}{minute} min</text>)}
  </svg></div>;
}
