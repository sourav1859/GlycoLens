import { PageIntro } from "../../../components/layout/PageIntro";
import { HistoricalResearch } from "../../../features/context-comparison/HistoricalResearch";

export default function Page() {
  return <><PageIntro title="Research evaluation results" eyebrow="Historical evidence" description="Existing cohort-level evaluations, separate from app scenario forecasts."/><HistoricalResearch/></>;
}
