"""Offline, independently authored Chronos C1 contract/resource smoke.

No Auth, provider transport, application database, training or accuracy claims.
Run in the pinned API environment with HF_HUB_OFFLINE=1 and mounted local weights.
Only sanitized metrics are returned; prediction arrays are not persisted.
"""

from datetime import datetime, timedelta, timezone
import json
import os
import threading
import time
from uuid import UUID

import psutil

from backend.app.services.integrations.dexcom.forecast_alignment import prepare_history
from backend.app.services.integrations.dexcom.forecasting import (
    resolve_option,
    validate_result,
    model_request,
)


def main():
    if os.environ.get("HF_HUB_OFFLINE") != "1":
        raise RuntimeError("Offline pinned inference is required")
    origin = datetime(2026, 10, 12, 19, tzinfo=timezone.utc)
    capture = origin + timedelta(minutes=10)
    rows = [
        dict(
            id=str(UUID(int=i + 1)),
            provider_id=str(UUID(int=i + 1)),
            version=1,
            kind="egv",
            deleted=False,
            content_hash=f"authored-c1-{i}",
            recorded_at=(origin - timedelta(minutes=5 * (23 - i))).isoformat(),
            imported_at=capture.isoformat(),
            first_seen_at=capture.isoformat(),
            normalized=dict(quality="exact", glucose_mg_dl=110 + (i % 5), unit="mg/dL"),
        )
        for i in range(24)
    ]
    spec = resolve_option()
    payload = {
        **prepare_history(rows, capture),
        "captured_at": capture.isoformat(),
        "source": dict(
            provider="dexcom",
            environment="sandbox",
            data_kind="synthetic",
            id=str(UUID(int=999)),
            generation=str(UUID(int=998)),
            revision=1,
        ),
        "model_identity": spec.identity,
    }
    process = psutil.Process()
    baseline = process.memory_info().rss
    peak = [baseline]
    stop = threading.Event()

    def sample():
        while not stop.wait(0.02):
            peak[0] = max(peak[0], process.memory_info().rss)

    worker = threading.Thread(target=sample, daemon=True)
    worker.start()
    elapsed = []
    results = []
    try:
        for _ in range(3):
            started = time.perf_counter()
            result = validate_result(payload, spec.predict(model_request(payload)))
            elapsed.append(time.perf_counter() - started)
            results.append(result)
        maximum = max(
            abs(first[field] - other[field])
            for result in results[1:]
            for first, other in zip(results[0]["forecast"], result["forecast"])
            for field in ("q10_mg_dl", "q50_mg_dl", "q90_mg_dl")
        )
        if maximum > 0.001:
            raise RuntimeError("Predeclared repeat tolerance exceeded")
    finally:
        stop.set()
        worker.join()
        peak[0] = max(peak[0], process.memory_info().rss)
    print(
        json.dumps(
            dict(
                status="PASS_AUTHORED_C1_CONTRACT_SMOKE",
                model_identity=spec.identity,
                input_digest=payload["input_digest"],
                runs=3,
                endpoints=24,
                cold_seconds=elapsed[0],
                warm_seconds=elapsed[1:],
                repeat_tolerance_mg_dl=0.001,
                max_repeat_difference_mg_dl=maximum,
                process_rss_baseline_bytes=baseline,
                process_rss_peak_sampled_bytes=peak[0],
                rss_sample_interval_seconds=0.02,
                provider_calls=0,
                database_writes=0,
                training=False,
                accuracy_validated=False,
                meal_effect_validated=False,
            )
        )
    )


if __name__ == "__main__":
    main()
