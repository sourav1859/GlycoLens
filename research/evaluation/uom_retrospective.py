"""Source-specific retrospective features and role/calibration arithmetic.

These features are not the native 24-hour MetaboNet artifact schema.
"""

import hashlib
import math
import numpy as np

LEVELS = ("C0", "C1", "C2", "C3")
VERSION = "uom_recorded_profile_v1"


def rank(text, seed=20261203):
    return hashlib.sha256(f"{seed}|{text}".encode()).hexdigest()


def subject_roles(subjects, *, seed=20261203):
    if len(set(subjects)) != len(subjects) or len(subjects) < 12:
        raise ValueError("at least twelve distinct metadata subjects required")
    people = sorted(subjects, key=lambda p: rank(p, seed))
    folds = []
    for fold in range(3):
        test = people[fold::3]
        pool = [p for p in people if p not in test]
        calibration = sorted(pool, key=lambda p: rank(f"cal|{fold}|{p}", seed))[:4]
        folds.append(
            {"fit": sorted(set(pool) - set(calibration)), "calibration": calibration, "test": test}
        )
    return folds


def features(request, level):
    if level not in LEVELS or len(request.target_history) != 24:
        raise ValueError("explicit C0–C3 and two-hour history required")
    glucose = np.array([p.value for p in request.target_history], dtype=float)
    values = list(glucose - glucose[-1]) + [
        glucose[-1],
        glucose.mean(),
        glucose.std(),
        glucose.min(),
        glucose.max(),
        (glucose[-1] - glucose[-7]) / 30,
    ]
    names = [f"glucose_lag_{i}" for i in range(24)] + [
        "glucose_last",
        "glucose_mean",
        "glucose_std",
        "glucose_min",
        "glucose_max",
        "glucose_slope30",
    ]
    origin = request.context_end
    if level != "C0":
        past = {s.name: s for s in request.past_covariates}
        if any(p.timestamp > origin for s in past.values() for p in s.points):
            raise ValueError("future event cannot enter retrospective features")

        def points(name, unit):
            series = past.get(name)
            if series is not None and series.unit != unit:
                raise ValueError("source event unit mismatch")
            return (
                sorted(
                    (
                        p
                        for p in series.points
                        if 0 <= (origin - p.timestamp).total_seconds() <= 21600
                    ),
                    key=lambda p: p.timestamp,
                )
                if series
                else []
            )

        bolus = points("insulin_bolus", "U")
        values += [
            len(bolus),
            sum(p.value for p in bolus) if bolus else np.nan,
            bolus[-1].value if bolus else np.nan,
            (origin - bolus[-1].timestamp).total_seconds() / 60 if bolus else np.nan,
            float(bool(bolus)),
        ]
        names += [
            "bolus_record_count",
            "bolus_recorded_sum_U",
            "bolus_last_U",
            "bolus_age_minutes",
            "bolus_record_present",
        ]
        for kind in ("R", "L", "unknown"):
            observed = points("insulin_basal_kind_" + kind, "source_U_or_U_per_hour")
            values += [
                len(observed),
                observed[-1].value if observed else np.nan,
                (origin - observed[-1].timestamp).total_seconds() / 60 if observed else np.nan,
                float(bool(observed)),
            ]
            names += [
                f"basal_{kind}_record_count",
                f"basal_{kind}_last_raw",
                f"basal_{kind}_age_minutes",
                f"basal_{kind}_record_present",
            ]
        other = [
            p
            for s in past.values()
            if s.name.startswith("insulin_basal_kind_")
            and s.name.removeprefix("insulin_basal_kind_") not in {"R", "L", "unknown"}
            for p in s.points
            if 0 <= (origin - p.timestamp).total_seconds() <= 21600
        ]
        values += [len(other), float(bool(other))]
        names += ["basal_other_record_count", "basal_other_record_present"]
    if level in {"C2", "C3"}:
        known = {s.name: s for s in request.known_covariates}
        for nutrient in (
            ("carbohydrates",) if level == "C2" else ("carbohydrates", "protein", "fat", "fiber")
        ):
            series = known.get("meal_" + nutrient)
            if (
                series is None
                or series.unit != "g"
                or len(series.points) != 1
                or series.points[0].timestamp != origin
            ):
                raise ValueError("complete current source nutrients at origin required")
            values += [series.points[0].value, 1]
            names += ["meal_" + nutrient + "_g", "meal_" + nutrient + "_present"]
    result = np.asarray(values, dtype=float)
    if np.isinf(result).any():
        raise ValueError("infinite feature")
    return result, tuple(names)


def radii(errors):
    errors = np.asarray(errors, dtype=float)
    if (
        errors.ndim != 2
        or errors.shape[1] != 24
        or not np.isfinite(errors).all()
        or np.any(errors < 0)
    ):
        raise ValueError("finite nonnegative calibration errors on 24 points required")
    order = math.ceil((len(errors) + 1) * 0.8)
    if order > len(errors):
        return None
    return np.sort(errors, axis=0)[order - 1], float(np.sort(errors.max(axis=1))[order - 1])


def interval_metrics(truth, low, high):
    y, a, b = (np.asarray(v, dtype=float) for v in (truth, low, high))
    if any(v.shape != (24,) or not np.isfinite(v).all() for v in (y, a, b)) or np.any(a > b):
        raise ValueError("finite ordered 24-point interval required")
    covered = (a <= y) & (y <= b)
    return {
        "point_coverage": float(covered.mean()),
        "whole_curve_coverage": float(covered.all()),
        "mean_width": float((b - a).mean()),
        **{f"coverage_{m}": float(covered[m // 5 - 1]) for m in (30, 60, 120)},
        **{f"width_{m}": float((b - a)[m // 5 - 1]) for m in (30, 60, 120)},
    }
