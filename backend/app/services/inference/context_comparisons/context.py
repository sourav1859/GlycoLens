"""Source-checked past-only inputs; no targets or invented event values."""

from datetime import datetime, timedelta, timezone
import math
import re

from research.models.adapters.base import CovariateSeries, ForecastRequest, TimePoint

LEVELS = ("C0", "C1", "C2", "C3")
CONTEXTS = dict(
    zip(LEVELS, ("cgm_only", "cgm_insulin", "cgm_insulin_carbohydrates", "cgm_insulin_nutrition"))
)
NUTRIENTS = (
    ("carbs_g", "meal_carbohydrates"),
    ("protein_g", "meal_protein"),
    ("fat_g", "meal_fat"),
    ("fiber_g", "meal_fiber"),
)
POLICY = "comparison_virtual_recorded_events_v1"


class ContextUnavailable(ValueError):
    """A bounded reason code, never a raw provider/health payload."""


def stamp(value):
    try:
        at = (
            value
            if isinstance(value, datetime)
            else datetime.fromisoformat(str(value).replace("Z", "+00:00"))
        )
        if at.tzinfo is None:
            raise ValueError()
        return at.astimezone(timezone.utc)
    except (TypeError, ValueError):
        raise ContextUnavailable("INVALID_SOURCE_TIME") from None


def number(value, *, minimum=0, maximum=100000):
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ContextUnavailable("INVALID_NUMERIC_INPUT")
    if not math.isfinite(value) or not minimum <= value <= maximum:
        raise ContextUnavailable("INVALID_NUMERIC_INPUT")
    return float(value)


def build_chronos(level, origin, meal, cgm, insulin):
    if level not in LEVELS:
        raise ContextUnavailable("UNSUPPORTED_CONTEXT")
    origin = stamp(origin)
    grid = tuple(origin - timedelta(minutes=5 * i) for i in range(23, -1, -1))
    by_time = {}
    for row in cgm:
        at = stamp(row["recorded_at"])
        if (
            at < grid[0]
            or at > origin
            or stamp(row.get("available_at", row["recorded_at"])) > origin
        ):
            continue
        if at in by_time or at not in grid or row.get("source") != "simulation":
            raise ContextUnavailable("INVALID_GLUCOSE_GRID_OR_SOURCE")
        by_time[at] = number(row["glucose_mg_dl"], minimum=20, maximum=600)
    if set(by_time) != set(grid):
        raise ContextUnavailable("INSUFFICIENT_GLUCOSE_HISTORY")
    past, known = [], []
    if level != "C0":
        groups = {}
        for row in insulin:
            at = stamp(row["recorded_at"])
            if (
                not origin - timedelta(hours=6) <= at <= origin
                or stamp(row.get("available_at", row["recorded_at"])) > origin
            ):
                continue
            kind = row.get("event_type")
            if row.get("source") != "simulation" or kind not in {"bolus", "basal"}:
                raise ContextUnavailable("INVALID_INSULIN_SOURCE")
            if row.get("source_unit") != ("U" if kind == "bolus" else "U/h"):
                raise ContextUnavailable("UNVERIFIED_INSULIN_UNIT")
            insulin_kind = row.get("insulin_kind")
            if not isinstance(insulin_kind, str) or not re.fullmatch(
                r"[A-Za-z0-9_-]{1,40}", insulin_kind
            ):
                raise ContextUnavailable("UNVERIFIED_INSULIN_KIND")
            name = "insulin_bolus" if kind == "bolus" else "insulin_basal_kind_" + insulin_kind
            values = groups.setdefault(name, {})
            value = number(row["units"], maximum=1000)
            if kind == "basal" and at in values and values[at] != value:
                raise ContextUnavailable("CONFLICTING_BASAL_RECORD")
            values[at] = values.get(at, 0) + value if kind == "bolus" else value
        if not groups:
            raise ContextUnavailable("RECORDED_INSULIN_UNAVAILABLE")
        for name, values in sorted(groups.items()):
            past.append(
                CovariateSeries(
                    name,
                    tuple(TimePoint(at, v) for at, v in sorted(values.items())),
                    "U" if name == "insulin_bolus" else "source_U_or_U_per_hour",
                )
            )
    if level in {"C2", "C3"}:
        for field, name in NUTRIENTS[: 1 if level == "C2" else 4]:
            if meal.get(field) is None:
                raise ContextUnavailable("INCOMPLETE_NUTRITION_" + field.upper())
            known.append(CovariateSeries(name, (TimePoint(origin, number(meal[field])),), "g"))
    return ForecastRequest(
        tuple(TimePoint(at, by_time[at]) for at in grid),
        past_covariates=tuple(past),
        known_covariates=tuple(known),
    )


def freeze_request(request):
    def points(values):
        return [{"at": p.timestamp.isoformat(), "value": p.value} for p in values]

    def channels(values):
        return [{"name": s.name, "unit": s.unit, "points": points(s.points)} for s in values]

    return dict(
        schema_version="forecast-input-1",
        history=points(request.target_history),
        past=channels(request.past_covariates),
        known=channels(request.known_covariates),
        frequency_minutes=request.frequency_minutes,
        prediction_length=request.prediction_length,
        quantiles=list(request.quantiles),
    )


def thaw_request(value):
    if (
        set(value)
        != {
            "schema_version",
            "history",
            "past",
            "known",
            "frequency_minutes",
            "prediction_length",
            "quantiles",
        }
        or value["schema_version"] != "forecast-input-1"
    ):
        raise ContextUnavailable("INVALID_FROZEN_INPUT")

    def points(values):
        return tuple(TimePoint(stamp(p["at"]), number(p["value"], minimum=-100000)) for p in values)

    def channels(values):
        return tuple(CovariateSeries(s["name"], points(s["points"]), s["unit"]) for s in values)

    return ForecastRequest(
        points(value["history"]),
        prediction_length=value["prediction_length"],
        frequency_minutes=value["frequency_minutes"],
        quantiles=tuple(value["quantiles"]),
        past_covariates=channels(value["past"]),
        known_covariates=channels(value["known"]),
    )
