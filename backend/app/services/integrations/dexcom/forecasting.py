"""CGM-only sandbox scenarios. No provider access, invented insulin or meal effect."""

from contextlib import suppress
from dataclasses import dataclass
import os
import json
from uuid import uuid4, UUID

from fastapi import HTTPException

from backend.app.core.settings import required_setting
from backend.app.db import transport
from backend.app.db.client import database_call
from backend.app.db.trusted import server_headers
from backend.app.models.sandbox_forecast import SandboxResult
from backend.app.services.inference.application import MODEL_LOCK
from backend.app.services.inference.registry import ROOT, sandbox_chronos_adapter
from backend.app.services.inference.selections import MEAL_FIELDS, totals
from research.models.adapters import ForecastRequest, TimePoint, Chronos2ForecastAdapter
from . import service
from .forecast_alignment import prepare_history, MAX_SOURCE_AGE_SECONDS
from .forecast_resources import compute_budget, POLICY as RESOURCE_POLICY
from .normalization import timestamp
from .security import canonical, digest, fail, require_owner, session_id, verified_claims

OPTION = "chronos_dexcom_trend_v1"
LIMITATIONS = [
    "Simulated Dexcom sandbox glucose; not personal glucose or treatment guidance.",
    "CGM-only trend: meal composition and portions are not model inputs and do not change this curve.",
    "Hypothetical retrospective scenario at source time, not a forecast from dinner time or now.",
    "Quantiles are model estimates; glucose accuracy and interval coverage are unvalidated here.",
]


def flag_enabled():
    return os.environ.get("GLYCOLENS_DEXCOM_FORECAST_ENABLED", "false").lower() == "true"


def store(session, op, **value):
    try:
        response = transport.request(
            "POST",
            required_setting("SUPABASE_URL").rstrip("/") + "/rest/v1/rpc/app_sandbox_forecast",
            headers=server_headers(),
            json=dict(
                p_user=session.user_id,
                p_op=op,
                p_value={**value, "session_id": session_id(session)},
            ),
            timeout=20,
        )
        if response.is_error:
            code = response.json().get("code")
            status = {
                "PT401": 401,
                "PT403": 403,
                "P0002": 404,
                "PT409": 409,
                "23505": 409,
                "PT429": 429,
                "22023": 422,
            }.get(code, 503)
            fail(
                {
                    401: "ACTIVE_SESSION_REQUIRED",
                    403: "FORECAST_EXECUTION_DISABLED",
                    404: "FORECAST_NOT_FOUND",
                    409: "STALE_SOURCE_MEAL_OR_REVIEW",
                    429: "CAPACITY_OR_FORECAST_LIMIT",
                    422: "INVALID_FORECAST_INPUT",
                }.get(status, "FORECAST_STORAGE_UNAVAILABLE"),
                status,
            )
        return response.json()
    except (transport.HTTPError, ValueError, RuntimeError):
        fail("FORECAST_STORAGE_UNAVAILABLE", 503)


def tagged(session):
    metadata = verified_claims(session).get("app_metadata", {})
    if not isinstance(metadata, dict):
        return False
    tag = metadata.get("glycolens_disposable_test", "")
    return isinstance(tag, str) and tag.startswith("dexcom-sandbox-")


def require_execution(session):
    require_owner(session)
    if not tagged(session):
        fail("TAGGED_TEST_ACCOUNT_REQUIRED", 403)
    if not flag_enabled():
        fail("FORECAST_EXECUTION_DISABLED", 403)
    control = store(session, "control")
    if not control["enabled"]:
        fail("FORECAST_EXECUTION_DISABLED", 403)
    return control


@dataclass(frozen=True)
class TrendSpec:
    identity: dict

    def predict(self, request):
        return sandbox_chronos_adapter().predict(request)


def resolve_option(option=OPTION):
    if option != OPTION:
        fail(
            "NO_COMPATIBLE_CGM_ONLY_LIGHTGBM_ARTIFACT"
            if option == "lightgbm_cgm"
            else "EVENTS_MODEL_UNSUPPORTED_FOR_DEXCOM",
            422,
        )
    return TrendSpec(
        dict(
            option=OPTION,
            model_id=Chronos2ForecastAdapter.model_id,
            model_version=Chronos2ForecastAdapter.model_version,
            feature_version="dexcom_cgm_only_v1",
            history_samples=24,
            frequency_minutes=5,
            prediction_length=24,
            quantiles=[0.1, 0.5, 0.9],
            interval_kind="model_quantiles",
            inputs=["glucose history"],
            meal_inputs_used=False,
            context_configuration="cgm_only",
            execution_policy=RESOURCE_POLICY,
        )
    )


def loader_available():
    return (
        ROOT
        / "artifacts/models/huggingface/models--amazon--chronos-2/snapshots"
        / Chronos2ForecastAdapter.model_version
        / "config.json"
    ).is_file()


def capabilities(session):
    require_owner(session)
    captured = service.now()
    connection = service.connection(session)
    history = prepare_history(
        service.rows(session, connection["id"]) if connection else [], captured
    )
    reasons = list(history["reasons"])
    if not tagged(session):
        reasons.append("TAGGED_TEST_ACCOUNT_REQUIRED")
    if not connection or connection["state"] != "active":
        reasons.append("ACTIVE_CONNECTION_REQUIRED")
    loaded = loader_available()
    if not loaded:
        reasons.append("PINNED_LOCAL_MODEL_UNAVAILABLE")
    control = store(session, "control")
    if not flag_enabled() or not control["enabled"]:
        reasons.append("FORECAST_EXECUTION_DISABLED")
    return dict(
        schema_version="1.0",
        purpose="glucose_trend",
        meal_inputs_used=False,
        origin=history["origin"],
        captured_at=captured.isoformat(),
        lag_seconds=history["lag_seconds"],
        policy=history["policy"],
        usable_samples=history["usable_samples"],
        required_samples=24,
        history_ready=history["history_ready"],
        options=[
            dict(
                key=OPTION,
                label="Chronos · CGM-only trend",
                available=not reasons,
                loader_available=loaded,
                reasons=reasons,
            ),
            dict(
                key="lightgbm_cgm",
                label="LightGBM · CGM-only trend",
                available=False,
                loader_available=False,
                reasons=["NO_COMPATIBLE_CGM_ONLY_ARTIFACT"],
            ),
            dict(
                key="lightgbm_events",
                label="LightGBM · existing event model",
                available=False,
                loader_available=False,
                reasons=["EVENTS_MODEL_UNSUPPORTED_FOR_DEXCOM"],
            ),
        ],
        limitations=LIMITATIONS,
    )


def selected_meals(session, selection):
    ids = sorted(str(m.meal_id) for m in selection.meals)
    values = database_call(
        session, f"meals?select={MEAL_FIELDS}&id=in.(" + ",".join(ids) + ")&order=id"
    )
    by_id = {m["id"]: m for m in values}
    if set(ids) != set(by_id):
        fail("MEAL_NOT_FOUND", 404)
    revisions = {str(m.meal_id): m.expected_revision for m in selection.meals}
    for meal in values:
        if meal["revision"] != revisions[meal["id"]]:
            fail("STALE_MEAL_REVISION", 409)
        if meal["workspace"] != "personal" or meal["state"] == "cancelled":
            fail("ACTIVE_PERSONAL_MEAL_REQUIRED")
    if len(canonical(values).encode()) > 256 * 1024:
        fail("MEAL_INPUT_BYTE_LIMIT", 429)
    return values


def review_value(selection, meals, context):
    groups = [meals] if selection.mode == "combined_meal" else [[m] for m in meals]
    value = dict(
        schema_version="dexcom-trend-review-1",
        context_id=context["id"],
        source=context["payload"]["source"],
        origin=context["payload"]["origin"],
        captured_at=context["payload"]["captured_at"],
        source_age_seconds=context["payload"]["lag_seconds"],
        option=selection.option,
        time_mode=selection.time_mode,
        interpretation=selection.mode,
        model_identity=context["payload"]["model_identity"],
        meal_inputs_used=False,
        input_digest=context["payload"]["input_digest"],
        limitations=LIMITATIONS,
        meals=meals,
        groups=[dict(ordinal=i, meals=g, totals=totals(g)) for i, g in enumerate(groups)],
    )
    # Match PostgreSQL JSON text spacing conservatively before any retained write.
    if len(json.dumps(value, ensure_ascii=False, allow_nan=False).encode()) > 256 * 1024:
        fail("MEAL_INPUT_BYTE_LIMIT", 429)
    return dict(review=value, digest=digest(canonical(value)), context_id=context["id"])


def preview(session, selection):
    control = require_execution(session)
    spec = resolve_option(selection.option)
    if not loader_available():
        fail("PINNED_LOCAL_MODEL_UNAVAILABLE", 503)
    meals = selected_meals(session, selection)
    captured = service.now()
    connection = service.connection(session)
    if not connection or connection["state"] != "active":
        fail("ACTIVE_CONNECTION_REQUIRED", 409)
    prepared = prepare_history(service.rows(session, connection["id"]), captured)
    if not prepared["history_ready"]:
        fail("HISTORY_NOT_READY:" + ",".join(prepared["reasons"]), 422)
    payload = {
        **prepared,
        "captured_at": captured.isoformat(),
        "source": connection,
        "model_identity": spec.identity,
        "execution_epoch": control["execution_epoch"],
    }
    if len(canonical(payload).encode()) > 128 * 1024:
        fail("CONTEXT_BYTE_LIMIT", 429)
    review_value(selection, meals, dict(id=str(UUID(int=0)), payload=payload))
    identity = digest(
        canonical({k: v for k, v in payload.items() if k != "captured_at" and k != "lag_seconds"})
    )
    context = store(session, "context", payload=payload, context_digest=identity)
    return review_value(selection, meals, context)


def create(session, body):
    require_execution(session)
    resolve_option(body.option)
    contexts = database_call(session, f"sandbox_forecast_contexts?id=eq.{body.context_id}&select=*")
    if not contexts:
        fail("FORECAST_NOT_FOUND", 404)
    context = contexts[0]
    if context["payload"]["model_identity"] != resolve_option(body.option).identity:
        fail("MODEL_IDENTITY_CHANGED", 409)
    current = review_value(body, selected_meals(session, body), context)
    if current["digest"] != body.expected_digest:
        fail("STALE_SOURCE_MEAL_OR_REVIEW", 409)
    return store(
        session,
        "create",
        context_id=str(body.context_id),
        idempotency_key=str(body.idempotency_key),
        digest=current["digest"],
        review=current["review"],
    )


def get_request(session, request_id):
    rid = str(UUID(str(request_id)))
    rows = database_call(session, f"sandbox_forecast_requests?id=eq.{rid}&select=*")
    if not rows:
        fail("FORECAST_NOT_FOUND", 404)
    request = rows[0]
    request["groups"] = database_call(
        session, f"sandbox_forecast_groups?request_id=eq.{rid}&select=*&order=ordinal"
    )
    predictions = database_call(
        session, f"sandbox_forecast_predictions?request_id=eq.{rid}&select=*"
    )
    request["result"] = (
        SandboxResult.model_validate(predictions[0]["response"]).model_dump(mode="json")
        if predictions
        else None
    )
    return request


def model_request(payload):
    return ForecastRequest(
        tuple(TimePoint(timestamp(p["model_time"]), p["glucose_mg_dl"]) for p in payload["history"])
    )


def validate_result(payload, result):
    request = model_request(payload)
    ident = payload["model_identity"]
    expected = request.forecast_timestamps
    if (
        result.model_id != ident["model_id"]
        or result.model_version != ident["model_version"]
        or result.context_end != request.context_end
        or result.context_start != request.target_history[0].timestamp
        or result.forecast_timestamps != expected
        or tuple(q.level for q in result.quantiles) != (0.1, 0.5, 0.9)
    ):
        raise ValueError("INVALID_MODEL_CONTRACT")
    return SandboxResult(
        origin=payload["origin"],
        captured_at=payload["captured_at"],
        source_age_seconds=payload["lag_seconds"],
        source=payload["source"],
        model_identity=ident,
        preprocessing=payload["policy"],
        input_digest=payload["input_digest"],
        history=payload["history"],
        forecast=[
            dict(
                minute=5 * (i + 1),
                q10_mg_dl=result.quantile_values(0.1)[i],
                q50_mg_dl=result.median[i],
                q90_mg_dl=result.quantile_values(0.9)[i],
            )
            for i in range(24)
        ],
        latency_ms=result.latency_ms,
        limitations=LIMITATIONS,
    ).model_dump(mode="json")


def execute(session, request_id):
    require_execution(session)
    if not MODEL_LOCK.acquire(blocking=False):
        fail("MODEL_BUSY_RECONCILE_STATUS", 429)
    attempt = str(uuid4())
    claimed = False
    try:
        claim = store(session, "claim", request_id=str(request_id), attempt=attempt)
        if not claim.get("claimed"):
            return get_request(session, request_id)
        claimed = True
        payload = claim["context"]
        spec = resolve_option(claim["review"]["option"])
        if payload["model_identity"] != spec.identity:
            fail("MODEL_IDENTITY_CHANGED", 409)
        if (service.now() - timestamp(payload["origin"])).total_seconds() > MAX_SOURCE_AGE_SECONDS:
            fail("SOURCE_TOO_OLD", 409)
        with compute_budget():
            result = validate_result(payload, spec.predict(model_request(payload)))
        require_execution(session)
        if resolve_option(claim["review"]["option"]).identity != payload["model_identity"]:
            fail("MODEL_IDENTITY_CHANGED", 409)
        store(session, "finish", request_id=str(request_id), attempt=attempt, response=result)
        return get_request(session, request_id)
    except Exception as exc:
        if claimed:
            with suppress(Exception):
                store(
                    session,
                    "fail",
                    request_id=str(request_id),
                    attempt=attempt,
                    final=isinstance(exc, ValueError)
                    or isinstance(exc, HTTPException)
                    and exc.status_code not in (429, 503),
                )
        if isinstance(exc, HTTPException):
            raise
        fail("FORECAST_FAILED_RECONCILE_STATUS", 503)
    finally:
        MODEL_LOCK.release()
