"""100 bounded real-cloud preview probes; no model, provider or paid calls.

Four separately guarded runs keep each run below the repository's 250-request
cloud ceiling, including cleanup. Measures host TestClient + real Auth/PostgREST,
not a production HTTP/load benchmark. All retained data is tagged synthetic.
"""

import argparse
from datetime import datetime, timedelta, timezone
import json
import os
from pathlib import Path
import statistics
import time
from uuid import uuid4

from scripts.dev.cloud_integration import CloudHarness
from scripts.dev.cloud_preflight import read_configuration, new_run_id, ROOT


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--allow-cloud", action="store_true")
    p.add_argument("--output", type=Path, required=True)
    args = p.parse_args()
    if not args.allow_cloud or not args.output.resolve().is_relative_to(ROOT / ".cache"):
        raise ValueError("Explicit approved-cloud opt-in and private evidence path required")
    values = read_configuration()
    probes, runs = [], []
    for _ in range(4):
        h = CloudHarness(values, allow_cloud=True, run_id=new_run_id())
        for name in (
            "SUPABASE_URL",
            "SUPABASE_ANON_KEY",
            "SUPABASE_SECRET_KEY",
            "SUPABASE_SERVICE_ROLE_KEY",
        ):
            os.environ[name] = values.get(name, "")
        os.environ["GLYCOLENS_MEAL_FORECAST_SELECTION_ENABLED"] = "true"
        from fastapi.testclient import TestClient
        from backend.app.main import app

        error = None
        with h.bounded_network():
            try:
                owner = h.create_user("profile")
                headers = {"Authorization": "Bearer " + owner["token"]}
                with TestClient(app) as api:
                    assert (
                        api.post("/api/v1/me/bootstrap", headers=headers, json={}).status_code
                        == 200
                    )
                    origin = datetime(2026, 1, 1, 12, tzinfo=timezone.utc)
                    sid = str(uuid4())

                    def insert(table, body):
                        assert (
                            h.request(
                                "POST", "/rest/v1/" + table, admin=True, body=body
                            ).status_code
                            == 201
                        )

                    insert(
                        "source_sessions",
                        dict(
                            id=sid,
                            user_id=owner["id"],
                            mode="simulation",
                            clock_at=origin.isoformat(),
                            metadata={
                                "inference_context_end": origin.isoformat(),
                                "synthetic": True,
                                "fixture": "GL23 regular preview profile",
                            },
                        ),
                    )
                    insert(
                        "cgm_readings",
                        [
                            dict(
                                user_id=owner["id"],
                                source_session_id=sid,
                                source="simulation",
                                recorded_at=(origin - timedelta(minutes=5 * i)).isoformat(),
                                glucose_mg_dl=100,
                            )
                            for i in range(24)
                        ],
                    )
                    insert(
                        "insulin_events",
                        dict(
                            user_id=owner["id"],
                            source_session_id=sid,
                            source="simulation",
                            event_type="bolus",
                            units=1,
                            recorded_at=origin.isoformat(),
                        ),
                    )
                    meals = [
                        dict(
                            id=str(uuid4()),
                            user_id=owner["id"],
                            name="Synthetic GL23 preview " + str(i),
                            workspace="personal",
                            state="planned",
                            recorded_at="2026-11-30T12:00:00Z",
                            nutrition_provenance={"food_snapshots": []},
                            calories=None if i == 50 else 100,
                            carbs_g=20,
                            protein_g=5,
                            fat_g=3,
                            fiber_g=None if i == 51 else 1,
                        )
                        for i in range(52)
                    ]
                    insert("meals", meals)
                    for i in range(25):
                        kind = i % 5
                        selected = (
                            meals[:1]
                            if kind == 0
                            else meals[:50]
                            if kind == 1
                            else meals[:10]
                            if kind == 2
                            else [meals[50 if kind == 3 else 51]]
                        )
                        body = dict(
                            meals=[dict(meal_id=m["id"], expected_revision=1) for m in selected],
                            input_workspace="personal",
                            source_policy="virtual_scenario",
                            execution_source_id=sid,
                            mode="independent" if kind == 2 else "combined_meal",
                            confirmed_combined=True,
                            origin=origin.isoformat(),
                        )
                        started = time.perf_counter()
                        r = api.post(
                            "/api/v1/forecast-selections/preview", headers=headers, json=body
                        )
                        elapsed = (time.perf_counter() - started) * 1000
                        assert r.status_code == (422 if kind == 4 else 200)
                        probes.append(
                            dict(
                                workload=[
                                    "single",
                                    "50_combined",
                                    "10_independent",
                                    "unknown_unused_calories",
                                    "blocked_unknown_fiber",
                                ][kind],
                                elapsed_ms=round(elapsed, 2),
                                status=r.status_code,
                                response_bytes=len(r.content),
                            )
                        )
            except Exception as exc:
                error = type(exc).__name__
            finally:
                h.cleanup()
        runs.append(
            dict(
                probes=len(probes) - sum(r["probes"] for r in runs),
                cloud_requests=h.calls,
                cleanup_completed=h.manifest.get("cleanup_completed", False),
                error=error,
            )
        )
        if error:
            break
    timings = [r["elapsed_ms"] for r in probes]
    report = dict(
        status="PASS" if len(probes) == 100 and all(not r["error"] for r in runs) else "FAIL",
        probes=probes,
        runs=runs,
        p50_ms=statistics.median(timings) if timings else None,
        p95_ms=statistics.quantiles(timings, n=100)[94] if len(timings) > 1 else None,
        target_ms=1500,
        qualification="Host TestClient with real cloud Auth/database; 20 probes per workload, synthetic regular source, no model inference or HTTP/load/browser latency claim",
        paid_calls=0,
    )
    report["latency_target_met"] = report["p95_ms"] is not None and report["p95_ms"] <= 1500
    args.output.write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps({k: v for k, v in report.items() if k != "probes"}))
    return 0 if report["status"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
