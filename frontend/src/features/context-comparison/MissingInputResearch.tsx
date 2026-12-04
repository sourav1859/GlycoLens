"use client";

import Link from "next/link";
import { useId, useState } from "react";
import data from "./uom-missingness-results.json";
import { contextColors } from "./comparison-visuals";

const regimes = [
  ["observed", "Recorded context"], ["insulin_absent", "Insulin absent"],
  ["insulin_delay30", "Recent insulin delayed"], ["insulin_sparse50", "Sparse insulin"],
  ["carbs_absent", "Carbs absent"], ["noncarb_absent", "Protein, fat and fibre absent"],
  ["nutrition_absent", "All meal nutrients absent"], ["delay30_nutrition_absent", "Delayed insulin + nutrients absent"],
] as const;
type Model = "chronos" | "lightgbm";
type Level = "C0" | "C1" | "C2" | "C3";
const labels = {C0:"Glucose only", C1:"Add recorded insulin", C2:"Add carbohydrates", C3:"Add protein, fat and fibre"};
const number = (n:number|null|undefined) => n == null ? "Unavailable" : n.toFixed(2);
const percent = (n:number|null|undefined) => n == null ? "Unavailable" : `${(n*100).toFixed(1)}%`;

export function MissingInputResearch() {
  const [model,setModel] = useState<Model>("chronos");
  const [level,setLevel] = useState<Level>("C3");
  const id=useId();
  const rows=regimes.map(([regime,label])=>{
    const key=`${model}_${level}_${regime}`;
    return {regime,label,run:data.runs[key as keyof typeof data.runs],
      contrast:regime === "observed" ? undefined : data.paired[key as keyof typeof data.paired],
      effect:data.effects[`${level}_${regime}` as keyof typeof data.effects]};
  });
  const max=Math.max(1,...rows.map(r=>r.run.mae ?? 0));
  return <section className="surface" aria-label="Missing-input research evidence">
    <p className="notice-panel"><strong>Retrospective artificial missing-input study.</strong> Same {data.meals} meals / {data.subjects} previously used participants, eight availability conditions and frozen models. These findings do not establish personal meal accuracy, independent validation or Dexcom C1–C3 support.</p>
    <p>Missing records are unknown, not recorded zero. Recent insulin delayed means hiding records from the final 30 minutes; event times are not shifted. Sparse insulin hides approximately half of observations by a value-independent hash. Actual arrival delays and missingness patterns were not measured.</p>
    <div style={{display:"flex", flexWrap:"wrap", gap:"1rem", marginBlock:"1rem"}}>
      <label style={{flex:"1 1 240px"}} htmlFor={`${id}-model`}>Research model<select id={`${id}-model`} value={model} onChange={e=>setModel(e.target.value as Model)}><option value="chronos">Chronos · frozen checkpoint</option><option value="lightgbm">LightGBM · frozen retrospective fold profiles</option></select></label>
      <label style={{flex:"1 1 240px"}} htmlFor={`${id}-context`}>Input context<select id={`${id}-context`} value={level} onChange={e=>setLevel(e.target.value as Level)}>{Object.entries(labels).map(([key,label])=><option key={key} value={key}>{key} · {label}</option>)}</select></label>
    </div>
    <p aria-live="polite">Showing {model === "chronos" ? "Chronos" : "LightGBM"} · {level} · {labels[level]}. Lower MAE means smaller average error. Compare conditions within this model and context.</p>
    {level === "C0" && <p className="notice-panel">C0 control: all conditions have identical glucose inputs and predictions. Insulin and nutrients are not C0 inputs.</p>}
    <h2>Average error under missing inputs</h2>
    <div role="img" aria-label={`${model} ${level} mean absolute error across availability conditions`}>
      {rows.map(r=><div key={r.regime} style={{marginBlock:"1rem"}}>
        <div style={{display:"flex",flexWrap:"wrap",justifyContent:"space-between",gap:".5rem"}}><span>{r.label}</span><strong>{number(r.run.mae)} mg/dL</strong></div>
        <div aria-hidden="true" style={{height:12,background:"#e7eeeb",borderRadius:4}}><div style={{height:"100%",width:`${(r.run.mae ?? 0)/max*100}%`,background:contextColors[level].color,borderRadius:4}}/></div>
      </div>)}
    </div>
    <p>Bars start at zero. Errors average meals within each participant, then participants. All attempted meals remain in failure counts; error/coverage scores use successful predictions. Paired deltas below use only meals scored in both conditions.</p>
    <div className="table-scroll"><table><caption>Selected model and context: errors, coverage and unchanged-calibration stress</caption><thead><tr><th scope="col">Condition</th><th scope="col">Affected meals</th><th scope="col">MAE mg/dL</th><th scope="col">Change from recorded</th><th scope="col">Point coverage</th><th scope="col">Whole curve in marginal bands</th><th scope="col">Mean width mg/dL</th><th scope="col">Saved / failed</th><th scope="col">Interval meals</th></tr></thead><tbody>{rows.map(r=><tr key={r.regime}><th scope="row">{r.label}</th><td>{r.effect.affected_meals} / {data.meals}</td><td>{number(r.run.mae)}</td><td>{r.contrast ? number(r.contrast.mae_delta) : "Reference"}</td><td>{percent(r.run.coverage)}</td><td>{percent(r.run.whole_curve_coverage)}</td><td>{number(r.run.mean_width)}</td><td>{r.run.successes} / {r.run.failures}</td><td>{r.run.interval_events}</td></tr>)}</tbody></table></div>
    <details><summary>Horizon errors and paired exploratory intervals</summary>
      <p>Errors at 30/60/120 minutes are absolute errors in mg/dL. Negative paired changes favour the missing-input condition on this cohort; they do not show that missing information is beneficial generally. The simultaneous bootstrap family contains 56 contrasts. No context/model is selected or retuned from these results.</p>
      <div className="table-scroll"><table><caption>Horizon errors and matched-cohort uncertainty</caption><thead><tr><th scope="col">Condition</th><th scope="col">30 min</th><th scope="col">60 min</th><th scope="col">120 min</th><th scope="col">MAE change family 95% interval</th><th scope="col">Paired meals / participants</th></tr></thead><tbody>{rows.map(r=><tr key={r.regime}><th scope="row">{r.label}</th><td>{number(r.run.error_30)}</td><td>{number(r.run.error_60)}</td><td>{number(r.run.error_120)}</td><td>{r.contrast?.family_95_ci?.map(number).join(" to ") ?? "Reference"}</td><td>{r.contrast ? `${r.contrast.paired_events} / ${r.contrast.paired_subjects}` : "Reference"}</td></tr>)}</tbody></table></div>
    </details>
    <h2>How to interpret coverage</h2>
    <p>{model === "chronos" ? "Chronos uses native q10–q90 estimates under each available input set." : "LightGBM retains the original recorded-context calibration radii. It is not recalibrated for missing inputs."} A nominal 80% band is not a coverage guarantee. Point coverage counts individual five-minute readings; whole-curve coverage requires all 24 readings to lie inside their marginal bands.</p>
    <p>The small reused cohort, four calibration participants per fold, resampled reference glucose, retrospective meal availability and ambiguous basal units still limit interpretation. C0–C3 here use the same two-hour CGM history and original participant roles. This study changes neither app models nor saved meal results.</p>
    <details><summary>Reproducibility and computation counts</summary><p>{data.executed_predictions} model predictions were executed and {data.reused_predictions} identical-input responses reused. Unchanged controls reuse the exact recorded response, including its interval. Models and calibration were not refitted. Raw interval endpoints are retained privately for all scored rows.</p><p>Protocol SHA-256: <code style={{overflowWrap:"anywhere"}}>{data.protocol_sha256}</code></p></details>
    <p><a className="button secondary" href="https://github.com/sourav1859/GlycoLens/blob/main/docs/reports/uom-missing-input-study-2026-12-04.md">Read missing-input methods and findings</a></p>
    <Link className="button secondary" href="/demo/research-results/retrospective">Manchester C0–C3 evaluation</Link>
  </section>;
}
