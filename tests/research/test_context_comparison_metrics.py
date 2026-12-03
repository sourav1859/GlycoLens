"""CA-P2-008/CA-P8-002: hand-calculated common-target/baseline oracles."""

from dataclasses import replace
from datetime import timedelta

import pytest

from backend.tests.test_context_comparison_contracts import prepare, result
from backend.app.services.inference.context_comparisons.context import thaw_request
from research.evaluation.context_comparisons import score_context_examples
from research.models.adapters.base import (
    ForecastExample,
    ForecastTarget,
    QuantileForecast,
    TimePoint,
)


def authored():
    variant = prepare()["review"]["variants"][0]
    request = thaw_request(variant["input"])
    example = ForecastExample(
        request, ForecastTarget(tuple(TimePoint(at, 100) for at in request.forecast_timestamps))
    )
    prediction = replace(
        result(variant),
        median=(105.0,) * 24,
        quantiles=tuple(
            QuantileForecast(q, (v,) * 24) for q, v in ((0.1, 100.0), (0.5, 105.0), (0.9, 110.0))
        ),
    )
    return {level: example for level in ("C0", "C1", "C2", "C3")}, {
        level: prediction for level in ("C0", "C1", "C2", "C3")
    }


def test_common_outcome_scores_have_independent_numeric_and_baseline_oracles():
    examples, forecasts = authored()
    report = score_context_examples(examples, forecasts)
    assert report["scored_contexts"] == 4 and report["unscored_contexts"] == 0
    scores = report["contexts"]["C3"]["metrics"]
    for name in (
        "mae",
        "rmse",
        "absolute_error_30",
        "absolute_error_60",
        "absolute_error_120",
        "p95_absolute_error",
    ):
        assert scores[name] == 5
    assert scores["interval_width"] == 10
    assert (
        scores["interval_coverage"]
        == scores["whole_curve_covered"]
        == scores["within_10_mg_dl"]
        == 1
    )
    assert scores["pinball_0.1"] == 0 and scores["pinball_0.5"] == 2.5
    assert scores["pinball_0.9"] == pytest.approx(1)
    assert report["baseline"]["metrics"]["mae"] == 20
    assert "interval_coverage" not in report["baseline"]["metrics"]
    assert report["accuracy_admission"] == "NOT_ESTABLISHED_BY_SCORING"


def test_one_uncovered_point_is_not_a_whole_curve_coverage_success():
    examples, forecasts = authored()
    for level, example in list(examples.items()):
        points = example.target.points[:-1] + (replace(example.target.points[-1], value=121),)
        examples[level] = replace(example, target=ForecastTarget(points))
    scores = score_context_examples(examples, forecasts)["contexts"]["C0"]["metrics"]
    assert scores["interval_coverage"] == pytest.approx(23 / 24)
    assert scores["whole_curve_covered"] == 0
    assert scores["mae"] == pytest.approx(131 / 24)


def test_failed_or_missing_context_is_explicit_not_zero_error():
    examples, forecasts = authored()
    forecasts["C2"] = None
    report = score_context_examples(examples, forecasts)
    assert report["scored_contexts"] == 3 and report["unscored_contexts"] == 1
    assert report["contexts"]["C2"] == {"status": "UNSCORED", "metrics": None}


@pytest.mark.parametrize(
    "change", ["target", "history", "grid", "history_start", "missing_context"]
)
def test_unpaired_contexts_and_shifted_outputs_cannot_be_scored(change):
    examples, forecasts = authored()
    example = examples["C3"]
    if change == "target":
        examples["C3"] = replace(
            example,
            target=ForecastTarget(tuple(replace(p, value=101) for p in example.target.points)),
        )
    elif change == "history":
        history = example.request.target_history[:-1] + (
            replace(example.request.target_history[-1], value=121),
        )
        examples["C3"] = replace(example, request=replace(example.request, target_history=history))
    elif change == "grid":
        prediction = forecasts["C3"]
        forecasts["C3"] = replace(
            prediction,
            context_start=prediction.context_start + timedelta(minutes=5),
            context_end=prediction.context_end + timedelta(minutes=5),
            forecast_timestamps=tuple(
                at + timedelta(minutes=5) for at in prediction.forecast_timestamps
            ),
        )
    elif change == "history_start":
        prediction = forecasts["C3"]
        forecasts["C3"] = replace(
            prediction, context_start=prediction.context_start - timedelta(minutes=5)
        )
    else:
        forecasts.pop("C3")
    with pytest.raises(ValueError):
        score_context_examples(examples, forecasts)
