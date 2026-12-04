# Research-data qualification decision

Date: December 3, 2026 (America/New_York). Status: **AUDIT COMPLETED; NO COHORT ADMITTED FOR FRESH CONFIRMATION**.

The user authorized data qualification first, then fresh evaluation, new intended LightGBM profiles and conditional Dexcom expansion. They additionally authorized inspection of the Manchester V1.0.4 archive and Downloads for missing documentation. This cycle completes the qualification investigation and its reproducible guards. It does not waive the existing unopened-outcome requirement or manufacture eligible subjects to start the dependent stages.

## Important correction to the earlier inventory interpretation

“Unselected for later development” does not mean “never accessed.” The earlier [metadata inventory](context-withholding-exploratory-2026-12-03.md#candidate-data-audit) established that the recent inventory itself opened no candidate outcomes. It did not establish historical non-access. The October [intake report](metabonet-intake-audit-2026-10-16.md) explicitly describes training-file numeric profiling before development selection.

The retained intake JSON and preparation protocol refer to exactly the same training file SHA-256, `2a6a3478d0f3f17b660ec88171af1113ff68d422d8ac1e5de325b12e6886dc3a`. Source profiles cover all **761 Loop / 188 ReplaceBG** identities and all source rows; the positive/zero/negative/missing CGM partitions account for every row. This includes the later 300 selected and **649 unselected** development identities. The historical source-wide numeric access is corroborated by the executed aggregate artifact, rather than inferred merely from current code.

| Qualification item | Observed decision |
|---|---|
| Candidate IDs | 649: Loop 611, ReplaceBG 38 |
| Prior source-wide numeric aggregate exposure | All 649; established from retained evidence without reopening their values |
| Literal unopened-data confirmation eligibility | 0 under the current frozen gate |
| Original model fitting on every candidate | **Not established**; publisher training membership and aggregate access are distinct from our fitting population |
| Source/ID identity overlap with selected/reserved keys | No candidate collision admitted; duplicate/overlap evidence is rejected |
| Bare-ID namespace cautions | 13 strings recur across candidate sources; 130 candidate bare-ID strings also occur in another selected/reserved source namespace. These are **not** identified shared people |
| Global participant/alias independence | Unverified; no cross-study mapping supplied or found in the inspected documents |
| MetaboNet schema | CGM, basal, bolus and carbs columns exist; protein/fat/fibre do not |
| Per-person/window completeness | Not measured in this audit; column presence does not prove reliable observation coverage |
| MetaboNet source/release permission evidence | Public terms reviewed; exact supplied-release permission/acceptance records remain missing |
| New model/evaluation admission | None; no roles frozen, outcomes scored, weights fitted or calibration changed |

Prior descriptive aggregate quality assurance is not equivalent to inspecting individual forecast errors or adaptively tuning on a test cohort. This finding does **not** prove that these data are statistically unusable for every research design. It prevents a literal “never opened” claim under the current gate. A different design allowing disclosed, non-adaptive aggregate QA would need an explicitly reviewed protocol and would still require identity, rights, access-history and precision evidence. This audit does not silently adopt that design or relabel prior exposure as absent.

## Terms and provenance reviewed

The publisher describes different access tiers and source-specific licences; its [current about page](https://metabo-net.org/about) does not provide a single blanket licence for every component. The original [Loop download page](https://public.jaeb.org/dataset/560) and [ReplaceBG download page](https://public.jaeb.org/dataset/546) specify attribution, responsibility and acknowledgement conditions. Reading these pages is not evidence that the user's exact MetaboNet v1.2 download satisfied all applicable conditions. No agreement was accepted, form submitted, account registered or provider contacted on the user's behalf.

The existing dictionary remains useful for documented units and previous-five-minute insulin amounts, but not proof of complete raw pump coverage, actual carbohydrate logging latency, cross-study identity or usage permission. The current schema cannot supply C3 by filling missing protein/fat/fibre with zero. Source-specific semantics and chronological availability still need qualification before a new intended training/evaluation cohort is frozen.

## User-specified Manchester archive

`ManchesterCSCoordinatedDiabetesStudy-V1.0.4.zip` contains 127 file members, including 113 CSV members. Only its archive inventory and root `LICENSE.md`, `README.md` and `CITATION.cff` were interpreted. The archive was hashed as opaque bytes; no participant CSV, notebook, Python script or HTML asset was executed/read as clinical data.

The root licence identifies **CC BY 4.0**. The README describes glucose, insulin and nutrition, including carbohydrate, protein, fat and fibre. This confirms a useful documented full-nutrition source. It does not grant rights to unrelated MetaboNet components.

The archive root has release marker `ea52718`, matching the project's pinned T1D-UOM V1.0.4 commit `ea52718b41cd27286df46acf87825555d4ec0463` in `research/datasets/t1d_uom.py`. The [October M2 report](milestone-2-model-results.md) already evaluates that release with C0–C3 contexts, and subsequent refinement consumed its validation/calibration/test roles. Thus this is a copy of the already-used release, not evidence of new participants or an unopened confirmation cohort. The release marker is not claimed to independently verify every old CSV byte.

Archive SHA-256: `f9725405a0761e4e6f51be7a0ea0a221e58afe8eda96ecedb213998cf382526c`.

| Documentation | SHA-256 |
|---|---|
| Root licence | `7e7170e3cebf88a9f60c7b8421418323c09304da1af4d5e90f4da1dc1c8a2661` |
| README | `edf20e7b7e2b68c7ba34d8eba10e45de804fcfc1fb8a477eeb459d0193c4ca61` |
| Citation | `487e5f14467c6ecc94e41e23bbcabc7e2b1299c991dbedc641bc5a32f0788934` |

## Downloads search and its limits

The authorized recursive Downloads search indexed **26,785 filenames and 139 ZIP member inventories**, with zero archive-read errors. It inspected 54 targeted README/licence/terms/permission/identity/access-log text documents no larger than 1 MiB. No depth limit was used and the 50,000-file safety cap was not reached; 1,301 dependency/build directories were excluded. An earlier depth-four scan is retained separately and superseded.

No relevant MetaboNet/Manchester/Loop/ReplaceBG document or candidate mapping matched this scope. This means no evidence was found by the described search, not proof that no record exists anywhere. Unrelated documents, binary office/image contents, clinical rows and dependency/build contents were not broadly inspected. The private receipt remains `.cache/data-qualification/downloads-document-search.json`; no unrelated filenames/content are published.

## Implementation and validation

- [Pinned qualification configuration](../../config/context-data-qualification.json) binds the subject manifest, retained intake aggregates and preparation protocol by exact SHA-256.
- [Assessment helper](../../research/evaluation/data_qualification.py) verifies matching training-file identity, source populations/row totals, numeric partitions, strict selection types and source-qualified non-overlap. It emits aggregates only and keeps bare-ID cautions distinct from verified person links.
- [CLI](../../scripts/research/qualify_context_data.py) reads allowlisted JSON metadata names under ignored evaluation artifacts. Hash mismatches, path escapes and private prediction/raw-data paths fail closed. It creates a new aggregate report directory and refuses to overwrite existing evidence.
- The older inventory now explicitly states that its no-new-outcome-read flag is scoped to that inventory and does not attest historical access.

**41 focused tests pass**, including 13 new qualification cases plus existing protocol/withholding regressions. Tests cover prior aggregate access, unknown access, different input hashes, population/row/partition disagreement, duplicate/overlapping identities, boolean selection, namespace caution, tampered JSON, raw/private path rejection and immutable report writing. Python lint/format passes. No UI/API/schema/model change occurred; prior frontend/browser evidence is reused rather than rerun without a relevant change.

The actual retained aggregate report is `artifacts/evaluation-results/context-data-qualification-v1/qualification-summary.json`. Protocol SHA-256 is `2b31559fa9fbe9413742426015fd6e9b201101117bc52f14a5e2848d43f79de5`. Intake JSON SHA-256 is `137ce763e7e2b742015038689ca8797114bf8c3660d29f61ccc8f7a11f25c7fc`; preparation protocol SHA-256 is `a4e976b788c2a3324dcbc9f6b742c582d6f0548806db3948290f8eab95ed2e6f`. Neither source artifacts nor research values were rewritten.

The retained qualification-summary SHA-256 is `6f1a8ad85f94a0d32c2eb6d2de9d28b960e7143f6c621e4018b75bf6bfcef173`. This is an assessment report, not a training/admission manifest: existing `freeze_manifest` and application admission remain separate and unchanged.

Reproduce from the repository root in the configured Python environment:

```text
python -m scripts.research.qualify_context_data --output artifacts/evaluation-results/NEW_PRIVATE_QUALIFICATION_RUN
python -m pytest tests/research/test_data_qualification.py tests/research/test_context_comparison_protocol.py tests/research/test_context_withholding.py -q -p no:cacheprovider
```

The metadata audit does not load a model, raw Parquet/CSV values or stored private predictions. It freezes no candidate subject roles and writes nothing to the application database.

## Ordered next stages

1. **Data qualification investigation: completed, decision blocked for fresh admission.** Obtain an appropriate rights record and source-linked identity/access provenance. For the current literal unopened gate, obtain a genuinely unexposed cohort with the required channels and a development-based precision justification before outcomes are opened. The user has not supplied such a cohort.
2. **Fresh accuracy and interval coverage: not started**, because stage 1 admitted no eligible cohort. The completed consumed-development diagnostic remains exploratory and current app meals retain `NO_MATCHED_OUTCOME`.
3. **New intended LightGBM profiles: not trained/admitted.** They need qualified training/selection data, complete C3 nutrients, separate calibration and confirmation. No zero-filled substitute or frozen event-model C3 was fabricated.
4. **Conditional Dexcom expansion: unchanged and blocked.** A local UOM archive is not source-matched insulin/nutrition for a Dexcom patient. Verified source context, source-specific adapters and transfer evidence remain required.

Core acceptance remains **61 PASS / 15 PARTIAL / 6 BLOCKED**, visualization **20 PASS**. The four user-confirmed human checks remain passed. Off-device recovery, provider physical/WAL telemetry and the documented Chrome/physical-device limits are separate operational work. No scientific gate is waived because the user authorized proceeding in order.
