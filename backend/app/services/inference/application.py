"""Validated past-only application context and process-cached selected model."""

from datetime import datetime, timedelta
from threading import Lock
from urllib.parse import quote
from uuid import UUID

from fastapi import HTTPException

from backend.app.db.client import UserSession, database_call
from backend.app.db.trusted import trusted_call
from backend.app.services.inference.demo import forecast_to_response
from research.models.adapters import (
    ContextConfiguration,
    ForecastRequest,
    TimePoint,
)
from research.models.adapters.base import CovariateSeries
from backend.app.services.inference.registry import resolve_model


MODEL_LOCK = Lock()
SELECTED_CONTEXT = ContextConfiguration.CGM_INSULIN_NUTRITION


def build_request(meal: dict, cgm: list[dict], insulin: list[dict]) -> ForecastRequest:
    origin = datetime.fromisoformat(meal["recorded_at"].replace("Z", "+00:00"))
    if origin.tzinfo is None:
        raise HTTPException(422, "Forecast origin must be timezone-aware")
    by_time = {datetime.fromisoformat(p["recorded_at"].replace("Z", "+00:00")): p for p in cgm}
    grid = tuple(origin - timedelta(minutes=5 * index) for index in range(23, -1, -1))
    if any(at not in by_time for at in grid):
        raise HTTPException(422, "24 regular CGM samples are required at the simulated origin")
    history = tuple(TimePoint(at, float(by_time[at]["glucose_mg_dl"])) for at in grid)
    if any(by_time[at].get("source") != "simulation" for at in grid):
        raise HTTPException(422, "This prototype accepts reviewed simulated context only")
    groups = {}
    for event in insulin:
        at = datetime.fromisoformat(event["recorded_at"].replace("Z", "+00:00"))
        if not origin - timedelta(hours=6) <= at <= origin:
            continue
        name = (
            "insulin_bolus"
            if event["event_type"] == "bolus"
            else "insulin_basal_kind_" + (event.get("insulin_kind") or "unknown")
        )
        values = groups.setdefault(name, {})
        amount = float(event["units"])
        if name == "insulin_bolus":
            values[at] = values.get(at, 0.0) + amount
        elif at in values and values[at] != amount:
            raise HTTPException(422, "Conflicting simulated basal context")
        else:
            values[at] = amount
    if not groups:
        raise HTTPException(422, "Recent simulated insulin context is unavailable")
    covariates = tuple(
        CovariateSeries(
            name,
            tuple(TimePoint(at, amount) for at, amount in sorted(points.items())),
            "U" if name == "insulin_bolus" else "source_U_or_U_per_hour",
        )
        for name, points in sorted(groups.items())
    )
    nutrients = []
    for field, channel in (
        ("carbs_g", "carbohydrates"),
        ("protein_g", "protein"),
        ("fat_g", "fat"),
        ("fiber_g", "fiber"),
    ):
        if meal.get(field) is None:
            raise HTTPException(422, "Confirm complete meal nutrition before forecasting")
        nutrients.append(
            CovariateSeries("meal_" + channel, (TimePoint(origin, float(meal[field])),), "g")
        )
    return ForecastRequest(history, past_covariates=covariates, known_covariates=tuple(nutrients))


def build_model_request(spec, meal, cgm, insulin, metadata):
    if spec.key == "lightgbm":
        from .tabular_context import build_tabular_request

        return build_tabular_request(meal, cgm, insulin, metadata)
    return build_request(meal, cgm, insulin)


def forecast_meal(session: UserSession, meal_id: UUID, key: UUID, model_key: str = "chronos"):
    if not MODEL_LOCK.acquire(blocking=False):
        raise HTTPException(429, "Model is busy; retry shortly")
    try:
        rows = database_call(session, f"meals?id=eq.{meal_id}&select=*")
        if not rows:
            raise HTTPException(404, "Meal not found in your demo session")
        meal = rows[0]
        if meal.get("workspace") == "personal":
            raise HTTPException(422, "No personal glucose connector is enabled. Use the separate virtual simulation for research forecasts.")
        spec = resolve_model(model_key)
        if not meal.get("source_session_id") or meal.get("state") == "cancelled":
            raise HTTPException(422, "Choose a source context and a reviewed active meal")
        source = str(UUID(meal["source_session_id"]))
        origin = meal["recorded_at"]
        sources = database_call(session, f"source_sessions?id=eq.{source}&select=metadata")
        metadata = sources[0]["metadata"] if sources else {}
        coverage = sources[0]["metadata"].get("inference_context_end") if sources else None
        if not coverage or datetime.fromisoformat(
            origin.replace("Z", "+00:00")
        ) > datetime.fromisoformat(coverage.replace("Z", "+00:00")):
            raise HTTPException(
                422, "Insulin context does not cover this origin; prepare a new reviewed source"
            )
        existing = database_call(
            session,
            f"forecasts?idempotency_key=eq.{key}&select=id,meal_id,meal_revision,model_id,model_version,input_snapshot",
        )
        if existing:
            if (
                existing[0]["meal_id"] != str(meal_id)
                or existing[0]["meal_revision"] != meal["revision"]
                or existing[0]["model_id"] != spec.identity["model_id"]
                or existing[0]["model_version"] != spec.identity["model_version"]
                or existing[0].get("input_snapshot", {}).get("model_identity", spec.identity)
                != spec.identity
            ):
                raise HTTPException(
                    409, "This request key belongs to a different meal or model configuration"
                )
            return {"forecast_id": existing[0]["id"], "reused": True}
        if meal.get("state") == "logged":
            # The legacy commit contract fixes origin to recorded_at. New eaten
            # events at another time must use the shared selection executor;
            # never rewrite the original meal or reinterpret a saved receipt.
            try:
                consumed = datetime.fromisoformat(meal["consumed_at"].replace("Z", "+00:00"))
                same_origin = consumed.tzinfo is not None and consumed == datetime.fromisoformat(
                    origin.replace("Z", "+00:00")
                )
            except (KeyError, AttributeError, TypeError, ValueError):
                same_origin = False
            if not same_origin:
                raise HTTPException(
                    422,
                    "REVIEW_REQUIRED: Use the shared forecast review to forecast this meal "
                    "from its eaten time instead of its original meal time.",
                )
        cgm = database_call(
            session,
            "cgm_readings?recorded_at=lte."
            + quote(origin, safe="")
            + f"&source=eq.simulation&source_session_id=eq.{source}&order=recorded_at.desc&limit={spec.history_samples}",
        )
        insulin = database_call(
            session,
            "insulin_events?recorded_at=lte."
            + quote(origin, safe="")
            + f"&source=eq.simulation&source_session_id=eq.{source}&order=recorded_at&limit=600",
        )
        request = build_model_request(spec, meal, cgm, insulin, metadata)
        result = spec.predict(request)
        context = "cgm_insulin_carbohydrates" if spec.key == "lightgbm" else SELECTED_CONTEXT.value
        response = forecast_to_response(
            request,
            result,
            data_mode="simulated",
            context_configuration=context,
            provenance=spec.identity,
        )
        forecast_id = trusted_call(
            session,
            "rpc/app_commit_forecast",
            method="POST",
            payload={
                "p_meal": str(meal_id),
                "p_revision": meal["revision"],
                "p_key": str(key),
                "p_model": result.model_id,
                "p_version": result.model_version,
                "p_context": context,
                "p_origin": origin,
                "p_latency": result.latency_ms,
                "p_provenance": {
                    "source": "simulated",
                    "feature_version": spec.identity["feature_version"],
                    "model_identity": spec.identity,
                },
                "p_points": [p.model_dump() for p in response.forecast],
                "p_input": {
                    "meal": meal,
                    "history": cgm,
                    "insulin": insulin,
                    "source_session_id": source,
                    "source_metadata": metadata,
                    "model_identity": spec.identity,
                    "response": response.model_dump(mode="json"),
                },
            },
        )
        return {
            "forecast_id": forecast_id,
            "reused": False,
            "forecast": response.model_dump(mode="json"),
        }
    except HTTPException:
        raise
    except Exception:
        raise HTTPException(
            503, "Forecast unavailable; validated model output is required"
        ) from None
    finally:
        MODEL_LOCK.release()
