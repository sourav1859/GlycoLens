"""Read-only C1–C3 feasibility evidence. Never grants forecasting eligibility."""

from collections import Counter
import math

from .normalization import current_records


def context_readiness(rows):
    current = current_records(rows)
    egvs = [r for r in current if r["kind"] == "egv"]
    events = [r["normalized"] for r in current if r["kind"] == "event"]
    types = Counter(e.get("event_type", "unknown") for e in events)
    valid_insulin = []
    for e in events:
        try:
            if (
                e.get("event_type") == "insulin"
                and e.get("unit") == "units"
                and e.get("subtype") in {"fastActing", "longActing"}
                and not isinstance(e.get("value"), bool)
                and math.isfinite(float(e["value"]))
                and float(e["value"]) >= 0
            ):
                valid_insulin.append(e)
        except (TypeError, ValueError, KeyError):
            pass
    blockers = {
        "C1": ["INSULIN_OBSERVATION_COVERAGE_UNVERIFIED", "SOURCE_SPECIFIC_ADAPTER_NOT_ADMITTED"],
        "C2": [
            "INSULIN_OBSERVATION_COVERAGE_UNVERIFIED",
            "SOURCE_MATCHED_MEAL_CONTEXT_UNVERIFIED",
            "SOURCE_SPECIFIC_ADAPTER_NOT_ADMITTED",
        ],
        "C3": [
            "INSULIN_OBSERVATION_COVERAGE_UNVERIFIED",
            "SOURCE_MATCHED_FULL_NUTRITION_UNAVAILABLE",
            "SOURCE_SPECIFIC_ADAPTER_NOT_ADMITTED",
        ],
    }
    if not valid_insulin:
        for values in blockers.values():
            values.append("NO_USABLE_RECORDED_INSULIN_EVENTS")
    if not types["carbs"]:
        blockers["C2"].append("NO_IMPORTED_CARBOHYDRATE_EVENTS")
    return {
        "schema_version": "dexcom_context_readiness_1",
        "assessment_only": True,
        "glucose_records": len(egvs),
        "event_types": dict(sorted(types.items())),
        "usable_recorded_insulin_events": len(valid_insulin),
        "coverage_labels": sorted({str(e.get("coverage", "unknown")) for e in events}),
        "basal_delivery_stream_verified": False,
        "contexts": {
            level: {"executable": False, "reasons": reasons} for level, reasons in blockers.items()
        },
        "native_lightgbm_transfer_reviewed": False,
        "frozen_lightgbm_C3_supported": False,
        "limitation": "Recorded events do not establish complete delivery or matching observed meal outcomes.",
    }
