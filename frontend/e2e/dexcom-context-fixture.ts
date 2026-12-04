// Independently authored software fixture, never a sandbox capture.
export function readinessFixture() {
  return {
    schema_version: "dexcom_context_readiness_2", assessment_only: true, executable: false,
    retrospective: true, timing_policy: "dexcom_source_origin_capture_cutoff_v1",
    connection_state: "active", origin: "2026-11-30T15:00:00Z", captured_at: "2026-11-30T16:00:00Z", source_age_seconds: 3600,
    histories: { chronos: { usable_samples: 24, required_samples: 24, ready: true, reasons: [] },
      native_lightgbm: { usable_samples: 252, required_samples: 288, ready: false, reasons: ["REGULAR_HISTORY_INCOMPLETE"] } },
    events: { insulin_2h: 0, insulin_6h: 1, carbs_2h: 0, carbs_6h: 0, fast_acting_6h: 1, long_acting_6h: 0 },
    excluded: { foreign_scope: 0, invalid_record: 0, not_available_at_capture: 0, identity_conflict: 0, after_source_origin: 0 },
    coverage_labels: ["user_entered_incomplete"], insulin_coverage_verified: false, basal_delivery_stream_verified: false,
    source_meal_link_verified: false, native_lightgbm_transfer_reviewed: false, frozen_lightgbm_C3_supported: false,
    contexts: [
      { level: "C1", executable: false, reasons: ["INSULIN_COVERAGE_UNVERIFIED", "BASAL_DELIVERY_STREAM_UNVERIFIED", "SOURCE_SPECIFIC_MODEL_ADAPTER_NOT_ADMITTED"] },
      { level: "C2", executable: false, reasons: ["INSULIN_COVERAGE_UNVERIFIED", "SOURCE_MATCHED_MEAL_CONTEXT_UNVERIFIED", "NO_IMPORTED_CARBOHYDRATE_EVENTS"] },
      { level: "C3", executable: false, reasons: ["SOURCE_MATCHED_FULL_NUTRITION_UNAVAILABLE", "FROZEN_LIGHTGBM_C3_UNSUPPORTED"] },
    ],
  };
}
