# Context comparison implementation and validation

Latest checkpoint: P1–P5 engineering and all 20 visualization cases are complete. Current core counts are 61 PASS / 14 PARTIAL / 7 BLOCKED. [Completion report](context-comparison-completion-2026-12-03.md) supersedes earlier open engineering variants; earlier measurements below retain their historical meaning. New data-dependent science and external operations remain conditional.

Current acceptance update: the user confirmed all four named human checks passed. They are removed from the open list; current core totals are 29 PASS / 46 PARTIAL / 7 BLOCKED / 0 NOT_RUN and visual totals are 19 PASS / 1 PARTIAL. The logout/Back and broader device/journey matrices remain separate. [User-reported evidence](context-comparison-human-acceptance-2026-12-03.md). Earlier checkpoints below preserve their original counts.

Date: December 3, 2026. Scope: Plan 26, research-first C0–C3 comparison. Core engineering is implemented; formal acceptance is partial. The new single-account local pilot is enabled under the user's separately approved exception; the shipped template stays off. No public/personal-CGM rollout or new accuracy claim is made.

Current visualization status: implemented locally with partial formal acceptance; see the [visualization delivery report](context-comparison-visualizations-2026-12-03.md). The planning checkpoints below describe the earlier state and are superseded for UI delivery status.

## December 3 completed-run review and planned visualizations

The user's newer saved comparison is SUCCEEDED for Chronos C0–C3, with 24 points per context from +5 to +120 minutes, one forecast origin, one checkpoint/version and one history snapshot. All four retain NO_MATCHED_OUTCOME. Read-only queries returned derived status/difference aggregates, not raw meal/glucose contents or research targets. No execution, provider sync or record mutation occurred during this review. The earlier READY request was not mistaken for or rewritten as the completed run.

Maximum absolute predicted differences from C0 are 0.682602 / 1.103310 / 1.195496 mg/dL for C1/C2/C3; means are 0.213550 / 0.409437 / 0.503523. Maximum incremental differences C1−C0 / C2−C1 / C3−C2 are 0.682602 / 0.420708 / 0.125519. These full-horizon sensitivity descriptors were calculated before display rounding. They are not accuracy errors, clinical benefit, causal meal effects or independent validation. A context-schema comparison is distinct from the earlier within-schema food/portion perturbation study; its failed capability gate is not reversed.

Source review found fixed SVG domains, roughly half the horizontal span devoted to history, y-limits influenced by hidden q10/q90 bands plus coarse padding, no cursor/zoom and a context-major 96-row values table. These explain why small existing separations are difficult to inspect.

[Plan 26 sections 12–13](../planning/GlycoLens_26_Context_Ablation_Comparison_Implementation.md#12-december-3-result-review-and-visualization-extension) add three **PLANNED_NOT_STARTED** tasks: VIS-ZOOM (bounded axis controls, forecast focus, linked inspector) and VIS-COMPARE (prediction-difference graph, compact/full matrix and semantic Values fallback), plus VIS-BANDS (curve-matched interval colors, translucent overlap, isolation and non-color outlines). Primary D3/Plotly/W3C sources, stack tradeoffs, U0–U3 phases, safeguards, 20 supplementary cases and a complete remaining-work register are included. The current app is unchanged by this planning work; no new zoom/matrix controls, model artifacts, migration or feature activation is claimed.

Core acceptance remains 28 PASS / 46 PARTIAL / 7 BLOCKED / 1 NOT_RUN. The new 20 CA-VIS cases are a separate all-NOT_RUN supplement. The earlier 225 frontend/16 browser passes apply to the installed navigation flow, not these new controls. Documentation/evidence checks and one final local code-graph refresh validate this plan update only; no new model-accuracy or human-accessibility pass is inferred.

Documentation review: planning 00/01 changed for navigation/status; 02/05 distinguish observed sensitivity from model/accuracy evidence; 03/17/23 describe planned UX; 04 records the saved-response-only architecture; 06 records sequence/estimates; 07 records primary technical references; 08/19 retain truthful scale/source/account boundaries; 09 records new deliverables; 26 adds the detailed specification and remaining-work register. README, the test catalog and result ledger are synchronized. Plan 25/Dexcom contracts and C4 scope remain unchanged.

## December 3 uncertainty-band planning follow-up

Source review confirms that the installed chart selects at most one band and always fills it with generic teal, independent of its curve hue. VIS-BANDS is feasible using the existing SVG palette/polygon and saved quantiles. The plan adds matching hues, light provisional opacity, clear median/boundary lines, explicit single/multiple-band modes, keyboard/touch isolation and deterministic rendering. Exact overlaps stay coincident; blended darkness does not denote greater confidence. Difference views do not fabricate uncertainty from marginal bounds. CA-VIS-017–020 are newly specified NOT_RUN cases; the total visual supplement is now 20, with original 82-case counts unchanged. No UI, model, API, data or activation change was made. Human visual/accessibility acceptance remains pending.

Documentation review for this follow-up: 00/01/README update the three-task status; 03/17/23 add band interaction scope; 05/08 preserve interval interpretation and non-color access; 06 updates sequencing/estimate; 07 records the SVG reference; 09/26 record deliverables, overlap rules and checks. Architecture 04 and workspace 19 were reviewed and remain unchanged because the same client-side saved-response and owner/time boundaries apply. Model/data definitions in 02, Dexcom Plan 25 and C4 scope remain unchanged. The catalog, ledger and structural validator account for all 20 unrun visual cases; plan-validation passes are not application-test passes.

## December 3 UI follow-up: separated tasks and saved-page navigation

The shared modal exposed the comparison save/run controls beside the older **Run selected forecasts** action. A diagnostic observation showed a saved comparison still READY with no execution attempts, followed by two 409 responses from the separate legacy create route. This was not evidence that comparison inference had failed. The UI change separates the actions and makes the save-to-run handoff explicit; it does not bypass server revision/source checks or claim to establish the cause of that legacy conflict.

| User action | Updated behavior |
|---|---|
| Choose forecast task | Explicit Single forecast / Compare C0–C3 inputs radios; only the chosen controls render |
| Choose comparison | Opens context/model review directly; single-model picker, acknowledgement and run button are hidden; its automatic legacy preview is stopped |
| Review/save comparison | Authoritative source/group/time checks and separate acknowledgement remain required; busy review/save disables shared source/task controls |
| Save and open comparison | Reuses the stable save key, validates the owned saved response, closes the modal and navigates to `/demo/context-comparisons/{id}`; never starts model computation |
| Saved comparison is READY | A visible notice explains that curves have not run; Run or resume comparison starts sequential execution and announces the number of results saved |
| Existing READY history row | Open and run comparison reaches the same saved request; completed history retains View comparison result |
| Run a single forecast | Successful one-group runs open their saved forecast result; multiple/unfinished groups open their saved request status |
| Create conflict or closed/changed review | A failed create stays in the modal with its error; closing, owner changes or selection changes suppress late redirects; leaving the comparison page stops scheduling subsequent contexts |

Validation on the installed production web build:

- Three new behavior checks failed before implementation: separate task controls, single-result navigation and comparison save handoff. The final full frontend suite passed **225 tests across 31 files**, including two additional conflict/closed-review checks. Focused ESLint and TypeScript passed.
- **16 Playwright checks passed**: three comparison flows and five shared meal-selection flows on each of desktop/mobile. Auth/API requests were fully intercepted by authored fixtures; no provider calls, real model execution or existing meal/result content was used. The comparison flow proves automatic save navigation, zero execution until the run button is clicked, zero legacy create requests, four sequential results, persistence on reload and no extra execution on history reads. Leaving/resuming preserves one in-flight result and executes only the remaining contexts.
- The shared independent-group browser case proves automatic status-page navigation, partial failure, retrying only the unfinished group and one retained request. Planned/logged quick-add, complete-day selection, removal, account-time formatting and 320–1440-pixel geometry remain covered. Comparison screenshots were visually inspected for desktop/mobile layout; this does not replace pending human accessibility/200%-zoom/screen-reader acceptance.
- Only the web image/container was rebuilt and installed; web/API are healthy on 3001/8000. The API container, private environment, durable controls, saved records, artifacts and unrelated port-3000 application were not changed by this follow-up. No new migration or backend inference behavior was introduced. Existing backend/native-model evidence was reused, not rerun or relabelled as new accuracy validation.
- Existing JSDOM full-document-navigation and scope-rerender `act` warnings remain informational; real browser navigation passed. Public-file/evidence/diff checks and the final local code-only Graphify refresh are recorded at handoff. Semantic document extraction is not implied.

Current steps for a new comparison: select saved food, open forecast review, confirm grouping, choose Virtual patient and **Compare C0–C3 inputs**, select/prepare an owned source and keep its valid account-local start, select input levels/models, review and acknowledge, then **Save and open comparison**. On the saved page choose **Run or resume comparison**; curves and per-context status appear below. For an already saved READY comparison, open it from Input comparisons and run/resume directly—do not create another batch.

Formal 82-case totals and the single-account activation exception remain unchanged. Newly trained profiles, independent accuracy/calibration, human acceptance and off-device recovery remain separate gates.

## Delivered behavior

Saved-meal review offers **Compare C0–C3 inputs** in its virtual research branch, shared by meal entries and breakfast/lunch/dinner/snack selections. The comparison has its own context/model choice, authoritative review, acknowledgement, immutable save and sequential run/resume. **Prepare 48-hour source for comparison** provides the longer context for explicitly mapped personal food. Original simulation meals stay with their own source; start the 48-hour protocol and log/select meals in that simulation for native LightGBM. Source/input changes invalidate the review; leaving the comparison view unmounts its scheduler. Completed variants are never scheduled again by a saved-request retry.

**Input comparisons** in the simulation navigation and **Saved input comparisons** in forecast history lead to `/demo/context-comparisons`; each saved row has a visible result button and an owned detail URL. Account-local origin/forecast times, context toggles, one selected interval band, observed history and an accessible table remain available outside the modal. Overlapping curves remain overlapping. Explicit owner-scoped closing of unfinished work preserves completed results.

| Experiment | Implemented input levels | Meaning |
|---|---|---|
| Frozen pinned Chronos | C0–C3 | Same checkpoint and two-hour history; progressively supplied recorded-event/nutrient channels |
| Frozen native LightGBM diagnostic | C0–C2; C3 BLOCKED | Same events-trained 127-feature layout plus horizon; withheld inputs use missingness masks; 24-hour history |
| Separately trained LightGBM | Research tooling; application option unavailable | Separate 89/113/127/133-feature candidates, pending qualified data, independent calibration/evaluation and verified packaging |
| Dexcom sandbox | Existing C0-only trend unchanged | Meal composition remains associated context and does not change its curve |

Calories are displayed information, not predictors. Additional input may have no useful effect. Virtual remapping does not turn app meals or simulator preset futures into matched outcome truth.

## Architecture and managed development

The modular monolith adds `/api/v1/research/context-comparisons` capabilities, preview, create, history/detail, execute-next and explicit owned invalidation routes. Model/context/schema/UUID validation and private no-store responses are enforced. Preview never computes a forecast. Feature authorization requires an independent environment flag, maximum-two-owner allowlist, verified non-anonymous Auth session, signed synthetic/disposable tags and durable admission. The reviewed OpenAPI snapshot adds six paths/seven operations and three request schemas; an exact comparison verified zero changes to pre-existing paths or schemas.

The dedicated project is `ecynkzptuslkuhjikzfc`. CLI-created local migration files are aligned to their recorded managed apply versions without editing applied SQL:

- `20261203084735_context_comparison_research.sql`: five owned tables, immutable snapshots/results, composite references, fenced claims and shared logical storage reservations.
- `20261203084957_context_comparison_trigger_guard.sql`: fixed the initial cross-table trigger's invalid `old.response` reference.
- `20261203090324_context_comparison_admission.sql`: durable availability, signed test-account admission and legacy selected-meal shared-lease guard.
- `20261203092142_context_comparison_test_admission.sql`: narrowed privileged Auth lookup to a boolean helper. Service role deliberately cannot SELECT Auth users directly.

The deployed local topology remains one API worker with the shared process lock. Database leases additionally coordinate supported research claims. Multiple-worker direct legacy inference is not an admitted deployment. Resource limits are soft admission/commit limits, not process cancellation: 180 seconds per variant, 300-second fenced lease and 2 GiB sampled process RSS. Up to eight unique computations, ten groups/retained batches per owner and bounded snapshots/responses share the existing 400 MB logical budget including its 100 MB reserve. Physical provider headroom remains unverified.

The Supabase security advisor flags the private comparison control as INFO for RLS with no client policy. This is intentional default-deny: only the trusted service role can access that control. No broader Auth-table or client-control policy was added. [Supabase linter explanation](https://supabase.com/docs/guides/database/database-linter?lint=0008_rls_enabled_no_policy).

An attempted bulk invalidation migration was rejected by automatic approval review because it could disrupt every unfinished comparison. It was removed, never applied, and replaced by the existing explicitly confirmed owner-scoped close route. The approved epoch guard still fences older work without deleting results or promising cancellation.

## Validation

All fixtures were independently authored or generated tagged disposable owners. No existing user's record contents, credentials, provider token or research outcome was used as a test fixture.

| Check | Observed result |
|---|---|
| Backend plus relevant adapters/metrics/research regression | 491 passed in the final full selected backend/research run |
| Full frontend Vitest regression | 220 passed across 31 files in the final run |
| Desktop/mobile Playwright | Six desktop/mobile checks passed, including modal-close scheduling and persisted progress |
| Managed PostgreSQL transaction | 22 named checks PASS; all generated owners/rows/control changes rolled back |
| Real Auth/API/models/export/delete | 13 checks PASS, seven real-model successes and one explicitly BLOCKED frozen C3; parent PARTIAL; generated owners deleted |
| Offline real-model diagnostic | 11 calls passed shape/identity/resource guards; no database/provider requests or targets |
| Metadata-only candidate inventory | 649 unselected source-qualified IDs; zero overlap with selected/reserved keys; qualification remains BLOCKED_PENDING_AUDIT |

Representative commands:

```text
python .cache/gl24-python.py -m pytest backend/tests tests/research/models/test_chronos2_adapter.py tests/research/models/test_forecast_adapters.py tests/research/test_m2_metrics.py tests/research/test_context_comparison_protocol.py tests/research/test_context_comparison_profiles.py -q -p no:cacheprovider
node node_modules/vitest/vitest.mjs run
node node_modules/@playwright/test/cli.js test --config playwright.comparison.config.ts --reporter=line
docker compose build api web
docker compose up -d --no-deps api web
```

Windows runners used the installed Codex Python and Node dependencies; no package/library upgrade was performed. The existing FastAPI/httpx TestClient deprecation warning is recorded, not converted into a test failure or an unsolicited dependency migration. Production Next.js build/type checking passed with both new routes.

The SQL fixture verifies idempotency/conflict, own/other-owner RLS, composite ownership references, immutability, claims/duplicate denial, lease recovery, attempt fencing, output shape, success state, account cascade, default-off/capability admission, foreign sessions, untagged denial, legacy lease guard, operator epoch fencing, explicit invalidation, atomic creation and revoked-session read denial. Its service-role probe catches the Auth privilege boundary that a postgres-only test would miss.

The live scoped fixture used a child process with its own enabled environment, while the running API's comparison flag stayed off. It tested real JWT validation, owned authoritative preview, repeated create, cross-account read/execute denial, seven actual computations, success reuse, all five new export tables, disabled-execution/readable-history behavior and fresh-password account deletion. The initial run finished in 38.358 seconds; the expanded final run finished in 40.063 seconds and additionally proved simultaneous-create idempotency, concurrent model-busy admission and explicit owner-close isolation. It made zero provider calls, read zero existing meals, wrote no login credentials and deleted both generated owners. It restored durable comparison control to disabled. These checks do not stand in for human acceptance or all concurrency/restart variants.

### Model sensitivity, not accuracy

The independently authored offline diagnostic used the existing pinned local weights and native bundle, with no matching outcomes. Its first call including cold load took 13.095919 seconds; the other calls ranged from 0.006831 to 0.129520 seconds. Total measured time was 13.948502 seconds, with peak sampled process RSS **1,001,467,904 bytes**. All were within the configured limits. These are one-run observations, not a representative p95 latency study.

| Contrast | Maximum point difference, mg/dL |
|---|---:|
| Chronos identical repeat | 0 |
| Chronos changed carbohydrates | 0 |
| Chronos equal-carb changed protein/fat/fibre | 0.0000152587890625 |
| Frozen LightGBM changed carbohydrates | 3.553019320921635 |

At the frozen 0.001 mg/dL diagnostic tolerance, the tested Chronos meal contrasts remain effectively invariant. LightGBM shows carbohydrate sensitivity. Neither observation proves meal causality, useful forecasting accuracy, calibrated coverage or incremental context benefit. App responses explicitly retain `NO_MATCHED_OUTCOME`.

### Research data and new profiles

The read-only inventory of the ignored MetaboNet subject manifest found 300 selected development IDs and 649 unselected candidate keys: Loop 432 train/89 validation/90 calibration; ReplaceBG 31 train/3 validation/4 calibration. Metadata SHA-256: `e2927b56401bf449bcac03c01910e9dbd0f191efcd25dfb4e8489862b678ee2e`. Source-qualified overlap with existing selected/reserved keys was zero. No outcomes were opened and no candidate was reserved by this audit.

These counts do not prove distinct untouched people, rights approval or complete historical access records. Cross-source aliases/access require review. Current MetaboNet feature inputs lack protein/fat/fibre. UOM insulin semantics also need their separate review. Thus no new real-data C0–C3 training, fresh holdout, calibration or independent confirmation is claimed.

The new manifest helper rejects consumed/unknown holdouts, role-crossing aliases, sandbox data, incomplete channel/rights/insulin/time-provenance audits and non-metadata payloads. Train-only candidate tooling uses the same eligible examples across four levels, three subject folds and two leaf counts: 24 fold fits plus four refits, on authored data only. It preserves old artifacts, returns unvalidated point candidates and does not admit them to the app. Packaging/calibration of real eligible new artifacts remains conditional work.

Paired metric tooling keeps attempted/failure/unscored counts, fixes the event cohort/model identity, uses participant-macro deltas and a seed-20261203, 20,000-draw participant bootstrap. The six-comparison family is frozen; descriptive and multiplicity-adjusted intervals are distinct. Exploratory statistical direction does not become independent confirmation or an app accuracy badge.

## Preservation

Before/after aggregate fingerprints use `md5(string_agg(to_jsonb(row)::text, '' order by id))`. They match after migrations, transactional fixtures and live acceptance cleanup:

| Existing table | Count | MD5 |
|---|---:|---|
| meals | 6 | 6979388b904d7ad161fc6896ac1f39f1 |
| forecasts | 4 | 096ddc354ac40d0f4cdff73e85562a03 |
| sandbox forecast requests | 1 | 83e0a3ca2762c07d1ecba897b817df43 |
| sandbox forecast predictions | 1 | d0e70f6cce467b45c29928cdb8df8c79 |

Zero new comparison requests/inputs were retained after acceptance cleanup. The user's existing Dexcom pilot, food snapshots, UTC instants, personal totals and old model artifacts were preserved.

## Acceptance gaps and operation

The [82-case ledger](../testing/context-comparison-results.json) records complete, partial, blocked and unrun variants honestly. Core fixture/transport passes do not pass untested concurrent reservations/creates, the complete restart/failure matrix, full new-profile artifact admission, physical provider capacity, human keyboard/200%-zoom/screen-reader review, off-device restoration or independent research confirmation.

The shipped template remains default-off. Local use is at `http://localhost:3001`; API is on port 8000 and the unrelated port-3000 app is untouched. The user separately approved the exact owner/model/context exception recorded below. The existing Dexcom exception was not used as substitute permission. Operator control is `scripts/dev/set_context_comparison_control.py`; disable the durable control before setting the environment false/recreating the worker. Do not drop tables or overwrite frozen models. An older image without these reader routes preserves rows but does not provide comparison UI access.

### Approved single-account local comparison pilot

The user explicitly approved **“Enable this scoped local pilot with checks pending.”** At **2026-12-03 16:04 UTC / 11:04 EST**, the private local environment and durable comparison control were enabled for exactly the existing disposable test owner. The shipped `.env.example` remains false/empty/false. Only the API container was recreated; API/web are healthy on 8000/3001 and the unrelated port-3000 app was untouched. Existing Dexcom settings and its separate durable admission were not changed.

The older account predated the new mandatory synthetic-account marker. Preflight verified its existing disposable tag before adding only server-managed `app_metadata.synthetic=true`. No ordinary account was retagged, no allowlist was broadened and no check was relaxed. **Sign out and back in once** so the browser receives fresh signed claims; an already issued JWT does not automatically gain that marker.

| Deployed activation check | Observation |
|---|---|
| Exact existing owner, signed synthetic/disposable admission | PASS; one account in both runtime and durable scope |
| Chronos comparison | Offered for C0–C3 with virtual sources |
| Frozen LightGBM diagnostic | Offered for C0–C2, with its original 24-hour history/48-hour-protocol requirements; C3 remains unsupported |
| Newly trained LightGBM profiles | Unavailable: `NO_ADMITTED_CONTEXT_PROFILE_ARTIFACTS` |
| Non-allowlisted generated tagged owner | Capabilities disabled; execute-next denied with 403; exact fixture removed |
| Unauthenticated / wrong-origin probes | 401 / 403; private no-store capabilities |
| Nonexistent request execution probe | Rejected with 422, matching the existing trusted-write mapping of PostgreSQL `P0002`; no inference started |
| Saved reader page | `/demo/context-comparisons` responds 200; prior authored browser tests cover its signed-in interaction |
| Provider calls / model calls / retained comparison writes | 0 / 0 / 0 during activation |
| Temporary verifier cleanup | Both fresh sessions signed out with local scope; generated unlisted owner deleted; existing browser sessions preserved |
| Aggregate preservation | Same six meals, four old forecasts, one sandbox request/prediction and all four prior fingerprints; zero new comparison requests/inputs |

An initial preflight stopped before changing settings because the marker was missing. A later verifier mistakenly expected 404 for the nonexistent-request probe; the activation script disabled durable admission, restored private configuration and recreated the API before proceeding. Source inspection confirmed the existing 422 contract. The corrected bounded verification then passed. This observed rollback does not pass every formal restart, in-flight or image-rollback variant.

**Human accessibility and off-device recovery remain pending under the approved exception.** The same-computer vault is not off-device recovery. Physical provider headroom, remaining full acceptance matrices, suitable new-profile data and independent accuracy/calibration remain unproven. The 82-case totals remain **28 PASS / 46 PARTIAL / 7 BLOCKED / 1 NOT_RUN**; CA-P9-007 records this runtime observation but remains PARTIAL. No public or personal-CGM release is authorized.

To try it: sign into the existing test account at `http://localhost:3001`, select saved meals in Meal Log, open forecast review, choose the virtual-patient context and confirm grouping, then open **Compare C0–C3 inputs**. Use a qualifying 48-hour virtual source for the frozen LightGBM diagnostic; original simulation meals keep their original source. Review and save before running. Saved results remain available under **Simulation → Input comparisons** at `/demo/context-comparisons`. This does not add C1–C3 to the separate Dexcom C0-only trend.

### Final verification checkpoint

Validation used the working tree based on commit `381735f`. Final selected backend/research regression: **491 PASS**; full frontend: **220 PASS**; desktop/mobile Playwright: **6 PASS**. Focused Ruff, ESLint, TypeScript, additive OpenAPI snapshot and production API/web builds pass. The public-file audit inspected 882 Git candidates with zero credential/private-file findings and no missing image exclusions. The installed local containers serve ports 8000/3001; the comparison execution environment and durable control are enabled only for the explicitly approved existing disposable owner, as recorded above. The actual 82-case totals are in the ledger.

The evidence validator checks unique case IDs, R01–R16 coverage, phase/status totals, complete-variant flags, local links and the four migration files. This is evidence-structure validation, not human/scientific acceptance. The final code-only Graphify refresh follows these supported edits; its observed status is reported in the assistant handoff. Documentation semantic indexing is not implied.
