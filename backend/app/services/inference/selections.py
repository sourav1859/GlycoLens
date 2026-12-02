"""Owned saved-meal inputs and explicitly virtual research scenarios."""

from datetime import date, datetime, timezone
from decimal import Decimal
import hashlib
import json
import math
import os
from typing import Literal
from urllib.parse import quote
from uuid import UUID, uuid4

from fastapi import HTTPException
from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

from backend.app.db.client import database_call
from backend.app.db.trusted import trusted_call
from backend.app.services.nutrition.windows import day_bounds
from . import application
from .registry import resolve_model
from .demo import forecast_to_response

NUTRIENTS = ("calories", "carbs_g", "protein_g", "fat_g", "fiber_g")
MEAL_FIELDS = "id,name,revision,state,workspace,source_session_id,recorded_at,consumed_at,meal_type,nutrition_provenance,calories,carbs_g,protein_g,fat_g,fiber_g"


def enabled():
    return os.environ.get("GLYCOLENS_MEAL_FORECAST_SELECTION_ENABLED", "false").lower() in {
        "true",
        "1",
    }


def fail(code, status=422):
    raise HTTPException(status, code)


def require_enabled():
    if not enabled():
        fail("Forecast selection is not enabled", 404)


def stamp(value):
    at = datetime.fromisoformat(str(value).replace("Z", "+00:00"))
    if at.tzinfo is None:
        fail("INVALID_ORIGIN")
    return at.astimezone(timezone.utc)


class Reference(BaseModel):
    model_config = ConfigDict(extra="forbid")
    meal_id: UUID
    expected_revision: int = Field(ge=1)


class Selection(BaseModel):
    model_config = ConfigDict(extra="forbid")
    selection_schema_version: Literal["1.0"] = "1.0"
    meals: list[Reference] = Field(min_length=1, max_length=50)
    input_workspace: Literal["personal", "simulation"]
    source_policy: Literal["original_simulation", "virtual_scenario"]
    execution_source_id: UUID
    mode: Literal["combined_meal", "independent"]
    model_key: Literal["chronos", "lightgbm"] = "chronos"
    origin: datetime | None = None
    confirmed_combined: bool = False

    @field_validator("mode", mode="before")
    @classmethod
    def supported_interpretation(cls, value):
        if not isinstance(value, str) or value not in {"combined_meal", "independent"}:
            raise ValueError("UNSUPPORTED_SCHEDULE: choose a supported meal interpretation")
        return value

    @field_validator("origin")
    @classmethod
    def aware(cls, value):
        if value is not None and value.tzinfo is None:
            raise ValueError("INVALID_ORIGIN")
        return value

    @model_validator(mode="after")
    def unique(self):
        if len({r.meal_id for r in self.meals}) != len(self.meals):
            raise ValueError("Duplicate meal IDs")
        if self.mode == "independent" and len(self.meals) > 10:
            raise ValueError("LIMIT_EXCEEDED: at most 10 groups")
        return self


class Resolve(BaseModel):
    model_config = ConfigDict(extra="forbid")
    workspace: Literal["personal", "simulation"] = "personal"
    meal_ids: list[UUID] = Field(default_factory=list, max_length=50)
    day: date | None = None
    slot: Literal["breakfast", "lunch", "dinner", "snack", ""] | None = None
    source_session_id: UUID | None = None


def resolve(session, body):
    prefs = database_call(session, "user_preferences?select=timezone&limit=1")
    if not prefs:
        fail("REVIEW_REQUIRED", 409)
    zone = prefs[0]["timezone"]
    filters = f"workspace=eq.{body.workspace}"
    if body.meal_ids:
        ids = sorted({str(i) for i in body.meal_ids})
        filters += "&id=in.(" + ",".join(ids) + ")"
    else:
        if not body.day or not 1970 <= body.day.year <= 2100:
            fail("INVALID_ORIGIN")
        a, b = day_bounds(body.day, zone)
        a, b = quote(a.isoformat(), safe=""), quote(b.isoformat(), safe="")
        filters += f"&state=neq.cancelled&or=(and(state.eq.logged,consumed_at.gte.{a},consumed_at.lt.{b}),and(state.neq.logged,recorded_at.gte.{a},recorded_at.lt.{b}))"
        if body.slot is not None:
            filters += "&meal_type=" + ("is.null" if body.slot == "" else "eq." + body.slot)
    if body.workspace == "simulation":
        if not body.source_session_id and not body.meal_ids:
            fail("MIXED_SOURCE")
        if body.source_session_id:
            filters += "&source_session_id=eq." + str(body.source_session_id)
    elif body.source_session_id:
        fail("MIXED_SOURCE")
    rows = database_call(session, f"meals?select={MEAL_FIELDS}&{filters}&order=id&limit=51")
    if len(rows) > 50:
        fail("LIMIT_EXCEEDED: more than 50 matching meals; narrow the selection")
    if body.meal_ids and {r["id"] for r in rows} != set(ids):
        fail("Meal not found", 404)
    return {"meals": rows, "timezone": zone}


def totals(meals):
    result = {}
    for field in NUTRIENTS:
        values = [m.get(field) for m in meals]
        known = [v for v in values if v is not None]
        if any(isinstance(v, bool) or not math.isfinite(float(v)) or float(v) < 0 for v in known):
            fail("INCOMPLETE_NUTRITION")
        if any(v is None for v in values):
            result[field] = None
        else:
            result[field] = float(sum((Decimal(str(v)) for v in values), Decimal(0)))
    return result


def digest(value):
    return hashlib.sha256(
        json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()
    ).hexdigest()


def prepare(session, body):
    resolved = resolve(
        session, Resolve(workspace=body.input_workspace, meal_ids=[r.meal_id for r in body.meals])
    )
    meals = sorted(resolved["meals"], key=lambda m: m["id"])
    revisions = {str(r.meal_id): r.expected_revision for r in body.meals}
    for m in meals:
        if m["revision"] != revisions[m["id"]]:
            fail("STALE_REVISION", 409)
        if m["state"] == "cancelled":
            fail("CANCELLED_MEAL")
        if m["workspace"] != body.input_workspace:
            fail("MIXED_SOURCE")
    if body.source_policy == "original_simulation":
        if body.input_workspace != "simulation" or any(
            m["source_session_id"] != str(body.execution_source_id) for m in meals
        ):
            fail("MIXED_SOURCE")
    elif body.input_workspace != "personal":
        fail("MIXED_SOURCE")
    sources = database_call(session, f"source_sessions?id=eq.{body.execution_source_id}&select=*")
    if not sources:
        fail("Source not found", 404)
    source = sources[0]
    spec = resolve_model(body.model_key)
    if body.mode == "combined_meal" and not body.confirmed_combined:
        fail("REVIEW_REQUIRED")
    groups = []
    contexts = {}
    for ordinal, members in enumerate(
        [meals] if body.mode == "combined_meal" else [[m] for m in meals]
    ):
        times = [
            stamp(m["consumed_at"] if m["state"] == "logged" else m["recorded_at"]) for m in members
        ]
        if body.source_policy == "original_simulation":
            if len(set(times)) != 1 or (body.origin and stamp(body.origin) != times[0]):
                fail("INVALID_ORIGIN: original events must share the same time")
            origin = times[0]
        else:
            origin = stamp(body.origin or source["clock_at"])
        coverage = source["metadata"].get("inference_context_end")
        if origin.second or origin.microsecond or origin.minute % 5:
            fail("INVALID_ORIGIN: use a five-minute virtual event time")
        if not coverage or origin > stamp(coverage) or origin > stamp(source["clock_at"]):
            fail("SOURCE_UNAVAILABLE")
        nutrition = totals(members)
        required = ("carbs_g",) if body.model_key == "lightgbm" else NUTRIENTS[1:]
        if any(nutrition[n] is None for n in required):
            fail("INCOMPLETE_NUTRITION")
        at = origin.isoformat()
        if at not in contexts:
            cgm = database_call(
                session,
                f"cgm_readings?source_session_id=eq.{body.execution_source_id}&source=eq.simulation&recorded_at=lte.{quote(at, safe='')}&order=recorded_at.desc&limit={spec.history_samples}",
            )
            insulin = database_call(
                session,
                f"insulin_events?source_session_id=eq.{body.execution_source_id}&source=eq.simulation&recorded_at=lte.{quote(at, safe='')}&order=recorded_at,id&limit=601",
            )
            if len(insulin) > 600:
                fail("LIMIT_EXCEEDED: source event history")
            cgm = [p for p in cgm if stamp(p.get("available_at", p["recorded_at"])) <= origin]
            insulin = [
                p for p in insulin if stamp(p.get("available_at", p["recorded_at"])) <= origin
            ]
            if (
                len(cgm) != spec.history_samples
                or len({stamp(p["recorded_at"]) for p in cgm}) != spec.history_samples
                or any(not 20 <= float(p["glucose_mg_dl"]) <= 600 for p in cgm)
            ):
                fail("INSUFFICIENT_HISTORY")
            contexts[at] = (cgm, insulin)
        cgm, insulin = contexts[at]
        aggregate = dict(recorded_at=at, **nutrition)
        try:
            application.build_model_request(spec, aggregate, cgm, insulin, source["metadata"])
        except (HTTPException, ValueError):
            fail("INSUFFICIENT_HISTORY: verified model context is required")
        frozen = dict(
            meal=aggregate,
            meals=members,
            history=cgm,
            insulin=insulin,
            source_metadata=source["metadata"],
            source_session_id=str(body.execution_source_id),
            model_identity=spec.identity,
        )
        groups.append(
            dict(
                ordinal=ordinal,
                origin=at,
                meals=members,
                totals=nutrition,
                known_totals={
                    n: float(
                        sum(
                            (Decimal(str(m[n])) for m in members if m.get(n) is not None),
                            Decimal(0),
                        )
                    )
                    for n in NUTRIENTS
                },
                input=frozen,
            )
        )
    selection = body.model_dump(mode="json")
    selection["meals"] = sorted(selection["meals"], key=lambda m: m["meal_id"])
    value = dict(
        selection_schema_version="1.0",
        selection=selection,
        timezone=resolved["timezone"],
        execution_workspace="simulation",
        groups=groups,
    )
    value["digest"] = digest(value)
    if len(json.dumps(value).encode()) > 1_000_000:
        fail("LIMIT_EXCEEDED: frozen selection exceeds the development input budget")
    return value


def public_preview(value):
    return {
        **value,
        "groups": [{k: v for k, v in g.items() if k != "input"} for g in value["groups"]],
    }


def get_request(session, request_id):
    rows = database_call(session, f"forecast_requests?id=eq.{request_id}&select=*")
    if not rows:
        fail("Request not found", 404)
    groups = database_call(
        session,
        f"forecast_request_groups?request_id=eq.{request_id}&select=id,ordinal,origin,state,error_code,forecast_id&order=ordinal",
    )
    return {**rows[0], "groups": groups}


def execute(session, request_id, group_id):
    rows = database_call(
        session, f"forecast_request_groups?id=eq.{group_id}&request_id=eq.{request_id}&select=*"
    )
    if not rows:
        fail("Group not found", 404)
    if rows[0]["state"] == "SUCCEEDED":
        return {"forecast_id": rows[0]["forecast_id"], "reused": True}
    require_enabled()
    if not application.MODEL_LOCK.acquire(blocking=False):
        fail("Model is busy; retry shortly", 429)
    attempt = str(uuid4())
    claimed = False
    try:
        group = trusted_call(
            session,
            "rpc/app_claim_forecast_group",
            payload={"p_request": str(request_id), "p_group": str(group_id), "p_attempt": attempt},
        )
        if group.get("forecast_id"):
            return {"forecast_id": group["forecast_id"], "reused": True}
        claimed = True
        frozen = group["input"]
        spec = resolve_model(
            frozen["model_identity"]["model_key"], expected=frozen["model_identity"]
        )
        request = application.build_model_request(
            spec, frozen["meal"], frozen["history"], frozen["insulin"], frozen["source_metadata"]
        )
        result = spec.predict(request)
        response = forecast_to_response(
            request,
            result,
            data_mode="simulated",
            context_configuration="cgm_insulin_carbohydrates"
            if spec.key == "lightgbm"
            else application.SELECTED_CONTEXT.value,
            provenance=spec.identity,
        )
        saved = trusted_call(
            session,
            "rpc/app_finish_forecast_group",
            payload={
                "p_group": str(group_id),
                "p_attempt": attempt,
                "p_response": response.model_dump(mode="json"),
                "p_error": None,
            },
        )
        claimed = False
        if not saved.get("forecast_id"):
            fail("STALE_REVISION: review the meals again", 409)
        return saved
    except Exception as exc:
        if claimed:
            try:
                trusted_call(
                    session,
                    "rpc/app_finish_forecast_group",
                    payload={
                        "p_group": str(group_id),
                        "p_attempt": attempt,
                        "p_response": None,
                        "p_error": "FAILED_FINAL"
                        if isinstance(exc, ValueError)
                        or (isinstance(exc, HTTPException) and exc.status_code in {404, 409, 422})
                        else "FAILED_RETRYABLE",
                    },
                )
            except Exception:
                # A failed status write leaves the bounded lease recoverable. Preserve
                # the original error; never expose model inputs or database responses.
                pass
        if isinstance(exc, HTTPException):
            raise
        fail("Validated forecast is unavailable; retry this group", 503)
    finally:
        application.MODEL_LOCK.release()
