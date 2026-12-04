"""Explicitly reused UOM study; never a fresh-confirmation or application runner."""

import argparse
from collections import Counter, defaultdict
import hashlib
from importlib.metadata import version
import json
import os
from pathlib import Path, PurePosixPath
import shutil
from statistics import mean
from time import perf_counter
import zipfile

import numpy as np
from sklearn.model_selection import GroupKFold

from research.datasets.t1d_uom import (
    MODALITY_SPECS,
    WindowConfig,
    WindowRejected,
    build_meal_window,
    discover_participant_files,
    load_participant,
)
from research.evaluation.context_comparisons import PairedMetric, paired_summary
from research.evaluation.refinement_metrics import event_metrics, summarize_records
from research.evaluation.uom_retrospective import (
    LEVELS,
    VERSION,
    features,
    interval_metrics,
    radii,
    rank,
    subject_roles,
)
from research.models.adapters.converters import (
    ContextConfiguration,
    meal_window_to_forecast_example,
)
from research.models.adapters.metabonet_tabular import MetaboNetTabularAdapter

ROOT = Path(__file__).resolve().parents[2]
CONFIG = ROOT / "config/uom-retrospective.json"


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def write(path, value):
    path.write_text(
        json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n", encoding="utf-8"
    )


def extract_source(archive, output, protocol):
    if digest(archive) != protocol["archive_sha256"]:
        raise ValueError("archive differs from the approved reused release")
    destination = output / "source"
    destination.mkdir()
    prefix = protocol["release_root"] + "/"
    with zipfile.ZipFile(archive) as bundle:
        if (
            hashlib.sha256(bundle.read(prefix + "LICENSE.md")).hexdigest()
            != protocol["license_sha256"]
        ):
            raise ValueError("source licence evidence differs")
        for item in bundle.infolist():
            if item.is_dir() or not item.filename.startswith(prefix):
                continue
            relative = PurePosixPath(item.filename[len(prefix) :])
            if relative.is_absolute() or ".." in relative.parts or "\\" in str(relative):
                raise ValueError("archive member escapes source")
            if not any(
                str(relative.parent) == Path(s.relative_directory).as_posix()
                and s.filename_pattern.fullmatch(relative.name)
                for s in MODALITY_SPECS
            ):
                continue
            target = (destination / str(relative)).resolve()
            if (
                not target.is_relative_to(destination.resolve())
                or item.file_size > 64 * 1024 * 1024
            ):
                raise ValueError("unsafe source member")
            target.parent.mkdir(parents=True, exist_ok=True)
            with bundle.open(item) as source, target.open("wb") as sink:
                shutil.copyfileobj(source, sink)
    return destination


def source_rows(source, protocol, output):
    files = discover_participant_files(source)
    subjects = sorted(
        p for p, f in files.items() if f.glucose and f.nutrition and (f.bolus or f.basal)
    )
    roles = subject_roles(subjects, seed=protocol["seed"])
    write(
        output / "private-subject-roles.json",
        {"roles": roles, "assigned_before_clinical_values": True},
    )
    config = WindowConfig(**{k: protocol[k] for k in WindowConfig.__dataclass_fields__})
    rows = []
    exclusions = Counter()
    windows_per_subject = {}
    for person in subjects:
        try:
            participant = load_participant(source, person)
        except ValueError as error:
            exclusions["participant_load_" + type(error).__name__] += 1
            windows_per_subject[person] = 0
            continue
        eligible = []
        for meal in participant.meals:
            try:
                window = build_meal_window(participant, meal, config)
                example = meal_window_to_forecast_example(
                    window, context=ContextConfiguration.CGM_INSULIN_NUTRITION
                )
                features(example.request, "C3")
            except (WindowRejected, ValueError) as error:
                exclusions[getattr(error, "reason", type(error).__name__)] += 1
                continue
            event = rank(f"{person}|{meal.timestamp.isoformat()}", protocol["seed"])
            eligible.append(dict(person=person, event=event, window=window))
        windows_per_subject[person] = len(eligible)
        rows.extend(
            sorted(eligible, key=lambda r: r["event"])[: protocol["max_events_per_subject"]]
        )
    fingerprints = defaultdict(set)
    for row in rows:
        points = [
            round(p.glucose_mg_dl, 3) for p in row["window"].cgm_history + row["window"].target_cgm
        ]
        if len(set(points)) >= 5:
            fingerprints[tuple(points)].add(row["person"])
    quarantined = set().union(*(people for people in fingerprints.values() if len(people) > 1))
    rows = [r for r in rows if r["person"] not in quarantined]
    write(
        output / "private-eligibility.json",
        dict(
            eligible_windows_per_subject=windows_per_subject,
            quarantined_subjects=sorted(quarantined),
        ),
    )
    return (
        rows,
        roles,
        dict(
            metadata_subjects=len(subjects),
            subjects_with_eligible_windows=sum(n > 0 for n in windows_per_subject.values()),
            subjects_after_quarantine=len({r["person"] for r in rows}),
            eligible_meals_before_cap=sum(windows_per_subject.values()),
            selected_meals=len(rows),
            quarantined_subjects=len(quarantined),
            exclusions=dict(exclusions),
        ),
    )


def arrays(rows, level):
    examples = [
        meal_window_to_forecast_example(
            r["window"], context=ContextConfiguration.CGM_INSULIN_NUTRITION
        )
        for r in rows
    ]
    pairs = [features(e.request, level) for e in examples]
    if not pairs or any(p[1] != pairs[0][1] for p in pairs):
        raise ValueError("nonempty fixed feature schema required")
    return (
        np.stack([p[0] for p in pairs]),
        np.array([[p.value for p in e.target.points] for e in examples]),
        np.array([e.request.target_history[-1].value for e in examples]),
        pairs[0][1],
    )


def fit_profile(rows, level, protocol):
    x, y, current, names = arrays(rows, level)
    groups = np.array([r["person"] for r in rows])
    if len(set(groups)) < protocol["inner_folds"]:
        raise ValueError("insufficient inner training subjects")
    folds = tuple(GroupKFold(n_splits=protocol["inner_folds"]).split(x, groups=groups))
    scores = {}

    def fit(indices, leaves):
        counts = Counter(groups[indices])
        model = MetaboNetTabularAdapter(
            algorithm="lightgbm", parameter=leaves, history_hours=2, profile="events"
        )
        model.fit_arrays(
            x[indices],
            y[indices],
            current[indices],
            sample_weight=np.array([1 / counts[g] for g in groups[indices]]),
        )
        return model

    for leaves in protocol["leaves"]:
        errors = defaultdict(list)
        for train, valid in folds:
            if set(groups[train]) & set(groups[valid]):
                raise ValueError("subject leakage in inner folds")
            prediction = fit(train, leaves).predict_array(x[valid], current[valid])
            for i, error in zip(valid, np.abs(prediction - y[valid]).mean(axis=1)):
                errors[groups[i]].append(float(error))
        scores[leaves] = mean(mean(v) for v in errors.values())
    chosen = min(scores, key=lambda p: (scores[p], p))
    return fit(np.arange(len(rows)), chosen), dict(
        feature_names=names, chosen_leaves=chosen, inner_macro_mae=scores
    )


def representatives(rows, roles, fold, protocol):
    result = []
    for person in roles["calibration"]:
        candidates = [r for r in rows if r["person"] == person]
        if candidates:
            result.append(
                min(
                    candidates,
                    key=lambda r: rank(f"representative|{fold}|{r['event']}", protocol["seed"]),
                )
            )
    return result


def record(row, name, prediction, low, high, wall_ms, *, whole_radius=None, error=None):
    truth = np.array([p.glucose_mg_dl for p in row["window"].target_cgm])
    result = dict(
        event_id=row["event"],
        participant_id=row["person"],
        truth=truth.tolist(),
        prediction=None,
        metrics={},
        interval={},
        error_type=error,
        wall_ms=wall_ms,
    )
    if prediction is not None:
        prediction = np.asarray(prediction, dtype=float)
        if prediction.shape != (24,) or not np.isfinite(prediction).all():
            raise ValueError("invalid 24-point prediction")
        result.update(
            prediction=prediction.tolist(),
            metrics=event_metrics(truth.tolist(), prediction.tolist()),
        )
        if low is not None:
            result["interval"] = interval_metrics(truth, low, high)
            result["interval"]["pinball"] = mean(
                float(np.maximum(q * (truth - v), (q - 1) * (truth - v)).mean())
                for q, v in ((0.1, np.asarray(low)), (0.5, prediction), (0.9, np.asarray(high)))
            )
            if whole_radius is not None:
                result["interval"]["max_curve_band_coverage"] = float(
                    np.all(np.abs(truth - prediction) <= whole_radius)
                )
                result["interval"]["max_curve_band_width"] = 2 * whole_radius
    return result


def aggregate_interval(rows):
    by_subject = defaultdict(list)
    for r in rows:
        if r["interval"]:
            by_subject[r["participant_id"]].append(r["interval"])
    if not by_subject:
        return dict(scored_events=0, subjects=0, metrics={})
    keys = set.intersection(*(set(v) for group in by_subject.values() for v in group))
    return dict(
        scored_events=sum(len(v) for v in by_subject.values()),
        subjects=len(by_subject),
        metrics={
            k: mean(mean(v[k] for v in group) for group in by_subject.values())
            for k in sorted(keys)
        },
    )


def run(archive, output):
    start = perf_counter()
    protocol = json.loads(CONFIG.read_text())
    if (
        protocol["purpose"] != "exploratory_reused_data_no_independent_confirmation"
        or protocol["promotion"] is not False
    ):
        raise ValueError("explicit retrospective non-promotion protocol required")
    output = output.resolve()
    if not output.is_relative_to(ROOT / "artifacts/evaluation-results"):
        raise ValueError("new ignored research output required")
    output.mkdir(parents=True, exist_ok=False)
    sources = [
        CONFIG,
        Path(__file__),
        ROOT / "research/evaluation/uom_retrospective.py",
        ROOT / "research/datasets/t1d_uom.py",
        ROOT / "research/models/adapters/converters.py",
        ROOT / "research/models/adapters/metabonet_tabular.py",
        ROOT / "research/models/adapters/chronos2.py",
        ROOT / "research/models/adapters/covariates.py",
        ROOT / "research/models/adapters/base.py",
        ROOT / "research/evaluation/context_comparisons.py",
        ROOT / "research/evaluation/refinement_metrics.py",
    ]
    freeze = dict(
        protocol=protocol,
        protocol_sha256=digest(CONFIG),
        source_sha256={p.relative_to(ROOT).as_posix(): digest(p) for p in sources},
        clinical_values_opened_by_this_run=False,
        previous_outcomes_already_consumed=True,
        independent_confirmation=False,
        packages={
            p: version(p)
            for p in ("numpy", "scikit-learn", "lightgbm", "torch", "chronos-forecasting")
        },
    )
    write(output / "frozen-protocol.json", freeze)
    snapshot = output / "code-snapshot"
    snapshot.mkdir()
    for path in sources:
        shutil.copyfile(path, snapshot / path.name)
    source = extract_source(archive, output, protocol)
    rows, roles, eligibility = source_rows(source, protocol, output)
    write(output / "eligibility-summary.json", eligibility)
    print(json.dumps({"stage": "eligibility", **eligibility}), flush=True)
    if not rows:
        raise ValueError("no source-consistent eligible meals")
    from research.models.adapters.chronos2 import Chronos2ForecastAdapter

    chronos = Chronos2ForecastAdapter(cache_dir=ROOT / "artifacts/models/huggingface")
    chronos.load()
    runs = {
        name: []
        for name in ["persistence"]
        + [f"{model}_{level}" for model in ("chronos", "lightgbm") for level in LEVELS]
    }
    fold_info = []
    peak_rss = 0
    import psutil

    process = psutil.Process()
    context_map = dict(zip(LEVELS, ContextConfiguration))
    for fold, role in enumerate(roles):
        train = [r for r in rows if r["person"] in role["fit"]]
        cal = representatives(rows, role, fold, protocol)
        test = [r for r in rows if r["person"] in role["test"]]
        info = dict(
            fold=fold,
            fit_subjects=len({r["person"] for r in train}),
            calibration_subjects=len(cal),
            test_subjects=len({r["person"] for r in test}),
            test_meals=len(test),
            profiles={},
        )
        baseline_cal = np.array(
            [
                [
                    abs(p.glucose_mg_dl - r["window"].cgm_history[-1].glucose_mg_dl)
                    for p in r["window"].target_cgm
                ]
                for r in cal
            ]
        ).reshape(-1, 24)
        baseline_radii = radii(baseline_cal)
        models = {}
        for level in LEVELS:
            tick = perf_counter()
            try:
                model, details = fit_profile(train, level, protocol)
                model._regressor.booster_.save_model(
                    str(output / f"private-fold-{fold}-{level}.txt")
                )
                details["model_sha256"] = digest(output / f"private-fold-{fold}-{level}.txt")
                if cal:
                    cx, cy, cc, _ = arrays(cal, level)
                    calibrated = radii(np.abs(cy - model.predict_array(cx, cc)))
                else:
                    calibrated = None
                details.update(
                    calibration_available=calibrated is not None,
                    marginal_radii=calibrated[0].tolist() if calibrated else None,
                    max_curve_radius=calibrated[1] if calibrated else None,
                )
                models[level] = (model, calibrated)
            except Exception as error:
                details = dict(error_type=type(error).__name__, calibration_available=False)
            details["fit_and_calibration_seconds"] = perf_counter() - tick
            info["profiles"][level] = details
            write(output / f"fold-{fold}-{level}-frozen-model.json", details)
        # All model selection/calibration is complete before any outer test prediction.
        for row in test:
            prediction = np.full(24, row["window"].cgm_history[-1].glucose_mg_dl)
            runs["persistence"].append(
                record(
                    row,
                    "persistence",
                    prediction,
                    prediction - baseline_radii[0] if baseline_radii else None,
                    prediction + baseline_radii[0] if baseline_radii else None,
                    0,
                    whole_radius=baseline_radii[1] if baseline_radii else None,
                )
            )
            for level in LEVELS:
                name = "chronos_" + level
                tick = perf_counter()
                try:
                    example = meal_window_to_forecast_example(
                        row["window"], context=context_map[level]
                    )
                    response = chronos.predict(example.request)
                    if response.forecast_timestamps != example.request.forecast_timestamps:
                        raise ValueError("Chronos grid changed")
                    saved = record(
                        row,
                        name,
                        response.median,
                        response.quantile_values(0.1),
                        response.quantile_values(0.9),
                        (perf_counter() - tick) * 1000,
                    )
                except Exception as error:
                    saved = record(
                        row,
                        name,
                        None,
                        None,
                        None,
                        (perf_counter() - tick) * 1000,
                        error=type(error).__name__,
                    )
                runs[name].append(saved)
        for level in LEVELS:
            name = "lightgbm_" + level
            for row in test:
                tick = perf_counter()
                try:
                    if level not in models:
                        raise ValueError("profile fit/calibration unavailable")
                    model, calibrated = models[level]
                    x, _, current, _ = arrays([row], level)
                    prediction = model.predict_array(x, current)[0]
                    saved = record(
                        row,
                        name,
                        prediction,
                        prediction - calibrated[0] if calibrated else None,
                        prediction + calibrated[0] if calibrated else None,
                        (perf_counter() - tick) * 1000,
                        whole_radius=calibrated[1] if calibrated else None,
                    )
                except Exception as error:
                    saved = record(
                        row,
                        name,
                        None,
                        None,
                        None,
                        (perf_counter() - tick) * 1000,
                        error=type(error).__name__,
                    )
                runs[name].append(saved)
        peak_rss = max(peak_rss, process.memory_info().rss)
        fold_info.append(info)
        print(
            json.dumps(
                {
                    "stage": "outer_fold_complete",
                    "fold": fold,
                    "test_meals": len(test),
                    "calibration_subjects": len(cal),
                }
            ),
            flush=True,
        )
        write(output / f"private-fold-{fold}-event-records.json", runs)
    result = dict(
        version=protocol["version"],
        status="EXPLORATORY_RETROSPECTIVE_REUSED_DATA",
        independent_confirmation=False,
        app_promotion=False,
        protocol_sha256=freeze["protocol_sha256"],
        eligibility=eligibility,
        history_minutes=120,
        insulin_history_minutes=360,
        subjects=len({r["person"] for r in rows}),
        meals=len(rows),
        folds=fold_info,
        feature_version=VERSION,
        chronos_identity=[chronos.model_id, chronos.model_version],
        packages=freeze["packages"],
        runs={
            name: summarize_records({name: values})["runs"][name] for name, values in runs.items()
        },
        intervals={name: aggregate_interval(values) for name, values in runs.items()},
        paired={},
        sampled_peak_process_rss_bytes=peak_rss,
    )
    for model in ("chronos", "lightgbm"):
        paired = []
        for level in LEVELS:
            for row in runs[model + "_" + level]:
                errors = (
                    tuple(np.array(row["prediction"]) - np.array(row["truth"]))
                    if row["prediction"] is not None
                    else None
                )
                paired.append(
                    PairedMetric(
                        row["participant_id"],
                        row["event_id"],
                        level,
                        errors,
                        failed=errors is None,
                        model_identity=model + "_uom_retrospective_v1",
                    )
                )
        for before, after in zip(LEVELS, LEVELS[1:]):
            result["paired"][model + "_" + after + "_minus_" + before] = paired_summary(
                paired, before, after
            )
    write(output / "private-event-records.json", runs)
    result["wall_seconds"] = perf_counter() - start
    write(output / "summary.json", result)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--previously-used-retrospective", action="store_true", required=True)
    args = parser.parse_args()
    if os.environ.get("HF_HUB_OFFLINE") != "1":
        raise ValueError("offline pinned model cache required")
    result = run(args.archive, args.output)
    print(
        json.dumps(
            {
                k: result[k]
                for k in (
                    "status",
                    "subjects",
                    "meals",
                    "wall_seconds",
                    "sampled_peak_process_rss_bytes",
                )
            }
        )
    )


if __name__ == "__main__":
    main()
