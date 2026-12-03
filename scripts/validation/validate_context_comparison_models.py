"""Opt-in offline authored-input diagnostic. No database, provider or outcomes.

Run inside the reviewed single-worker API image with read-only model mounts.
Outputs only identities, resource measurements and scalar differences, no CGM rows.
"""

import argparse
from datetime import datetime, timedelta, timezone
import json
import math
import os
from time import monotonic

import psutil

from backend.app.services.inference.context_comparisons.context import build_chronos, freeze_request
from backend.app.services.inference.context_comparisons.service import identity, result_value
from backend.app.services.inference.registry import sandbox_chronos_adapter, resolve_model
from backend.app.services.inference.tabular_context import build_tabular_request, PROTOCOL
from backend.app.services.integrations.dexcom.forecast_resources import compute_budget
from backend.app.services.integrations.dexcom.security import canonical, digest
from research.models.adapters.context_profiles import withhold_events


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--authored-offline-diagnostic", action="store_true", required=True)
    parser.add_argument("--include-frozen-lightgbm", action="store_true")
    args = parser.parse_args()
    origin = datetime(2026, 1, 2, 12, tzinfo=timezone.utc)
    cgm = [
        dict(
            recorded_at=(origin - timedelta(minutes=5 * i)).isoformat(),
            glucose_mg_dl=130 + 15 * math.sin(i / 8),
            source="simulation",
        )
        for i in range(287, -1, -1)
    ]
    insulin = [
        dict(
            recorded_at=(origin - timedelta(hours=7)).isoformat(),
            event_type="basal",
            units=1,
            source_unit="U/h",
            insulin_kind="R",
            source="simulation",
        ),
        dict(
            recorded_at=(origin - timedelta(minutes=20)).isoformat(),
            event_type="bolus",
            units=2,
            source_unit="U",
            insulin_kind="R",
            source="simulation",
        ),
    ]
    meal = dict(
        carbs_g=40, protein_g=12, fat_g=8, fiber_g=3, calories=300, recorded_at=origin.isoformat()
    )
    metadata = dict(
        scenario=PROTOCOL,
        event_coverage_start=(origin - timedelta(hours=7)).isoformat(),
        event_coverage_end=origin.isoformat(),
        meal_events=[],
    )
    timings = []
    outputs = {}
    inputs = {}
    process = psutil.Process()
    peak = [process.memory_info().rss]
    import threading

    stop = threading.Event()

    def sample():
        while not stop.wait(0.025):
            peak[0] = max(peak[0], process.memory_info().rss)

    watcher = threading.Thread(target=sample, daemon=True)
    watcher.start()

    def run(option, level, name, food):
        at = monotonic()
        ident = identity(option)
        request = (
            build_chronos(level, origin, food, cgm, insulin)
            if option == "chronos"
            else withhold_events(
                build_tabular_request(food, cgm, insulin, metadata, context_level=level), level
            )
        )
        variant = dict(
            input=freeze_request(request),
            identity=ident,
            context=level,
            origin=origin.isoformat(),
            context_configuration=level,
            meal_inputs_used=level in {"C2", "C3"},
        )
        with compute_budget():
            adapter = (
                sandbox_chronos_adapter() if option == "chronos" else resolve_model("lightgbm")
            )
            result = adapter.predict(request)
            result_value(variant, result)
        timings.append(round(monotonic() - at, 6))
        inputs[name] = digest(canonical(variant["input"]))
        outputs[name] = result.median

    try:
        for level in ("C0", "C1", "C2", "C3"):
            run("chronos", level, "chronos_" + level, meal)
        run("chronos", "C3", "chronos_repeat", meal)
        run("chronos", "C3", "chronos_carbs", dict(meal, carbs_g=80))
        run(
            "chronos",
            "C3",
            "chronos_equal_carb_nutrients",
            dict(meal, protein_g=30, fat_g=25, fiber_g=8),
        )
        if args.include_frozen_lightgbm:
            # Child process diagnostic opt-in only; no application control is changed.
            os.environ["GLYCOLENS_CONTEXT_LIGHTGBM_DIAGNOSTIC"] = "true"
            for level in ("C0", "C1", "C2"):
                run("lightgbm_withholding", level, "lightgbm_" + level, meal)
            run("lightgbm_withholding", "C2", "lightgbm_carbs", dict(meal, carbs_g=80))
    finally:
        stop.set()
        watcher.join(timeout=1)

    def delta(a, b):
        return max(abs(x - y) for x, y in zip(outputs[a], outputs[b]))

    differences = {
        "chronos_repeat": delta("chronos_C3", "chronos_repeat"),
        "chronos_carb_change": delta("chronos_C3", "chronos_carbs"),
        "chronos_equal_carb_nutrient_change": delta("chronos_C3", "chronos_equal_carb_nutrients"),
    }
    if args.include_frozen_lightgbm:
        differences["lightgbm_carb_change"] = delta("lightgbm_C2", "lightgbm_carbs")
    print(
        json.dumps(
            dict(
                schema_version="comparison-diagnostic-1",
                fixture="independently-authored-no-outcomes",
                calls=len(timings),
                seconds_per_variant=timings,
                total_seconds=sum(timings),
                peak_sampled_process_rss_bytes=peak[0],
                input_sha256=inputs,
                max_curve_difference_mg_dl=differences,
                tolerance_mg_dl=0.001,
                engineering="PASS",
                accuracy="NOT_EVALUATED",
                limitation="Sensitivity is not meal causality, accuracy or independent confirmation.",
            ),
            sort_keys=True,
        )
    )


if __name__ == "__main__":
    main()
