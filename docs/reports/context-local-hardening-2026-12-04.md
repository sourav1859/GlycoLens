# Context comparison: work independent of new research data

Date: December 4, 2026. Scope: the five user-approved local engineering tasks.

## Delivered status

| Task | Result | Remaining boundary |
|---|---|---|
| Acceptance reconciliation | COMPLETE: current case observations link the completed retrospective, stress and packaging evidence; earlier observations retained | Original 61 PASS / 15 PARTIAL / 6 BLOCKED and visual 20 PASS preserved |
| Installed Chrome | BLOCKED at OS process launch; installed version 158.0.8127.91 identified and scoped elevated launch still returns EACCES | A supported launchable Chrome environment is required before its app journeys can run |
| Local resource measurements | COMPLETE: two fresh offline containers, 114 predictions, exact repeated medians, process/whole-cgroup measurements | Authored workload; no representative population/concurrency or new serving-profile admission claim |
| Local recovery hardening | COMPLETE: external-digest backup integrity, separate fresh restore container, application-reader ownership checks and 43 SQL checks | Authored dependencies and SQL transport shim; not complete managed Auth/PostgREST/project or off-device recovery |
| Future source-context contracts | COMPLETE preparation: strict draft evidence schema and synthetic tests, no executable adapter | Actual source semantics, independently reviewed evidence and model transfer/admission still required |

No app API, UI, managed schema, pilot admission, environment controls, model weights or calibration change. No new dataset is opened. The four user-confirmed human accessibility checks stay closed. These engineering results do not change accuracy claims or enable Dexcom C1-C3.

## Resource methods and observed results

[Launcher](../../scripts/validation/run_context_resource_checks.py), [profiler](../../scripts/validation/profile_context_resources.py), [sampler](../../scripts/validation/resource_sampler.py), [aggregate receipt](../testing/context-resource-validation.json).

Each family runs in a new container from the existing immutable cached API image, with no network, read-only source/model mounts, no forwarded provider credentials, 2 CPUs, a 2 GiB limit and generated-container cleanup. The running app is not restarted. The existing seven options and the twelve offline-only retrospective folds are separate experiments, not nineteen app offerings. Each variant receives six identical authored requests: its first call and five warm calls. The shared Chronos model is initialized once, so later context first calls are not independent model-cold loads.

| Measurement | Existing seven | Quarantine twelve |
|---|---:|---:|
| Predictions / failures | 42 / 0 | 72 / 0 |
| Imports and initial adapter/package loading, seconds | 13.510 | 3.323 |
| Process CPU seconds in measured region | 18.750 | 3.210 |
| Sampled process RSS peak, bytes | 995,205,120 | 157,270,016 |
| Kernel cgroup lifetime memory peak, bytes | 970,178,560 | 108,277,760 |
| Samples | 740 | 131 |
| Largest observed sample gap, seconds | 0.438 | 0.071 |
| Largest repeated median difference, mg/dL | 0 | 0 |
| Container OOM / OOM-kill counters | 0 / 0 | 0 / 0 |

Sampling requests 20 ms intervals; actual scheduling/GIL gaps are reported. Sampled process peaks are lower bounds. Kernel cgroup peak covers the fresh container lifetime, including imports before the sampling region. Process RSS and cgroup-accounted memory differ in shared-page/cache accounting and must not be treated as the same measurement. Only the current process is sampled; the cgroup covers the whole container. Small-sample empirical warm p95 values are retained per variant in the receipt, not claimed as stable service SLOs. Chronos C0's first prediction took 2.471 seconds; the largest warm p95 among existing variants was 0.126 seconds. The maximum quarantine warm p95 was 0.000303 seconds. These results do not establish real-data latency, multi-user capacity or leakage-free scientific performance.

## Recovery integrity and application readability

[Restore runner](../../scripts/validation/validate_context_comparison_restore.py), [integrity checker](../../scripts/validation/restore_integrity.py), [sanitized receipt](../testing/context-local-restore-validation.json).

The runner creates only generated, network-disabled PostgreSQL 17.12 containers without host ports and with tmpfs storage. It applies the six existing comparison migrations to authored dependency tables/functions, creates the authored successful result, dumps it and records an externally anchored manifest containing dump size/hash, immutable image, migration hashes and source table fingerprints. Size, format, scope and trusted manifest/dump hashes are checked before `pg_restore` into a second clean cluster. The externally recorded digest is needed for later verification; a co-located editable manifest alone is not an independent trust anchor. This is integrity checking, not encryption, signing, anti-malware inspection or authorization to restore arbitrary archives.

All five comparison table fingerprints match, all 43 SQL checks pass before and after restoration, and concurrency/idempotency/reservation checks pass. The actual application `get_request` reader uses a narrow local SQL transport shim executing under `authenticated` with authored JWT claims: the owner receives its successful result and a foreign owner receives 404. The application Auth provider and PostgREST service are not present. Existing managed Auth/RLS and process-crash results remain separate evidence; the dependency stubs cannot prove their full recovery. Both generated containers are removed in `finally`.

The standalone integrity command rechecks the already-produced private authored dump without restoring a database. Mutation tests reject damaged/missing dumps, changed manifests, wrong anchors and incompatible scope/format. No cloud backup, real-account export, secret-key backup or public artifact is created by this local rehearsal.

## Source-context preparation

[Draft schema/assessment](../../research/evaluation/source_context_contract.py), [authored tests](../../tests/research/test_source_context_contract.py).

The module is not connected to the application registry, provider connector or capability API. It accepts only explicitly typed Dexcom-sandbox evidence with aware event and availability timestamps, same source account/person, exact 24- or 288-point five-minute CGM history, declared insulin lookback and source provenance digests. It distinguishes bolus U from basal-rate U/h; it never turns an ambiguous dose into a rate or constructs missing delivery. Unknown values remain absent; explicit zero remains a numeric observation. Calories are excluded from model inputs.

C1 additionally requires externally reviewed coverage evidence covering both bolus and basal channels over the requested lookback, available at origin. C2 requires one same-origin, source-matched carb value. C3 requires protein, fat and fibre too. Missing, duplicate, late, future, foreign-person/source and incompatible-unit evidence is rejected or produces explicit unmet requirements. Glucose bounds are a draft contract (40-400 mg/dL), not a medical safety assessment. Lookback/history parameters must later be frozen for each intended adapter; the draft is not a universal model specification.

Even a complete authored fixture reports `executable=false`, `admitted=false`, and `SOURCE_ADAPTER_AND_TRANSFER_NOT_ADMITTED`. A hash or a claimed verified flag is not independent proof of source completeness. This prepares validation infrastructure; it supplies no actual verified insulin stream, matched meal response, insulin estimate, final model, calibrated coverage or source eligibility.

## Validation and reproduction

Focused authored/source/quarantine regression: **71 tests PASS**, including 36 new operational/source-contract tests and 35 retained readiness/quarantine checks. Python lint/format pass. Existing source/model packages retain their frozen implementation contracts. Frontend/build/cloud acceptance is not rerun because no application runtime surface changes.

Final local verification: all twelve existing quarantine packages recheck successfully using authored inputs and their original external completion digest; no clinical rows are read. Evidence structure checks validate the unchanged 82 core/20 visual cases and 94 local links. The public-candidate audit checks 966 files with zero findings and no missing image exclusions. Generated validation containers are absent after cleanup, while the existing web/API containers remain healthy. Whitespace checks pass. The Chrome restriction is an OS launch error, not an automatic-approval rejection or an app assertion failure.

Run from repository root in the configured environment:

```text
python -m pytest tests/research/test_operational_validation.py tests/research/test_source_context_contract.py backend/tests/test_dexcom_context_readiness.py backend/tests/test_context_profile_quarantine.py tests/research/test_staged_context_package.py -q -p no:cacheprovider
python -m scripts.validation.run_context_resource_checks --authored-offline
python -m scripts.validation.validate_context_comparison_restore --authored-offline-restore --report .cache/comparison-restore-hardened-final.json
python -m scripts.validation.restore_integrity .cache/comparison-restore-hardened-final.authored.dump .cache/comparison-restore-hardened-final.manifest.json --manifest-sha256 DIGEST_FROM_RESTORE_RECEIPT
python -m scripts.validation.validate_context_comparison_evidence
```

The public restore receipt omits generated owner IDs, rows, dump contents and local backup paths. Dumps/manifests stay in ignored `.cache`; weights remain ignored. No downloaded model or database image is needed: cached resources are used. Supabase's current [backup documentation](https://supabase.com/docs/guides/platform/backups) also distinguishes database backups from Storage object contents; this rehearsal does not close whole-project recovery. The current changelog was reviewed; no SDK/CLI/provider migration is introduced.

## What remains

Later December 4 follow-up: the [provider audit and recovery inventory](provider-recovery-readiness-2026-12-04.md) now measure physical `/data`/WAL telemetry and prepare the whole-project runbook. Chrome is deferred by the user. The list below is the earlier checkpoint; full/off-device managed recovery and scientific/device prerequisites remain open as specified in the follow-up.

1. Installed Chrome needs an approved launchable environment; the elevated probe still fails before app assertions. Existing Edge/Firefox/mobile-WebKit engine observations are not relabelled Chrome or physical-phone evidence.
2. Physical Android/iOS evidence needs a device. The four already-passed human checks are not reopened.
3. Provider physical disk/WAL telemetry needs provider access; local cgroup metrics are not a substitute.
4. Full managed-project recovery needs a suitable isolated provider restore target, account/session/storage/configuration verification and a private off-device destination. The same-computer vault is not off-device storage.
5. Independent scientific accuracy/calibration, natural availability evidence, final serving models and Dexcom C1-C3 still require their qualified source/participant/semantic/admission prerequisites. Existing reused-cohort outcomes are not new independent observations.

No scientific/operational case is promoted merely because its locally testable subtask passed. Publication and final Graphify/public-file verification are reported at delivery.

Final code-only Graphify refresh: **6,300 nodes / 15,339 edges / 424 communities**. Semantic document/media extraction and LLM relabeling were not requested. The optional `tree_sitter_sql` dependency remains unavailable, so 44 SQL files are omitted from the graph; the actual SQL checks above supply database evidence instead.
