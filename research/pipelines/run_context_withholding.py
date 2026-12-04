"""Bounded exploratory run on previously consumed development validation only.

Freezes protocol/subject-selection metadata before reading selected-window values.
Never reads raw candidate/test outcomes, fits weights/bands, uploads or promotes.
"""

import argparse
from collections import defaultdict
from dataclasses import replace
import json
import os
from pathlib import Path
import shutil
from time import perf_counter

from research.evaluation.context_withholding import (
    diagnostic_summary,
    diagnostic_request,
    interval_statistics,
    participant_interval_summary,
    stable_rank,
)
from research.evaluation.refinement_metrics import event_metrics
from research.evaluation.statistics import paired_participant_interval
from research.datasets.metabonet import window_to_example
from research.pipelines.prepare_metabonet import iter_prepared_windows, hash_file

ROOT = Path(__file__).resolve().parents[2]
CONFIG = ROOT / "config/context-withholding-exploratory.json"
PREPARED = ROOT / "artifacts/evaluation-results/metabonet-phase2-v1"


def select_subjects(manifest, protocol):
    if (
        protocol["purpose"] != "previously_used_development_only"
        or protocol["split"] != "validation"
    ):
        raise ValueError("only consumed development validation is allowed")
    candidates = {
        (r["source"], r["sid"])
        for r in manifest["all_development_assignments"]
        if not r["selected"]
    }
    reserved = {
        (r["source"], r["sid"]) for role in ("primary_test", "source_test") for r in manifest[role]
    }
    rows = [r for r in manifest["development"] if r["split"] == "validation"]
    keys = [(r["source"], r["sid"]) for r in rows]
    if len(keys) != len(set(keys)) or set(keys) & (candidates | reserved):
        raise ValueError("selected development overlaps reserved/candidate identities")
    return sorted(keys, key=lambda k: stable_rank("|".join(k), protocol["selection_seed"]))[
        : protocol["max_subjects"]
    ]


def run(output, *, native, chronos, native_identity):
    protocol = json.loads(CONFIG.read_text())
    manifest = json.loads((PREPARED / "subject-manifest.json").read_text())
    subjects = select_subjects(manifest, protocol)
    output = output.resolve()
    if not output.is_relative_to(ROOT / "artifacts/evaluation-results") or output.exists():
        raise ValueError("use a new ignored research output directory")
    output.mkdir(parents=True)
    freeze = {
        "protocol": protocol,
        "protocol_sha256": hash_file(CONFIG),
        "subject_manifest_sha256": hash_file(PREPARED / "subject-manifest.json"),
        "preparation_sha256": hash_file(PREPARED / "frozen-protocol.json"),
        "selected_subjects": subjects,
        "native_identity": native_identity,
        "chronos_identity": [chronos.model_id, chronos.model_version],
        "code_sha256": {
            str(p.relative_to(ROOT)): hash_file(p)
            for p in (Path(__file__), ROOT / "research/evaluation/context_withholding.py")
        },
        "outcomes_read_at_freeze": False,
    }
    (output / "frozen-protocol.json").write_text(json.dumps(freeze, indent=2))
    source_snapshot = output / "source-snapshot"
    source_snapshot.mkdir()
    for path in (Path(__file__), ROOT / "research/evaluation/context_withholding.py", CONFIG):
        shutil.copyfile(path, source_snapshot / path.name)
    # From this point on, only the already-used validation role may be opened.
    grouped = defaultdict(list)
    for w in iter_prepared_windows(PREPARED, split="validation", hours=24, delay=5):
        if w["split"] != "validation":
            raise ValueError("unexpected outcome role")
        if (w["source"], w["sid"]) in subjects:
            grouped[(w["source"], w["sid"])].append(w)
    windows = [
        w
        for subject in subjects
        for w in sorted(grouped[subject], key=lambda w: stable_rank(w["event_id"]))[
            : protocol["max_events_per_subject"]
        ]
    ]
    if not windows:
        raise ValueError("no selected eligible development windows")
    specs = [("lightgbm_" + r, native, r, 24) for r in protocol["native_regimes"]]
    specs += [("chronos_" + r, chronos, r, 2) for r in protocol["chronos_regimes"]]
    from research.models.adapters.persistence import PersistenceForecastAdapter

    persistence = PersistenceForecastAdapter()
    persistence.load()
    specs += [("persistence", persistence, "C0", 24)]
    runs = {name: [] for name, *_ in specs}
    for i, w in enumerate(windows):
        example = window_to_example(w, with_covariates=True)
        for name, adapter, regime, hours in specs:
            row = {
                "event_id": w["event_id"],
                "participant_id": w["source"] + ":" + w["sid"],
                "truth": list(w["truth"]),
                "prediction": None,
                "metrics": {},
                "interval": {},
                "error_type": None,
                "wall_ms": None,
            }
            start = perf_counter()
            try:
                request = diagnostic_request(
                    example.request, regime, event_key=w["event_id"], history_hours=hours
                )
                scoped = replace(example, request=request)
                result = adapter.predict(request)
                if (
                    result.forecast_timestamps != request.forecast_timestamps
                    or result.context_start != request.context_start
                ):
                    raise ValueError("result chronology differs")
                row["prediction"] = list(result.median)
                row["metrics"] = event_metrics(
                    tuple(p.value for p in scoped.target.points), result.median
                )
                row["interval"] = interval_statistics(
                    row["truth"], result.quantile_values(0.1), result.quantile_values(0.9)
                )
            except Exception as e:
                row["error_type"] = type(e).__name__
            row["wall_ms"] = (perf_counter() - start) * 1000
            runs[name].append(row)
        print(f"Completed development event {i + 1}/{len(windows)}", flush=True)
    summary = diagnostic_summary(runs)
    summary.update(
        {
            "status": "EXPLORATORY_PREVIOUSLY_USED_DEVELOPMENT",
            "version": protocol["version"],
            "subjects": len({r["participant_id"] for r in runs["persistence"]}),
            "selected_subject_metadata_count": len(subjects),
            "native_manifest_sha256": native_identity,
            "native_intervals": "legacy_transfer_coverage_measured_descriptively_not_recalibrated",
            "chronos_intervals": "q10_q90_measured_descriptively",
            "calibration_fitted": False,
            "weights_fitted": False,
            "candidate_or_test_outcomes_read": False,
            "opened_role": "previously_used_validation",
            "app_promotion": False,
            "independent_confirmation": False,
            "limitations": [
                "Bounded development sample; not independent confirmation.",
                "Native 24h and Chronos 2h histories are separate experiments.",
                "Event missingness only; no sparse-CGM policy was introduced.",
                "No C3, new profiles, recalibration or personal meal accuracy.",
            ],
        }
    )
    summary["intervals"] = {
        name: participant_interval_summary(rows)
        for name, rows in runs.items()
        if name != "persistence"
    }
    summary["paired_diagnostics"] = {}
    for model in ("lightgbm", "chronos"):
        for a, b in (("C1", "C0"), ("C2", "C1")):
            left, right = runs[f"{model}_{a}"], runs[f"{model}_{b}"]
            if {r["event_id"] for r in left if not r["error_type"]} & {
                r["event_id"] for r in right if not r["error_type"]
            }:
                summary["paired_diagnostics"][f"{model}_{a}_minus_{b}"] = (
                    paired_participant_interval(
                        left,
                        right,
                        seed=protocol["bootstrap_seed"],
                        samples=protocol["bootstrap_draws"],
                    )
                )
    (output / "private-event-records.json").write_text(json.dumps(runs, allow_nan=False))
    (output / "summary.json").write_text(json.dumps(summary, indent=2, allow_nan=False))
    print(
        json.dumps(
            {
                "status": summary["status"],
                "subjects": summary["subjects"],
                "events": len(windows),
                "variants": len(runs),
            },
            sort_keys=True,
        )
    )
    return summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--previously-used-development-only", action="store_true", required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--native-manifest-sha256", required=True)
    parser.add_argument("--bundle-dir", type=Path, default=ROOT / "artifacts/models/lightgbm")
    args = parser.parse_args()
    if os.environ.get("HF_HUB_OFFLINE") != "1":
        raise ValueError("offline model cache required")
    from backend.app.services.inference.lightgbm_bundle import load_bundle
    from research.models.adapters.chronos2 import Chronos2ForecastAdapter

    native = load_bundle(args.bundle_dir, args.native_manifest_sha256)
    chronos = Chronos2ForecastAdapter(cache_dir=ROOT / "artifacts/models/huggingface")
    chronos.load()
    run(args.output, native=native, chronos=chronos, native_identity=args.native_manifest_sha256)


if __name__ == "__main__":
    main()
