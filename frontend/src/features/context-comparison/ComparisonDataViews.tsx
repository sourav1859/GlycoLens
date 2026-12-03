import { useId, useState, useSyncExternalStore } from "react";
import { formatAccountTime } from "../../lib/account-time";
import { type Variant } from "./contracts";
import { checkpoints, differenceAt, displayValue, horizons, matrixColor, pointAt, predictionSummary } from "./comparison-visuals";

function subscribeNarrow(change: () => void) {
  const media = window.matchMedia?.("(max-width: 700px)");
  media?.addEventListener("change", change);
  return () => media?.removeEventListener("change", change);
}
const narrowSnapshot = () => window.matchMedia?.("(max-width: 700px)").matches ?? false;
const wideServer = () => false;
type Props = { rows: Variant[]; baseline?: Variant; selected: number; onSelect: (m: number) => void; time: (m: number) => string };

export function ComparisonMatrix({ rows, baseline, selected, onSelect }: Props) {
  const [mode, setMode] = useState("absolute"), [all, setAll] = useState(false), [page, setPage] = useState(0);
  const narrow = useSyncExternalStore(subscribeNarrow, narrowSnapshot, wideServer);
  const delta = mode === "difference";
  const valueAt = (v: Variant, m: number) => delta ? differenceAt(v, baseline, m) : pointAt(v, m)?.q50_mg_dl ?? null;
  const values = rows.flatMap(v => horizons.flatMap(m => { const n = valueAt(v, m); return n === null ? [] : [n]; }));
  const extent = Math.max(...values.map(Math.abs), 0);
  const high = values.length ? Math.max(...values) : 0, low = values.length ? Math.min(...values) : 0;
  const minutes = !all ? checkpoints : narrow ? horizons.slice(page * 6, page * 6 + 6) : horizons;
  return <>
    <div className="visual-controls"><label>Matrix values<select value={mode} onChange={e => setMode(e.target.value)}><option value="absolute">Absolute prediction</option><option value="difference" disabled={!baseline}>Difference from C0</option></select></label><label>Matrix horizons<select value={all ? "all" : "checkpoints"} onChange={e => { setAll(e.target.value === "all"); setPage(0); }}><option value="checkpoints">Selected checkpoints</option><option value="all">All 24 readings</option></select></label></div>
    <p className="small">{all ? narrow ? `Showing readings ${page * 6 + 1}–${page * 6 + 6} of 24 (+${minutes[0]} to +${minutes.at(-1)} min).` : "All 24 saved readings (+5 to +120 min)." : "Four exact saved checkpoints: +30, +60, +90, +120 min; not averages."} {delta ? `Difference scale: ${displayValue(-extent)} to +${displayValue(extent)} mg/dL, centered at zero. Higher/lower predictions do not mean better/worse accuracy.` : `Prediction color scale: ${displayValue(low)} to ${displayValue(high)} mg/dL.`} Scale adapts to displayed contexts across the full horizon, not the window.</p>
    {all && narrow && <div className="visual-actions"><button className="button secondary" disabled={page === 0} onClick={() => setPage(n => n - 1)}>Previous readings</button><button className="button secondary" disabled={page === 3} onClick={() => setPage(n => n + 1)}>Next readings</button></div>}
    <div className="comparison-table-scroll"><table className={`prediction-matrix ${all ? "all-readings" : ""}`}><caption>{all ? "Saved reading matrix" : "Saved checkpoint matrix"} · {delta ? "difference from C0" : "median mg/dL"}</caption><thead><tr><th scope="col">Context</th>{minutes.map(m => <th key={m} scope="col">+{m}</th>)}</tr></thead><tbody>{rows.map(v => <tr key={v.id}><th scope="row">{v.definition.context}</th>{minutes.map(m => {
      const value = valueAt(v, m);
      return <td key={m} style={{ background: matrixColor(value, delta ? extent : high, delta, low) }}><button className="matrix-cell" aria-pressed={selected === m} aria-label={`${v.definition.context}, +${m} minutes, ${value === null ? "Not available" : `${value} mg/dL${delta ? " difference from C0" : ""}`}`} onClick={() => onSelect(m)} onFocus={() => onSelect(m)}>{value === null ? "N/A" : displayValue(value, delta)}</button></td>;
    })}</tr>)}</tbody></table></div>
  </>;
}
export function ComparisonValues({ rows, time, onSelect }: Props) {
  return <div className="comparison-table-scroll"><table><caption>All saved median values · mg/dL · account times · individual bounds in selected-point inspector</caption><thead><tr><th scope="col">Horizon / account time</th>{rows.map(v => <th scope="col" key={v.id}>{v.definition.context}</th>)}</tr></thead><tbody>{horizons.map(m => <tr key={m}><th scope="row"><button className="matrix-cell" onClick={() => onSelect(m)}>+{m} min</button><span className="small">{time(m)}</span></th>{rows.map(v => <td key={v.id}>{displayValue(pointAt(v, m)?.q50_mg_dl ?? null)}</td>)}</tr>)}</tbody></table></div>;
}
export function ComparisonInspector({ rows, baseline, selected, onSelect, time }: Props) {
  const id = useId();
  return <section className="point-inspector" aria-label="Selected forecast point">
    <label htmlFor={id}>Selected horizon: +{selected} minutes</label><input id={id} type="range" min="5" max="120" step="5" value={selected} onChange={e => onSelect(Number(e.target.value))} />
    <p className="small" role="status">+{selected} minutes · {time(selected)}</p>
    <details><summary>Exact selected values and individual intervals</summary><div className="comparison-table-scroll"><table><caption>Unrounded saved values · mg/dL · baseline C0{baseline && !rows.some(v => v.id === baseline.id) ? " (curve hidden)" : ""}</caption><thead><tr><th scope="col">Context</th><th scope="col">Median</th><th scope="col">Lower</th><th scope="col">Upper</th><th scope="col">Difference from C0</th></tr></thead><tbody>{rows.map(v => { const p = pointAt(v, selected); return <tr key={v.id}><th scope="row">{v.definition.context}</th><td>{p?.q50_mg_dl ?? "Not available"}</td><td>{p?.q10_mg_dl ?? "Not available"}</td><td>{p?.q90_mg_dl ?? "Not available"}</td><td>{differenceAt(v, baseline, selected) ?? "Not available"}</td></tr>; })}</tbody></table></div><p className="small">Individual intervals retain their original model meaning; coverage is not established for this scenario. These are not intervals for differences.</p></details>
  </section>;
}
export function DifferenceSummary({ rows, baseline }: { rows: Variant[]; baseline?: Variant }) {
  return <div className="comparison-table-scroll"><table><caption>Prediction differences from C0 · full +5 to +120 min · not accuracy errors</caption><thead><tr><th scope="col">Context</th><th scope="col">Maximum absolute difference</th><th scope="col">Mean absolute difference</th><th scope="col">Paired points</th></tr></thead><tbody>{rows.map(v => { const s = predictionSummary(v, baseline); return <tr key={v.id}><th scope="row">{v.definition.context}</th><td>{s ? `${displayValue(s.max)} mg/dL at +${s.minute} min` : "Not available"}</td><td>{s ? `${displayValue(s.mean)} mg/dL` : "Not available"}</td><td>{s?.count ?? 0}</td></tr>; })}</tbody></table></div>;
}
export const forecastTime = (origin: string, zone: string) => (minute: number) =>
  formatAccountTime(new Date(Date.parse(origin) + minute * 60000).toISOString(), zone);
