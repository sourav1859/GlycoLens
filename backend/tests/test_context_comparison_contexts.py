"""Independent authored input oracles; no provider/research rows."""

from copy import deepcopy
from datetime import datetime, timedelta, timezone

import numpy as np
import pytest

from backend.app.services.inference.context_comparisons.context import (
    ContextUnavailable,
    build_chronos,
    freeze_request,
    thaw_request,
)
from research.models.adapters.context_profiles import profile_features, withhold_events
from backend.tests.test_lightgbm_context import fixture as tabular_fixture
from backend.app.services.inference.tabular_context import build_tabular_request


def authored():
    origin = datetime(2026, 1, 2, 12, tzinfo=timezone.utc)
    glucose = [
        dict(
            recorded_at=(origin - timedelta(minutes=5 * i)).isoformat(),
            source="simulation",
            glucose_mg_dl=120 + i,
        )
        for i in range(23, -1, -1)
    ]
    insulin = [
        dict(
            recorded_at=(origin - timedelta(minutes=15)).isoformat(),
            source="simulation",
            event_type="bolus",
            units=2,
            source_unit="U",
            insulin_kind="R",
        )
    ]
    meal = dict(carbs_g=40, protein_g=12, fat_g=8, fiber_g=3, calories=300)
    return origin, glucose, insulin, meal


@pytest.mark.parametrize(
    "level,nutrients",
    [
        ("C0", []),
        ("C1", []),
        ("C2", ["meal_carbohydrates"]),
        ("C3", ["meal_carbohydrates", "meal_protein", "meal_fat", "meal_fiber"]),
    ],
)
def test_exact_incremental_channels_and_roundtrip(level, nutrients):
    origin, glucose, insulin, meal = authored()
    r = build_chronos(level, origin, meal, glucose, insulin)
    assert [s.name for s in r.known_covariates] == nutrients
    assert bool(r.past_covariates) == (level != "C0")
    assert len(r.target_history) == 24 and r.context_end == origin
    assert thaw_request(freeze_request(r)) == r
    assert "calories" not in repr(r.known_covariates)


def test_c0_ignores_unneeded_missing_nutrition_and_insulin():
    origin, glucose, _, _ = authored()
    assert build_chronos("C0", origin, {}, glucose, []).target_history[-1].value == 120
    with pytest.raises(ContextUnavailable, match="INSULIN"):
        build_chronos("C1", origin, {}, glucose, [])


def test_future_and_late_available_rows_do_not_change_input():
    origin, glucose, insulin, meal = authored()
    baseline = build_chronos("C3", origin, meal, glucose, insulin)
    glucose += [
        dict(
            glucose[-1], recorded_at=(origin + timedelta(minutes=5)).isoformat(), glucose_mg_dl=500
        )
    ]
    insulin += [
        dict(insulin[0], units=100, available_at=(origin + timedelta(microseconds=1)).isoformat())
    ]
    assert baseline == build_chronos("C3", origin, meal, glucose, insulin)


@pytest.mark.parametrize("mutation", ["duplicate", "gap", "wrong_source", "nonfinite", "unit"])
def test_invalid_input_fails_closed(mutation):
    origin, glucose, insulin, meal = authored()
    if mutation == "duplicate":
        glucose.append(deepcopy(glucose[-1]))
    if mutation == "gap":
        glucose.pop(3)
    if mutation == "wrong_source":
        glucose[0]["source"] = "personal"
    if mutation == "nonfinite":
        glucose[0]["glucose_mg_dl"] = float("nan")
    if mutation == "unit":
        insulin[0]["source_unit"] = "unknown"
    with pytest.raises(ContextUnavailable):
        build_chronos("C3", origin, meal, glucose, insulin)


def test_context_gates_only_its_nutrients_and_is_not_a_calorie_model():
    origin, glucose, insulin, meal = authored()
    meal["protein_g"] = None
    assert build_chronos("C2", origin, meal, glucose, insulin)
    with pytest.raises(ContextUnavailable, match="NUTRITION"):
        build_chronos("C3", origin, meal, glucose, insulin)


def test_tabular_profiles_and_withheld_missingness_have_independent_counts():
    _, meal, cgm, insulin, metadata = tabular_fixture()
    full = build_tabular_request(meal, cgm, insulin, metadata)
    from dataclasses import replace
    from research.models.adapters.base import CovariateSeries, TimePoint

    full = replace(
        full,
        known_covariates=full.known_covariates
        + tuple(
            CovariateSeries("meal_" + name, (TimePoint(full.context_end, value),), "g")
            for name, value in [("protein", 20), ("fat", 30), ("fiber", 2)]
        ),
    )
    for level, count in [("C0", 89), ("C1", 113), ("C2", 127), ("C3", 133)]:
        values, names = profile_features(full, level)
        assert len(values) == len(names) == count
    from research.models.adapters.metabonet_tabular import request_features

    values, names = request_features(
        withhold_events(full, "C0"), history_hours=24, profile="events"
    )
    assert len(values) == 127 and np.isnan(values[names.index("bolus_recorded_sum_30m")])
    assert values[names.index("bolus_present_fraction_30m")] == 0
    assert np.isnan(values[names.index("meal_carbs_g")])
    with pytest.raises(ValueError, match="C3"):
        withhold_events(full, "C3")


def test_frozen_c0_does_not_require_unused_events_or_nutrition():
    _, meal, cgm, _, metadata = tabular_fixture()
    meal["carbs_g"] = None
    metadata.pop("event_coverage_start", None)
    metadata.pop("event_coverage_end", None)
    request = withhold_events(
        build_tabular_request(meal, cgm, [], metadata, context_level="C0"), "C0"
    )
    assert len(request.target_history) == 288 and request.known_covariates == ()
    assert all(
        "insulin" not in c.name or all(p.value == 0 for p in c.points)
        for c in request.past_covariates
    )
