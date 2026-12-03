# Saved comparison visualization delivery

Latest checkpoint: P1–P5 engineering and all 20 visualization cases are complete. Current core counts are 61 PASS / 14 PARTIAL / 7 BLOCKED. [Completion report](context-comparison-completion-2026-12-03.md) supersedes earlier open engineering variants; earlier measurements below retain their historical meaning. New data-dependent science and external operations remain conditional.

Current acceptance update: the user confirmed all four named human checks passed. They are removed from the open list; current core totals are 29 PASS / 46 PARTIAL / 7 BLOCKED / 0 NOT_RUN and visual totals are 19 PASS / 1 PARTIAL. The logout/Back and broader device/journey matrices remain separate. [User-reported evidence](context-comparison-human-acceptance-2026-12-03.md). Earlier checkpoints below preserve their original counts.

Date: December 3, 2026. VIS-ZOOM, VIS-COMPARE and VIS-BANDS engineering is implemented and installed locally at http://localhost:3001. Formal visual acceptance is partial: 15 PASS / 5 PARTIAL supplementary cases, with human and further logout/Back observations pending. The original 82-case research acceptance counts remain unchanged.

## User visual approval and repository handoff

The user reported that the revised presentation looks good and authorized committing/pushing all accumulated work. Ordinary visual approval is recorded; formal human accessibility and color-perception variants remain pending. The final repository review passed **240 frontend tests / 33 files**, **75 focused offline backend/research tests**, changed-Python Ruff and the **891-file public-file audit** (zero findings; required Docker exclusions present). Earlier build, TypeScript/ESLint and desktop/touch evidence below is reused because no implementation changed during this documentation/publication cycle. Tests, checks and Graphify metadata are recorded in the ledger; original core and visualization acceptance counts are unchanged.

Planning 00/01/06/26 now records visual approval, current checks and the remaining work register. Product/safety/workflow plans 03/08/17/23 were reviewed; their behavior and boundaries are unchanged. Other model/data/architecture/scientific/source decisions remain as already synchronized by the implementation. The remaining research-data/training, independent accuracy, engineering security/recovery and human/operational work remains in Plan 26 section 13. GitHub publication is repository delivery, not broader pilot or deployment authorization.

## December 3 band-recognition follow-up

The user could not reliably associate overlapping shading with contexts. Source review confirmed that fills already shared fixed curve hues, but translucent overlap mixed them toward gray; the controls lacked matching fill swatches. The correction makes the existing identity explicit: C0 teal/rising diagonals, C1 orange/falling diagonals, C2 blue/dots, C3 purple/horizontal lines. A context-keyed palette is shared across models and reordered/hidden subsets. A compact Band color key sits directly above the graph, with matching miniature interval/median samples and color names. Separate Band controls cards show each texture and color-coded isolation actions in both One curve and Compare bands modes. Interval outlines are 1.5px; a patterned polygon supplements each original translucent fill. All patterns use the same exact saved geometry, behind all median lines. Overlaps still blend, so Isolate remains the way to inspect a single original interval without moving or changing it.

Validation: the new key expectation failed before the fix. Afterwards **38 focused comparison tests**, **six desktop/touch browser checks**, ESLint, TypeScript and the production Docker web build passed. Tests pin all four exact hues independently of model/order, match plotted base fills to median strokes, require named keys and patterned overlays, preserve numeric geometry, exercise isolation/restore, check 320–1440px matrices/forced-colors and assert zero chart writes. Eight-curve display p95 remained **34.10ms desktop / 34.20ms mobile** on the same recorded workstation. These follow-up checks supplement the earlier full regression; no new full-suite total is inferred. The API, saved results, model admissions and the original 15 PASS / 5 PARTIAL acceptance accounting are preserved. Human color-perception/accessibility checks remain pending.

Documentation follow-up: 00/01 update discoverability; 03/17/23 document the color key and controls; 08 retains truthful overlap/uncertainty meaning; 26 and this report record the correction. Model/scientific definitions, stack, schedules, workspace/account boundaries and Dexcom eligibility were reviewed and unchanged. No new dependencies, schema or external service changes were needed. The code graph and final evidence checks are recorded in the ledger.

## What users can do

Open **Virtual simulation → Input comparisons → View comparison result** for an existing completed comparison. Refresh the browser if an older bundle is cached. No rerun is needed to inspect saved curves.

- **Curves:** Forecast only/Overview, Time/Glucose/Both zoom, pan buttons, Fit/Reset and exact five-minute time/numeric glucose limits. Fitted/manual limits and clipping are labelled. Overview shows the last 24 readings and states the model's full history count.
- **Differences:** signed saved-median differences from C0, with zero reference and full-horizon max/mean absolute prediction-difference summaries. Missing C0 disables this view. An optional incremental-baseline mode was not added.
- **Matrix:** four exact checkpoints or all 24 readings; small screens use six-reading windows with Previous/Next. Absolute/difference scales are labelled; missing cells are N/A, never zero. Cells share the selected horizon with the inspector.
- **Values:** 24 side-by-side time rows, replacing the context-major 96/192-row layout. The inspector exposes original unrounded medians/lower/upper values in the saved account timezone, including offset changes at DST.
- **Bands:** Hide/One curve/Compare modes, matching C0 teal/C1 orange/C2 blue/C3 purple, crisp patterned median/boundary lines, 0.10 multiple-fill or 0.18 isolated-fill opacity, individual toggles and Isolate/Show enabled bands. Identical bounds coincide. Blended darker overlap does not denote greater confidence.

## Implementation and boundaries

`ComparisonChart` separates model experiments; `ComparisonPanel` owns transient view state; `ComparisonPlot` renders scaled/clipped SVG geometry; `ComparisonDataViews` provides matrix/Values/inspector; `comparison-visuals` supplies pure domain and paired-value helpers. Parent request/group/owner boundaries reset transient state. ResizeObserver measures the HTML container so axis labels stay at their rendered size instead of shrinking a fixed SVG on mobile. No chart dependency, CDN/service, new API, migration or stored-result rewrite is required.

Compatible origin, checkpoint/experiment identity, history snapshot, interval kind and saved output grid are checked before plotting. Chronos and native LightGBM have separate panels/history policies. The authored eight-curve stress fixture does not enable unsupported native C3 or admit new weights. UI reads and transforms saved values only; no model/provider/DB acceptance runs were performed for this frontend change. Account bootstrap POST on full reload is a normal lifecycle operation and is excluded from the zero forecast-write assertion; chart interactions themselves issue zero API writes.

Individual Chronos q10–q90 estimates and legacy native calibration retain their original unvalidated scenario/transfer coverage limitations. No uncertainty interval for differences is inferred from marginal quantiles. Zoom, color, overlap and changed predictions establish neither accuracy nor causal meal response. The earlier saved observation remains NO_MATCHED_OUTCOME.

## Verification and actual limits

- **239 frontend tests / 33 files passed**, including 37 focused comparison cases: independent arithmetic/domain oracles, signed/sub-display deltas, missing baseline/results, unchanged arrays, matching fills, exact lower/upper geometry, manual clipping/reset, all-hidden state, separate histories/models, scenario-state reset and repeated DST-hour labels. Existing JSDOM full-document-navigation warnings remain informational; browser navigation is tested separately.
- **22 desktop/touch browser checks passed**, zero failed/skipped. All Auth/API traffic was intercepted using authored fixtures; no real meals, provider glucose or evaluation subjects were fixtures. Tests cover existing meal save/run/resume/retry/history flow, new keyboard/touch cursor/bands, reload read-only behavior, 320/390/768/1440px geometry, all 24 matrix points via mobile windows and forced-colors outline behavior. The fixture login helper now waits for sign-in navigation to finish before another goto; an initial run exposed that race and an overbroad bootstrap-write assertion, both corrected before the final pass.
- Focused ESLint, TypeScript and the production Docker web build passed. Only the web service was replaced; web/API health was checked. Backend, managed DB, feature controls, artifacts and unrelated port 3000 were preserved.
- Two-animation-frame interaction timing across 30 zoom/reset samples, 192 authored forecast points displayed across two model panels: desktop p95 **35.10ms**, touch/mobile p95 **34.20ms**, under the provisional 100ms target. Chromium on win32, AMD Ryzen 7 7840HS w/ Radeon 780M Graphics, 16 logical CPUs. This is local display latency, not model latency or clinical performance.
- Aggregate uncompressed static JavaScript changed from 1,716,997 to 1,735,042 bytes (+18,045 bytes, about 1.05%); this is the whole build's JS total, not a measured route download or compressed transfer. No dependency was added. The final installed build also passed two focused desktop/touch smoke checks after a copy-only clarification; two additional eight-curve checks explicitly asserted zero API writes. The public-file audit checked 890 candidate files with zero findings; evidence/link validation, validator Ruff and diff/new-file whitespace checks passed. The final code-only Graphify refresh is recorded in the result ledger. No semantic document extraction was requested. No human accessibility or off-device recovery pass is inferred.

## Supplementary case mapping

| Cases | Actual evidence / remaining variants |
|---|---|
| CA-VIS-001–006 | Domain/geometry and component tests; browser axis, cursor, missingness and separate-model checks PASS |
| CA-VIS-007 | Automated keyboard/touch/viewport checks PASS; human 200%-zoom/screen-reader observations pending: PARTIAL |
| CA-VIS-008 | Immutable eight-curve fixtures, zero chart/forecast writes, local bundle and measured p95 evidence PASS |
| CA-VIS-009–013 | Independent signed-delta oracles, missing baseline, checkpoint/full matrices, labelled scales and linked inspector PASS |
| CA-VIS-014 | Semantic numeric fallback automated checks PASS; human screen-reader observations pending: PARTIAL |
| CA-VIS-015 | Account/device timezone distinction, repeated DST-hour test, non-color patterns and truthful copy PASS |
| CA-VIS-016 | Save/run/resume/retry/read/reload and component isolation PASS; dedicated logout/Back variants for each view pending: PARTIAL |
| CA-VIS-017 / 019 | Color/swatch/context identity, deterministic ordering, exact individual geometry, fit/clipping and interval-source labels PASS |
| CA-VIS-018 / 020 | Automated layering/overlap, forced-colors, keyboard/touch and performance checks PASS; human/color-perception/200%-zoom/screen-reader evidence pending: PARTIAL |

Reviewed/synchronized planning: 00/01 status; 03/17/23 delivered UX; 04 native-stack/modules; 05/08 interval and scientific meaning; 06 actual delivery versus historical estimates; 07 engineering references; 09 deliverables; 19 owner/time/workspace boundaries; 26 detailed scope and remaining work. Model/data policy 02 and Dexcom Plan 25 were reviewed and unchanged. The remaining non-visual data/training, independent accuracy, security/recovery and operations acceptance work stays in Plan 26 section 13.
