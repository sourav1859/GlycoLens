# Context Comparison Acceptance Test Catalog

Latest December 3 acceptance: **61 PASS / 14 PARTIAL / 7 BLOCKED / 0 NOT_RUN**; visualization **20 PASS**. P1–P5 engineering is closed. [Completion evidence](../reports/context-comparison-completion-2026-12-03.md) supersedes earlier dated checkpoints.

Date: December 3, 2026. Status: acceptance specification with an executed results ledger; core engineering is implemented and full acceptance remains partial.

[Implementation plan](../planning/GlycoLens_26_Context_Ablation_Comparison_Implementation.md) · [Actual results](context-comparison-results.json)

Cases remain specifications; observed complete/partial/blocked/unrun variants are recorded in the linked ledger and implementation report. Frozen research diagnostics, separately trained models and clinical/accuracy claims remain distinct. The user confirmed the plan's three scope choices and authorized implementation on December 3. Missing prerequisites produce BLOCKED/PARTIAL evidence, never an inferred PASS.

December 3 runtime observation: the separately approved existing one-account local pilot is enabled with the four named human checks now user-verified and off-device recovery pending under the explicit exception. This does not change unrun cases into passes; CA-P9-007 exact scoped eligibility is now PASS; separate recovery/device cases retain their actual gaps. See the linked results ledger and activation report.

## Requirements and traceability

| Requirement | Acceptance cases |
|---|---|
| R01: Original C0–C3 semantics and versioned experiment identity | CA-P0-001, CA-P0-006, CA-P1-008, CA-P2-001, CA-P9-008 |
| R02: Model-intended features, pinned artifacts and honest capability | CA-P0-001, CA-P0-002, CA-P2-001, CA-P2-002, CA-P2-003, CA-P2-004, CA-P2-006, CA-P6-001, CA-P6-002, CA-P6-003, CA-P6-005, CA-P6-006, CA-P7-002, CA-P7-006, CA-P7-007 |
| R03: Owned, coherent sources and context-specific data eligibility | CA-P0-003, CA-P1-001, CA-P1-004, CA-P1-005, CA-P1-006, CA-P1-007, CA-P1-008, CA-P1-010, CA-P2-007, CA-P5-002, CA-P6-004, CA-P6-006 |
| R04: Strict origin/availability chronology and target separation | CA-P1-001, CA-P1-002, CA-P1-003, CA-P1-007, CA-P7-003, CA-P8-001 |
| R05: Correct event units, missingness and feature parity | CA-P1-004, CA-P1-005, CA-P2-007, CA-P6-001, CA-P6-002, CA-P6-004 |
| R06: Immutable, owner-bound, idempotent multi-variant persistence | CA-P1-009, CA-P3-001, CA-P3-002, CA-P3-003, CA-P3-004, CA-P3-005, CA-P3-006, CA-P3-007, CA-P3-009, CA-P5-006 |
| R07: Validated forecast outputs, uncertainty and baseline semantics | CA-P2-005, CA-P2-008, CA-P3-005, CA-P4-005, CA-P5-003, CA-P5-004, CA-P6-005, CA-P7-005, CA-P8-002, CA-P8-007 |
| R08: Bounded sequential execution, fencing and recoverable status | CA-P3-006, CA-P3-007, CA-P4-001, CA-P4-002, CA-P4-003, CA-P4-004, CA-P4-005, CA-P4-006, CA-P4-007, CA-P4-008, CA-P5-007, CA-P9-004 |
| R09: Discoverable comparison UI and saved history | CA-P5-001, CA-P5-002, CA-P5-003, CA-P5-004, CA-P5-005, CA-P5-006, CA-P5-007, CA-P5-008, CA-P5-009, CA-P5-010 |
| R10: Automated and human accessibility evidence | CA-P5-009, CA-P9-006 |
| R11: Account-local display with preserved UTC/source clocks | CA-P1-010, CA-P5-005 |
| R12: Authorization, privacy, export/deletion and preservation | CA-P0-003, CA-P3-001, CA-P3-003, CA-P3-008, CA-P4-004, CA-P4-008, CA-P5-008, CA-P7-006, CA-P9-002, CA-P9-005 |
| R13: Fair research design, sensitivity/accuracy separation and leakage control | CA-P0-002, CA-P0-004, CA-P2-004, CA-P2-008, CA-P5-010, CA-P6-003, CA-P6-007, CA-P7-001, CA-P7-002, CA-P7-003, CA-P7-004, CA-P7-005, CA-P7-007, CA-P8-001, CA-P8-002, CA-P8-003, CA-P8-004, CA-P8-005, CA-P8-006, CA-P8-007, CA-P8-008 |
| R14: Explicit compute, storage and capacity admission | CA-P0-005, CA-P2-003, CA-P3-009, CA-P4-006, CA-P8-008, CA-P9-002, CA-P9-003 |
| R15: Legacy compatibility, regressions and documentation | CA-P0-006, CA-P2-006, CA-P7-008, CA-P9-001, CA-P9-008 |
| R16: Controlled opt-in rollout, rollback and truthful acceptance status | CA-P0-005, CA-P7-008, CA-P9-004, CA-P9-005, CA-P9-006, CA-P9-007, CA-P9-008 |

## Evidence and fixture policy

Use independently authored glucose/event/meal windows and hand-calculated feature/metric expectations. No private/provider rows, tokens or research data belong in committed fixtures. Two tagged disposable owners support isolation tests; scoped managed-dev transactional writes require exact-target guards, preservation aggregates and cleanup evidence. Model runs and cohort access require the frozen P0 protocol and bounded compute; no provider sync is a test substitute.

For every case record build/commit, command, environment, fixture/run ID, action, expected versus observed outcome, all boundary variants, sanitized evidence links and cleanup. PASS requires every listed variant; PARTIAL, BLOCKED, NOT_RUN and FAIL retain their meanings. Automation cannot pass human accessibility, provider physical capacity or independent model-accuracy gates. The actual new tests are added during implementation at the paths in Plan 26.

## P0 Scope and scientific contract

6 cases.

| ID / requirements | Scenario and action | Fixture / independent oracle | Expected validation | Layer |
|---|---|---|---|---|
| CA-P0-001 (R01, R02) | Freeze original C0–C3 definitions and distinguish the newer Dexcom C1 label. | Specification diagram plus legacy converter and Plan 25. | C0 maps only to CGM; legacy records retain their stored identity; C3 explicitly lists four nutrient channels and calorie decision. | review |
| CA-P0-002 (R02, R13) | Separate fixed-model input withholding from separately trained profiles. | One frozen event-model manifest and four proposed profile manifests. | Each experiment has a distinct type/version; results cannot be pooled or relabelled as the other experiment. | contract |
| CA-P0-003 (R03, R12) | Audit source availability without reading record contents. | Owned tagged source IDs, aggregate counts/completeness and source-qualified event metadata. | Read-only inventory identifies gaps, unknown units, unavailable event coverage and consumed cohorts; no personal record values or tokens appear in evidence. | integration |
| CA-P0-004 (R13) | Freeze a new development/calibration/test access manifest. | Authored source-qualified subjects, a consumed test cohort and development-only precision assumptions. | Consumed tests are excluded from new independent claims; holdouts and sample-size/precision justification are frozen before outcomes/tuning; insufficient subjects keep confirmation exploratory or blocked. | scientific |
| CA-P0-005 (R14, R16) | Freeze compute, storage, admission and rollout policy. | Eight-variant batch, proposed byte limits, existing 180s/2GiB/300s policy and provider-capacity metadata. | Versioned numeric limits and measured capacity prerequisites are recorded before execution; no flag or activation change follows planning. | review |
| CA-P0-006 (R01, R15) | Preserve baseline scope and document dependencies. | Existing Chronos virtual C3, native event model, Dexcom C0 and course schedule. | Baseline regression suite and dated historical evidence remain distinct; implementation/test/research/rollout status is not marked complete by a drafted plan. | review |

## P1 Canonical context and source eligibility

10 cases.

| ID / requirements | Scenario and action | Fixture / independent oracle | Expected validation | Layer |
|---|---|---|---|---|
| CA-P1-001 (R03, R04) | Construct paired C0–C3 requests at one origin. | Authored 24-point glucose history, six-hour insulin records and reviewed meal grams. | History, origin and future grid are identical within a model; only declared input channels differ between levels. | unit |
| CA-P1-002 (R04) | Exclude later physiological observations. | Canary CGM and insulin timestamps at origin+1 microsecond and origin+5 minutes. | Neither canary enters any input or input-derived feature; a legitimate future target remains accessible only to evaluation. | unit |
| CA-P1-003 (R04) | Reject hindsight from late record availability. | An event with occurrence before origin but provider-recorded/available time after decision cutoff. | Strict as-of replay excludes it; unknown availability is flagged and cannot be labelled prospective. | unit |
| CA-P1-004 (R03, R05) | Distinguish recorded zero, unknown and withheld event input. | Three independent interval masks with identical numeric placeholders. | Observed zero stays 0/present=1; unknown stays missing/present=0; intentionally withheld inputs are additionally labelled as withheld. | unit |
| CA-P1-005 (R03, R05) | Verify basal interval conversion and incompatible insulin kinds. | Hand-calculated rate intervals crossing a five-minute boundary plus one long-acting injection. | Only verified delivered amounts are integrated once; injection is not spread into invented basal delivery; unit errors fail eligibility. | unit |
| CA-P1-006 (R03) | Prevent cross-subject or cross-workspace context mixing. | Two owners, two overlapping virtual sessions and one Dexcom sandbox subject. | CGM/insulin are resolved from one owned source; food mappings require explicit hypothetical interpretation and preserve original meal timestamps. | integration |
| CA-P1-007 (R03, R04) | Check history lengths, source age and alignment boundaries. | 24/288 and 23/287 samples; duplicate/censored/nonfinite/off-grid/60-minute-gap variants; ±30s and one microsecond beyond; age 48h and one microsecond beyond. | Each versioned profile applies its exact policy; no automatic long-gap interpolation, fingerstick substitution or silent history shortening. | property |
| CA-P1-008 (R01, R03) | Gate inputs by selected context rather than every nutrient. | Meals with known carbs but unknown protein; and complete glucose with no event records. | C0 is not blocked by missing nutrition; C2 requires its declared inputs; C3 reports missing nutrients; richer-context absence never silently selects C0. | unit |
| CA-P1-009 (R06) | Derive deterministic input identity and invalidation. | Reordered records; changed meal revision, source generation, unit, mask or profile hash. | Ordering alone preserves digest; meaningful input/identity changes invalidate review and produce a different digest. | contract |
| CA-P1-010 (R03, R11) | Render account time and preserve source time semantics. | America/New_York DST gap/fold; timezone-naive research source and timezone-aware app source. | Stored UTC instants remain unchanged; aware app times use account timezone; unknown research timezone is labelled rather than guessed. | unit |

## P2 Chronos context adapter and capability

8 cases.

| ID / requirements | Scenario and action | Fixture / independent oracle | Expected validation | Layer |
|---|---|---|---|---|
| CA-P2-001 (R01, R02) | Deliver each Chronos context to the adapter boundary. | Independent capture adapter recording target, past and known covariate keys. | C0 has no insulin/meal channels; C1 adds only insulin; C2 adds carbs; C3 adds protein/fat/fibre; calorie behaviour matches frozen decision. | contract |
| CA-P2-002 (R02) | Preserve the pinned Chronos runtime and checkpoint. | Expected revision, installed-version mismatch and absent local model cache. | Matching pinned local weights load once; mismatch or missing cache fails without network download or automatic upgrade. | unit |
| CA-P2-003 (R02, R14) | Handle differing context schemas without cross-context information sharing. | C0–C3 requests with distinct covariate keys. | Separate calls per schema preserve isolation; no unsupported heterogeneous batch or cross-learning of another context's inputs. | integration |
| CA-P2-004 (R02, R13) | Classify real-model sensitivity without forcing output differences. | Independently authored identical-repeat, carbohydrate and equal-carb protein/fat/fibre contrasts. | Input delivery is verified; endpoint differences and repeat noise are recorded; invariant curves remain invariant and cannot pass a meal-response claim. | model diagnostic |
| CA-P2-005 (R07) | Reject malformed model output. | Wrong checkpoint, 23/25 points, wrong origin/grid, NaN/infinity, crossed intervals and invalid median variants. | Each invalid output is rejected before persistence; no clipping, quantile sorting or replacement output conceals the error. | unit |
| CA-P2-006 (R02, R15) | Keep legacy Chronos virtual results reproducible. | Existing virtual C3 synthetic fixture and frozen metadata. | Default legacy request channels/results and old response readers remain compatible; new comparison selection does not change the default. | regression |
| CA-P2-007 (R03, R05) | Report sparse/ambiguous insulin honestly. | Recorded-only bolus context, unknown basal units and no insulin observations. | Capabilities distinguish recorded-only diagnostic from verified coverage; unsupported units/empty richer context have specific reasons. | contract |
| CA-P2-008 (R07, R13) | Keep persistence and interval meaning explicit. | Constant-last-value oracle and Chronos quantiles. | Persistence baseline is exact and deterministic; its duplicate bands are not calibrated uncertainty; no accuracy score exists without a matching target. | unit |

## P3 Immutable storage and ownership

9 cases.

| ID / requirements | Scenario and action | Fixture / independent oracle | Expected validation | Layer |
|---|---|---|---|---|
| CA-P3-001 (R06, R12) | Verify additive migration preserves existing records. | Explicit managed-dev target; aggregate counts and one-way checksums of all existing meal/forecast tables. | Preview identifies additive objects; before/after aggregates match and legacy constraints remain intact; rollback disables new writes rather than deleting old data. | database |
| CA-P3-002 (R06) | Persist one request with distinct context/model variants. | One group, two model families and four contexts using authored registered/stub identities, including one unsupported variant. | Eight logical variants retain separate identities, with unsupported input profiles explicitly BLOCKED; unique keys cannot overwrite one context with another. | database |
| CA-P3-003 (R06, R12) | Enforce owner/session isolation. | Two tagged disposable owners plus anonymous, expired and revoked-session callers. | Other-owner select/read/write/link attempts fail at API and RLS; no raw source snapshots leak through list or error payloads. | database |
| CA-P3-004 (R06) | Enforce immutability and source/group foreign keys. | Attempted snapshot/result edits and cross-owner request/context/prediction links. | Immutable fields cannot be updated; every child and reference has the same owner and request scope. | database |
| CA-P3-005 (R06, R07) | Deduplicate computations only by canonical input and full identity. | Identical C0 across food groups; distinct C2 carbs; numerically equal results from different contexts. | Identical eligible inputs may share execution with explicit group links; different contexts/inputs remain separate despite coincident curves. | database |
| CA-P3-006 (R06, R08) | Bind idempotency key to the complete reviewed batch. | Same key/same payload; same key/changed context/model/groups; simultaneous creates. | Same request is returned once; conflicting reuse is rejected; concurrent creation leaves no duplicate batch or partial children. | database |
| CA-P3-007 (R06, R08) | Make partial writes atomic and fence stale attempts. | Injected failure between parent/child writes; an expired claim finishing after a replacement. | Transaction rolls back partial creation; old attempt cannot commit over the valid attempt. | database |
| CA-P3-008 (R12) | Export and delete new owned data consistently. | Small tagged disposable account with comparison rows and a second untouched owner. | Export includes own snapshots/results without credentials; fresh-password account deletion cascades own children; second owner aggregates remain unchanged. | integration |
| CA-P3-009 (R06, R14) | Reserve storage before admission under concurrency. | At-limit and limit+1 byte/count requests; two concurrent reservations with insufficient combined headroom. | Proposed per-object/aggregate/owner caps are enforced atomically; capacity denial occurs before retained writes and never deletes existing data. | database |

## P4 Execution and recovery

8 cases.

| ID / requirements | Scenario and action | Fixture / independent oracle | Expected validation | Layer |
|---|---|---|---|---|
| CA-P4-001 (R08) | Execute a reviewed batch sequentially. | Two independently authored pending variants and one shared process/DB lease. | At most one model computation runs; only the claimed variant changes state; next work starts after authoritative completion. | integration |
| CA-P4-002 (R08) | Reconcile client timeout with later success. | Client disconnect before a valid in-flight completion. | Timeout does not create a replacement request; status later reports the single saved result; pending variants can resume. | integration |
| CA-P4-003 (R08) | Recover a server restart and lease expiry. | READY and RUNNING variants, clock-controlled lease expiry and one resumed attempt. | Unstarted work remains pending; expired work is retryable according to policy; attempt fencing prevents duplicate commits. | integration |
| CA-P4-004 (R08, R12) | Invalidate new work after source or access changes. | Disconnect, consent generation change, revoked session, execution epoch or artifact identity change between review and finish. | New execution/commit fails; saved historical results remain owned/readable according to established retention rules. | integration |
| CA-P4-005 (R07, R08) | Represent partial batch outcomes. | One success, one unsupported option, one retryable failure and one final failure. | Parent is READY/RUNNING while retryable/pending work remains, then PARTIAL for terminal mixed outcomes, with per-variant explanations; never SUCCEEDED while any requested variant is blocked/failed. This preserves scheduling and pending-capacity accounting. | contract |
| CA-P4-006 (R08, R14) | Reject compute overrun and oversized results. | Controlled 180-second/RSS budget boundary and response size boundary using stub work. | Admission/commit obey versioned limits; soft time budget is not described as cancellation; overrun cannot commit a success. | integration |
| CA-P4-007 (R08) | Resume without repeating successful variants. | Previously persisted successful variant and remaining pending work; repeated execute-next requests. | Success is reused; only eligible unfinished variants run; retry/final-failure counts and budget reservations stay consistent. | integration |
| CA-P4-008 (R08, R12) | Validate routes, model allowlists and privacy-safe errors. | Unknown model/context/schema, extra fields, bad UUID/digest and another owner's ID. | Stable validated errors; no dynamic artifact path, arbitrary model execution, provider request or sensitive payload in logs. | API |

## P5 Comparison interface and saved history

10 cases.

| ID / requirements | Scenario and action | Fixture / independent oracle | Expected validation | Layer |
|---|---|---|---|---|
| CA-P5-001 (R09) | Open comparison from every meal slot and meal entry. | Breakfast/lunch/dinner/snack fixtures, per-entry and selected-group navigation. | Compare inputs is visibly available in the intended research flow; original meal type, dates, portions and revisions remain authoritative. | browser |
| CA-P5-002 (R09, R03) | Show eligible and blocked contexts with actionable explanations. | C0-ready/C3-incomplete source and unavailable LightGBM manifest. | UI names exact missing input/profile requirement; disabled options cannot be executed and never silently fall back. | component |
| CA-P5-003 (R09, R07) | Render genuinely overlapping curves. | Four identical predictions and four labelled context identities. | All contexts remain selectable and identifiable; no artificial offsets, forced separation or claim of improvement appears. | component |
| CA-P5-004 (R09, R07) | Render different curves, bands and accessible values. | Known three-point differences embedded in a valid 24-point forecast fixture. | Legend/toggles match correct curves; selected uncertainty type is labelled; table values match saved points and no different origins share an unqualified overlay. | component |
| CA-P5-005 (R09, R11) | Preserve account-local time across routes and DST. | Account New York/device different; result origin around DST change. | Review/history/detail use account timezone consistently; absolute origin and +5…+120-minute horizon agree with stored UTC. | browser |
| CA-P5-006 (R09, R06) | Keep saved results discoverable outside the modal. | Create one saved comparison, close modal, refresh page and open copied owned URL. | Save and open comparison closes the modal and opens the same saved batch without inference; visible history/result/run buttons retain that batch; pagination and empty/error states work. | browser |
| CA-P5-007 (R09, R08) | Present progress, partial failure and resume. | Slow one-variant execution, browser close/reopen, one failed variant and network loss. | Progress is announced; saved successes stay visible; resume/reconcile cannot issue duplicate work and failure reasons identify the affected variant. | browser |
| CA-P5-008 (R09, R12) | Clear private state on account/workspace change. | Two owners, logout, Back, tab switch and aborted stale response. | No old owner's meals/results remain in UI or caches; personal totals are not populated from virtual context. | browser |
| CA-P5-009 (R09, R10) | Verify keyboard, zoom and screen-reader access. | Desktop/mobile layouts, keyboard-only operation, 200% zoom, automated accessible names plus human assistive-technology session. | Focus/order/close-return are correct; no clipped essential controls; status/errors/table are announced; human observations are recorded separately. | human accessibility |
| CA-P5-010 (R09, R13) | Show accuracy only when its evidence is appropriate. | Historical imported report, hypothetical meal scenario and genuinely matched evaluation fixture. | Research dataset/mode/sample size and metric scope are labelled; unsupported per-meal accuracy is absent; no estimate is labelled measured personal response. | component |

## P6 Frozen LightGBM information withholding

7 cases.

| ID / requirements | Scenario and action | Fixture / independent oracle | Expected validation | Layer |
|---|---|---|---|---|
| CA-P6-001 (R02, R05) | Preserve the native event model feature order and shape. | Reviewed 127-feature manifest plus horizon column; tampered name/order/hash/profile variants. | Exactly 128 booster inputs in the frozen order; mismatches are rejected rather than bypassing shape checks. | contract |
| CA-P6-002 (R02, R05) | Withhold inputs using the existing missingness mechanism. | Same event model with C0-like no events/carbs, C1-like insulin and C2 full declared features. | Every variant retains the same feature layout; withheld information uses missing masks, not invented zero, and experiment type is visible. | unit |
| CA-P6-003 (R02, R13) | Keep CGM-only-trained and masked-event experiments distinct. | A cgm-profile manifest and an events-profile manifest with all event inputs withheld. | Neither reader/registry/result label can treat the masked events model as the admitted CGM-only artifact. | contract |
| CA-P6-004 (R03, R05) | Translate source amounts with hand-derived parity. | Authored basal intervals, bolus/current/prior-carb boundaries and observation masks. | Features equal independent expected summaries; no current-carbohydrate double count or later-available event inclusion. | unit |
| CA-P6-005 (R02, R07) | Verify native export/reload parity and calibrated-band provenance. | Independently authored synthetic windows and the trusted artifact/calibration manifests. | Native and trusted reference predictions agree within frozen tolerance; old bands are labelled unvalidated for a newly masked regime until evaluated. | model diagnostic |
| CA-P6-006 (R02, R03) | Keep unsupported C3 and incompatible Dexcom data blocked. | Protein/fat/fibre changes against frozen events model; 252-point/gapped CGM and sparse insulin fixtures. | C3 is unsupported by these weights; no nutrition effect is claimed; incompatible sources fail the declared admission policy. | integration |
| CA-P6-007 (R13) | Evaluate missingness stress without promoting the artifact. | Predeclared development scenarios at observed, sparse and fully withheld coverage. | Errors/failures/coverage and paired baseline deltas are reported per regime; acceptance rules are frozen before outcomes; model is not auto-promoted. | scientific |

## P7 Separately trained LightGBM profiles

8 cases.

| ID / requirements | Scenario and action | Fixture / independent oracle | Expected validation | Layer |
|---|---|---|---|---|
| CA-P7-001 (R13) | Establish suitable training data and untouched evaluation sources. | Rights-approved source metadata; full-nutrition absent and present variants; consumed test registry. | C0/C1/C2/C3 availability is demonstrated before fitting; unavailable C3 remains blocked; sandbox/app's six meals are never a training cohort. | scientific |
| CA-P7-002 (R02, R13) | Train distinct intended feature profiles. | Frozen 24-hour C0/C1/C2/C3 manifests with 89/113/127/133 derived features; approved four-nutrient C3; two-leaf-count/three-fold search. | Profile-specific booster counts are 90/114/128/134 including horizon; 24 fold fits and four final refits follow frozen train-only selection; no old weights or calibration are overwritten/relabelled. | scientific |
| CA-P7-003 (R04, R13) | Split before windows, horizon expansion and preprocessing. | Synthetic overlapping subjects/targets plus train/validation/calibration/test assignments. | Source-qualified subject isolation and temporal purge policy hold; transforms/hyperparameter selection use training only and no target can enter inputs. | scientific |
| CA-P7-004 (R13) | Perform fair train-only selection. | Fixed feature/parameter grid, participant weights and identical common-cohort candidate eligibility. | Same tuning budget and targets are used; context/model/history effects are reported separately; validation/test do not drive repeated selection. | scientific |
| CA-P7-005 (R07, R13) | Calibrate each admitted configuration separately. | Frozen selected models with independent calibration subjects and a missingness-shift fixture. | Band method/quantile/radii/digest are per configuration; claimed coverage is not borrowed from old event weights or another context. | scientific |
| CA-P7-006 (R02, R12) | Admit only trusted reproducible artifacts. | Missing/tampered files, native hash mismatch, unsupported library version and absent local bundle. | Admission fails closed; no runtime fitting/pickle loading/network fetch; native parity and reproducibility record precede enablement. | contract |
| CA-P7-007 (R02, R13) | Validate C3's actual feature use. | Equal-carb protein/fat/fibre contrasts plus feature-extractor capture and unchanged-repeat controls. | Declared nutrient features reach C3; observed sensitivity/flatness is reported honestly; differing predictions alone do not prove correct meal effects. | model diagnostic |
| CA-P7-008 (R15, R16) | Keep legacy artifacts and the app default intact. | Existing 24-hour events manifest and newly generated profile-specific artifacts. | Old digests/results remain readable and reproducible; new artifacts stay opt-in until their own research and operational gates pass. | regression |

## P8 Accuracy and scientific reporting

8 cases.

| ID / requirements | Scenario and action | Fixture / independent oracle | Expected validation | Layer |
|---|---|---|---|---|
| CA-P8-001 (R04, R13) | Score only matching observed outcomes. | One actual source-consistent meal event, a hypothetical remapped meal and simulator future from a different preset meal. | Only matching outcomes receive an accuracy score; remapped/sandbox/preset-mismatch examples receive no meal-response accuracy claim. | scientific |
| CA-P8-002 (R07, R13) | Verify metrics with hand-calculated errors. | Tiny independent predictions/truth arrays, persistence and known interval boundaries. | MAE/RMSE, 30/60/120-minute errors, within-10 rate, coverage/width and pinball match independent arithmetic; deterministic baseline is not probabilistic. | unit |
| CA-P8-003 (R13) | Use paired common-eligible comparisons and report coverage loss. | Fixed requests where one context lacks insulin or full nutrition. | Primary paired differences use predeclared common eligibility; per-option usable population and exclusions are reported without treating absent inputs as observed zero. | scientific |
| CA-P8-004 (R13) | Retain failures in denominators. | An option with one failed forecast and another with all valid outputs. | Attempted, successful and unusable counts are explicit; common-success diagnostic cannot hide the failed attempt or become the primary ranking. | scientific |
| CA-P8-005 (R13) | Quantify incremental benefit and uncertainty. | Predeclared C1−C0/C2−C1/C3−C2 pairs with participant clusters. | Participant-macro deltas and cluster intervals are reproduced; multiplicity/exploratory status and small-cohort limitations are stated. | scientific |
| CA-P8-006 (R13) | Prevent consumed-test reuse and adaptive confirmation. | Manifest access audit with attempted retuning after viewing a reserved outcome. | Run cannot label reused/tuned-on data independent; access log/hash and one-shot confirmation are preserved. | scientific |
| CA-P8-007 (R07, R13) | Separate model intervals from empirical calibration. | Chronos quantiles, LightGBM marginal bands and whole-curve-band evidence. | Coverage is scored per horizon and regime; nominal 80% is not a guarantee; whole-curve and marginal intervals stay distinct. | scientific |
| CA-P8-008 (R13, R14) | Publish reproducible positive, null and negative findings. | Predeclared seeds/protocol/artifact versions plus simulated no-improvement outcomes. | Report includes provenance, failures, latency/RSS, all planned contexts and frozen thresholds; failed benefit gates are reported without post-hoc curve alteration. | scientific |

## P9 Regression and controlled rollout

8 cases.

| ID / requirements | Scenario and action | Fixture / independent oracle | Expected validation | Layer |
|---|---|---|---|---|
| CA-P9-001 (R15) | Run the focused existing forecast regression suite. | Legacy virtual Chronos/native event LightGBM, selected meals, Dexcom C0, time and saved-history fixtures. | Relevant Python/frontend/Playwright checks pass; existing meanings and result readers are preserved. | regression |
| CA-P9-002 (R12, R14) | Verify capacity and credential/log hygiene. | Scoped managed-dev test batch, measured reservations and sanitized application logs. | No secrets/raw health payloads are logged or committed; provider physical headroom and logical reservation checks precede retained pilot writes. | integration |
| CA-P9-003 (R14) | Profile bounded full comparisons. | One-group four-context Chronos run and, when eligible, eight-variant two-model run on fixed local hardware. | Peak sampled RSS ≤2GiB and per-variant soft time ≤180s; measured total/p95 and model-load reuse are recorded; caps are not silently relaxed. | performance |
| CA-P9-004 (R08, R16) | Prove kill switch and rollback behaviour. | Disable new execution before claim/during compute; restore a pretested reader-compatible image; preserve saved rows. | New claims/late commits are denied by epoch; legacy pilot is governed separately; comparison reads survive the reader-compatible rollback; a pre-feature full image revert is not claimed to provide new readers. | integration |
| CA-P9-005 (R12, R16) | Test export/recovery without deleting existing data. | Tagged comparison fixture, local restore rehearsal and external/off-device evidence if available. | Owned export/schema recovery is verified; off-device recovery is separately PASS/PARTIAL/NOT_RUN and old exception is not silently widened. | recovery |
| CA-P9-006 (R10, R16) | Complete human acceptance for the new interface. | Human keyboard/200%-zoom/screen-reader and mobile observations. | Observed outcomes and limitations are recorded; automation does not substitute for human evidence; any exception is scoped and explicit. | human acceptance |
| CA-P9-007 (R16) | Verify default-off and exact pilot eligibility. | New feature flag off/on, allowed owner, second tagged owner and untagged owner. | Template stays off; only the explicitly scoped local pilot may execute after required gates or a recorded exact user-approved exception; UI availability is not authorization. | integration |
| CA-P9-008 (R01, R15, R16) | Reconcile documentation, ledgers and Graphify before handoff. | Final diff, requirements-to-cases map, actual commands/evidence and graph status. | No NOT_RUN/PARTIAL case becomes PASS by inference; living docs accurately distinguish demo/diagnostic/accuracy/release and graph refresh is reported honestly. | review |

## Completion rules

Chronos engineering readiness uses P0–P5 and applicable P9 cases. P6 is conditional frozen-LightGBM diagnostics; P7 is conditional new training; P8 validates scientific claims for each actually frozen/evaluated option. Conditional work remains unfinished when data or artifacts are unavailable. A valid research UI can show invariant curves, blocked options and failed benefit gates. It cannot claim full two-model C0–C3 completion until that scope is delivered and its evidence recorded.


## Supplementary visualization tests planned December 3

The 82-case catalog is unchanged; current core evidence records **61 PASS / 14 PARTIAL / 7 BLOCKED / 0 NOT_RUN**. The implemented VIS-ZOOM, VIS-COMPARE and VIS-BANDS tasks have 20 separate cases, now **20 PASS** after all-view logout/Back/tab coverage. The four named human checks remain user-verified. [Completion evidence](../reports/context-comparison-completion-2026-12-03.md), [user-reported human evidence](../reports/context-comparison-human-acceptance-2026-12-03.md).

| Case / task | Scenario | Fixture | Expected validation | Layer |
|---|---|---|---|---|
| CA-VIS-001 (VIS-ZOOM) | Fit overview versus forecast domains | Authored histories, medians and very wide hidden/selected bands. | Overview includes its history; Forecast only uses saved future support. Fit includes medians and every explicitly visible band; hidden bands do not determine the fitted range. Hand-calculated domain/tick oracles match. | unit/component |
| CA-VIS-002 (VIS-ZOOM) | Bound zoom, pan and reset | Flat/equal, all-hidden and two-point minimum fixtures; range endpoints at +5/+120 minutes. | Button/input zoom and pan stay within saved support, preserve at least two points, avoid zero-width domains, show current axis limits and reset deterministically. No interpolation or forced curve displacement occurs. | unit/component |
| CA-VIS-003 (VIS-ZOOM) | Preserve saved values and honest precision | Independent equal, 0.0005 mg/dL and 1.2 mg/dL difference fixtures. | Plotting/inspector arithmetic uses unchanged unrounded saved values; equal curves coincide; the 0.001 display tolerance is labelled without a statistical-equivalence claim. Round only for display. | unit/component |
| CA-VIS-004 (VIS-ZOOM) | Synchronize discrete cursor inputs | Mouse, touch and keyboard select first/middle/last five-minute points and change the time window. | All input methods choose the same saved minute and exact values across contexts. Selection outside a new window is clamped/reset explicitly; no invented readings are shown. | component/browser |
| CA-VIS-005 (VIS-ZOOM) | Preserve uncertainty under clipping | One or several enabled Chronos/native-transfer bands in separate model panels and manually narrowed x/y limits. | Band and median use the same scales and clipping path; clipped bounds are signalled; reset restores the full data; interval source/coverage limitations remain visible. | component/browser |
| CA-VIS-006 (VIS-ZOOM) | Keep axes and identity coherent | Context hide/show, different origins/groups and two model experiments. | Manual domain remains fixed until Fit/Reset; shown contexts share axes. Different origins/history policies cannot silently share an overlay. Hiding all curves has a clear empty state. | component |
| CA-VIS-007 (VIS-ZOOM) | Provide accessible responsive inspection | 320/390/768/1440px, keyboard-only, touch, wheel scrolling, 200% zoom and screen reader. | Zoom/pan has keyboard and non-drag pointer alternatives; page/browser zoom still works; labels/focus/controls remain usable and status is announced. Human observations are recorded separately from automation. | browser/human |
| CA-VIS-008 (VIS-ZOOM) | Prove read-only bounded interaction | Eight authored 24-point curves, immutable input snapshots and request spies. | All interactions preserve saved objects and issue zero POST/execute calls. Measure bundle delta and p95 interaction latency on named hardware/build; the provisional <=100ms target is not inferred from data size. | component/browser/performance |
| CA-VIS-009 (VIS-COMPARE) | Validate signed prediction differences | Hand-calculated positive/negative/zero C0–C3 arrays with known max/mean absolute differences. | C0-baseline and any explicitly offered incremental deltas have correct sign, horizon pairing, count and summary arithmetic before rounding. Values are prediction differences, never accuracy metrics. | unit |
| CA-VIS-010 (VIS-COMPARE) | Handle absent or incompatible baselines | C0 unavailable; failed/pending variants; mixed origins, models and missing horizon cells. | Missing points/contexts remain Not available, never zero. Disable the comparison or require an explicit valid baseline; do not subtract across incompatible source/model groups or silently resample. | unit/component |
| CA-VIS-011 (VIS-COMPARE) | Map compact and full matrices exactly | Four exact checkpoint columns and 24 distinct saved horizons for each context. | +30/+60/+90/+120 cells are exact saved checkpoints, labelled as a subset. All 24 readings map correctly; the mobile six-column window reaches every horizon without pretending to be averages or complete visible data. | unit/browser |
| CA-VIS-012 (VIS-COMPARE) | Use truthful matrix scales and missingness | Signed/flat/zero/missing values, multiple context groups and absolute/difference modes. | Difference colors share a symmetric zero-centered scale within the declared comparison; absolute predictions use a labelled mg/dL scale. Zero is neutral; cells also expose exact text. Missing cells do not take the zero color/value. | unit/component |
| CA-VIS-013 (VIS-COMPARE) | Link views and interval inspection | Switch Curves/Differences/Matrix/Values at a selected horizon using pointer and keyboard. | Selection and values agree across views, including account-local time and bounds. Individual model intervals remain identified; no derived calibrated interval of a difference is invented from marginal quantiles. | component/browser |
| CA-VIS-014 (VIS-COMPARE) | Retain a compact semantic numeric alternative | Side-by-side contexts, selected lower/upper values and unavailable variants. | All saved points remain reachable with meaningful table headers/captions and keyboard navigation. There is no forced 96-row context-major comparison; hidden/failed values are labelled accurately. A text/data alternative remains available. | component/browser/human |
| CA-VIS-015 (VIS-COMPARE) | Preserve model meaning and account time | Different device/account timezone, DST transition, two models with different histories and overlapping curves. | Elapsed horizons and local labels agree through DST; model/history/experiment identity stays explicit. Non-color context cues remain. Zoom/matrix/delta copy never claims improved accuracy, meal causality or personal response. | component/browser |
| CA-VIS-016 (VIS-COMPARE) | Verify saved-result integration and isolation | Existing owned success/partial rows, disabled execution, view changes, reload, logout/Back and owner/scenario switch. | Existing results render without recomputation or storage rewrites; no stale owner/scenario view state leaks. View changes never start inference; existing save/run/history/retry journeys still pass. Record rollout and human gaps explicitly. | component/browser |
| CA-VIS-017 (VIS-BANDS) | Match band, curve and legend identity | Authored C0–C3 curves with disjoint/crossing intervals, shuffled completion order, two separately labelled model panels and a missing context. | Every band/curve/swatch shares its context hue and non-color label/pattern; order is deterministic. Hide bands, One curve and Compare bands have explicit state; hiding a curve hides its band. Missing intervals are unavailable, never invented. | unit/component |
| CA-VIS-018 (VIS-BANDS) | Keep overlapping shading readable and honest | Four nested, crossing, identical and narrow intervals on actual chart backgrounds; isolated/highlighted states, monochrome/color-vision simulation and forced colors. | Fills are light and behind all crisp medians; boundary patterns/labels and isolation remain usable. Stable layering does not depend on completion order. Identical bands coincide; no stacking, width inflation or curve shift. Explain that darker overlap is blending, not confidence. Record visual review separately. | component/browser/visual/human |
| CA-VIS-019 (VIS-BANDS) | Preserve exact intervals through band fit and zoom | Hand-calculated unequal lower/median/upper arrays, wide hidden/enabled bands, manual clipping and Chronos versus native interval-source labels. | Polygons retain each saved bound and share median axes/clipping. Fit includes every explicitly enabled band only; manual limits stay fixed until Fit/Reset. Source/coverage limitations remain. Differences show individual bounds in the inspector without an invented difference interval. | unit/component/browser |
| CA-VIS-020 (VIS-BANDS) | Operate band isolation accessibly without computation | Keyboard/touch-only band toggles and isolate/restore at 320/390/768/1440px, 200% zoom/screen reader, immutable snapshots, request spies and owner/group changes. | All actions have meaningful names, visible focus, non-hover access and readable legends/Values alternatives. View state resets on identity changes; saved values are unchanged and zero POST/execute calls occur. Include bands in the named-build 192-point performance check; human acceptance stays pending until observed. | component/browser/performance/human |
