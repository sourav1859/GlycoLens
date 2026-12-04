"""Artificial origin-available context stress; source-specific, no training."""

from collections import defaultdict
from dataclasses import replace
import hashlib
from statistics import mean

import numpy as np

from research.evaluation.uom_retrospective import features

REGIMES = (
    "observed",
    "insulin_absent",
    "insulin_delay30",
    "insulin_sparse50",
    "carbs_absent",
    "noncarb_absent",
    "nutrition_absent",
    "delay30_nutrition_absent",
)
SEED = 20261204
NUTRIENTS = ("meal_carbohydrates", "meal_protein", "meal_fat", "meal_fiber")


def perturb(request, regime, event_key):
    if regime not in REGIMES:
        raise ValueError("prespecified availability regime required")
    past = []
    hidden = 0
    for series in request.past_covariates:
        points = []
        for point in series.points:
            hide = False
            if series.name.startswith("insulin_"):
                age = (request.context_end - point.timestamp).total_seconds() / 60
                if age < 0:
                    raise ValueError("future insulin cannot be hidden into validity")
                hide = (
                    regime == "insulin_absent"
                    or (regime in {"insulin_delay30", "delay30_nutrition_absent"} and age < 30)
                    or (
                        regime == "insulin_sparse50"
                        and int(
                            hashlib.sha256(
                                f"{SEED}|{event_key}|{series.name}|{point.timestamp.isoformat()}".encode()
                            ).hexdigest(),
                            16,
                        )
                        % 2
                        == 0
                    )
                )
            if hide:
                hidden += 1
            else:
                points.append(point)
        if points:
            past.append(replace(series, points=tuple(points)))
    dropped = set()
    if regime == "carbs_absent":
        dropped = {NUTRIENTS[0]}
    elif regime == "noncarb_absent":
        dropped = set(NUTRIENTS[1:])
    elif regime in {"nutrition_absent", "delay30_nutrition_absent"}:
        dropped = set(NUTRIENTS)
    known = tuple(s for s in request.known_covariates if s.name not in dropped)
    changed = replace(request, past_covariates=tuple(past), known_covariates=known)
    return changed, dict(
        hidden_insulin_observations=hidden,
        hidden_nutrient_channels=len(request.known_covariates) - len(known),
        affected=int(changed != request),
    )


def stress_features(request, regime, event_key, level):
    changed, effect = perturb(request, regime, event_key)
    # The frozen builder requires complete nutrients. They affect only named
    # direct nutrient columns, which are masked below before model inference.
    # No retained aggregate/derived nutrient feature can leak withheld values.
    x, names = features(replace(changed, known_covariates=request.known_covariates), level)
    available = {s.name for s in changed.known_covariates}
    for nutrient in NUTRIENTS:
        if nutrient not in available and nutrient + "_g" in names:
            x[names.index(nutrient + "_g")] = np.nan
            x[names.index(nutrient + "_present")] = 0
    return x, names, effect


def paired_change(observed, changed, *, draws=20000):
    def index(rows):
        result = {(r["participant_id"], r["event_id"]): r for r in rows}
        if len(result) != len(rows):
            raise ValueError("duplicate stress event")
        return result

    a, b = index(observed), index(changed)
    if a.keys() != b.keys() or any(a[k]["truth"] != b[k]["truth"] for k in a):
        raise ValueError("identical event cohort and reference required")
    groups = defaultdict(list)
    shifts = []
    for key in sorted(a):
        if a[key]["prediction"] is None or b[key]["prediction"] is None:
            continue
        groups[key[0]].append(b[key]["metrics"]["mae"] - a[key]["metrics"]["mae"])
        shifts.append(float(np.max(np.abs(np.array(a[key]["prediction"]) - b[key]["prediction"]))))
    result = dict(
        attempted_events=len(a),
        paired_events=sum(map(len, groups.values())),
        paired_subjects=len(groups),
        unpaired_events=len(a) - sum(map(len, groups.values())),
        mae_delta=None,
        family_95_ci=None,
        maximum_median_change=None,
    )
    if groups:
        values = np.array([mean(groups[s]) for s in sorted(groups)])
        rng = np.random.default_rng(SEED)
        boot = np.concatenate(
            [
                values[rng.integers(0, len(values), (min(256, draws - i), len(values)))].mean(
                    axis=1
                )
                for i in range(0, draws, 256)
            ]
        )
        result.update(
            mae_delta=float(values.mean()),
            family_95_ci=np.quantile(boot, [0.05 / 112, 1 - 0.05 / 112]).tolist(),
            maximum_median_change=max(shifts),
        )
    return result
