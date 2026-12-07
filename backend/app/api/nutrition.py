"""One consumed-only daily/seven-day aggregate for Home and Nutrition."""

from datetime import date, datetime, timedelta, timezone
from urllib.parse import quote
from uuid import UUID
from zoneinfo import ZoneInfo

from fastapi import APIRouter, Depends, HTTPException
from decimal import Decimal
from pydantic import BaseModel, ConfigDict, Field, model_validator
from backend.app.db.trusted import trusted_call
from backend.app.api.catalog import ui_refresh_enabled

from backend.app.db.client import UserSession, database_call, user_session
from backend.app.services.nutrition.windows import day_bounds
from backend.app.services.nutrition.targets import resolve_targets

from backend.app.services.workspaces import owned_source, meal_partition
from typing import Literal

router = APIRouter(prefix="/api/v1", tags=["nutrition-summary"])


def require_refresh():
    if not ui_refresh_enabled():
        raise HTTPException(404, "UI refresh is unavailable")


@router.get("/meal-calendar")
def calendar(start_day: date, end_day: date, session: UserSession = Depends(user_session)):
    require_refresh()
    if (
        not 1970 <= start_day.year <= end_day.year <= 2100
        or not 0 < (end_day - start_day).days <= 42
    ):
        raise HTTPException(422, "Choose at most 42 local days")
    prefs = database_call(session, "user_preferences?select=timezone&limit=1")
    if not prefs:
        raise HTTPException(409, "Complete account setup first")
    return database_call(
        session,
        "rpc/meal_calendar",
        method="POST",
        payload={
            "p_start": start_day.isoformat(),
            "p_end": end_day.isoformat(),
            "p_timezone": prefs[0]["timezone"],
        },
    )


Nutrient = Literal["calories", "carbs_g", "protein_g", "fat_g", "fiber_g"]


class GoalValue(BaseModel):
    model_config = ConfigDict(extra="forbid")
    nutrient: Nutrient
    target: Decimal = Field(gt=0, le=10000, allow_inf_nan=False)
    unit: Literal["kcal", "g"]

    @model_validator(mode="after")
    def units(self):
        if self.unit != ("kcal" if self.nutrient == "calories" else "g"):
            raise ValueError("Use kcal for calories and grams for nutrients")
        return self


class GoalSave(BaseModel):
    model_config = ConfigDict(extra="forbid")
    effective_date: date
    idempotency_key: UUID
    values: list[GoalValue] = Field(min_length=1, max_length=5)
    expected: list[GoalValue] = Field(max_length=5)

    @model_validator(mode="after")
    def unique(self):
        for rows in (self.values, self.expected):
            if len({v.nutrient for v in rows}) != len(rows):
                raise ValueError("Each nutrient may appear once")
        return self


@router.get("/nutrition/targets")
def targets(day: date, session: UserSession = Depends(user_session)):
    require_refresh()
    if not 1970 <= day.year <= 2100:
        raise HTTPException(422, "Choose a local day between 1970 and 2100")
    rows = database_call(
        session,
        f"nutrition_goals?effective_date=lte.{day.isoformat()}&select=nutrient,target,unit,effective_date&order=effective_date.desc,nutrient.asc",
    )
    active = {}
    for row in rows:
        active.setdefault(row["nutrient"], row)
    return {
        # The write RPC compares only rows on this exact date, not inherited goals.
        "values": sorted(
            [{k: row[k] for k in ("nutrient", "target", "unit")}
             for row in rows if row["effective_date"] == day.isoformat()],
            key=lambda row: row["nutrient"],
        ),
        "active": sorted(active.values(), key=lambda row: row["nutrient"]),
        "references": [row for row in resolve_targets(active.values()) if row["source"] == "calorie_reference"],
    }


@router.post("/nutrition/targets")
def save_targets(body: GoalSave, session: UserSession = Depends(user_session)):
    require_refresh()
    prefs = database_call(session, "user_preferences?select=timezone&limit=1")
    if not prefs:
        raise HTTPException(409, "Complete account setup first")
    today = datetime.now(timezone.utc).astimezone(ZoneInfo(prefs[0]["timezone"])).date()
    if not today <= body.effective_date <= date(2100, 12, 31):
        raise HTTPException(422, "Targets must take effect today or later")

    def values(rows):
        return [
            {"nutrient": v.nutrient, "target": float(v.target), "unit": v.unit}
            for v in sorted(rows, key=lambda v: v.nutrient)
        ]

    return {
        "values": trusted_call(
            session,
            "rpc/app_set_nutrition_goals",
            payload={
                "p_key": str(body.idempotency_key),
                "p_day": body.effective_date.isoformat(),
                "p_values": values(body.values),
                "p_expected": values(body.expected),
            },
        )
    }


def nutrition_summary(session, day=None, workspace="personal", source_session_id=None):
    if day and not 1970 <= day.year <= 2100:
        raise HTTPException(422, "Choose a local day between 1970 and 2100")
    prefs = database_call(session, "user_preferences?select=timezone&limit=1")
    if not prefs:
        raise HTTPException(409, "Complete account setup first")
    zone = prefs[0]["timezone"]
    if workspace == "personal" and source_session_id:
        raise HTTPException(422, "Personal nutrition cannot use a virtual source")
    source = owned_source(session, source_session_id) if workspace == "simulation" else None
    source_id = source["id"] if source else None
    now = datetime.now(timezone.utc)
    clock = datetime.fromisoformat(source["clock_at"].replace("Z", "+00:00")) if source else now
    selected = day or clock.astimezone(ZoneInfo(zone)).date()
    start, end = day_bounds(selected, zone)
    week_start, _ = day_bounds(selected - timedelta(days=6), zone)
    days = database_call(
        session,
        "rpc/workspace_nutrition_window",
        method="POST",
        payload={
            "p_source": source_id,
            "p_workspace": workspace,
            "p_start": week_start.isoformat(),
            "p_end": end.isoformat(),
            "p_timezone": zone,
        },
    )
    meals = database_call(
        session,
        f"meals?{meal_partition(session, workspace, source_id)}&state=eq.logged&consumed_at=gte.{quote(start.isoformat(), safe='')}&consumed_at=lt.{quote(end.isoformat(), safe='')}&select=*&order=consumed_at.desc,id.desc&limit=100",
    )
    goals = database_call(
        session,
        f"nutrition_goals?effective_date=lte.{selected.isoformat()}&select=nutrient,target,unit,effective_date&order=effective_date.desc",
    )
    # The newest saved value wins. Only personal missing macros receive labelled references.
    active_goals = {row["nutrient"]: row for row in reversed(goals)}
    return {
        "available": True,
        "workspace": workspace,
        "clock_at": clock.isoformat(),
        "timezone": zone,
        "source": source,
        "day": selected.isoformat(),
        "days": days,
        "goals": resolve_targets(active_goals.values()) if workspace == "personal" else list(active_goals.values()),
        "meals": meals,
        "meals_display_limit": 100,
    }


@router.get("/nutrition")
def nutrition(
    day: date | None = None,
    workspace: Literal["personal", "simulation"] = "personal",
    source_session_id: UUID | None = None,
    session: UserSession = Depends(user_session),
):
    return nutrition_summary(session, day, workspace, source_session_id)


@router.get("/home")
def home(
    day: date | None = None,
    workspace: Literal["personal", "simulation"] = "personal",
    source_session_id: UUID | None = None,
    session: UserSession = Depends(user_session),
):
    result = nutrition_summary(session, day, workspace, source_session_id)
    source_id = result["source"]["id"] if result["source"] else None
    result["latest_glucose"] = (
        database_call(
            session,
            f"cgm_readings?source_session_id=eq.{source_id}&select=recorded_at,glucose_mg_dl,source&order=recorded_at.desc&limit=1",
        )
        if source_id
        else []
    )
    result["forecasts"] = (
        database_call(
            session,
            f"forecasts?source_session_id=eq.{source_id}&request_group_id=is.null&select=id,meal_id,meal_revision,forecast_origin,model_id&order=created_at.desc&limit=1",
        )
        if source_id
        else []
    )
    if result["forecasts"]:
        candidate = result["forecasts"][0]
        meals = (
            database_call(
                session, f"meals?id=eq.{UUID(candidate['meal_id'])}&select=revision,state"
            )
            if candidate.get("meal_id")
            else []
        )
        if (
            not meals
            or meals[0]["revision"] != candidate["meal_revision"]
            or meals[0]["state"] == "cancelled"
        ):
            result["forecasts"] = []
    return result
