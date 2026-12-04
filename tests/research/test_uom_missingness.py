from dataclasses import replace
from datetime import datetime, timedelta
import numpy as np
import pytest

from research.evaluation.uom_missingness import REGIMES, perturb, stress_features, paired_change
from research.models.adapters.base import ForecastRequest, CovariateSeries, TimePoint


def request():
    origin = datetime(2026, 1, 1, 12)
    return ForecastRequest(
        tuple(TimePoint(origin - timedelta(minutes=i * 5), 100 + i) for i in reversed(range(24))),
        past_covariates=(
            CovariateSeries(
                "insulin_bolus",
                tuple(
                    TimePoint(origin - timedelta(minutes=i), v)
                    for i, v in ((60, 2), (30, 0), (29, 3), (0, 4))
                ),
                "U",
            ),
        ),
        known_covariates=tuple(
            CovariateSeries("meal_" + n, (TimePoint(origin, v),), "g")
            for n, v in (("carbohydrates", 30), ("protein", 5), ("fat", 0), ("fiber", 1))
        ),
    )


def test_delay_is_availability_removal_not_a_time_shift_or_zero_fill():
    source = request()
    changed, effect = perturb(source, "insulin_delay30", "authored")
    assert [p.value for p in changed.past_covariates[0].points] == [2, 0]
    assert changed.past_covariates[0].points == source.past_covariates[0].points[:2]
    assert effect["hidden_insulin_observations"] == 2
    assert changed.target_history == source.target_history
    assert perturb(source, "insulin_absent", "authored")[0].past_covariates == ()
    assert source.past_covariates[0].points[-1].value == 4


def test_sparse_mask_is_deterministic_and_independent_of_values():
    source = request()
    poisoned = replace(
        source,
        past_covariates=tuple(
            replace(s, points=tuple(replace(p, value=900) for p in s.points))
            for s in source.past_covariates
        ),
    )
    a, _ = perturb(source, "insulin_sparse50", "key")
    b, _ = perturb(poisoned, "insulin_sparse50", "key")
    assert [[p.timestamp for p in s.points] for s in a.past_covariates] == [
        [p.timestamp for p in s.points] for s in b.past_covariates
    ]
    assert a == perturb(source, "insulin_sparse50", "key")[0]


def test_withheld_nutrient_poison_cannot_leak_and_unknown_is_not_zero():
    source = request()
    poisoned = replace(
        source,
        known_covariates=tuple(
            replace(s, points=(replace(s.points[0], value=999),)) for s in source.known_covariates
        ),
    )
    a, names, _ = stress_features(source, "nutrition_absent", "key", "C3")
    b, _, _ = stress_features(poisoned, "nutrition_absent", "key", "C3")
    assert np.array_equal(a, b, equal_nan=True)
    for nutrient in ("carbohydrates", "protein", "fat", "fiber"):
        assert np.isnan(a[names.index("meal_" + nutrient + "_g")])
        assert a[names.index("meal_" + nutrient + "_present")] == 0
    observed, _, _ = stress_features(source, "observed", "key", "C3")
    assert (
        observed[names.index("meal_fat_g")] == 0 and observed[names.index("meal_fat_present")] == 1
    )
    assert (
        perturb(source, "noncarb_absent", "key")[0].known_covariates == source.known_covariates[:1]
    )


def test_unused_inputs_and_c0_are_invariant_without_mutating_source():
    source = request()
    expected, _, _ = stress_features(source, "observed", "key", "C0")
    for regime in REGIMES:
        x, _, _ = stress_features(source, regime, "key", "C0")
        assert np.array_equal(expected, x, equal_nan=True)
    for level in ("C0", "C1"):
        a, _, _ = stress_features(source, "observed", "key", level)
        b, _, _ = stress_features(source, "nutrition_absent", "key", level)
        assert np.array_equal(a, b, equal_nan=True)
    with pytest.raises(ValueError):
        perturb(source, "invented", "key")


def test_pairing_reports_missing_predictions_and_weights_subjects_equally():
    def row(s, e, error):
        return dict(
            participant_id=s,
            event_id=e,
            truth=[100] * 24,
            prediction=[100 + error] * 24 if error is not None else None,
            metrics=dict(mae=error) if error is not None else {},
        )

    a = [row("a", str(i), 1) for i in range(10)] + [row("b", "b", 1), row("c", "c", 1)]
    b = [row("a", str(i), 2) for i in range(10)] + [row("b", "b", 4), row("c", "c", None)]
    result = paired_change(a, b, draws=512)
    assert (
        result["mae_delta"] == 2
        and result["paired_events"] == 11
        and result["unpaired_events"] == 1
    )
    assert result["maximum_median_change"] == 3
    with pytest.raises(ValueError, match="identical"):
        paired_change(a, b[:-1])
    with pytest.raises(ValueError, match="duplicate"):
        paired_change(a, a + a[:1])


def test_chronos_payload_omits_unknown_channels_instead_of_zero_impulses():
    from research.models.adapters.covariates import aligned_covariates

    changed, _ = perturb(request(), "nutrition_absent", "key")
    past, future = aligned_covariates(changed)
    assert not any(k.startswith("meal_") for k in past | future)
    changed, _ = perturb(request(), "insulin_absent", "key")
    past, _ = aligned_covariates(changed)
    assert not any(k.startswith("insulin_") for k in past)
    x, names, _ = stress_features(request(), "insulin_absent", "key", "C1")
    assert np.isnan(x[names.index("bolus_recorded_sum_U")])
    assert x[names.index("bolus_record_present")] == 0


def test_stress_export_is_an_explicit_aggregate_allowlist():
    from research.pipelines.run_uom_missingness import public_summary

    summary = dict(
        status="RETROSPECTIVE_FROZEN_INPUT_STRESS",
        promotion=False,
        version="authored",
        subjects=1,
        meals=1,
        regimes=["observed"],
        protocol_sha256="hash",
        parent_summary_sha256="hash",
        executed_predictions=1,
        reused_predictions=0,
        parity_max_difference={},
        wall_seconds=1,
        runs={},
        paired={},
        effects={},
        private_records="private sentinel",
    )
    assert "private sentinel" not in str(public_summary(summary))
    with pytest.raises(ValueError, match="non-promotion"):
        public_summary({**summary, "promotion": True})
