from dataclasses import replace
import numpy as np
import pytest
from backend.tests.test_lightgbm_context import fixture
from backend.app.services.inference.tabular_context import build_tabular_request
from research.models.adapters.base import (
    CovariateSeries,
    ForecastExample,
    ForecastTarget,
    TimePoint,
)
from research.pipelines.train_context_profiles import TrainingSample, fit_profiles
from research.evaluation.context_comparisons import freeze_manifest


def authored():
    rows = [
        dict(
            source="authored",
            release="test-1",
            subject_id=str(i),
            identity_group=str(i),
            role="train" if i < 3 else "calibration" if i == 3 else "test",
            rights_reviewed=True,
            access_audited=True,
            outcomes_opened=i < 3,
            channels=["cgm", "insulin", "carbs", "protein", "fat", "fiber"],
            insulin_compatible=True,
            timezone_provenance="Authored UTC",
        )
        for i in range(5)
    ]
    manifest = freeze_manifest(
        rows, consumed_identity_groups=set(), precision_justification="Authored unit fixture only"
    )
    _, meal, cgm, insulin, metadata = fixture()
    request = build_tabular_request(meal, cgm, insulin, metadata)
    request = replace(
        request,
        known_covariates=request.known_covariates
        + tuple(
            CovariateSeries("meal_" + n, (TimePoint(request.context_end, v),), "g")
            for n, v in [("protein", 12), ("fat", 8), ("fiber", 3)]
        ),
    )
    target = ForecastTarget(tuple(TimePoint(t, 130) for t in request.forecast_timestamps))
    example = ForecastExample(request, target)
    samples = [
        TrainingSample(str(i), f"event-{j}", "train", example) for i in range(3) for j in range(2)
    ]
    return manifest, samples


def test_bounded_train_only_profile_search_produces_separate_unadmitted_candidates():
    manifest, samples = authored()
    models = fit_profiles(samples, manifest)
    assert set(models) == {"C0", "C1", "C2", "C3"}
    for level, count in [("C0", 89), ("C1", 113), ("C2", 127), ("C3", 133)]:
        model = models[level]
        assert len(model.feature_names) == count and model.point_model.feature_count_ == count
        assert model.point_model._regressor.n_features_in_ == count + 1
        assert set(model.cv_macro_mae) == {15, 31} and model.chosen_leaves in {15, 31}
        assert (
            model.admission_status == "UNVALIDATED_POINT_CANDIDATE"
            and model.manifest_sha256 == manifest["sha256"]
        )
        assert model.predict_points(samples[0].example.request).shape == (24,)
        assert np.isfinite(model.predict_points(samples[0].example.request)).all()


@pytest.mark.parametrize("change", ["test", "calibration", "alias", "digest", "duplicate"])
def test_holdouts_or_changed_manifests_never_reach_fitting(change):
    manifest, samples = authored()
    if change in {"test", "calibration"}:
        samples[0] = replace(samples[0], role=change)
    if change == "alias":
        samples[0] = replace(samples[0], identity_group="4")
    if change == "digest":
        manifest["precision_justification"] = "changed after freeze"
    if change == "duplicate":
        samples.append(samples[0])
    with pytest.raises(ValueError):
        fit_profiles(samples, manifest)
