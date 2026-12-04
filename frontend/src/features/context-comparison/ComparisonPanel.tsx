import { useState, type FormEvent } from "react";
import { formatAccountTime } from "../../lib/account-time";
import { contextLabels, levels, type Variant } from "./contracts";
import { boundTime, colorFor, contextColors, differenceAt, displayValue, fitValues, horizons,
  panelProblem, patterns, pointAt, zoomTime, type Domain } from "./comparison-visuals";
import { ComparisonPlot } from "./ComparisonPlot";
import { BandSwatch } from "./BandSwatch";
import { ComparisonInspector, ComparisonMatrix, ComparisonValues, DifferenceSummary, forecastTime } from "./ComparisonDataViews";

type View = "Curves" | "Differences" | "Matrix" | "Values";
export function ComparisonPanel({ rows, zone }: { rows: Variant[]; zone: string }) {
  const [view, setView] = useState<View>("Curves"), [hidden, setHidden] = useState<string[]>([]);
  const [overview, setOverview] = useState(false), [windowRange, setWindowRange] = useState<Domain>([5, 120]);
  const [manualY, setManualY] = useState<Domain | null>(null), [axis, setAxis] = useState("both");
  const [selected, setSelected] = useState(5), [error, setError] = useState("");
  const [bandMode, setBandMode] = useState("hidden"), [enabledBands, setEnabledBands] = useState(rows.map(v => v.id));
  const [isolated, setIsolated] = useState<string | null>(null);
  const [singleBand, setSingleBand] = useState(rows.find(v => v.response)?.id ?? "");
  const good = rows.filter(v => v.response), first = good[0], problem = panelProblem(rows);
  if (problem) return <p role="alert">{problem}</p>;
  if (!first) return null;
  const origin = first.response!.origin;
  const modelName = first.definition.option === "chronos" ? "Chronos" : "LightGBM diagnostic";
  const baseline = rows.find(v => v.definition.context === "C0" && v.response);
  const visible = good.filter(v => !hidden.includes(v.id)), shownRows = rows.filter(v => !hidden.includes(v.id));
  const activeSingle = visible.some(v => v.id === singleBand) ? singleBand : "";
  const history = first.response!.history.slice(-24).map(p => ({ minute: (Date.parse(p.at) - Date.parse(origin)) / 60000, value: p.value }));
  const support: Domain = overview && view === "Curves" ? [history[0].minute, 120] : [5, 120];
  const bands = view !== "Curves" || bandMode === "hidden" ? [] : visible.filter(v =>
    bandMode === "single" ? v.id === activeSingle : isolated ? v.id === isolated : enabledBands.includes(v.id));
  const deltas = view === "Differences";
  const forecastValues = visible.flatMap(v => v.response!.forecast.filter(p => p.minute >= windowRange[0] && p.minute <= windowRange[1])
    .flatMap(p => deltas ? [differenceAt(v, baseline, p.minute)!] : [p.q50_mg_dl]));
  const bandValues = bands.flatMap(v => v.response!.forecast.filter(p => p.minute >= windowRange[0] && p.minute <= windowRange[1]).flatMap(p => [p.q10_mg_dl, p.q90_mg_dl]));
  const historyValues = overview && !deltas ? history.filter(p => p.minute >= windowRange[0] && p.minute <= windowRange[1]).map(p => p.value) : [];
  const yDomain = manualY ?? fitValues([...forecastValues, ...bandValues, ...historyValues], deltas);
  const overlap = visible.some((v, i) => visible.slice(i + 1).some(other => v.response!.forecast.every(p =>
    Math.abs(p.q50_mg_dl - pointAt(other, p.minute)!.q50_mg_dl) <= 0.001)));
  const clipping = [...forecastValues, ...bandValues, ...historyValues].some(value => value < yDomain[0] || value > yDomain[1]);
  const time = forecastTime(origin, zone);
  const selectMinute = (minute: number) => {
    const available = horizons.filter(m => m >= windowRange[0] && m <= windowRange[1]);
    const candidates = available.length ? available : horizons;
    setSelected(candidates.reduce((a, b) => Math.abs(b - minute) < Math.abs(a - minute) ? b : a));
  };
  const changeWindow = (domain: Domain) => {
    const bounded = boundTime(domain, support); setWindowRange(bounded);
    const available = horizons.filter(m => m >= bounded[0] && m <= bounded[1]);
    if (available.length) setSelected(old => Math.max(available[0], Math.min(available.at(-1)!, old)));
    setError("");
  };
  const chooseView = (next: View) => {
    setView(next); setManualY(null); setWindowRange([5, 120]); setOverview(false); setError("");
  };
  const zoom = (factor: number) => {
    if (axis !== "glucose") changeWindow(zoomTime(windowRange, factor, support));
    if (axis !== "time") {
      const center = yDomain[0] + (yDomain[1] - yDomain[0]) / 2;
      const half = Math.max(Number.EPSILON * Math.max(1, Math.abs(center)) * 8, Math.min(1e6, Math.max(1e-6, (yDomain[1] - yDomain[0]) * factor / 2)));
      setManualY([center - half, center + half]);
    }
  };
  const fit = () => { setOverview(false); setWindowRange([5, 120]); setManualY(null); setError(""); };
  const pan = (direction: number) => {
    if (axis !== "glucose") {
      const distance = Math.max(5, Math.round((windowRange[1] - windowRange[0]) / 10) * 5) * direction;
      const start = Math.max(support[0], Math.min(support[1] - (windowRange[1] - windowRange[0]), windowRange[0] + distance));
      changeWindow([start, start + windowRange[1] - windowRange[0]]);
    }
    if (axis !== "time") {
      const distance = (yDomain[1] - yDomain[0]) * 0.25 * direction;
      setManualY([yDomain[0] + distance, yDomain[1] + distance]);
    }
  };
  const applyRange = (event: FormEvent<HTMLFormElement>, kind: "time" | "glucose") => {
    event.preventDefault(); const data = new FormData(event.currentTarget);
    const start = Number(data.get("start")), end = Number(data.get("end"));
    if (!Number.isFinite(start) || !Number.isFinite(end) || !Number.isFinite(end - start) || end <= start ||
      end - start < Number.EPSILON * Math.max(1, Math.abs(start), Math.abs(end)) * 8 ||
      (kind === "time" && (start < support[0] || end > support[1] || end - start < 5 || start % 5 !== 0 || end % 5 !== 0))) {
      setError("Choose ordered finite limits; time limits must use saved five-minute boundaries with at least two points."); return;
    }
    if (kind === "time") changeWindow([start, end]); else { setManualY([start, end]); setError(""); }
  };
  const zoomed = manualY !== null || windowRange[0] !== support[0] || windowRange[1] !== support[1];
  const dataProps = { rows: shownRows, baseline, selected, onSelect: setSelected, time };
  return <section className="comparison-visuals" aria-label={`${modelName} comparison visualizations`}>
    <h4>{modelName} · {first.definition.identity.experiment.replaceAll("_", " ")}</h4>
    <p className="small">Forecast start: {formatAccountTime(origin, zone)}. Each curve covers the following two hours. Model history: {first.response!.history.length} readings. Panels with different history policies are separate experiments.</p>
    <div className="visual-tabs" role="group" aria-label="Comparison view">{(["Curves", "Differences", "Matrix", "Values"] as View[]).map(name =>
      <button key={name} className={`button ${view === name ? "" : "secondary"}`} aria-pressed={view === name} disabled={name === "Differences" && !baseline} onClick={() => chooseView(name)}>{name}</button>)}</div>
    {!baseline && <p className="notice-panel">C0 baseline unavailable. Differences cannot be calculated; missing predictions are not zero.</p>}
    <fieldset className="comparison-legend"><legend>Visible forecast curves</legend>{rows.map(v => <label className="filter-check" key={v.id}>
      <input type="checkbox" disabled={!v.response} checked={!!v.response && !hidden.includes(v.id)} onChange={() => setHidden(old => old.includes(v.id) ? old.filter(k => k !== v.id) : [...old, v.id])} />
      <span className="curve-key" style={{ color: colorFor(v) }}><svg width="32" height="12" aria-hidden="true"><line x1="0" x2="32" y1="6" y2="6" stroke="currentColor" strokeWidth="3" strokeDasharray={patterns[levels.indexOf(v.definition.context)]} /></svg>{contextLabels[v.definition.context]}{!v.response && " · Not available"}</span>
    </label>)}</fieldset>
    {overlap && <p className="small">Some curves overlap within 0.001 mg/dL (display tolerance). No separation has been added; this is not statistical equivalence.</p>}
    {!visible.length && <p role="status">Select a context to show its curve.</p>}
    {(view === "Curves" || view === "Differences") && <>
      <div className="visual-controls">
        {view === "Curves" && <label>Time focus<select value={overview ? "overview" : "forecast"} onChange={e => { const next = e.target.value === "overview"; setOverview(next); setWindowRange(next ? [history[0].minute, 120] : [5, 120]); }}><option value="forecast">Forecast only</option><option value="overview">Overview with earlier glucose</option></select></label>}
        <label>Zoom axis<select value={axis} onChange={e => setAxis(e.target.value)}><option value="both">Time and glucose</option><option value="time">Time only</option><option value="glucose">Glucose only</option></select></label>
      </div>
      <label className="filter-check"><input type="checkbox" checked={manualY !== null} onChange={e => setManualY(e.target.checked ? [...yDomain] : null)} />Keep glucose scale fixed</label>
      <div className="visual-actions"><button className="button secondary" onClick={() => zoom(0.5)}>Zoom in</button><button className="button secondary" onClick={() => zoom(2)}>Zoom out</button><button className="button secondary" onClick={fit}>Fit forecast</button><button className="button secondary" onClick={fit}>Reset view</button><button className="button secondary" onClick={() => pan(-1)}>Pan earlier / lower</button><button className="button secondary" onClick={() => pan(1)}>Pan later / higher</button></div>
      <p className="small" role="status" aria-label="Chart range">{zoomed ? "Zoomed view" : "Fitted view"} · Time {windowRange[0]} to +{windowRange[1]} min · {displayValue(yDomain[0])} to {displayValue(yDomain[1])} mg/dL. {manualY ? "Glucose limits stay fixed. Unlock the scale or choose Fit or Reset to fit again." : "Fit follows displayed curves and enabled bands."}</p>
      {view === "Curves" && <p className="small">Forecast values stay unchanged across band and time-focus views. Automatic scaling includes visible bands and earlier glucose, so the curves may look flatter or closer together. Keep the glucose scale fixed to compare their heights; Overview also compresses the forecast horizontally to make room for history.</p>}
      <details className="visual-ranges"><summary>Set exact axis limits</summary><div className="visual-controls">
        <form key={`time:${windowRange.join(":")}`} onSubmit={e => applyRange(e, "time")}><label>Time start (min)<input name="start" type="number" step="5" min={support[0]} max={support[1] - 5} defaultValue={windowRange[0]} required /></label><label>Time end (min)<input name="end" type="number" step="5" min={support[0] + 5} max={support[1]} defaultValue={windowRange[1]} required /></label><button className="button secondary">Apply time limits</button></form>
        <form key={`glucose:${yDomain.join(":")}`} onSubmit={e => applyRange(e, "glucose")}><label>Glucose lower (mg/dL)<input name="start" type="number" step="any" defaultValue={yDomain[0]} required /></label><label>Glucose upper (mg/dL)<input name="end" type="number" step="any" defaultValue={yDomain[1]} required /></label><button className="button secondary">Apply glucose limits</button></form>
      </div></details>
      {error && <p role="alert">{error}</p>}
      {view === "Curves" && <>
        <div className="visual-controls"><label>Uncertainty bands<select value={bandMode} onChange={e => { setBandMode(e.target.value); setIsolated(null); if (!singleBand || hidden.includes(singleBand)) setSingleBand(visible[0]?.id ?? ""); }}><option value="hidden">Hide bands</option><option value="single">One curve</option><option value="compare">Compare bands</option></select></label>{bandMode === "single" && <label>Band for curve<select value={activeSingle} onChange={e => setSingleBand(e.target.value)}><option value="">Choose a visible curve</option>{visible.map(v => <option key={v.id} value={v.id}>{contextLabels[v.definition.context]}</option>)}</select></label>}</div>
        {bandMode !== "hidden" && <fieldset className="band-choices band-color-key"><legend>Band controls</legend>{visible.map(v => <div key={v.id} className="band-color-card" style={{ borderLeftColor: colorFor(v) }}>
          <span className="band-color-heading"><BandSwatch context={v.definition.context} /><strong style={{ color: colorFor(v) }}>{v.definition.context} · {contextColors[v.definition.context].name}</strong></span>
          <span className="small">{contextColors[v.definition.context].texture}</span>
          {bandMode === "compare" && <label className="filter-check"><input type="checkbox" checked={enabledBands.includes(v.id)} onChange={() => { setIsolated(null); setEnabledBands(old => old.includes(v.id) ? old.filter(k => k !== v.id) : [...old, v.id]); }} />Show {v.definition.context} band</label>}
          <button className="button secondary" aria-pressed={bands.length === 1 && bands[0].id === v.id} style={{ color: colorFor(v), borderColor: colorFor(v) }} onClick={() => bandMode === "compare" ? setIsolated(v.id) : setSingleBand(v.id)}>Isolate {v.definition.context} band</button>
        </div>)}{bandMode === "compare" && isolated && <button className="button secondary" onClick={() => setIsolated(null)}>Show enabled bands</button>}</fieldset>}
        {bandMode !== "hidden" && <p className="small">{first.response!.interval_kind === "model_quantiles" ? "Chronos q10–q90 model estimates; coverage is not validated for this scenario." : "Legacy calibration bands; coverage has not been established for this withheld-input regime."} Context colors stay fixed across models and views. Match the shading, texture and outline to the color key; choose Isolate to see one context&apos;s band clearly. Overlapping colors still blend; darker areas do not mean greater confidence. {isolated && `Isolated band: ${rows.find(v => v.id === isolated)?.definition.context}.`}</p>}
      </>}
      {deltas && <p className="notice-panel">Higher or lower prediction relative to C0, in mg/dL. Zero means the same predicted median. These differences do not measure accuracy or meal effects. Individual intervals are available in the inspector; no uncertainty band for differences is established.</p>}
      {overview && <p className="small">Overview shows the last {history.length} history readings; the model received {first.response!.history.length}.</p>}
      {(selected < windowRange[0] || selected > windowRange[1]) && <p className="small">The selected forecast point is outside the visible time window. Use Fit forecast to show the full prediction horizon.</p>}
      {clipping && <p className="small" role="status">Some curve or interval values extend beyond the glucose limits and are clipped. Use Fit forecast to include them.</p>}
      {view === "Curves" && bandMode !== "hidden" && <div className="band-inline-key" role="group" aria-label="Band color key">{visible.map(v => <span key={v.id} className="band-inline-context"><BandSwatch context={v.definition.context} /><strong style={{ color: colorFor(v) }}>{v.definition.context} · {contextColors[v.definition.context].name}</strong></span>)}</div>}
      <ComparisonPlot visible={visible} bands={bands} baseline={baseline} modelName={modelName} history={history} overview={overview} deltas={deltas} windowRange={windowRange} yDomain={yDomain} selected={selected} onSelect={selectMinute} />
    </>}
    {view === "Matrix" && <ComparisonMatrix {...dataProps} />}
    {view === "Values" && <ComparisonValues {...dataProps} />}
    <ComparisonInspector {...dataProps} />
    {deltas && <DifferenceSummary rows={visible} baseline={baseline} />}
  </section>;
}
