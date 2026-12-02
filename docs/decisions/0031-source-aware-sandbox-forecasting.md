# ADR 0031: Source-aware sandbox trends after meal logging

Date: November 30, 2026. **Status: ACCEPTED for default-off core; December 1 explicit exception enables one existing local test account.**

## Context

The user requested a detailed implementation plan for forecasting after logging
meals in a Dexcom-connected test account, with Chronos/LightGBM options. Plan 24
delivers ingestion/review; execution remains denied. Its dinner audit identifies
exact-timestamp admission/display issues, simulator-specific executors and failed
current Chronos meal sensitivity. The native serving bundle is fixed to a 24h
events profile; research code additionally supports CGM-only feature extraction.

## Options and recommendation

Hard constraints eliminate relabelled simulator records, made-up insulin, hidden
fallback and sandbox-data training/formal validation. Keeping review-only does not
fulfil the new inference workflow. Remaining option scores are planning judgments
from 1-5, not measured performance or scientific evidence.

Weights: source/claim honesty 30%, delivery fit 25%, compatibility/correctness 20%,
operations/testability 15%, future research fit 10%.

| Sequence | Honesty | Delivery | Compatibility | Operations | Research | Weighted |
|---|---:|---:|---:|---:|---:|---:|
| Chronos C1 first; conditional native C1 and meal research | 5 | 5 | 4 | 4 | 4 | 4.55 |
| Native C1 first | 5 | 3 | 4 | 4 | 4 | 4.05 |
| Both C1 options before any rollout | 5 | 2 | 4 | 3 | 5 | 3.75 |
| Meal-conditioned evidence before any trend feature | 4 | 1 | 3 | 3 | 5 | 3.00 |

Recommend the first sequence in [Plan 25](../planning/GlycoLens_25_Dexcom_Meal_Forecasting_Implementation.md).
Chronos already represents target-only input and can reuse pinned local weights.
Native C1 needs a matching verified bundle or separately scoped model work. A
meal-conditioned result remains dependent on independent model evidence. This
ordering delivers a trend workflow sooner but does not claim the meal-impact goal
is complete. Prefer the meal-evidence-first sequence if that is the only acceptable
product outcome; its research duration cannot currently be estimated.

## Proposed design

- Add an explicit source/model-option contract, versioned alignment and immutable
  sandbox request/results, preserving all old simulator/v1/v2 paths.
- Make source time, capture/age and hypothetical food mapping visible. First release
  supports latest-source retrospective scenarios; actual dinner-time and future
  meal forecasting remain unsupported.
- A C1 option declares meal_inputs_used=false. Different meal groups with identical
  model inputs share a single inference/prediction within a request. Dynamic food
  totals and review digests still respond to portion/selection changes.
- Offer model options with truthful reasons. Keep existing events-native unavailable
  for Dexcom. Enable a separate C1 artifact only after matching identity, calibration,
  history, domain and validation gates.
- Preserve raw observations and real gaps. Proposed +/-30s one-candidate alignment
  and 330s chart-edge rules require E0 freeze and independent boundary tests.
- Use additive owner/RLS/storage design, bounded capacity, durable attempts and
  source/meal checks. Separate default-off execution from connector enablement;
  a service-only durable control epoch prevents an off/on toggle from reviving
  old attempts while their connection generation remains unchanged.
- Keep formal software fixtures, optional provider observations and permitted-data
  scientific evaluation separate. Plan 25's 72 cases initially remain NOT_RUN.

## Consequences, rollback and acceptance

New source-aware schemas, request/history UX and resource operations are required;
this is larger than exposing a button. Raw-time preservation plus a versioned model
grid prevents silently changing earlier research copies. Native profile/calibration
cannot be changed by a runtime dropdown setting. Missing insulin stays unknown.

Rollback disables new execution and invalidates in-flight generations while keeping
owned history/export and connector/meal logging available. Do not drop schema or
erase original records. E7 requires exact scoped rollout evidence; current local
key recovery does not itself establish off-device/full operational acceptance.
Production/personal CGM, dosing and clinical claims remain outside this proposal.

The initial authorization covered the recommended core implementation; E0 contracts are frozen as recorded in Plan 25. Engineering validation is partial; this original permission did not itself authorize rollout.
It neither amends accepted ADR 0030's delivered boundary nor grants consent for
new provider access, model training, public deployment or inference activation.

December 1: core APIs/storage/UI and automated checks are implemented. The user subsequently explicitly approved **Enable the scoped local test pilot**, accepting pending human accessibility and off-device/full recovery for the existing single disposable local account. Both local execution controls are enabled; deployed Chronos readiness and outside-owner 403 denial are verified. The template remains false, native/meal-response work stays conditional, and formal acceptance remains partial. This exception authorizes no public/personal-CGM rollout or meal-effect claim. See [activation evidence](../reports/dexcom-meal-forecast-implementation-2026-12-01.md#approved-single-account-local-pilot).
