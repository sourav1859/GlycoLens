"""Bounded offline model profiling and native reload parity on authored inputs.

Run in the configured API image; never writes weights, reads subjects, queries
the app database or calls a provider. Seven executable variants are available:
four Chronos levels and three frozen LightGBM levels. An eighth is not invented.
"""

import argparse
from datetime import datetime, timedelta, timezone
import json
import math
import os
from pathlib import Path
from time import monotonic

import numpy as np
import psutil

from backend.app.services.inference.context_comparisons.context import build_chronos
from backend.app.services.inference.lightgbm_bundle import load_bundle
from backend.app.services.inference.registry import sandbox_chronos_adapter
from backend.app.services.inference.tabular_context import PROTOCOL, build_tabular_request
from backend.app.services.integrations.dexcom.forecast_resources import compute_budget
from research.models.adapters.context_profiles import withhold_events


def authored_requests():
    origin = datetime(2026, 1, 2, 12, tzinfo=timezone.utc)
    cgm = [
        dict(
            recorded_at=(origin - timedelta(minutes=5 * i)).isoformat(),
            source="simulation",
            glucose_mg_dl=130 + 15 * math.sin(i / 8),
        )
        for i in range(287, -1, -1)
    ]
    insulin = [
        dict(
            recorded_at=(origin - timedelta(hours=7)).isoformat(),
            source="simulation",
            event_type="basal",
            units=1,
            source_unit="U/h",
            insulin_kind="R",
        ),
        dict(
            recorded_at=(origin - timedelta(minutes=20)).isoformat(),
            source="simulation",
            event_type="bolus",
            units=2,
            source_unit="U",
            insulin_kind="R",
        ),
    ]
    meal = dict(
        recorded_at=origin.isoformat(), carbs_g=40, protein_g=12, fat_g=8, fiber_g=3, calories=300
    )
    metadata = dict(
        scenario=PROTOCOL,
        event_coverage_start=(origin - timedelta(hours=7)).isoformat(),
        event_coverage_end=origin.isoformat(),
        meal_events=[],
    )
    requests = {
        "chronos_" + level: build_chronos(level, origin, meal, cgm, insulin)
        for level in ("C0", "C1", "C2", "C3")
    }
    requests.update(
        {
            "lightgbm_" + level: withhold_events(
                build_tabular_request(meal, cgm, insulin, metadata, context_level=level), level
            )
            for level in ("C0", "C1", "C2")
        }
    )
    return requests


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--authored-offline-profile", action="store_true", required=True)
    parser.add_argument("--repetitions", type=int, default=5, choices=range(3, 21))
    args = parser.parse_args()
    if os.environ.get("HF_HUB_OFFLINE") != "1":
        raise RuntimeError("Offline cache mode required")
    directory = Path(os.environ["GLYCOLENS_LIGHTGBM_BUNDLE_DIR"])
    trusted = os.environ["GLYCOLENS_LIGHTGBM_MANIFEST_SHA256"]
    before = psutil.Process().memory_info().rss
    started = monotonic()
    native = load_bundle(directory, trusted)
    chronos = sandbox_chronos_adapter()
    requests = authored_requests()
    first = {}
    timings = {key: [] for key in requests}
    batches = []
    peak = before
    for repeat in range(args.repetitions):
        batch = monotonic()
        for name, request in requests.items():
            at = monotonic()
            with compute_budget():
                result = (chronos if name.startswith("chronos") else native).predict(request)
            timings[name].append(monotonic() - at)
            if repeat == 0:
                first[name] = result
            assert len(result.median) == 24 and all(math.isfinite(v) for v in result.median)
            peak = max(peak, psutil.Process().memory_info().rss)
        batches.append(monotonic() - batch)
    reloaded = load_bundle(directory, trusted)
    parity = {}
    for name, request in requests.items():
        if not name.startswith("lightgbm"):
            continue
        actual = reloaded.predict(request)
        delta = max(abs(a - b) for a, b in zip(first[name].median, actual.median))
        quantile_delta = max(
            abs(a - b)
            for qa, qb in zip(first[name].quantiles, actual.quantiles)
            for a, b in zip(qa.values, qb.values)
        )
        assert delta == 0 and quantile_delta == 0
        parity[name] = dict(max_median_difference=delta, max_quantile_difference=quantile_delta)
    print(
        json.dumps(
            dict(
                result="PASS_ENGINEERING_ONLY",
                fixture="authored-no-outcomes",
                repetitions=args.repetitions,
                executable_variants_per_batch=7,
                nonexistent_eighth_variant="NOT_ADMITTED",
                native_reload_parity=parity,
                seconds_per_variant={
                    name: dict(
                        first=values[0],
                        warm_p95=float(np.quantile(values[1:], 0.95)),
                        maximum=max(values),
                    )
                    for name, values in timings.items()
                },
                batch_seconds=batches,
                batch_p95_seconds=float(np.quantile(batches, 0.95)),
                total_seconds=monotonic() - started,
                peak_observed_process_rss_bytes=peak,
                provider_calls=0,
                app_writes=0,
                subjects_read=0,
                accuracy="NOT_EVALUATED",
                limitation="Authored local batch latency is not a representative real-data or eight-admitted-variant benchmark. RSS samples are per process and not continuous container peaks.",
            ),
            sort_keys=True,
        )
    )


if __name__ == "__main__":
    main()
