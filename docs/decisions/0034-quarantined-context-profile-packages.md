# ADR 0034: Quarantined native context-profile packages

Date: December 4, 2026. Status: accepted for the user-approved packaging/validation increment; application admission remains blocked.

The approved retrospective studies retain twelve UOM-specific LightGBM fold models. They are neither a final serving fit nor the original native 24-hour MetaboNet/context-profile schema. Exporting them through the existing native app bundle format would misrepresent their inputs, calibration and scientific status.

Use a separate `glycolens-staged-context-1` package with an out-of-band SHA-256 anchor, strict manifest/file allowlists, native text weights (no pickle/joblib deserialization), versioned feature/unit/missing-value/clock contracts, original calibration and source digests. C0–C3 have 30/49/51/57 source features plus the horizon coordinate. Source code hashes normalize CRLF to LF for portable implementation identity. Insulin rates/doses are not converted; missing is distinct from observed zero; signed uncertainty endpoints are preserved.

The loader is an offline validation tool, deliberately outside the application adapter/registry interface. It requires explicit offline use and rejects metadata that claims application admission. A valid hash does not prove scientific eligibility or authorize deployment. The existing app registry, comparison model guard and original native loader continue to reject the staged family even when its directory/digest is configured. No environment flag, new route, migration, API or enabled option is added.

Export original weight bytes without fitting or recalibration, separately per fold/context. Verify cold reload with authored inputs and features/medians/endpoints against all saved same-cohort LightGBM stress cases. Keep raw inputs, weights and calibration files private; publish aggregate engineering receipts only. A completion index is emitted only after parity passes and original weights are unchanged.

This closes quarantine packaging engineering for the available retrospective fold family. Intended serving profiles still require qualified data, independent outcomes/precision/calibration, resolved source/input semantics, a reviewed final-fit procedure and a separate application admission decision. No best fold is chosen as a deployable winner. Existing scoped pilots and human-check results are unchanged.
