import Link from "next/link";

const reportRoot = "https://github.com/sourav1859/GlycoLens/blob/main/docs/reports/";
const cohorts = [
  { name: "Primary Loop / ReplaceBG research cohort", identities: 102, meals: 3533, mae: "29.91", rmse: "34.68", within: "28.20%", coverage: "79.05%", baseline: "36.81" },
  { name: "PEDAP source-shift research cohort", identities: 64, meals: 2177, mae: "40.92", rmse: "46.99", within: "19.57%", coverage: "63.94%", baseline: "48.77" },
] as const;

export function HistoricalResearch() {
  return <section aria-label="Historical research evidence" className="surface">
    <h2>Historical research results</h2>
    <Link className="button secondary" href="/demo/research-results/retrospective">View retrospective Manchester evaluation</Link>
    <p className="notice-panel">These are published project research aggregates from October 16, 2026. They are separate from your saved meals, Dexcom sandbox and current C0–C3 sensitivity curves. They do not measure the accuracy of your selected meal or establish treatment reliability.</p>
    <section aria-labelledby="historical-chronos"><h3 id="historical-chronos">Frozen Chronos development study</h3>
      <p>MetaboNet validation data: 48 source-qualified identities and 1,509 matched meal events. Each forecast covers two hours. These outcomes were already reviewed; they are unavailable as an untouched confirmation cohort.</p>
      <div className="table-scroll"><table><caption>Failure-free full matched cohort; participant-average error. Lower MAE is better.</caption><thead><tr><th scope="col">Configuration</th><th scope="col">History</th><th scope="col">MAE (mg/dL)</th><th scope="col">Within ±10 mg/dL</th></tr></thead><tbody>
        <tr><th scope="row">Persistence baseline</th><td>Last observed glucose</td><td>37.12</td><td>25.47%</td></tr>
        <tr><th scope="row">Chronos C0 · glucose only</th><td>2 hours</td><td>42.52</td><td>23.52%</td></tr>
        <tr><th scope="row">Chronos C2 · recorded insulin and carbohydrates</th><td>6 hours</td><td>37.61</td><td>25.98%</td></tr>
      </tbody></table></div>
      <p>Persistence won the predefined development ranking. Different history lengths prevent attributing the C0–C2 difference only to added inputs. C1 and longer-history attempts had failures; this table shows the failure-free ranking, not all attempted configurations. No historical C3 score is supplied here.</p>
      <a className="button secondary" href={reportRoot + "metabonet-phase3-inference-2026-10-16.md"}>Read Chronos study and all failures</a>
    </section>
    <section aria-labelledby="historical-lightgbm"><h3 id="historical-lightgbm">Frozen native LightGBM independent study</h3>
      <p>The original Phase 4 event model used 24-hour glucose history, recorded insulin and carbohydrate features. It was frozen before the Phase 6 reserved outcomes. These scores do not validate the newly masked C0/C1 regimes, the proposed separately trained profiles or C3 nutrition.</p>
      {cohorts.map(cohort => <section key={cohort.name}><h4>{cohort.name}</h4>
        <p>{cohort.identities} eligible source-qualified identities · {cohort.meals.toLocaleString("en-US")} matched meals · 0 failed forecasts.</p>
        <dl className="nutrition-totals"><div><dt>MAE</dt><dd>{cohort.mae} mg/dL</dd></div><div><dt>RMSE</dt><dd>{cohort.rmse} mg/dL</dd></div><div><dt>Within ±10</dt><dd>{cohort.within}</dd></div><div><dt>Marginal point coverage</dt><dd>{cohort.coverage}</dd></div><div><dt>Persistence MAE</dt><dd>{cohort.baseline} mg/dL</dd></div></dl>
      </section>)}
      <p>Errors and coverage average participant-level meal metrics. Within ±10 is a point-error rate, not classification accuracy or the probability an entire curve is accurate. Nominal 80% marginal coverage targets individual points; it is distinct from whole-curve coverage and deteriorated on PEDAP. Identity uniqueness and exchangeability were not fully verified. Do not rank models across these different cohorts or histories.</p>
      <a className="button secondary" href={reportRoot + "metabonet-phase6-independent-2026-10-16.md"}>Read LightGBM study and interval limitations</a>
    </section>
    <Link className="button secondary" href="/demo/context-comparisons">Return to saved input comparisons</Link>
  </section>;
}
