"use client";

import { useEffect, useState } from "react";
import { api } from "../../lib/application-api";
import { formatAccountTime, formatSourceAge } from "../../lib/account-time";

type Level = "C1" | "C2" | "C3";
type History = { usable_samples: number; required_samples: number; ready: boolean; reasons: string[] };
type Readiness = {
  origin: string | null; captured_at: string; source_age_seconds: number | null; connection_state: string;
  histories: { chronos: History; native_lightgbm: History };
  events: { insulin_2h: number; insulin_6h: number; carbs_2h: number; carbs_6h: number; fast_acting_6h: number; long_acting_6h: number };
  excluded: Record<string, number>;
  contexts: { level: Level; executable: false; reasons: string[] }[];
};
const labels = { C1: "Recorded insulin", C2: "Add carbohydrates", C3: "Add protein, fat and fibre" };
const reasons: Record<string, string> = {
  ACTIVE_CONNECTION_REQUIRED: "Connect the sandbox account and sync its history first.",
  NO_EXACT_SOURCE: "No usable glucose source origin is saved.",
  SOURCE_TOO_OLD: "The latest glucose reading is older than the 48-hour limit. Sync newer history.",
  INSULIN_COVERAGE_UNVERIFIED: "Recorded insulin does not prove complete delivery or distinguish unrecorded insulin from no insulin.",
  BASAL_DELIVERY_STREAM_UNVERIFIED: "A verified basal delivery stream is missing; a long-acting dose is not a basal rate.",
  SOURCE_SPECIFIC_MODEL_ADAPTER_NOT_ADMITTED: "Model input preparation and source transfer have not been admitted for Dexcom C1–C3.",
  SOURCE_MATCHED_MEAL_CONTEXT_UNVERIFIED: "Personal saved meals are not verified meals of this simulated Dexcom patient.",
  NO_IMPORTED_CARBOHYDRATE_EVENTS: "No usable source carbohydrate events occur in the six-hour window.",
  SOURCE_MATCHED_FULL_NUTRITION_UNAVAILABLE: "Source-matched protein, fat and fibre are unavailable.",
  FROZEN_LIGHTGBM_C3_UNSUPPORTED: "The existing LightGBM weights do not support C3; separately trained serving profiles remain unavailable.",
};

function isReadiness(value: unknown): value is Readiness {
  if (!value || typeof value !== "object") return false;
  const v = value as Record<string, unknown>;
  if (v.schema_version !== "dexcom_context_readiness_2" || v.assessment_only !== true || v.retrospective !== true || v.executable !== false || v.timing_policy !== "dexcom_source_origin_capture_cutoff_v1") return false;
  if (["insulin_coverage_verified", "basal_delivery_stream_verified", "source_meal_link_verified", "native_lightgbm_transfer_reviewed", "frozen_lightgbm_C3_supported"].some(key => v[key] !== false)) return false;
  const instant = (s: unknown) => typeof s === "string" && /(Z|[+-]\d\d:\d\d)$/.test(s) && Number.isFinite(Date.parse(s));
  if (!instant(v.captured_at) || (v.origin !== null && (!instant(v.origin) || Date.parse(v.origin as string) > Date.parse(v.captured_at as string)))) return false;
  if (v.origin === null ? v.source_age_seconds !== null : typeof v.source_age_seconds !== "number" || !Number.isFinite(v.source_age_seconds) || v.source_age_seconds < 0) return false;
  if (!["none", "active", "refreshing", "reauth_required"].includes(String(v.connection_state))) return false;
  const count = (n: unknown) => typeof n === "number" && Number.isInteger(n) && n >= 0 && n <= 3000;
  const strings = (x: unknown): x is string[] => Array.isArray(x) && x.length <= 20 && x.every(s => typeof s === "string" && s.length <= 160);
  const h = v.histories as Readiness["histories"] | undefined;
  if (!h || !([['chronos', 24], ['native_lightgbm', 288]] as const).every(([k, required]) => h[k] && count(h[k].usable_samples) && h[k].usable_samples <= required && h[k].required_samples === required && typeof h[k].ready === "boolean" && strings(h[k].reasons))) return false;
  const events = v.events as Record<string, unknown> | undefined, excluded = v.excluded as Record<string, unknown> | undefined;
  if (!events || !["insulin_2h", "insulin_6h", "carbs_2h", "carbs_6h", "fast_acting_6h", "long_acting_6h"].every(k => count(events[k])) || !excluded || !["foreign_scope", "invalid_record", "not_available_at_capture", "identity_conflict", "after_source_origin"].every(k => count(excluded[k]))) return false;
  return Array.isArray(v.contexts) && v.contexts.length === 3 && v.contexts.every((c, i) => c && c.level === ["C1", "C2", "C3"][i] && c.executable === false && strings(c.reasons) && c.reasons.length > 0);
}

/** Caller supplies an owned scope key; remount before accepting another scope's responses. */
export function DexcomContextReadiness({ zone, scopeKey }: { zone: string; scopeKey: string }) {
  return <ReadinessPanel key={scopeKey} zone={zone} />;
}

function ReadinessPanel({ zone }: { zone: string }) {
  const [state, setState] = useState<{ value?: Readiness; failed?: boolean }>({});
  const [refresh, setRefresh] = useState(0);
  useEffect(() => {
    let active = true;
    void api("/integrations/dexcom/sandbox/context-readiness").then(value => {
      if (active) setState(isReadiness(value) ? { value } : { failed: true });
    }).catch(() => { if (active) setState({ failed: true }); });
    return () => { active = false; };
  }, [refresh]);
  const { value, failed } = state;
  return <section aria-label="Dexcom C1–C3 readiness">
    <h3>Additional input readiness (C1–C3)</h3>
    <p>Assessment only for simulated Dexcom data. C1–C3 execution remains disabled. The existing CGM-only trend is checked separately above.</p>
    {!value && !failed && <p role="status">Checking saved source context…</p>}
    {failed && <p role="alert">C1–C3 readiness could not be checked. Refresh to retry; no forecast was started.</p>}
    {value && <>
      <ul>{value.contexts.map(c => <li key={c.level}><strong>{c.level} · {labels[c.level]} · unavailable</strong></li>)}</ul>
      <details><summary>Review C1–C3 source requirements</summary>
        <p>Account timezone: {zone}. Source origin: {value.origin ? formatAccountTime(value.origin, zone) : "No eligible reading"}. Checked at: {formatAccountTime(value.captured_at, zone)}.{value.source_age_seconds !== null && <> Source age: {formatSourceAge(value.source_age_seconds)}.</>}</p>
        <p>This is a retrospective check: records must be imported by the check time, and events must occur at or before the source origin. It does not establish what was known prospectively at that origin.</p>
        <ul>{Object.entries(value.histories).map(([model, h]) => <li key={model}>{model === "chronos" ? "Chronos · 2-hour history" : "Existing LightGBM · 24-hour history"}: {h.usable_samples}/{h.required_samples} aligned readings. {h.ready ? "Glucose history ready; this does not enable C1–C3." : "Glucose history is incomplete, stale or the connection is inactive."}</li>)}</ul>
        <p>{value.events.insulin_2h} insulin events in the last 2 hours; {value.events.insulin_6h} in the last 6 hours before source origin. Of the 6-hour events: {value.events.fast_acting_6h} fast-acting and {value.events.long_acting_6h} long-acting.</p>
        <p>{value.events.carbs_2h} carbohydrate events in the last 2 hours; {value.events.carbs_6h} in the last 6 hours. Zero counts mean no usable events were found, not zero insulin or carbohydrate intake.</p>
        {Object.values(value.excluded).some(n => n > 0) && <p>Excluded records: {Object.entries(value.excluded).map(([k, n]) => `${k.replaceAll("_", " ")}: ${n}`).join("; ")}. No missing values or basal rates are invented.</p>}
        {value.contexts.map(c => <div key={c.level}><h4>{c.level} requirements</h4><ul>{c.reasons.map(r => <li key={r}>{reasons[r] ?? "This source requires further review before activation."}</li>)}</ul></div>)}
        <p>Use the existing connection controls to sync 24 or 48 hours of history, then refresh. Syncing more glucose alone cannot verify insulin coverage or source-matched nutrition.</p>
      </details>
    </>}
    <button className="button secondary" disabled={!value && !failed} onClick={() => { setState({}); setRefresh(n => n + 1); }}>Refresh C1–C3 assessment</button>
    <p className="small">Refresh reads saved records only. It does not contact Dexcom, save a request or run a model.</p>
  </section>;
}
