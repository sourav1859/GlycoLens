import { isResult, type Level, type Point, type Variant } from "./contracts";

export type Domain = [number, number];
// Context identity is permanent, independent of ordering, model or visible subset.
export const contextColors: Record<Level, { color: string; name: string; texture: string }> = {
  C0: { color: "#176b5f", name: "Teal", texture: "rising diagonal" },
  C1: { color: "#a24c08", name: "Orange", texture: "falling diagonal" },
  C2: { color: "#3c5ba7", name: "Blue", texture: "dots" },
  C3: { color: "#85449b", name: "Purple", texture: "horizontal lines" },
};
export const patterns = [undefined, "8 3", "2 3", "8 3 2 3"];
export const horizons = Array.from({ length: 24 }, (_, i) => (i + 1) * 5);
export const checkpoints = [30, 60, 90, 120];
export const colorFor = (v: Variant) => contextColors[v.definition.context].color;
export const pointAt = (v: Variant | undefined, minute: number): Point | undefined =>
  v?.response?.forecast.find(p => p.minute === minute);

export function differenceAt(row: Variant, baseline: Variant | undefined, minute: number) {
  const point = pointAt(row, minute), reference = pointAt(baseline, minute);
  return point && reference ? point.q50_mg_dl - reference.q50_mg_dl : null;
}
export function predictionSummary(row: Variant, baseline: Variant | undefined) {
  const paired = horizons.flatMap(minute => {
    const delta = differenceAt(row, baseline, minute);
    return delta === null ? [] : [{ minute, delta: Math.abs(delta) }];
  });
  if (!paired.length) return null;
  const max = paired.reduce((a, b) => b.delta > a.delta ? b : a);
  return { count: paired.length, max: max.delta, minute: max.minute,
    mean: paired.reduce((sum, p) => sum + p.delta, 0) / paired.length };
}
export function fitValues(values: number[], symmetric = false): Domain {
  const finite = values.filter(Number.isFinite);
  if (!finite.length) return symmetric ? [-1, 1] : [40, 200];
  const min = Math.min(...finite), max = Math.max(...finite);
  if (symmetric) {
    const span = Math.max(Math.abs(min), Math.abs(max));
    return span === 0 ? [-1, 1] : [-span * 1.12, span * 1.12];
  }
  const padding = Math.max((max - min) * 0.12, (1 - (max - min)) / 2, 0.1);
  return [min - padding, max + padding];
}
export function boundTime([start, end]: Domain, support: Domain): Domain {
  const low = Math.max(support[0], Math.min(support[1] - 5, Math.round(start / 5) * 5));
  return [low, Math.min(support[1], Math.max(low + 5, Math.round(end / 5) * 5))];
}
export function zoomTime(domain: Domain, factor: number, support: Domain): Domain {
  const width = Math.min(support[1] - support[0], Math.max(5, Math.round((domain[1] - domain[0]) * factor / 5) * 5));
  const start = Math.max(support[0], Math.min(support[1] - width, Math.round(((domain[0] + domain[1] - width) / 2) / 5) * 5));
  return [start, start + width];
}
export function panelProblem(rows: Variant[]): string | null {
  const good = rows.filter(v => v.response);
  if (!good.length) return null;
  const first = good[0];
  if (good.some(v => v.response!.origin !== first.response!.origin))
    return "These results have different origins. Review them in separate groups.";
  if (good.some(v => v.definition.option !== first.definition.option ||
    JSON.stringify(v.definition.identity) !== JSON.stringify(first.definition.identity)))
    return "These results have incompatible checkpoint or experiment identities. Review them separately.";
  if (good.some(v => JSON.stringify(v.response!.history) !== JSON.stringify(first.response!.history)))
    return "These results have different glucose history snapshots. Review them separately.";
  if (good.some(v => !isResult(v.response) || v.response!.context !== v.definition.context ||
    v.response!.origin !== v.definition.origin || v.response!.interval_kind !== first.response!.interval_kind))
    return "Saved points or interval types are incompatible. The chart cannot compare these results.";
  return null;
}
export function matrixColor(value: number | null, extent: number, difference: boolean, low = 0) {
  if (value === null) return "transparent";
  if (difference && value === 0) return "#f4f7f6";
  const ratio = difference ? Math.abs(value) / (extent || 1) : (value - low) / (extent - low || 1);
  const alpha = 0.06 + Math.min(1, Math.max(0, ratio)) * 0.18;
  return `rgba(${difference && value < 0 ? "162,76,8" : "60,91,167"},${alpha})`;
}
export function displayValue(value: number | null, signed = false) {
  if (value === null) return "Not available";
  if (value !== 0 && Math.abs(value) < 0.001) return `${value < 0 ? "−" : signed ? "+" : ""}<0.001`;
  return `${signed && value > 0 ? "+" : ""}${Number(value.toFixed(3))}`;
}
