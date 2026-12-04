# ADR 0035: Dexcom retrospective source-context readiness

Date: December 4, 2026. Status: ACCEPTED for assessment only; C1–C3 execution remains disabled.

The approved increment exposes why Dexcom C1–C3 cannot run, using saved records
from the existing scoped sandbox connection. It does not activate conditional
source support. The earlier research source contract uses an origin-time
availability cutoff and cannot be reused unchanged for delayed Dexcom imports.

Use a separate versioned observation adapter with policy
`dexcom_source_origin_capture_cutoff_v1`: glucose and event revisions must be
available by capture; events counted as context must occur at or before the
latest eligible glucose origin. Resolve revisions/deletions before applying the
event occurrence cutoff. Preserve raw occurrence/import/first-seen times and
record identity internally. This is a retrospective source-time assessment,
not evidence that the records were known prospectively at origin. Never shift
dates or borrow virtual-patient/personal meal inputs.

Map provider insulin `units` to dose `U` and carbohydrate `grams` to `g` only.
Keep fast-acting and long-acting subtypes distinct. A long-acting dose does not
establish basal delivery in `U/h`. User-entered events never establish complete
insulin observation coverage, even with apparently continuous CGM. Missing
events/nutrients stay unknown; a recorded numeric zero remains an observation.

Add authenticated GET `/api/v1/integrations/dexcom/sandbox/context-readiness`.
Require the existing configured allowlist plus the trusted disposable-account
tag. Use existing user-session/RLS reads for one current connection, check its
generation/revision/state again after reading, and reject a changed source.
Return only aggregate counts, history completeness, source/check times and
blockers. Literal-false response fields cannot express execution/admission.
No provider request, model load, inference, stored review or new database schema
is added. The endpoint is an ephemeral assessment, not a saved forecast result.

Show the assessment on Connections and in the Dexcom meal review, in the saved
account timezone. Owner/source changes discard prior responses; refresh clears
old evidence and reads only saved records. Keep C0 capabilities/execution and
virtual comparisons independent. The native LightGBM 24-hour history check is
data evidence only; its transfer remains unreviewed and existing weights cannot
support C3. Quarantined fold models are not serving replacements.

Activation still needs verified source-specific insulin/basal completeness,
source-matched meal/nutrition and availability provenance, compatible reviewed
model input adapters/artifacts, and appropriate transfer/evaluation evidence.
Do not train or establish formal algorithm accuracy on Dexcom sandbox data.
The existing scoped pilot, independent-data gates and deferred Chrome work are
unchanged. [Implementation evidence](../reports/dexcom-context-readiness-2026-12-04.md).
