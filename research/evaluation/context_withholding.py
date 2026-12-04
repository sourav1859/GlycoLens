"""Development-only input diagnostics. Never admits a cohort or changes weights."""

from dataclasses import replace
import hashlib
import math
from statistics import mean

from research.models.adapters.context_profiles import withhold_events

EVENT_CHANNELS = ("insulin_bolus", "insulin_basal", "previous_meal_carbohydrates")
REGIMES = ("C0", "C1", "C2", "C2_sparse25", "C2_recent60_missing")


def stable_rank(value, seed=20261203):
    return hashlib.sha256(f"{seed}|{value}".encode()).hexdigest()


def diagnostic_request(request, regime, *, event_key, history_hours=24):
    if regime not in REGIMES or history_hours not in (2, 24):
        raise ValueError("unsupported diagnostic regime/history")
    names = {"cgm_record_present", *EVENT_CHANNELS}
    names |= {name + "_record_present" for name in EVENT_CHANNELS}
    request = replace(
        request, past_covariates=tuple(s for s in request.past_covariates if s.name in names)
    )
    # The source's redundant insulin_total channel must never leak into C0/C1.
    if regime in ("C0", "C1", "C2"):
        request = withhold_events(request, regime)
    else:
        masks = {}
        for s in request.past_covariates:
            if s.name.removesuffix("_record_present") not in EVENT_CHANNELS or not s.name.endswith(
                "_record_present"
            ):
                continue
            channel = s.name.removesuffix("_record_present")
            masks[channel] = {
                p.timestamp
                for p in s.points
                if p.value == 1
                and (
                    (
                        regime == "C2_recent60_missing"
                        and 0 <= (request.context_end - p.timestamp).total_seconds() < 3600
                    )
                    or (
                        regime == "C2_sparse25"
                        and int(stable_rank(f"{event_key}|{channel}|{p.timestamp.isoformat()}"), 16)
                        % 4
                        == 0
                    )
                )
            }
        channels = []
        for s in request.past_covariates:
            if s.name.removesuffix("_record_present") not in EVENT_CHANNELS:
                channels.append(s)
                continue
            is_mask = s.name.endswith("_record_present")
            hidden = masks.get(s.name.removesuffix("_record_present"), set())
            points = tuple(
                replace(p, value=0) if is_mask and p.timestamp in hidden else p
                for p in s.points
                if is_mask or p.timestamp not in hidden
            )
            # No observations is an absent value channel with an explicit mask,
            # not a fabricated zero dose or an invalid empty covariate series.
            if points:
                channels.append(replace(s, points=points))
        request = replace(request, past_covariates=tuple(channels))
    if history_hours == 2:
        history = request.target_history[-24:]
        request = replace(
            request,
            target_history=history,
            past_covariates=tuple(
                replace(s, points=tuple(p for p in s.points if p.timestamp >= history[0].timestamp))
                if s.name == "cgm_record_present"
                else s
                for s in request.past_covariates
            ),
        )
    return request


def interval_statistics(truth, low, high):
    if (
        len(truth) != 24
        or len(low) != 24
        or len(high) != 24
        or any(not math.isfinite(float(v)) for values in (truth, low, high) for v in values)
        or any(a > b for a, b in zip(low, high))
    ):
        raise ValueError("24 finite ordered interval points required")
    covered = [a <= y <= b for y, a, b in zip(truth, low, high)]
    return {
        "point_coverage": mean(covered),
        "whole_curve_coverage": float(all(covered)),
        "mean_width": mean(b - a for a, b in zip(low, high)),
    }


def participant_interval_summary(rows):
    groups = {}
    for row in rows:
        if row["error_type"] is None:
            groups.setdefault(row["participant_id"], []).append(row["interval"])
    return {
        key: mean(mean(r[key] for r in group) for group in groups.values()) if groups else None
        for key in ("point_coverage", "whole_curve_coverage", "mean_width")
    }


def diagnostic_summary(runs):
    from research.evaluation.refinement_metrics import summarize_records

    # Each option reports its own attempted/scored population. Comparisons use
    # explicit matched cohorts; sparse failures cannot shrink the C0–C2 cohort.
    matched = {
        model: summarize_records(
            {
                name: runs[name]
                for name in (f"{model}_C0", f"{model}_C1", f"{model}_C2", "persistence")
            }
        )
        for model in ("lightgbm", "chronos")
    }
    return {
        "requested_event_count": len(runs["persistence"]),
        "contains_row_level_data": False,
        "runs": {
            name: summarize_records({name: rows})["runs"][name] for name, rows in runs.items()
        },
        "matched_context_cohorts": matched,
        "matched_missingness_cohorts": {
            name: summarize_records({"lightgbm_C2": runs["lightgbm_C2"], name: rows})
            for name, rows in runs.items()
            if name.startswith("lightgbm_C2_")
        },
    }
