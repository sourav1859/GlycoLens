"use client";
import { orderedVariants, type Variant } from "./contracts";
import { ComparisonPanel } from "./ComparisonPanel";

/** Views of saved responses: no network requests, writes or model execution. */
export function ComparisonChart({ variants, zone }: { variants: Variant[]; zone: string }) {
  const models = [...new Set(variants.map(v => v.definition.option))].sort();
  return <>{models.map(model => {
    const rows = orderedVariants(variants.filter(v => v.definition.option === model));
    const identity = JSON.stringify(rows.map(v => [v.id, v.definition, v.response?.origin]));
    return <ComparisonPanel key={`${identity}:${zone}`} rows={rows} zone={zone} />;
  })}</>;
}
