# Context-profile quarantine packaging and validation

December 4, 2026. Status: **PASS_QUARANTINED_PACKAGE_ENGINEERING**, application admission **false**. This delivers the user-approved next engineering step after the expanded missing-input study. It does not turn retrospective fold models into independently validated serving models.

## Delivered result

Twelve unchanged native LightGBM fold weights were exported into distinct `glycolens-staged-context-1` packages. Each carries a strict manifest, feature/unit/missing-value contract, original separate calibration and source digests. No pickle/joblib is deserialized, no weights fitted, no calibration recomputed and no fold selected as a deployable winner.

| Context | Source features | Native estimator columns | History | Packages |
|---|---:|---:|---|---:|
| C0 | 30 | 31 | Two-hour CGM | 3 |
| C1 | 49 | 50 | Same CGM + six-hour recorded insulin lookback | 3 |
| C2 | 51 | 52 | C1 + origin carbohydrates | 3 |
| C3 | 57 | 58 | C2 + protein, fat and fibre | 3 |

The extra column is the appended horizon step divided by 24. These are the UOM `uom_recorded_profile_v1` schemas, **not** native 24-hour `context_profiles_v1` (89/113/127/133 features), the app's existing 127-feature event model or a Dexcom adapter. Chronos's pinned package/serving path is unchanged.

All twelve source hashes remain unchanged. Twenty-four cold native loads passed 48 authored request-pair comparisons. Reconstructed features matched all **7,456** saved LightGBM stress requests from the exact original 233 meals/15 participants. Their **536,832 median/lower/upper values** matched exactly: maximum difference **0.0 mg/dL**, against the frozen tolerance 0.000001. Max-curve radii also matched. This validates serialization/feature parity on already-used data; it is not a new accuracy evaluation.

The legacy application loader rejected all twelve staged packages. A separate completed-package recheck verified all twelve anchors/contracts using 24 authored requests, rejected application-purpose use twelve times and read no clinical rows. The unit registry test also points the existing LightGBM environment configuration at an authored staged package and confirms 503/no substitute/no native construction; profile selection remains denied. No application route, registry entry, environment control, schema or pilot was changed. No local API/web rebuild is necessary for this offline increment.

## Trust, contract and safety behaviour

- The caller must supply a trusted SHA-256 manifest anchor from outside the package; a colocated self-declared checksum is not enough. The completion index has a separately recorded digest. Hashes establish byte identity under that trust policy, not scientific eligibility or cryptographic approval of deployment.
- Fixed file allowlist: `booster.txt`, `calibration.json`, `contract.json`, plus the manifest. Paths are resolved within the package and bounded before read; bytes are verified before native construction. No model-specified module/file is imported. The source model digest must match the packaged bytes. Duplicate/nonfinite JSON, missing or changed files, unexpected manifest fields, invalid source identities and dependency changes fail closed.
- Feature order, feature count, normalized source-implementation hashes, target units, five-minute frequency, two-hour target/history grid, six-hour event lookback and the prediction transform are explicit. Wrong native dimensions are rejected. CRLF-normalized source hashes preserve implementation identity across line endings; this does not claim cross-platform numerical acceptance beyond executed checks.
- Input validation rejects excluded context channels, unknown units, negative dose/nutrient values, old insulin observations, future-origin nutrient descriptors, calories and wrong grids. It does not convert ambiguous basal raw values into a rate or delivered amount.
- Unavailable values remain NaN/presence=0; observed zero stays zero/presence=1. Temporary schema-builder placeholders are removed before inference. No hidden aggregate nutrient field survives. Signed lower endpoints are preserved rather than clipped, and final predictions/bounds must be finite.
- Calibration requires the exact original four-subject/four-representative/rank-four method, 24 finite nonnegative marginal radii and a separate max-curve radius. Nominal 80% is a target, not validation. Missingness transfer remains unvalidated.
- The loader requires explicit `offline_validation=True` and returns a separate research-only type, outside application adapter/registry wiring. A package claiming `app_admitted=true` is rejected even if file hashes are recomputed. There is no promotion flag or enabled profile path.
- Original and packaged weights, calibration values, reconstructed records and private completion anchors remain ignored. Published receipts contain aggregate engineering counts/hashes only. User-confirmed human checks remain closed.

## Evidence and reproducibility

[ADR 0034](../decisions/0034-quarantined-context-profile-packages.md), [staging policy](../../config/context-profile-staging.json), [package contract/loader](../../research/models/staged_context_package.py), [export/parity runner](../../research/pipelines/package_context_profiles.py), [export receipt](../testing/context-profile-packaging-validation.json), [existing-package recheck](../testing/context-profile-package-recheck.json).

Protocol SHA-256: `a573bacdc9a4a2ab42473c11495b23694431571b95d56cac0a75f538c8e972d0`.

Trusted completed-package index SHA-256: `de7f23be1b292c5bbbf2fb419b655bc9f47575d03884c3de51d9c6bcaf5ab432`.

Private packages: `artifacts/models/context-profile-staging/uom-v1/fold-{0,1,2}-{C0,C1,C2,C3}`. Private freeze/validation source material: `artifacts/evaluation-results/context-profile-packaging-v1`. The pinned original archive, parent study summary and stress study summary are checked before export; no existing output is overwritten. A completion index is written only after all parity checks pass. Export processing took **30.74 seconds** on the local machine; this is not an app serving latency measurement.

To recheck the existing packages without any research dataset:

```powershell
python -m scripts.validation.validate_context_profile_packages artifacts/models/context-profile-staging/uom-v1 --completion-sha256 de7f23be1b292c5bbbf2fb419b655bc9f47575d03884c3de51d9c6bcaf5ab432
```

The hash is an explicit trust input, not copied automatically from an adjacent sidecar. The recheck uses authored formula inputs only and writes an aggregate receipt. To export a separately approved new copy, follow the research README with new private destinations; do not overwrite the published run or change source identities silently.

## Actual acceptance matrix

| Check | Observed status/evidence |
|---|---|
| Native package identity and byte/hash/file allowlists | PASS: twelve exports/reloads; authored altered/missing/oversize/path/JSON/dependency tests |
| Versioned features/units/unknown/zero/grid/context | PASS: authored guard tests; 7,456 exact saved feature vectors |
| Native serialization and interval retention | PASS: 536,832 exact endpoint values; original max-curve radii preserved |
| Application rejection | PASS: all twelve legacy loads denied; real registry/config unit rejection; explicit offline-purpose denial |
| Dataset-free completed-package verification | PASS: twelve packages, 24 authored requests, zero clinical rows |
| Original weights/calibration and research records | PASS: twelve original hashes unchanged; no fitting/recalibration |
| New independent accuracy/calibration or serving admission | BLOCKED: qualified cohort, source semantics/input mapping and final-fit/admission prerequisites remain |

Focused acceptance is **86 tests PASS** across package/registry/native-serving and research contract regressions. This includes 33 focused quarantine tests and 53 retained legacy/research checks. Python formatting/lint and whitespace checks pass. The public-file audit checks **955 files**, with zero findings and no missing Docker exclusions. Evidence structure/local-link validation passes (84 local links, original 82 core cases and 20 visual cases unchanged).

Frontend, provider, model download, paid requests, cloud/database migration and deployment checks are not rerun: no such runtime surface changed. Earlier UI/browser/health evidence is not upgraded into new release/device acceptance. Final Graphify/publication status is reported at delivery; private artifacts remain excluded.

## What remains

Quarantine packaging/reload engineering is complete for the available retrospective family. Intended **application serving profiles** still need qualified/access-audited data and participant identity provenance, sufficient independent precision, resolved source insulin/availability semantics, a prespecified final-fit/calibration procedure, untouched outcomes and compatible app/source request contracts. A later reviewed adapter/registry admission is required; there is no automatic promotion of a successful fold package.

Conditional Dexcom C1–C3, natural missingness/arrival evidence and outstanding device/provider/off-device operational work also remain. The original 82-case core and 20-case visual acceptance counts are unchanged; these supplemental packaging checks do not waive them.
