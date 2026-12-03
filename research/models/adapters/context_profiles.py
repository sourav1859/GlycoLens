"""Explicit feature ablations; frozen events weights never become CGM weights."""

from dataclasses import replace
import numpy as np

from research.models.adapters.metabonet_tabular import request_features

VERSION = "context_profiles_v1"
COUNTS = {"C0": 89, "C1": 113, "C2": 127, "C3": 133}


def withhold_events(request, level):
    if level not in {"C0", "C1", "C2"}:
        raise ValueError("C3 is unsupported by frozen events weights")
    if level == "C2":
        return request
    remove = {"previous_meal_carbohydrates"}
    if level == "C0":
        remove.update({"insulin_bolus", "insulin_basal"})
    channels = []
    for series in request.past_covariates:
        if series.name in remove:
            continue
        if (
            series.name.endswith("_record_present")
            and series.name.removesuffix("_record_present") in remove
        ):
            series = replace(series, points=tuple(replace(p, value=0) for p in series.points))
        channels.append(series)
    return replace(request, past_covariates=tuple(channels), known_covariates=())


def profile_features(request, level):
    if level not in COUNTS:
        raise ValueError("unsupported context profile")
    values, names = request_features(request, history_hours=24, profile="events")
    keep = [
        i
        for i, name in enumerate(names)
        if i < 89
        or (level != "C0" and name.startswith(("bolus_", "basal_")))
        or level in {"C2", "C3"}
    ]
    values, names = values[keep], tuple(names[i] for i in keep)
    if level == "C3":
        known = {s.name: s for s in request.known_covariates}
        additions = []
        extra_names = []
        for name in ("protein", "fat", "fiber"):
            series = known.get("meal_" + name)
            if series is not None and (
                series.unit != "g"
                or len(series.points) != 1
                or series.points[0].timestamp != request.context_end
            ):
                raise ValueError("nutrition feature unit/origin mismatch")
            additions.extend(
                [series.points[0].value if series else np.nan, float(series is not None)]
            )
            extra_names.extend(["meal_" + name + "_g", "meal_" + name + "_present"])
        values = np.concatenate((values, np.asarray(additions)))
        names += tuple(extra_names)
    if len(names) != COUNTS[level] or len(set(names)) != len(names):
        raise ValueError("context profile schema mismatch")
    return values, names
