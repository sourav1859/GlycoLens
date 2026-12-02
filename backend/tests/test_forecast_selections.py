from copy import deepcopy
from unittest.mock import patch
from uuid import uuid4
from contextlib import ExitStack
from datetime import date
from types import SimpleNamespace

import pytest
from fastapi import HTTPException
from pydantic import ValidationError

from backend.app.db.client import UserSession
from backend.app.services.inference import selections as s
from backend.tests.test_m2_context import fixture


def sample():
    origin, meal, cgm, insulin = fixture()
    source = str(uuid4())
    meals = []
    for name, values in [
        ("Rice", (190, 40, 4, 1, 1)),
        ("Chicken", (165, 0, 30, 5, 0)),
        ("Vegetables", (55, 10, 3, 0, 4)),
    ]:
        meals.append(
            dict(
                meal,
                id=str(uuid4()),
                name=name,
                revision=1,
                state="logged",
                workspace="personal",
                source_session_id=None,
                consumed_at=origin.isoformat(),
                nutrition_provenance={"food_snapshots": []},
                **dict(zip(s.NUTRIENTS, values)),
            )
        )
    spec = s.Selection.model_validate(
        dict(
            meals=[{"meal_id": m["id"], "expected_revision": 1} for m in meals],
            input_workspace="personal",
            source_policy="virtual_scenario",
            execution_source_id=source,
            mode="combined_meal",
            confirmed_combined=True,
        )
    )

    def db(session, path, **kwargs):
        if path.startswith("meals?"):
            return deepcopy(meals)
        if path.startswith("source_sessions?"):
            return [
                dict(
                    id=source,
                    clock_at=origin.isoformat(),
                    metadata={"inference_context_end": origin.isoformat()},
                )
            ]
        if path.startswith("user_preferences?"):
            return [{"timezone": "America/New_York"}]
        if path.startswith("cgm_readings?"):
            return deepcopy(cgm)
        if path.startswith("insulin_events?"):
            return deepcopy(insulin)
        return []

    return spec, meals, db


def test_saved_portions_aggregate_once_and_preview_is_readonly():
    spec, meals, db = sample()
    with patch.object(s, "database_call", side_effect=db), patch.object(s, "trusted_call") as write:
        value = s.prepare(UserSession("synthetic", str(uuid4())), spec)
    assert value["groups"][0]["totals"] == dict(
        calories=410, carbs_g=50, protein_g=37, fat_g=6, fiber_g=5
    )
    assert len(value["groups"][0]["meals"]) == 3
    assert value["execution_workspace"] == "simulation"
    write.assert_not_called()


def test_canonical_digest_and_semantic_changes():
    spec, meals, db = sample()
    with patch.object(s, "database_call", side_effect=db):
        a = s.prepare(UserSession("synthetic", str(uuid4())), spec)
        b = s.prepare(
            UserSession("synthetic", str(uuid4())),
            spec.model_copy(update={"meals": list(reversed(spec.meals))}),
        )
        assert a["digest"] == b["digest"]
        c = s.prepare(
            UserSession("synthetic", str(uuid4())), spec.model_copy(update={"mode": "independent"})
        )
        assert a["digest"] != c["digest"] and len(c["groups"]) == 3


@pytest.mark.parametrize(
    "mutation,code",
    [
        ("stale", "STALE_REVISION"),
        ("cancel", "CANCELLED_MEAL"),
        ("unknown", "INCOMPLETE_NUTRITION"),
        ("mixed", "MIXED_SOURCE"),
        ("unconfirmed", "REVIEW_REQUIRED"),
    ],
)
def test_ineligible_selection_is_visible(mutation, code):
    spec, meals, db = sample()
    if mutation == "stale":
        meals[0]["revision"] = 2
    if mutation == "cancel":
        meals[0]["state"] = "cancelled"
    if mutation == "unknown":
        meals[0]["carbs_g"] = None
    if mutation == "mixed":
        meals[0]["workspace"] = "simulation"
    if mutation == "unconfirmed":
        spec = spec.model_copy(update={"confirmed_combined": False})
    with patch.object(s, "database_call", side_effect=db), pytest.raises(HTTPException) as exc:
        s.prepare(UserSession("synthetic", str(uuid4())), spec)
    assert code in str(exc.value.detail)


def test_null_and_zero_remain_distinct():
    spec, meals, db = sample()
    meals[2]["fiber_g"] = None
    assert s.totals(meals)["fiber_g"] is None
    assert s.totals([meals[1]])["carbs_g"] == 0


def test_saved_multi_item_portion_is_not_scaled_again():
    spec, meals, db = sample()
    meals[:] = [
        {
            **meals[0],
            "calories": 410,
            "carbs_g": 50,
            "protein_g": 37,
            "fat_g": 6,
            "fiber_g": 5,
            "nutrition_provenance": {"food_snapshots": [], "saved_servings": 2},
        }
    ]
    spec = spec.model_copy(
        update={"meals": [s.Reference(meal_id=meals[0]["id"], expected_revision=1)]}
    )
    with patch.object(s, "database_call", side_effect=db):
        value = s.prepare(None, spec)
    assert value["groups"][0]["totals"] == dict(
        calories=410, carbs_g=50, protein_g=37, fat_g=6, fiber_g=5
    )


def test_decimal_totals_unknown_subtotal_and_invalid_values():
    spec, meals, db = sample()
    meals[0]["calories"], meals[1]["calories"], meals[2]["calories"] = 0.1, 0.2, None
    assert s.totals(meals)["calories"] is None
    with patch.object(s, "database_call", side_effect=db):
        assert s.prepare(None, spec)["groups"][0]["known_totals"]["calories"] == 0.3
    meals[2]["calories"] = 0
    assert s.totals(meals)["calories"] == 0.3
    for invalid in [-1, float("inf"), float("nan"), True]:
        meals[0]["carbs_g"] = invalid
        with pytest.raises(HTTPException):
            s.totals(meals)


@pytest.mark.parametrize(
    "count,mode,valid",
    [
        (0, "combined_meal", False),
        (1, "combined_meal", True),
        (50, "combined_meal", True),
        (51, "combined_meal", False),
        (1, "independent", True),
        (10, "independent", True),
        (11, "independent", False),
    ],
)
def test_exact_selection_and_group_bounds(count, mode, valid):
    spec, _, _ = sample()
    value = {
        **spec.model_dump(mode="json"),
        "mode": mode,
        "meals": [{"meal_id": str(uuid4()), "expected_revision": 1} for _ in range(count)],
    }
    if valid:
        assert len(s.Selection.model_validate(value).meals) == count
    else:
        with pytest.raises(ValidationError):
            s.Selection.model_validate(value)


@pytest.mark.parametrize(
    "change",
    [
        {"meals": []},
        {"source_policy": "personal"},
        {"mode": "full_day"},
        {"mode": {}},
        {"owner": str(uuid4())},
        {"model_key": "external"},
        {"origin": "2026-01-01T12:32:00"},
    ],
)
def test_contract_rejects_invalid_and_unsupported(change):
    spec, _, _ = sample()
    with pytest.raises(ValidationError):
        s.Selection.model_validate({**spec.model_dump(mode="json"), **change})


def test_duplicate_ids_and_group_limit():
    spec, _, _ = sample()
    with pytest.raises(ValidationError):
        s.Selection.model_validate(
            {**spec.model_dump(mode="json"), "meals": [spec.meals[0].model_dump()] * 2}
        )
    refs = [{"meal_id": str(uuid4()), "expected_revision": 1} for _ in range(51)]
    with pytest.raises(ValidationError):
        s.Selection.model_validate({**spec.model_dump(mode="json"), "meals": refs})


def test_future_and_unavailable_context_filtered():
    spec, meals, db = sample()

    def altered(session, path, **kwargs):
        rows = db(session, path, **kwargs)
        if path.startswith("cgm_readings?"):
            rows[0]["available_at"] = "2099-01-01T00:00:00Z"
        return rows

    with patch.object(s, "database_call", side_effect=altered), pytest.raises(HTTPException) as exc:
        s.prepare(UserSession("synthetic", str(uuid4())), spec)
    assert "INSUFFICIENT_HISTORY" in str(exc.value.detail)


def test_personal_feature_gate_has_no_side_effect(monkeypatch):
    monkeypatch.setenv("GLYCOLENS_MEAL_FORECAST_SELECTION_ENABLED", "false")
    with pytest.raises(HTTPException) as exc:
        s.require_enabled()
    assert exc.value.status_code == 404


@pytest.mark.parametrize(
    "day,start,end",
    [
        ("2026-03-08", "2026-03-08T05%3A00%3A00", "2026-03-09T04%3A00%3A00"),
        ("2026-11-01", "2026-11-01T04%3A00%3A00", "2026-11-02T05%3A00%3A00"),
    ],
)
def test_complete_day_resolve_obeys_account_dst(day, start, end):
    paths = []

    def db(session, path):
        paths.append(path)
        return [{"timezone": "America/New_York"}] if path.startswith("user_preferences") else []

    with patch.object(s, "database_call", side_effect=db):
        assert s.resolve(None, s.Resolve(day=date.fromisoformat(day)))["meals"] == []
    assert start in paths[-1] and end in paths[-1]
    assert "consumed_at" in paths[-1] and "limit=51" in paths[-1]


def test_original_simulation_uses_consumption_time_not_entry_time():
    selection, meals, db = sample()
    selection = selection.model_copy(
        update={"input_workspace": "simulation", "source_policy": "original_simulation"}
    )
    for m in meals:
        m.update(
            workspace="simulation",
            source_session_id=str(selection.execution_source_id),
            recorded_at="2026-01-01T13:00:00+00:00",
        )
    with patch.object(s, "database_call", side_effect=db):
        prepared = s.prepare(None, selection)
    assert prepared["groups"][0]["origin"] == meals[0]["consumed_at"]


def test_completed_result_remains_readable_with_gate_off(monkeypatch):
    monkeypatch.setenv("GLYCOLENS_MEAL_FORECAST_SELECTION_ENABLED", "false")
    with (
        patch.object(s, "database_call", return_value=[{"state": "SUCCEEDED", "forecast_id": "f"}]),
        patch.object(s, "trusted_call") as write,
    ):
        assert s.execute(None, uuid4(), uuid4()) == {"forecast_id": "f", "reused": True}
    write.assert_not_called()


@pytest.mark.parametrize(
    "error,expected_state,status",
    [
        (ValueError("invalid model output"), "FAILED_FINAL", 503),
        (HTTPException(503, "temporary"), "FAILED_RETRYABLE", 503),
        (HTTPException(422, "invalid frozen context"), "FAILED_FINAL", 422),
    ],
)
def test_failed_inference_records_bounded_retry_state_and_releases_lock(
    monkeypatch, error, expected_state, status
):
    monkeypatch.setenv("GLYCOLENS_MEAL_FORECAST_SELECTION_ENABLED", "true")
    group = {
        "input": {
            "model_identity": {"model_key": "chronos"},
            "meal": {},
            "history": [],
            "insulin": [],
            "source_metadata": {},
        }
    }
    spec = SimpleNamespace(predict=lambda request: (_ for _ in ()).throw(error))
    writes = []

    def write(session, path, payload):
        writes.append((path, payload))
        return group if "claim" in path else {"state": payload["p_error"]}

    with ExitStack() as stack:
        stack.enter_context(patch.object(s, "database_call", return_value=[{"state": "READY"}]))
        stack.enter_context(patch.object(s, "trusted_call", side_effect=write))
        stack.enter_context(patch.object(s, "resolve_model", return_value=spec))
        stack.enter_context(
            patch.object(s.application, "build_model_request", return_value=object())
        )
        with pytest.raises(HTTPException) as exc:
            s.execute(None, uuid4(), uuid4())
    assert exc.value.status_code == status
    assert writes[-1][1]["p_error"] == expected_state
    assert s.application.MODEL_LOCK.acquire(blocking=False)
    s.application.MODEL_LOCK.release()


def test_stale_finish_is_not_overwritten_with_retry_state(monkeypatch):
    monkeypatch.setenv("GLYCOLENS_MEAL_FORECAST_SELECTION_ENABLED", "true")
    group = {
        "input": {
            "model_identity": {"model_key": "chronos"},
            "meal": {},
            "history": [],
            "insulin": [],
            "source_metadata": {},
        }
    }
    spec = SimpleNamespace(key="chronos", identity={}, predict=lambda request: object())
    response = SimpleNamespace(model_dump=lambda **kwargs: {})
    with ExitStack() as stack:
        stack.enter_context(patch.object(s, "database_call", return_value=[{"state": "READY"}]))
        write = stack.enter_context(
            patch.object(s, "trusted_call", side_effect=[group, {"state": "STALE_REVIEW_REQUIRED"}])
        )
        stack.enter_context(patch.object(s, "resolve_model", return_value=spec))
        stack.enter_context(
            patch.object(s.application, "build_model_request", return_value=object())
        )
        stack.enter_context(patch.object(s, "forecast_to_response", return_value=response))
        with pytest.raises(HTTPException) as exc:
            s.execute(None, uuid4(), uuid4())
        assert exc.value.status_code == 409 and write.call_count == 2


def test_busy_guard_never_claims_or_runs(monkeypatch):
    monkeypatch.setenv("GLYCOLENS_MEAL_FORECAST_SELECTION_ENABLED", "true")
    s.application.MODEL_LOCK.acquire()
    try:
        with (
            patch.object(s, "database_call", return_value=[{"state": "READY"}]),
            patch.object(s, "trusted_call") as write,
        ):
            with pytest.raises(HTTPException) as exc:
                s.execute(None, uuid4(), uuid4())
            assert exc.value.status_code == 429
            write.assert_not_called()
    finally:
        s.application.MODEL_LOCK.release()
