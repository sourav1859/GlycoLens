# Dexcom C1–C3 readiness delivery — December 4, 2026

The authorized assessment increment is implemented. **Dexcom C1–C3 execution
remains disabled.** This is observation preparation and a readiness explanation,
not an executable model adapter or scientific admission. Existing C0 trends and
virtual C0–C3 comparisons retain their behavior. See [ADR 0035](../decisions/0035-dexcom-retrospective-readiness.md).

## Behavior and review boundaries

- New owner-scoped GET `/api/v1/integrations/dexcom/sandbox/context-readiness`
  reads existing imported records, with configured sandbox-owner and trusted
  disposable-tag checks. RLS remains the authoritative database read boundary.
  A connection generation/revision/state change during reading returns 409.
- The source adapter keeps occurrence, import, first-seen and revision identity.
  Availability is bounded by capture; context events are bounded by the latest
  eligible glucose source origin. Delayed import is explicitly retrospective.
  Newer moved/deleted events cannot resurrect older doses. Conflicting
  identities, wrong owners/connections and malformed values do not count.
- Provider insulin `units` becomes dose `U`, with fast/long subtypes retained;
  carbohydrate `grams` becomes `g`. No basal rate, missing insulin, nutrition,
  timestamp shift or patient-meal linkage is fabricated. User-entered coverage
  remains unverified; a numeric zero event differs from an absent event.
- The response exposes aggregates only: two-hour/six-hour usable event counts,
  24/288-sample aligned glucose completeness, source/check time, source age and
  per-level blockers. Dose values, provider IDs, tokens and raw rows are absent.
  Assessment/execution/admission flags are fixed literals in the response model.
- **Settings → Data connections → Dexcom sandbox → Additional input readiness
  (C1–C3)** displays all three unavailable contexts. Expand **Review C1–C3 source
  requirements** for evidence and reasons; **Refresh C1–C3 assessment** only
  checks saved records. The same panel appears in a meal review after choosing
  the Dexcom sandbox glucose context. All times use the saved account timezone.
- Owner/source scope changes discard old responses. A failed refresh clears old
  counts. Existing sync controls remain the only 24/48-hour import flow; no
  duplicate importer, model call, write, new permission or schema is introduced.

## Validation

All fixtures are independently authored; they are not copied sandbox records.

| Check | Observed result |
|---|---|
| New backend adapter/API tests | 23 pass, included in the full suite |
| Full offline backend regression | 533 pass; actual external network blocked |
| New readiness component tests | 4 pass |
| Full frontend regression | 256 pass across 37 files |
| Frontend lint / TypeScript | Pass |
| Backend focused Ruff / reviewed OpenAPI | Pass |
| Production API/web images / installed health | Build pass; both containers healthy; API health OK, web 200, anonymous readiness 401 |
| Installed Edge / mobile WebKit authored journeys | All 22 cases validated: 18 passed initially, four passed after test-only assertion corrections |
| Privacy / diff | No public-file/credential findings, image exclusions complete, nine repository skills valid; whitespace check passes |

The Windows Python environment lacks Authlib, so API tests ran in the existing
pinned Linux API image, without network/provider credentials, using the existing
test package read-only. Starlette's existing httpx deprecation warning remains.
The first authored adapter tests caught naive stored timestamps and a diagnostic
ordering issue; both were corrected before the final passing backend run.

Browser requests use authored Auth/API fixtures against the installed web app; no live provider sync or model inference is invoked by these browser checks. The new read-only assessment is tested through FastAPI with synthetic authenticated sessions; this increment does not claim new live managed-RLS acceptance. The initial browser failures were a strict locator matching two identical C1/C2 explanations and an existing assertion for superseded dinner-specific wording. Only the test assertions changed; the other 18 passing journeys remain valid. Captured authored desktop/mobile panels were visually inspected.

These are engineering/transport checks. They do not establish accuracy,
complete real insulin delivery, source nutrition or eligible C1–C3 execution.
Core Plan 26 stays **61 PASS / 15 PARTIAL / 6 BLOCKED**; visualization stays
**20 PASS**. The four confirmed human checks remain closed, and Chrome remains
explicitly deferred. No managed schema/provider setting, serving model, pilot
scope, research source weights or frozen evaluation code changes.

## Remaining requirements

1. Verified insulin/basal coverage and availability provenance for the same
   Dexcom source patient, including no-event versus missing-record semantics.
2. Source-matched carbohydrate meals for C2, plus protein/fat/fibre for C3.
   Personal saved meals cannot provide this linkage by assumption.
3. Reviewed source-specific model input preparation/transfer and compatible
   artifacts. The frozen native LightGBM model has no C3 nutrient features;
   independently qualified final serving profiles remain unavailable.
4. Qualified independent matched-outcome data for fresh accuracy/coverage and
   appropriate calibration. Synthetic Dexcom sandbox data cannot satisfy this.
5. Separate outstanding physical-device and whole-project/off-device/managed
   recovery prerequisites, with Chrome left aside at the user's request.

Preparing or displaying this assessment does not waive any of those gates.

## Delivery receipt

The production API and web were rebuilt and installed in the existing local Compose services on 8000/3001; both are healthy. The code-only Graphify refresh completed with 6,418 nodes, 15,642 edges and 437 communities. The existing optional SQL parser is still absent, so 44 SQL files are omitted; no parser install, semantic document extraction or LLM relabeling was attempted. Generated graph/cache files remain private and excluded from Git.

Reproduction: run the new backend assessment suite (or backend/tests) in the pinned offline API image, pnpm test/lint/typecheck in frontend, and pnpm exec playwright test --config playwright.dexcom-readiness.config.ts against the built app. Full first browser run: 18 passed, four assertion failures; targeted corrected-case run: four passed. All 22 unique cases therefore have current passing evidence with unchanged application code.
