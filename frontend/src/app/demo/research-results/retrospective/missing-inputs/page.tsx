import { PageIntro } from "../../../../../components/layout/PageIntro";
import { MissingInputResearch } from "../../../../../features/context-comparison/MissingInputResearch";

export default function Page() {
  return <><PageIntro title="Missing-input evaluation" eyebrow="Retrospective research" description="How frozen models behave when insulin or nutrition context is unavailable."/><MissingInputResearch/></>;
}
