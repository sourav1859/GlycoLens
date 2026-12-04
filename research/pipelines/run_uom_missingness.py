"""Frozen-model missing-input stress on the exact published retrospective cohort."""

import argparse
from copy import deepcopy
from importlib.metadata import version
import json
import os
from pathlib import Path
from time import perf_counter

import numpy as np

from research.evaluation.refinement_metrics import summarize_records
from research.evaluation.uom_missingness import REGIMES, paired_change, perturb, stress_features
from research.evaluation.uom_retrospective import LEVELS
from research.models.adapters.converters import (
    ContextConfiguration,
    meal_window_to_forecast_example,
)
from research.models.adapters.metabonet_tabular import horizon_matrix
from research.pipelines.run_uom_retrospective import (
    ROOT,
    aggregate_interval,
    digest,
    extract_source,
    record,
    source_rows,
    write,
)

CONFIG = ROOT / "config/uom-missingness.json"
PUBLIC = ROOT / "frontend/src/features/context-comparison/uom-missingness-results.json"


def public_summary(summary):
    if (
        summary["status"] != "RETROSPECTIVE_FROZEN_INPUT_STRESS"
        or summary["promotion"] is not False
    ):
        raise ValueError("non-promotion stress summary required")
    fields = (
        "status",
        "version",
        "promotion",
        "subjects",
        "meals",
        "regimes",
        "protocol_sha256",
        "parent_summary_sha256",
        "executed_predictions",
        "reused_predictions",
        "parity_max_difference",
        "wall_seconds",
        "runs",
        "paired",
        "effects",
    )
    result = {k: summary[k] for k in fields if k not in {"runs", "paired", "effects"}}
    result["runs"] = {}
    for name, r in summary["runs"].items():
        result["runs"][name] = {
            "successes": r["point"]["success_count"],
            "failures": r["point"]["failure_count"],
            "subjects": r["point"]["participant_count"],
            "mae": r["point"]["participant_macro"].get("mae"),
            "error_30": r["point"]["participant_macro"].get("absolute_error_30"),
            "error_60": r["point"]["participant_macro"].get("absolute_error_60"),
            "error_120": r["point"]["participant_macro"].get("absolute_error_120"),
            "within_10": r["point"]["participant_macro"].get("within_10"),
            "interval_events": r["interval"]["scored_events"],
            "coverage": r["interval"]["metrics"].get("point_coverage"),
            "whole_curve_coverage": r["interval"]["metrics"].get("whole_curve_coverage"),
            "mean_width": r["interval"]["metrics"].get("mean_width"),
        }
    result["paired"] = {
        name: {
            k: r[k]
            for k in (
                "attempted_events",
                "paired_events",
                "paired_subjects",
                "unpaired_events",
                "mae_delta",
                "family_95_ci",
                "maximum_median_change",
            )
        }
        for name, r in summary["paired"].items()
    }
    result["effects"] = {
        name: {
            k: r[k]
            for k in ("affected_meals", "hidden_insulin_observations", "hidden_nutrient_channels")
        }
        for name, r in summary["effects"].items()
    }
    return result


def run(parent, archive, output):
    start = perf_counter()
    parent, output = parent.resolve(), output.resolve()
    private_root = ROOT / "artifacts/evaluation-results"
    if not parent.is_relative_to(private_root) or not output.is_relative_to(private_root):
        raise ValueError("private evaluation directories required")
    protocol = json.loads(CONFIG.read_text())
    if (
        tuple(protocol["regimes"]) != REGIMES
        or protocol["promotion"] is not False
        or protocol["family_size"] != 56
        or protocol["bootstrap_draws"] != 20000
        or protocol["seed"] != 20261204
    ):
        raise ValueError("reviewed frozen stress protocol required")
    if digest(parent / "summary.json") != protocol["parent_summary_sha256"]:
        raise ValueError("original completed parent summary required")
    parent_freeze = json.loads((parent / "frozen-protocol.json").read_text())
    for name, expected in parent_freeze["source_sha256"].items():
        if digest(ROOT / name) != expected:
            raise ValueError("parent source changed; explicit version review required")
    output.mkdir(parents=True, exist_ok=False)
    sources = [CONFIG, Path(__file__), ROOT / "research/evaluation/uom_missingness.py"]
    weights = {}
    for fold in range(3):
        for level in LEVELS:
            info = json.loads((parent / f"fold-{fold}-{level}-frozen-model.json").read_text())
            file = parent / f"private-fold-{fold}-{level}.txt"
            if digest(file) != info["model_sha256"]:
                raise ValueError("retained fold weights differ")
            weights[f"{fold}_{level}"] = info
    frozen = dict(
        protocol=protocol,
        protocol_sha256=digest(CONFIG),
        source_sha256={p.relative_to(ROOT).as_posix(): digest(p) for p in sources},
        parent_source_sha256=parent_freeze["source_sha256"],
        fold_model_sha256={k: v["model_sha256"] for k, v in weights.items()},
        packages={p: version(p) for p in ("numpy", "lightgbm", "torch", "chronos-forecasting")},
        no_refit=True,
        no_recalibration=True,
        independent_confirmation=False,
    )
    write(output / "frozen-protocol.json", frozen)
    source = extract_source(archive, output, parent_freeze["protocol"])
    rows, roles, eligibility = source_rows(source, parent_freeze["protocol"], output)
    original_roles = json.loads((parent / "private-subject-roles.json").read_text())["roles"]
    original = json.loads((parent / "private-event-records.json").read_text())
    indexed = {name: {r["event_id"]: r for r in values} for name, values in original.items()}
    if (
        roles != original_roles
        or {r["event"] for r in rows} != set(indexed["persistence"])
        or len(rows) != 233
    ):
        raise ValueError("cohort or roles changed; no replacement allowed")
    for row in rows:
        truth = [p.glucose_mg_dl for p in row["window"].target_cgm]
        old = indexed["persistence"][row["event"]]
        if old["participant_id"] != row["person"] or old["truth"] != truth:
            raise ValueError("held-out reference changed")
    print(
        json.dumps(
            dict(
                stage="cohort_verified",
                meals=len(rows),
                subjects=eligibility["subjects_after_quarantine"],
            )
        ),
        flush=True,
    )
    from lightgbm import Booster
    from research.models.adapters.chronos2 import Chronos2ForecastAdapter

    chronos = Chronos2ForecastAdapter(cache_dir=ROOT / "artifacts/models/huggingface")
    chronos.load()
    context = dict(zip(LEVELS, ContextConfiguration))
    runs = {
        f"{model}_{level}_{regime}": []
        for model in ("chronos", "lightgbm")
        for level in LEVELS
        for regime in REGIMES
    }
    effects = {
        f"{level}_{regime}": dict(
            affected_meals=0, hidden_insulin_observations=0, hidden_nutrient_channels=0
        )
        for level in LEVELS
        for regime in REGIMES
    }
    executed = reused = 0
    parity = {f"{m}_{c}": 0.0 for m in ("chronos", "lightgbm") for c in LEVELS}
    for fold, role in enumerate(roles):
        models = {
            level: Booster(model_file=str(parent / f"private-fold-{fold}-{level}.txt"))
            for level in LEVELS
        }
        test = [r for r in rows if r["person"] in role["test"]]
        for row in test:
            for level in LEVELS:
                request = meal_window_to_forecast_example(
                    row["window"], context=context[level]
                ).request
                observed = {}
                for regime in REGIMES:
                    changed, effect = perturb(request, regime, row["event"])
                    for k, v in effect.items():
                        effects[f"{level}_{regime}"][
                            "affected_meals" if k == "affected" else k
                        ] += v
                    for model in ("chronos", "lightgbm"):
                        key = f"{model}_{level}_{regime}"
                        tick = perf_counter()
                        if regime != "observed" and not effect["affected"]:
                            saved = deepcopy(observed[model])
                            saved.update(wall_ms=0, reused_response=True)
                            reused += 1
                        else:
                            executed += 1
                            try:
                                if model == "chronos":
                                    response = chronos.predict(changed)
                                    if response.forecast_timestamps != request.forecast_timestamps:
                                        raise ValueError("forecast grid changed")
                                    median = np.asarray(response.median)
                                    low, high = (
                                        np.asarray(response.quantile_values(q)) for q in (0.1, 0.9)
                                    )
                                    whole = None
                                else:
                                    x, names, _ = stress_features(
                                        request, regime, row["event"], level
                                    )
                                    details = weights[f"{fold}_{level}"]
                                    if tuple(details["feature_names"]) != names:
                                        raise ValueError("frozen feature schema differs")
                                    median = (
                                        models[level]
                                        .predict(horizon_matrix(x[None, :]), num_threads=2)
                                        .reshape(24)
                                        + request.target_history[-1].value
                                    )
                                    radius = (
                                        np.asarray(details["marginal_radii"])
                                        if details["calibration_available"]
                                        else None
                                    )
                                    low, high = (
                                        (median - radius, median + radius)
                                        if radius is not None
                                        else (None, None)
                                    )
                                    whole = details["max_curve_radius"]
                                saved = record(
                                    row,
                                    key,
                                    median,
                                    low,
                                    high,
                                    (perf_counter() - tick) * 1000,
                                    whole_radius=whole,
                                )
                                saved.update(
                                    lower=low.tolist() if low is not None else None,
                                    upper=high.tolist() if high is not None else None,
                                    max_curve_radius=whole,
                                    reused_response=False,
                                )
                            except Exception as error:
                                saved = record(
                                    row,
                                    key,
                                    None,
                                    None,
                                    None,
                                    (perf_counter() - tick) * 1000,
                                    error=type(error).__name__,
                                )
                                saved.update(
                                    lower=None,
                                    upper=None,
                                    max_curve_radius=None,
                                    reused_response=False,
                                )
                        if regime == "observed":
                            observed[model] = saved
                            if saved["prediction"] is None:
                                raise ValueError("observed replay failed; no valid stress baseline")
                            difference = float(
                                np.max(
                                    abs(
                                        np.array(saved["prediction"])
                                        - indexed[f"{model}_{level}"][row["event"]]["prediction"]
                                    )
                                )
                            )
                            parity[f"{model}_{level}"] = max(parity[f"{model}_{level}"], difference)
                            if difference > protocol["parity_tolerance_mg_dl"]:
                                raise ValueError("observed model replay parity failed")
                        runs[key].append(saved)
        write(
            output / f"private-fold-{fold}-records.json",
            {k: [r for r in v if r["participant_id"] in role["test"]] for k, v in runs.items()},
        )
        print(
            json.dumps(
                dict(
                    stage="fold_complete",
                    fold=fold,
                    executed_predictions=executed,
                    reused_predictions=reused,
                )
            ),
            flush=True,
        )
    summary = dict(
        status="RETROSPECTIVE_FROZEN_INPUT_STRESS",
        version=protocol["version"],
        promotion=False,
        protocol_sha256=frozen["protocol_sha256"],
        parent_summary_sha256=protocol["parent_summary_sha256"],
        subjects=15,
        meals=233,
        regimes=REGIMES,
        executed_predictions=executed,
        reused_predictions=reused,
        parity_max_difference=parity,
        runs={
            k: dict(point=summarize_records({k: v})["runs"][k], interval=aggregate_interval(v))
            for k, v in runs.items()
        },
        effects=effects,
        paired={},
    )
    for model in ("chronos", "lightgbm"):
        for level in LEVELS:
            for regime in REGIMES[1:]:
                key = f"{model}_{level}_{regime}"
                comparison = paired_change(runs[f"{model}_{level}_observed"], runs[key])
                summary["paired"][key] = comparison
                if level == "C0" and (
                    comparison["maximum_median_change"] != 0 or comparison["unpaired_events"]
                ):
                    raise ValueError("C0 invariance control failed")
    summary["wall_seconds"] = perf_counter() - start
    write(output / "private-event-records.json", runs)
    write(output / "summary.json", summary)
    published = public_summary(summary)
    published["private_summary_sha256"] = digest(output / "summary.json")
    write(PUBLIC, published)
    print(
        json.dumps(
            dict(
                stage="complete",
                executed=executed,
                reused=reused,
                total=sum(map(len, runs.values())),
                failures=sum(r["point"]["failure_count"] for r in summary["runs"].values()),
                wall_seconds=summary["wall_seconds"],
            )
        )
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--parent", type=Path, required=True)
    parser.add_argument("--archive", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if os.environ.get("HF_HUB_OFFLINE") != "1":
        raise ValueError("offline cached models required")
    run(args.parent, args.archive, args.output)


if __name__ == "__main__":
    main()
