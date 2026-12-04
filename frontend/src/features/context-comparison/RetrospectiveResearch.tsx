import Link from "next/link";
import data from "./uom-retrospective-results.json";
import { contextColors } from "./comparison-visuals";

const colors = [contextColors.C0.color, contextColors.C1.color, contextColors.C2.color, contextColors.C3.color];
const contexts = ["C0 · Glucose only", "C1 · Add recorded insulin", "C2 · Add carbohydrates", "C3 · Add protein, fat and fibre"];
type RunName = keyof typeof data.runs;
const number = (n: number | null | undefined) => n == null ? "Unavailable" : n.toFixed(2);
const percent = (n: number | null | undefined) => n == null ? "Unavailable" : `${(n * 100).toFixed(1)}%`;
const models = ["chronos", "lightgbm"] as const;

export function RetrospectiveResearch() {
  const baseline = data.runs.persistence.metrics.mae;
  return <section className="surface" aria-label="Retrospective Manchester evidence">
    <p className="notice-panel"><strong>Exploratory retrospective evaluation.</strong> These Manchester/T1D-UOM outcomes were used in earlier project work. This is a new participant-separated analysis of reused data, not fresh independent confirmation, personal meal accuracy or Dexcom validation. New fold models are research artifacts and are not enabled in app forecasting.</p>
    <h2>What was evaluated</h2>
    <Link className="button secondary" href="/demo/research-results/retrospective/missing-inputs">View missing-input evaluation</Link>
    <p>{data.subjects} participants · {data.meals} sampled meal windows from {data.eligible_meals} eligible windows · three outer evaluation folds. All models use the same two-hour glucose history and forecast the following two hours at five-minute intervals. C1–C3 use up to six hours of recorded insulin context.</p>
    <p>Chronos weights stay frozen. Four LightGBM profiles are trained separately for C0–C3 in each fold; they are different from the app’s frozen event-model diagnostic. Each fold separates fitting/tuning, calibration and evaluation participants. Eligible calibration subjects contribute one hash-selected meal each.</p>
    <div className="table-scroll"><table><caption>Actual participant roles within each outer fold; roles can change between folds</caption><thead><tr><th scope="col">Fold</th><th scope="col">Fit / inner tune</th><th scope="col">Calibration</th><th scope="col">Evaluation</th><th scope="col">Evaluation meals</th></tr></thead><tbody>{data.folds.map(f => <tr key={f.fold}><th scope="row">{f.fold + 1}</th><td>{f.fit_subjects}</td><td>{f.calibration_subjects}</td><td>{f.test_subjects}</td><td>{f.test_meals}</td></tr>)}</tbody></table></div>
    <p>Persistence repeats the last glucose value: MAE <strong>{number(baseline)} mg/dL</strong>. Lower MAE is better. Metrics average meals within each participant and then participants, so prolific loggers do not dominate. Every option’s successes and failures are shown below.</p>
    {models.map(model => {
      const rows = contexts.map((label, i) => ({ label, key: `${model}_C${i}` as RunName, color: colors[i] }));
      const max = Math.max(1, baseline ?? 0, ...rows.map(r => data.runs[r.key].metrics.mae ?? 0)) * 1.1;
      return <section key={model} aria-labelledby={`retrospective-${model}`}>
        <h2 id={`retrospective-${model}`}>{model === "chronos" ? "Frozen Chronos" : "Separately trained LightGBM profiles"}</h2>
        <svg viewBox="0 0 640 205" role="img" aria-labelledby={`${model}-chart-title ${model}-chart-desc`} style={{width:"100%", maxWidth:800, minHeight:170}}>
          <title id={`${model}-chart-title`}>{model === "chronos" ? "Chronos" : "LightGBM"} mean absolute error by context</title>
          <desc id={`${model}-chart-desc`}>Bars start at zero. The dashed vertical line is persistence. Exact numbers, horizon errors and failures follow in the table.</desc>
          {baseline != null && <line x1={215+baseline/max*350} x2={215+baseline/max*350} y1="8" y2="173" stroke="#495d57" strokeDasharray="5 4"/>}
          {rows.map((r,i) => <g key={r.key}><text x="4" y={30+i*43} fontSize="13">C{i}</text><rect x="215" y={13+i*43} width={(data.runs[r.key].metrics.mae ?? 0)/max*350} height="23" fill={r.color}/><text x="55" y={30+i*43} fontSize="14">{number(data.runs[r.key].metrics.mae)} mg/dL</text></g>)}
          <text x="215" y="200" fontSize="13">0 · MAE (mg/dL); dashed line = persistence</text>
        </svg>
        <div className="table-scroll"><table><caption>{model === "chronos" ? "Chronos" : "LightGBM"} participant-average errors; mg/dL except within ±10</caption><thead><tr><th scope="col">Context</th><th scope="col">MAE</th><th scope="col">RMSE</th><th scope="col">Error at 30 min</th><th scope="col">60 min</th><th scope="col">120 min</th><th scope="col">Within ±10</th><th scope="col">Saved / failed</th></tr></thead><tbody>{rows.map(r => {const v=data.runs[r.key]; return <tr key={r.key}><th scope="row" style={{color:r.color}}>{r.label}</th><td>{number(v.metrics.mae)}</td><td>{number(v.metrics.rmse)}</td><td>{number(v.metrics.absolute_error_30)}</td><td>{number(v.metrics.absolute_error_60)}</td><td>{number(v.metrics.absolute_error_120)}</td><td>{percent(v.metrics.within_10)}</td><td>{v.success_count} / {v.failure_count}</td></tr>;})}</tbody></table></div>
        <p>{model === "chronos" ? "Chronos intervals below are its native q10–q90 estimates." : "LightGBM intervals use separate calibration participants. Marginal bands and the separate max-curve band use different calibration scores."} Coverage is an observed frequency, not a confidence score for your meal.</p>
        <div className="table-scroll"><table><caption>{model === "chronos" ? "Chronos" : "LightGBM"} interval evaluation; unavailable intervals are not counted as successes</caption><thead><tr><th scope="col">Context</th><th scope="col">Scored meals</th><th scope="col">Point coverage</th><th scope="col">Mean width mg/dL</th><th scope="col">Whole curve in marginal bands</th><th scope="col">Separate max-curve band coverage</th><th scope="col">Max-curve width mg/dL</th></tr></thead><tbody>{rows.map(r=>{const v=data.intervals[r.key];return <tr key={r.key}><th scope="row">C{rows.indexOf(r)}</th><td>{v.scored_events}</td><td>{percent(v.metrics.point_coverage)}</td><td>{number(v.metrics.mean_width)}</td><td>{percent(v.metrics.whole_curve_coverage)}</td><td>{percent(v.metrics.max_curve_band_coverage)}</td><td>{number(v.metrics.max_curve_band_width)}</td></tr>;})}</tbody></table></div>
      </section>;
    })}
    <h2>Did adding context reduce error?</h2>
    <p>Negative deltas favour the added input. These six participant-level bootstrap contrasts use a simultaneous family interval. They describe this reused cohort; they do not establish causal meal effects or confirmed superiority.</p>
    <div className="table-scroll"><table><caption>Added-context MAE minus preceding-context MAE, mg/dL</caption><thead><tr><th scope="col">Experiment</th><th scope="col">Change</th><th scope="col">Family 95% interval</th><th scope="col">Paired meals / participants</th></tr></thead><tbody>{Object.entries(data.paired).map(([key,v])=><tr key={key}><th scope="row">{key.replaceAll("_", " ")}</th><td>{number(v.macro_mae_delta)}</td><td>{v.simultaneous_family_95_ci?.map(number).join(" to ") ?? "Unavailable"}</td><td>{v.paired_scored_events} / {v.subjects}</td></tr>)}</tbody></table></div>
    <h2>Limits and reproducibility</h2>
    <ul><li>The sample is small and previously examined. Nested cross-validation cannot undo earlier data reuse or rule out unknown identity aliases.</li><li>Four calibration participants per fold provide weak coverage evidence; nominal 80% is not a guarantee. Whole-curve coverage is distinct from individual-point coverage.</li><li>Targets are resampled references, with limited interpolation. Meal availability and exclusion of later meals are retrospective assumptions. Source timestamps have no verified timezone, so this page reports relative horizons.</li><li>Missing insulin records are not zero doses. Basal values keep their source type and ambiguous rate/dose units; they are not converted to delivered insulin. Calories, clock and activity are not predictors.</li><li>These results do not validate your saved snack, recommend insulin or qualify Dexcom C1–C3.</li></ul>
    <details><summary>Exclusions and frozen protocol</summary><ul>{Object.entries(data.exclusions).map(([reason,count])=><li key={reason}>{reason}: {count}</li>)}</ul><p>{data.quarantined_subjects} subjects quarantined by the frozen exact-trajectory rule. Runtime: {number(data.wall_seconds/60)} minutes. Sampled process RSS: {number(data.sampled_peak_process_rss_bytes/1024**3)} GiB; this is not continuously measured peak memory.</p><p>Protocol SHA-256: <code style={{overflowWrap:"anywhere"}}>{data.protocol_sha256}</code></p></details>
    <p><a className="button secondary" href="https://github.com/sourav1859/GlycoLens/blob/main/docs/reports/uom-retrospective-context-study-2026-12-04.md">Read methods and full findings</a></p>
    <Link className="button secondary" href="/demo/research-results">Historical research results</Link>{" "}<Link className="button secondary" href="/demo/context-comparisons">Saved input comparisons</Link>
  </section>;
}
