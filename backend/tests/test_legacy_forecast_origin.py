"""Legacy execution must never silently forecast an eaten meal at another time."""

from types import SimpleNamespace
from unittest.mock import Mock
from uuid import uuid4

import pytest
from fastapi import HTTPException

from backend.app.services.inference import application
from backend.tests.test_m2_context import fixture


@pytest.fixture
def legacy(monkeypatch):
    origin, meal, cgm, insulin = fixture()
    meal.update(
        id=str(uuid4()),
        workspace="simulation",
        revision=1,
        state="logged",
        consumed_at="2026-01-01T12:30:00+00:00",
        source_session_id=str(uuid4()),
    )
    identity = dict(model_id="authored", model_version="1", feature_version="authored")
    predict = Mock(
        return_value=SimpleNamespace(model_id="authored", model_version="1", latency_ms=1)
    )
    spec = SimpleNamespace(key="chronos", identity=identity, history_samples=24, predict=predict)
    existing = []
    paths = []

    def rows(session, path):
        paths.append(path)
        if path.startswith("meals?"):
            return [meal]
        if path.startswith("source_sessions?"):
            return [{"metadata": {"inference_context_end": "2026-01-01T13:00:00+00:00"}}]
        if path.startswith("forecasts?"):
            return existing
        if path.startswith("cgm_readings?"):
            return cgm
        if path.startswith("insulin_events?"):
            return insulin
        raise AssertionError("Unexpected fixture query")

    monkeypatch.setattr(application, "database_call", rows)
    monkeypatch.setattr(application, "resolve_model", lambda key: spec)
    build = Mock(return_value=object())
    monkeypatch.setattr(application, "build_model_request", build)
    response = SimpleNamespace(forecast=[], model_dump=lambda **kwargs: {"fixture": True})
    monkeypatch.setattr(application, "forecast_to_response", lambda *args, **kwargs: response)
    write = Mock(return_value="authored-forecast")
    monkeypatch.setattr(application, "trusted_call", write)
    return SimpleNamespace(
        meal=meal,
        origin=origin,
        existing=existing,
        paths=paths,
        predict=predict,
        build=build,
        write=write,
        identity=identity,
    )


@pytest.mark.parametrize("consumed", ["2026-01-01T12:30:00+00:00", None, "invalid"])
def test_new_mismatched_or_invalid_eaten_time_requires_shared_review(legacy, consumed):
    legacy.meal["consumed_at"] = consumed
    with pytest.raises(HTTPException) as exc:
        application.forecast_meal(None, legacy.meal["id"], uuid4())
    assert exc.value.status_code == 422
    assert "REVIEW_REQUIRED" in exc.value.detail
    legacy.build.assert_not_called()
    legacy.predict.assert_not_called()
    legacy.write.assert_not_called()
    assert not any(p.startswith("cgm_readings?") for p in legacy.paths)
    assert not application.MODEL_LOCK.locked()


@pytest.mark.parametrize(
    "state,consumed",
    [
        ("planned", None),
        ("logged", "2026-01-01T12:00:00+00:00"),
        ("logged", "2026-01-01T07:00:00-05:00"),
    ],
)
def test_compatible_times_keep_legacy_execution_and_exact_snapshot(legacy, state, consumed):
    legacy.meal.update(state=state, consumed_at=consumed)
    result = application.forecast_meal(None, legacy.meal["id"], uuid4())
    assert result["forecast_id"] == "authored-forecast" and not result["reused"]
    payload = legacy.write.call_args.kwargs["payload"]
    assert payload["p_origin"] == legacy.meal["recorded_at"]
    assert payload["p_input"]["meal"] == legacy.meal
    legacy.predict.assert_called_once()


def test_matching_old_receipt_reuses_saved_result_without_reinterpreting_time(legacy):
    legacy.existing.append(
        dict(
            id="old-result",
            meal_id=legacy.meal["id"],
            meal_revision=1,
            model_id="authored",
            model_version="1",
            input_snapshot={"model_identity": legacy.identity},
        )
    )
    assert application.forecast_meal(None, legacy.meal["id"], uuid4()) == {
        "forecast_id": "old-result",
        "reused": True,
    }
    legacy.predict.assert_not_called()
    legacy.write.assert_not_called()


def test_changed_meal_revision_still_rejects_old_request_key(legacy):
    legacy.existing.append(
        dict(
            id="old-result",
            meal_id=legacy.meal["id"],
            meal_revision=0,
            model_id="authored",
            model_version="1",
            input_snapshot={"model_identity": legacy.identity},
        )
    )
    with pytest.raises(HTTPException) as exc:
        application.forecast_meal(None, legacy.meal["id"], uuid4())
    assert exc.value.status_code == 409
    legacy.predict.assert_not_called()
