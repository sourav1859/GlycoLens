import { PageIntro } from "../../../../components/layout/PageIntro";
import { RetrospectiveResearch } from "../../../../features/context-comparison/RetrospectiveResearch";

export default function Page() {
  return <><PageIntro title="Manchester C0–C3 evaluation" eyebrow="Retrospective research" description="Cohort-level errors and interval coverage from reused research data."/><RetrospectiveResearch/></>;
}
