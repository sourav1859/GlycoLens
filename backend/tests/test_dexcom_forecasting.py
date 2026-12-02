"""Source-aware trend contracts using independent software/model oracles."""

from datetime import timedelta
from types import SimpleNamespace
from unittest.mock import Mock
from uuid import uuid4
import base64
import json

import pytest
from fastapi import HTTPException
from fastapi.testclient import TestClient
from pydantic import ValidationError

from backend.app.main import app
from backend.app.db.client import user_session
from backend.app.api.integrations import forecast_history
from backend.app.models.sandbox_forecast import TrendSelection, CreateTrend, SandboxResult
from backend.app.services.integrations.dexcom import forecasting as f
from backend.tests.test_dexcom_flow import configured  # noqa: F401
from backend.tests.test_dexcom_forecast_alignment import authored, ORIGIN, CAPTURE
from research.models.adapters.base import ForecastResult, QuantileForecast


@pytest.fixture
def scenario(request, monkeypatch):
    auth_session = request.getfixturevalue("configured")
    from backend.app.db.client import UserSession

    claims = {
        "session_id": f.session_id(auth_session),
        "app_metadata": {"glycolens_disposable_test": "dexcom-sandbox-authored-25"},
    }
    token = (
        "authored."
        + base64.urlsafe_b64encode(json.dumps(claims).encode()).decode().rstrip("=")
        + ".authored"
    )
    auth_session = UserSession(token, auth_session.user_id)
    monkeypatch.setenv("GLYCOLENS_DEXCOM_FORECAST_ENABLED", "true")
    monkeypatch.setattr(f.service, "now", lambda: CAPTURE)
    source = dict(id=str(uuid4()), generation=str(uuid4()), revision=1, state="active")
    epoch = str(uuid4())
    monkeypatch.setattr(f.service, "connection", lambda s: source)
    records = authored()
    monkeypatch.setattr(f.service, "rows", lambda s, c: records)
    monkeypatch.setattr(f, "loader_available", lambda: True)
    meals = [
        dict(
            id=str(uuid4()),
            revision=1,
            workspace="personal",
            state="logged",
            name="Authored dinner",
            recorded_at=ORIGIN.isoformat(),
            consumed_at=ORIGIN.isoformat(),
            carbs_g=15.4,
            protein_g=None,
            calories=None,
            fat_g=None,
            fiber_g=None,
            nutrition_provenance={"food_snapshots": []},
        )
    ]
    monkeypatch.setattr(f, "database_call", lambda s, p: meals)
    context = {}

    def storage(session, op, **v):
        if op == "control":
            return dict(enabled=True, execution_epoch=epoch)
        if op == "context":
            context.update(id=str(uuid4()), payload=v["payload"])
            return context
        return dict(request_id=str(uuid4()))

    store = Mock(side_effect=storage)
    monkeypatch.setattr(f, "store", store)
    body = TrendSelection(
        meals=[dict(meal_id=meals[0]["id"], expected_revision=1)], confirmed_combined=True
    )
    return SimpleNamespace(
        session=auth_session,
        source=source,
        epoch=epoch,
        records=records,
        meals=meals,
        context=context,
        store=store,
        body=body,
    )


def output(payload):
    request = f.model_request(payload)
    return ForecastResult(
        model_id=payload["model_identity"]["model_id"],
        model_version=payload["model_identity"]["model_version"],
        context_start=request.target_history[0].timestamp,
        context_end=request.context_end,
        forecast_timestamps=request.forecast_timestamps,
        median=(110.0,) * 24,
        quantiles=tuple(
            QuantileForecast(q, (v,) * 24) for q, v in ((0.1, 90.0), (0.5, 110.0), (0.9, 130.0))
        ),
        latency_ms=1,
    )


def test_preview_is_cgm_only_and_unknown_nutrients_remain_unknown(scenario):
    preview = f.preview(scenario.session, scenario.body)
    payload = scenario.context["payload"]
    request = f.model_request(payload)
    assert not request.past_covariates and not request.known_covariates
    assert preview["review"]["groups"][0]["totals"]["protein_g"] is None
    assert preview["review"]["meal_inputs_used"] is False
    assert payload["origin"] == ORIGIN.isoformat()
    assert preview["review"]["meals"][0]["consumed_at"] == ORIGIN.isoformat()


def test_portions_change_review_but_not_glucose_input(scenario):
    first = f.preview(scenario.session, scenario.body)
    first_input = scenario.context["payload"]["input_digest"]
    scenario.meals[0]["carbs_g"] = 30
    second = f.preview(scenario.session, scenario.body)
    assert first["digest"] != second["digest"]
    assert scenario.context["payload"]["input_digest"] == first_input


def test_ready_capabilities_only_admit_the_chronos_trend(scenario):
    value = f.capabilities(scenario.session)
    assert value["options"][0]["available"] is True
    assert all(not option["available"] for option in value["options"][1:])
    assert value["meal_inputs_used"] is False


@pytest.mark.parametrize("option", ["lightgbm_cgm", "lightgbm_events", "unrecognized"])
def test_no_native_or_unknown_fallback(scenario, option):
    with pytest.raises(HTTPException):
        f.resolve_option(option)
    assert not scenario.store.called


@pytest.mark.parametrize("switch", ["environment", "durable", "allowlist"])
def test_separate_execution_controls_fail_closed(scenario, monkeypatch, switch):
    if switch == "environment":
        monkeypatch.delenv("GLYCOLENS_DEXCOM_FORECAST_ENABLED")
    if switch == "durable":
        scenario.store.side_effect = lambda *a, **k: dict(enabled=False)
    if switch == "allowlist":
        monkeypatch.setenv("GLYCOLENS_DEXCOM_TEST_USERS", str(uuid4()))
    with pytest.raises(HTTPException):
        f.preview(scenario.session, scenario.body)
    assert not scenario.context


def test_capabilities_separate_history_execution_and_native_support(scenario, monkeypatch):
    monkeypatch.delenv("GLYCOLENS_DEXCOM_FORECAST_ENABLED")
    value = f.capabilities(scenario.session)
    assert value["history_ready"] and value["usable_samples"] == 24
    assert not value["options"][0]["available"]
    assert value["options"][0]["reasons"] == ["FORECAST_EXECUTION_DISABLED"]
    assert all(not o["available"] for o in value["options"])


@pytest.mark.parametrize("change", ["revision", "cancel", "workspace", "foreign", "gap"])
def test_invalid_meal_or_source_rejects_before_context_write(scenario, change):
    if change == "revision":
        scenario.meals[0]["revision"] = 2
    if change == "cancel":
        scenario.meals[0]["state"] = "cancelled"
    if change == "workspace":
        scenario.meals[0]["workspace"] = "simulation"
    if change == "foreign":
        scenario.meals.clear()
    if change == "gap":
        scenario.records.pop(4)
    with pytest.raises(HTTPException):
        f.preview(scenario.session, scenario.body)
    assert not scenario.context


def test_create_checks_frozen_model_and_digest(scenario, monkeypatch):
    preview = f.preview(scenario.session, scenario.body)
    body = CreateTrend(
        **scenario.body.model_dump(),
        context_id=preview["context_id"],
        expected_digest=preview["digest"],
        idempotency_key=uuid4(),
        confirmed_hypothetical=True,
    )
    old_db = f.database_call
    monkeypatch.setattr(
        f,
        "database_call",
        lambda s, p: (
            [scenario.context] if p.startswith("sandbox_forecast_contexts") else old_db(s, p)
        ),
    )
    assert f.create(scenario.session, body)["request_id"]
    scenario.meals[0]["carbs_g"] = 30
    with pytest.raises(HTTPException, match="STALE"):
        f.create(scenario.session, body)


def test_v3_result_preserves_provenance_and_rejects_wrong_identity(scenario):
    f.preview(scenario.session, scenario.body)
    payload = scenario.context["payload"]
    result = output(payload)
    value = f.validate_result(payload, result)
    assert value["schema_version"] == "3.0" and value["meal_inputs_used"] is False
    assert len(value["forecast"]) == 24 and value["forecast"][-1]["minute"] == 120
    changed = SimpleNamespace(**result.__dict__)
    changed.model_version = "wrong"
    with pytest.raises(ValueError):
        f.validate_result(payload, changed)


@pytest.mark.parametrize(
    "mutation",
    [
        "nan",
        "infinite",
        "crossed",
        "short",
        "grid",
        "source",
        "purpose",
        "meal_inputs",
        "provider",
        "data_kind",
        "context",
        "model",
        "feature",
    ],
)
def test_invalid_v3_output_never_validates(scenario, mutation):
    f.preview(scenario.session, scenario.body)
    value = f.validate_result(scenario.context["payload"], output(scenario.context["payload"]))
    if mutation == "nan":
        value["forecast"][0]["q50_mg_dl"] = float("nan")
    if mutation == "infinite":
        value["forecast"][0]["q90_mg_dl"] = float("inf")
    if mutation == "crossed":
        value["forecast"][0]["q10_mg_dl"] = 150
    if mutation == "short":
        value["forecast"].pop()
    if mutation == "grid":
        value["forecast"][0]["minute"] = 10
    if mutation == "source":
        value["origin"] = (CAPTURE + timedelta(seconds=1)).isoformat()
    if mutation == "purpose":
        value["purpose"] = "meal_response"
    if mutation == "meal_inputs":
        value["meal_inputs_used"] = True
    if mutation == "provider":
        value["provider"] = "other"
    if mutation == "data_kind":
        value["data_kind"] = "personal"
    if mutation == "context":
        value["context_configuration"] = "cgm_insulin_nutrition"
    if mutation == "model":
        value["model_identity"]["model_id"] = "other"
    if mutation == "feature":
        value["model_identity"]["feature_version"] = "events"
    with pytest.raises(ValidationError):
        SandboxResult.model_validate(value)


def test_one_model_call_per_request_even_with_multiple_groups(scenario, monkeypatch):
    f.preview(scenario.session, scenario.body)
    payload = scenario.context["payload"]
    request_id = uuid4()
    calls = Mock(return_value=output(payload))
    monkeypatch.setattr(
        f,
        "resolve_option",
        lambda *a: SimpleNamespace(identity=payload["model_identity"], predict=calls),
    )
    scenario.store.side_effect = lambda s, op, **v: (
        dict(enabled=True, execution_epoch=scenario.epoch)
        if op == "control"
        else dict(claimed=True, context=payload, review={"option": f.OPTION, "groups": [{}, {}]})
        if op == "claim"
        else {}
    )
    monkeypatch.setattr(f, "get_request", lambda s, r: dict(id=str(r), state="SUCCEEDED"))
    assert f.execute(scenario.session, request_id)["state"] == "SUCCEEDED"
    assert calls.call_count == 1
    assert [c.args[1] for c in scenario.store.call_args_list].count("finish") == 1


def test_busy_or_succeeded_claim_does_not_recompute(scenario, monkeypatch):
    scenario.store.side_effect = lambda s, op, **v: (
        dict(enabled=True) if op == "control" else dict(claimed=False)
    )
    monkeypatch.setattr(f, "get_request", lambda s, r: dict(state="RUNNING"))
    predictor = Mock()
    monkeypatch.setattr(f, "resolve_option", predictor)
    assert f.execute(scenario.session, uuid4())["state"] == "RUNNING"
    predictor.assert_not_called()


@pytest.mark.parametrize("route", ["forecast-previews", "forecast-requests"])
def test_mutations_reject_wrong_origin(scenario, route):
    app.dependency_overrides[user_session] = lambda: scenario.session
    try:
        body = scenario.body.model_dump(mode="json")
        if route == "forecast-requests":
            body.update(
                context_id=str(uuid4()),
                expected_digest="a" * 64,
                idempotency_key=str(uuid4()),
                confirmed_hypothetical=True,
            )
        with TestClient(app) as client:
            response = client.post(
                f"/api/v1/integrations/dexcom/sandbox/{route}",
                json=body,
                headers={"Origin": "https://foreign.invalid"},
            )
        assert response.status_code == 403
        assert not scenario.store.called
    finally:
        app.dependency_overrides.clear()


@pytest.mark.parametrize(
    "extra",
    [
        dict(user_id=str(uuid4())),
        dict(history=[110]),
        dict(time_mode="dinner_time"),
        dict(origin=ORIGIN.isoformat()),
        dict(carbs_g=999),
        dict(alignment_parameters={"tolerance_seconds": 999}),
        dict(model_path="arbitrary-model"),
    ],
)
def test_client_cannot_supply_owner_history_or_actual_dinner_origin(scenario, extra):
    with pytest.raises(ValidationError):
        TrendSelection(**{**scenario.body.model_dump(), **extra})


def test_retained_history_does_not_require_compute_allowlist(scenario, monkeypatch):
    monkeypatch.setenv("GLYCOLENS_DEXCOM_TEST_USERS", "")
    monkeypatch.setattr("backend.app.api.integrations.database_call", lambda s, p: [])
    assert forecast_history(offset=0, session=scenario.session) == dict(requests=[], has_more=False)


def test_api_v3_uses_utc_instants_and_private_cache_headers(scenario, monkeypatch):
    f.preview(scenario.session, scenario.body)
    payload = scenario.context["payload"]
    result = f.validate_result(payload, output(payload))
    assert result["origin"].endswith("Z") and payload["origin"].endswith("+00:00")
    request_id = str(uuid4())
    monkeypatch.setattr(
        f,
        "get_request",
        lambda *a: dict(
            id=request_id,
            state="SUCCEEDED",
            created_at=CAPTURE.isoformat(),
            attempt_count=1,
            review={"groups": []},
            groups=[],
            result=result,
        ),
    )
    app.dependency_overrides[user_session] = lambda: scenario.session
    try:
        with TestClient(app) as client:
            response = client.get(
                f"/api/v1/integrations/dexcom/sandbox/forecast-requests/{request_id}"
            )
        assert response.status_code == 200
        assert response.json()["result"]["context_configuration"] == "cgm_only"
        assert response.headers["cache-control"] == "private, no-store"
    finally:
        app.dependency_overrides.clear()


@pytest.mark.parametrize("path", ["forecast-capabilities", "forecast-requests"])
def test_signed_out_requests_are_denied_without_provider_work(path):
    with TestClient(app) as client:
        assert client.get("/api/v1/integrations/dexcom/sandbox/" + path).status_code == 401


def test_untagged_allowlisted_owner_cannot_compute(scenario, monkeypatch):
    monkeypatch.setattr(f, "tagged", lambda s: False)
    with pytest.raises(HTTPException, match="TAGGED_TEST"):
        f.preview(scenario.session, scenario.body)
    assert (
        "TAGGED_TEST_ACCOUNT_REQUIRED" in f.capabilities(scenario.session)["options"][0]["reasons"]
    )


@pytest.mark.parametrize("seconds,rss", [(181, 1000000), (1, 3 * 1024**3)])
def test_soft_resource_budget_prevents_success(seconds, rss, monkeypatch):
    from backend.app.services.integrations.dexcom import forecast_resources as resources

    clock = iter([0, seconds])
    monkeypatch.setattr(resources, "monotonic", lambda: next(clock))
    monkeypatch.setattr(
        resources.psutil,
        "Process",
        lambda: SimpleNamespace(memory_info=lambda: SimpleNamespace(rss=rss)),
    )
    with pytest.raises(HTTPException):
        with resources.compute_budget():
            pass


def test_shared_model_lock_rejects_a_second_request_before_durable_claim(scenario):
    assert f.MODEL_LOCK.acquire(blocking=False)
    try:
        with pytest.raises(HTTPException, match="MODEL_BUSY"):
            f.execute(scenario.session, uuid4())
        assert not any(call.args[1] == "claim" for call in scenario.store.call_args_list)
    finally:
        f.MODEL_LOCK.release()


@pytest.mark.parametrize("mode", ["actual_dinner_time", "future_time", "unknown_mode"])
def test_only_latest_source_time_mode_is_supported(scenario, mode):
    with pytest.raises(ValidationError):
        TrendSelection(**{**scenario.body.model_dump(), "time_mode": mode})


def test_anonymous_or_foreign_owner_never_gets_capabilities(scenario):
    from backend.app.db.client import UserSession

    for claims, owner in [({"is_anonymous": True}, scenario.session.user_id), ({}, str(uuid4()))]:
        token = (
            "authored."
            + base64.urlsafe_b64encode(json.dumps(claims).encode()).decode().rstrip("=")
            + ".authored"
        )
        with pytest.raises(HTTPException):
            f.capabilities(UserSession(token, owner))


def test_model_change_requires_a_fresh_review(scenario, monkeypatch):
    preview = f.preview(scenario.session, scenario.body)
    body = CreateTrend(
        **scenario.body.model_dump(),
        context_id=preview["context_id"],
        expected_digest=preview["digest"],
        idempotency_key=uuid4(),
        confirmed_hypothetical=True,
    )
    scenario.context["payload"]["model_identity"]["model_version"] = "changed-after-review"
    monkeypatch.setattr(f, "database_call", lambda *a: [scenario.context])
    with pytest.raises(HTTPException, match="MODEL_IDENTITY_CHANGED"):
        f.create(scenario.session, body)


def test_large_combined_food_snapshot_rejects_before_retaining_context(scenario):
    scenario.meals[0]["nutrition_provenance"]["authored_padding"] = "x" * 140000
    with pytest.raises(HTTPException, match="MEAL_INPUT_BYTE_LIMIT"):
        f.preview(scenario.session, scenario.body)
    assert not scenario.context


@pytest.mark.parametrize("count,mode,accepted", [(50,"combined_meal",True),(51,"combined_meal",False),(10,"independent",True),(11,"independent",False)])
def test_meal_reference_and_group_count_boundaries(count, mode, accepted):
    value = dict(meals=[dict(meal_id=uuid4(), expected_revision=1) for _ in range(count)],
                 mode=mode, confirmed_combined=True)
    if accepted:
        assert len(TrendSelection(**value).meals) == count
    else:
        with pytest.raises(ValidationError):
            TrendSelection(**value)


@pytest.mark.parametrize("delta", [0, 1])
def test_full_meal_review_exact_byte_boundary_before_context_write(scenario, delta):
    # Stored JSON UTF-8 input size includes every duplicate food snapshot in groups.
    payload = {**f.prepare_history(scenario.records, CAPTURE), "source":scenario.source,
               "captured_at":CAPTURE.isoformat(), "model_identity":f.resolve_option().identity,
               "execution_epoch":scenario.epoch}
    meal = scenario.meals[0]
    meal["nutrition_provenance"]["padding"] = ""
    payload["model_identity"]["authored_padding"] = ""
    review = f.review_value(scenario.body, scenario.meals, dict(id=str(uuid4()), payload=payload))["review"]
    size = len(json.dumps(review, ensure_ascii=False, allow_nan=False).encode())
    # The selected meal appears once in meals and once in the combined group.
    if (256*1024-size) % 2:
        payload["model_identity"]["authored_padding"] = "x"
        review = f.review_value(scenario.body, scenario.meals, dict(id=str(uuid4()), payload=payload))["review"]
        size = len(json.dumps(review, ensure_ascii=False, allow_nan=False).encode())
    meal["nutrition_provenance"]["padding"] = "x" * ((256*1024-size)//2)
    if delta:
        payload["model_identity"]["authored_padding"] += "x"
        with pytest.raises(HTTPException, match="MEAL_INPUT_BYTE_LIMIT"):
            f.review_value(scenario.body, scenario.meals, dict(id=str(uuid4()), payload=payload))
    else:
        value = f.review_value(scenario.body, scenario.meals, dict(id=str(uuid4()), payload=payload))
        assert len(json.dumps(value["review"], ensure_ascii=False, allow_nan=False).encode()) == 256*1024


@pytest.mark.parametrize("failure_op", ["finish", "finish_and_fail"])
def test_commit_and_status_outages_leave_no_false_success(scenario, monkeypatch, failure_op):
    f.preview(scenario.session, scenario.body)
    payload = scenario.context["payload"]
    operations = []
    def storage(session, op, **values):
        operations.append(op)
        if op == "control":
            return dict(enabled=True)
        if op == "claim":
            return dict(claimed=True, context=payload, review={"option":f.OPTION})
        if op == "finish" or (op == "fail" and failure_op == "finish_and_fail"):
            raise HTTPException(503, "FORECAST_STORAGE_UNAVAILABLE")
        return {}
    monkeypatch.setattr(f, "store", storage)
    monkeypatch.setattr(f.TrendSpec, "predict", lambda spec, req: output(payload))
    monkeypatch.setattr(f, "get_request", Mock(side_effect=AssertionError("False success")))
    with pytest.raises(HTTPException, match="FORECAST_STORAGE_UNAVAILABLE"):
        f.execute(scenario.session, uuid4())
    assert operations.count("finish") == 1 and operations.count("fail") == 1
    assert f.MODEL_LOCK.acquire(blocking=False)
    f.MODEL_LOCK.release()


@pytest.mark.parametrize("app_on,durable_on", [(False,False),(False,True),(True,False),(True,True)])
def test_execution_requires_both_independent_controls(scenario, monkeypatch, app_on, durable_on):
    monkeypatch.setenv("GLYCOLENS_DEXCOM_FORECAST_ENABLED", str(app_on).lower())
    scenario.store.side_effect = lambda session, op, **v: dict(enabled=durable_on)
    assert f.capabilities(scenario.session)["options"][0]["available"] == (app_on and durable_on)
    if not (app_on and durable_on):
        with pytest.raises(HTTPException, match="FORECAST_EXECUTION_DISABLED"):
            f.preview(scenario.session, scenario.body)
        assert not any(c.args[1] == "context" for c in scenario.store.call_args_list)


def test_old_snapshot_identifier_cannot_be_promoted_to_executable_context(scenario, monkeypatch):
    body = CreateTrend(**scenario.body.model_dump(), context_id=uuid4(), expected_digest="a"*64,
                       idempotency_key=uuid4(), confirmed_hypothetical=True)
    monkeypatch.setattr(f, "database_call", lambda session, path: [])
    with pytest.raises(HTTPException, match="FORECAST_NOT_FOUND"):
        f.create(scenario.session, body)
    assert not any(c.args[1] == "create" for c in scenario.store.call_args_list)


@pytest.mark.parametrize("change,reason", [("exact",None),("aligned",None),("missing","MISSING_SLOT"),("ambiguous","AMBIGUOUS_SLOT"),("stale","SOURCE_TOO_OLD"),("loader","PINNED_LOCAL_MODEL_UNAVAILABLE")])
def test_capabilities_report_actual_context_readiness(scenario, monkeypatch, change, reason):
    if change == "aligned":
        scenario.records[:] = authored(1)
    elif change == "missing":
        scenario.records.pop(3)
    elif change == "ambiguous":
        scenario.records.append(dict(scenario.records[3], id=str(uuid4()), provider_id=str(uuid4())))
    elif change == "stale":
        monkeypatch.setattr(f.service, "now", lambda: ORIGIN+timedelta(hours=49))
    elif change == "loader":
        monkeypatch.setattr(f, "loader_available", lambda: False)
    caps = f.capabilities(scenario.session)
    if reason:
        assert reason in caps["options"][0]["reasons"] and not caps["options"][0]["available"]
    else:
        assert caps["options"][0]["available"] and caps["usable_samples"] == 24
    assert not caps["options"][1]["available"] and not caps["options"][2]["available"]


def test_model_identity_change_during_prediction_cannot_commit(scenario, monkeypatch):
    f.preview(scenario.session, scenario.body)
    payload = scenario.context["payload"]
    real_resolve = f.resolve_option
    def predicted(spec, request):
        value = output(payload)
        monkeypatch.setattr(f, "resolve_option", lambda option: f.TrendSpec({**spec.identity, "model_version":"changed"}))
        return value
    scenario.store.side_effect = lambda s, op, **v: dict(enabled=True) if op == "control" else dict(
        claimed=True, context=payload, review={"option":f.OPTION}) if op == "claim" else {}
    monkeypatch.setattr(f.TrendSpec, "predict", predicted)
    monkeypatch.setattr(f, "resolve_option", real_resolve)
    with pytest.raises(HTTPException, match="MODEL_IDENTITY_CHANGED"):
        f.execute(scenario.session, uuid4())
    assert not any(c.args[1] == "finish" for c in scenario.store.call_args_list)


@pytest.mark.parametrize("error,final", [(ValueError("invalid authored model contract"),True),
                                        (RuntimeError("authored temporary adapter failure"),False),
                                        (HTTPException(422,"authored unsupported identity"),True)])
def test_invalid_or_failed_adapter_never_commits_and_records_retry_class(scenario, monkeypatch, error, final):
    f.preview(scenario.session, scenario.body)
    payload = scenario.context["payload"]
    scenario.store.side_effect = lambda s, op, **v: dict(enabled=True) if op == "control" else dict(
        claimed=True, context=payload, review={"option":f.OPTION}) if op == "claim" else {}
    monkeypatch.setattr(f.TrendSpec, "predict", Mock(side_effect=error))
    with pytest.raises(HTTPException):
        f.execute(scenario.session, uuid4())
    failures = [c for c in scenario.store.call_args_list if c.args[1] == "fail"]
    assert len(failures) == 1 and failures[0].kwargs["final"] == final
    assert not any(c.args[1] == "finish" for c in scenario.store.call_args_list)
