from dataclasses import replace
from datetime import datetime, timedelta
import math

import numpy as np
import pytest

from research.models.adapters.base import CovariateSeries, ForecastRequest, TimePoint
from research.evaluation.uom_retrospective import features, subject_roles, radii, interval_metrics


def request():
    origin = datetime(2026, 1, 1, 12)
    return ForecastRequest(
        tuple(TimePoint(origin - timedelta(minutes=5 * i), 100 + i) for i in reversed(range(24))),
        past_covariates=(
            CovariateSeries("insulin_bolus", (TimePoint(origin, 2),), "U"),
            CovariateSeries(
                "insulin_basal_kind_R", (TimePoint(origin, 0),), "source_U_or_U_per_hour"
            ),
        ),
        known_covariates=tuple(
            CovariateSeries("meal_" + name, (TimePoint(origin, value),), "g")
            for name, value in (("carbohydrates", 30), ("protein", 10), ("fat", 5), ("fiber", 2))
        ),
    )


def test_ablation_does_not_leak_withheld_nutrients_or_insulin():
    base = request()
    changed = replace(base, past_covariates=(), known_covariates=())
    assert np.array_equal(features(base, "C0")[0], features(changed, "C0")[0])
    for level in ("C0", "C1", "C2", "C3"):
        values, names = features(base, level)
        assert len(values) == len(names) == len(set(names))
        assert not any("clock" in n or "calorie" in n or "subject" in n for n in names)
    assert (
        len(features(base, "C0")[0])
        < len(features(base, "C1")[0])
        < len(features(base, "C2")[0])
        < len(features(base, "C3")[0])
    )
    assert np.array_equal(
        features(base, "C1")[0],
        features(replace(base, known_covariates=()), "C1")[0],
        equal_nan=True,
    )


def test_unknown_basal_is_not_zero_and_recorded_zero_is_preserved():
    values, names = features(request(), "C1")
    assert values[names.index("basal_R_last_raw")] == 0
    assert math.isnan(values[names.index("basal_L_last_raw")])
    assert values[names.index("basal_R_record_present")] == 1
    assert values[names.index("basal_L_record_present")] == 0
    assert not any("basal_total" in n for n in names)


def test_future_events_and_missing_current_nutrients_fail():
    base = request()
    with pytest.raises(ValueError, match="future"):
        bad = replace(
            base,
            past_covariates=(
                CovariateSeries(
                    "insulin_bolus", (TimePoint(base.context_end + timedelta(minutes=1), 2),), "U"
                ),
            ),
        )
        features(bad, "C1")
    with pytest.raises(ValueError, match="complete"):
        features(replace(base, known_covariates=()), "C3")


def test_outer_inner_calibration_subjects_never_cross_roles():
    people = [str(i) for i in range(15)]
    folds = subject_roles(people)
    assert folds == subject_roles(list(reversed(people)))
    tested = []
    for fold in folds:
        fit, cal, test = map(set, (fold["fit"], fold["calibration"], fold["test"]))
        assert not (fit & cal or fit & test or cal & test)
        assert len(cal) == 4 and len(fit) == 6 and len(test) == 5
        tested.extend(test)
    assert sorted(tested) == sorted(people)
    with pytest.raises(ValueError):
        subject_roles(["same", "same"])


def test_calibration_rank_and_whole_curve_have_independent_oracles():
    errors = np.array([[i] * 24 for i in (1, 2, 3, 4)], dtype=float)
    errors[0, -1] = 9
    marginal, whole = radii(errors)
    assert marginal[0] == 4 and marginal[-1] == 9 and whole == 9
    assert radii(errors[:3]) is None
    with pytest.raises(ValueError):
        radii(np.full((4, 24), np.nan))
    truth = np.full(24, 100.0)
    truth[-1] = 150
    result = interval_metrics(truth, np.full(24, 90), np.full(24, 110))
    assert result["point_coverage"] == 23 / 24 and result["whole_curve_coverage"] == 0
    assert result["coverage_120"] == 0 and result["coverage_30"] == 1


def test_archive_allowlist_hash_and_traversal(tmp_path):
    import hashlib
    import zipfile
    from research.pipelines.run_uom_retrospective import digest, extract_source

    archive = tmp_path / "source.zip"
    with zipfile.ZipFile(archive, "w") as bundle:
        bundle.writestr("release/LICENSE.md", "licence")
        bundle.writestr("release/Glucose Data/UoMGlucose1.csv", "authored")
        bundle.writestr("release/untrusted.py", "raise Exception('never execute')")
    protocol = dict(
        archive_sha256=digest(archive),
        release_root="release",
        license_sha256=hashlib.sha256(b"licence").hexdigest(),
    )
    output = tmp_path / "run"
    output.mkdir()
    result = extract_source(archive, output, protocol)
    assert [p.name for p in result.rglob("*") if p.is_file()] == ["UoMGlucose1.csv"]
    with pytest.raises(ValueError, match="approved"):
        extract_source(archive, tmp_path, {**protocol, "archive_sha256": "wrong"})
    with zipfile.ZipFile(archive, "a") as bundle:
        bundle.writestr("release/../escape.csv", "authored")
    other = tmp_path / "other"
    other.mkdir()
    with pytest.raises(ValueError, match="escapes"):
        extract_source(archive, other, {**protocol, "archive_sha256": digest(archive)})
    assert not (tmp_path / "escape.csv").exists()


def test_inner_tuning_only_sees_fit_subjects_and_balances_weights(monkeypatch):
    from research.pipelines import run_uom_retrospective as study

    rows = [dict(person=str(i // 2)) for i in range(12)]
    x = np.arange(12, dtype=float).reshape(-1, 1)
    y = np.zeros((12, 24))
    fits = []
    predictions = []

    class Spy:
        def __init__(self, **kwargs):
            pass

        def fit_arrays(self, train_x, train_y, current, sample_weight):
            self.ids = set(train_x[:, 0])
            fits.append(self.ids)
            assert np.all(train_y == 0)
            assert np.all(sample_weight == 0.5)

        def predict_array(self, valid_x, current):
            assert not self.ids & set(valid_x[:, 0])
            predictions.append(set(valid_x[:, 0]))
            return np.zeros((len(valid_x), 24))

    monkeypatch.setattr(study, "MetaboNetTabularAdapter", Spy)
    monkeypatch.setattr(study, "arrays", lambda r, level: (x, y, np.zeros(12), ("authored",)))
    _, details = study.fit_profile(rows, "C0", dict(inner_folds=3, leaves=[15, 31]))
    assert len(fits) == 7 and len(predictions) == 6
    assert fits[-1] == set(range(12)) and details["chosen_leaves"] == 15
    for train in fits[:-1]:
        for i in range(0, 12, 2):
            assert (i in train) == (i + 1 in train)


def test_interval_aggregation_is_subject_weighted_and_missing_stays_unscored():
    from research.pipelines.run_uom_retrospective import aggregate_interval

    rows = [dict(participant_id="a", interval={"point_coverage": 1})] * 10
    rows += [dict(participant_id="b", interval={"point_coverage": 0})]
    rows += [dict(participant_id="c", interval={})]
    result = aggregate_interval(rows)
    assert result == dict(scored_events=11, subjects=2, metrics={"point_coverage": 0.5})
    assert aggregate_interval(rows[-1:])["scored_events"] == 0
    assert radii(np.empty((0, 24))) is None


def test_numpy_predictions_use_python_scalars_for_metric_contract():
    from types import SimpleNamespace
    from research.pipelines.run_uom_retrospective import record

    row = dict(
        person="authored",
        event="authored",
        window=SimpleNamespace(
            target_cgm=tuple(SimpleNamespace(glucose_mg_dl=100.0) for _ in range(24))
        ),
    )
    result = record(row, "authored", np.full(24, 102.0), None, None, 1)
    assert result["metrics"]["mae"] == 2 and result["metrics"]["within_10"] == 1
    assert result["interval"] == {}


def test_public_export_does_not_copy_private_or_unreviewed_fields():
    from research.pipelines.export_uom_retrospective import public_summary

    runs = {
        name: dict(
            success_count=1,
            failure_count=0,
            participant_count=1,
            wall_p95_ms=1,
            participant_macro=dict(mae=1),
            participant_id="private sentinel",
        )
        for name in ["persistence"]
        + [f"{model}_C{i}" for model in ("chronos", "lightgbm") for i in range(4)]
    }
    summary = dict(
        status="EXPLORATORY_RETROSPECTIVE_REUSED_DATA",
        independent_confirmation=False,
        app_promotion=False,
        version="authored",
        protocol_sha256="hash",
        subjects=1,
        meals=1,
        eligibility=dict(eligible_meals_before_cap=1, exclusions={}, quarantined_subjects=0),
        history_minutes=120,
        insulin_history_minutes=360,
        folds=[],
        runs=runs,
        intervals={n: dict(scored_events=0, subjects=0, metrics={}) for n in runs},
        paired={},
        wall_seconds=1,
        sampled_peak_process_rss_bytes=1,
        truth="private sentinel",
    )
    assert "private sentinel" not in str(public_summary(summary))
    with pytest.raises(ValueError, match="non-promotion"):
        public_summary({**summary, "app_promotion": True})
