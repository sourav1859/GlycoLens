"""Offline authored cold/warm profiling, separated by serving/quarantine family."""

import argparse
import gc
import hashlib
import json
import math
import os
from pathlib import Path
from time import monotonic

import numpy as np

from scripts.validation.resource_sampler import ResourceSampler


def measure(models, requests, repeats):
    timings = {key: [] for key in requests}
    first = {}
    differences = {key: 0.0 for key in requests}
    for repeat in range(repeats):
        for key, request in requests.items():
            start = monotonic()
            result = models[key].predict(request)
            timings[key].append(monotonic() - start)
            values = tuple(result.median)
            if len(values) != 24 or not all(math.isfinite(v) for v in values):
                raise ValueError("invalid authored prediction")
            if repeat == 0:
                first[key] = values
            else:
                delta = max(abs(a - b) for a, b in zip(first[key], values))
                differences[key] = max(differences[key], delta)
                if delta > 1e-6:
                    raise ValueError("repeated prediction changed")
    return {
        key: dict(
            first_seconds=v[0],
            warm_p95_seconds=float(np.quantile(v[1:], 0.95)),
            maximum_seconds=max(v),
            repeated_median_max_difference=differences[key],
        )
        for key, v in timings.items()
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--family", choices=("existing-seven", "quarantine-twelve"), required=True)
    parser.add_argument("--repetitions", type=int, choices=range(3, 21), default=6)
    parser.add_argument("--packages", type=Path)
    parser.add_argument("--completion-sha256")
    args = parser.parse_args()
    if os.environ.get("HF_HUB_OFFLINE") != "1":
        raise ValueError("offline model cache required")
    with ResourceSampler() as sample:
        started = monotonic()
        if args.family == "existing-seven":
            from backend.app.services.inference.lightgbm_bundle import load_bundle
            from backend.app.services.inference.registry import sandbox_chronos_adapter
            from scripts.validation.profile_context_comparisons import authored_requests

            native = load_bundle(
                Path(os.environ["GLYCOLENS_LIGHTGBM_BUNDLE_DIR"]),
                os.environ["GLYCOLENS_LIGHTGBM_MANIFEST_SHA256"],
            )
            chronos = sandbox_chronos_adapter()
            requests = authored_requests()
            models = {k: chronos if k.startswith("chronos") else native for k in requests}
        else:
            from research.models.staged_context_package import authored_request, load_staged_package

            if not args.packages or not args.completion_sha256:
                raise ValueError("externally trusted package index required")
            data = (args.packages / "complete.json").read_bytes()
            if hashlib.sha256(data).hexdigest() != args.completion_sha256:
                raise ValueError("package index trust mismatch")
            index = json.loads(data)
            expected = {f"fold-{f}-{c}" for f in range(3) for c in ("C0", "C1", "C2", "C3")}
            if (
                set(index["packages"]) != expected
                or index["app_admitted"] is not False
                or index["usage"] != "offline_validation_only"
            ):
                raise ValueError("quarantine index required")
            models, requests = {}, {}
            for key, anchor in sorted(index["packages"].items()):
                _, fold, context = key.split("-")
                models[key] = load_staged_package(
                    args.packages / key,
                    anchor,
                    context=context,
                    fold=int(fold),
                    offline_validation=True,
                )
                requests[key] = authored_request(context)
        load_seconds = monotonic() - started
        timings = measure(models, requests, args.repetitions)
        del models, requests
        gc.collect()
    print(
        json.dumps(
            dict(
                result="PASS_AUTHORED_OFFLINE_RESOURCES",
                family=args.family,
                process_cold=True,
                repetitions=args.repetitions,
                variants=len(timings),
                predictions=len(timings) * args.repetitions,
                load_seconds=load_seconds,
                timings=timings,
                resources=sample.receipt,
                failed_predictions=0,
                provider_calls=0,
                database_calls=0,
                clinical_rows_read=0,
                models_fitted=0,
                app_admitted=False,
                accuracy="NOT_EVALUATED",
                limitation="Single fresh process; first predictions include lazy initialization. Empirical warm p95 has few samples. Authored workload is not population latency, concurrency capacity or a serving-profile admission.",
            )
        )
    )


if __name__ == "__main__":
    main()
