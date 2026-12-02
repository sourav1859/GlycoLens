"""Endpoint-specific clocks, quality and non-executable context eligibility."""

from datetime import datetime, timezone, timedelta
import math
from uuid import UUID

from .security import canonical, digest, fail


def provider_envelope(resource, value):
    names = {"egvs": ("egv", "egvs"), "events": ("event", "events"), "dataRange": ("dataRange",)}
    if (
        not isinstance(value, dict)
        or value.get("recordVersion") != "3.0"
        or value.get("recordType") not in names.get(resource, ())
        or not isinstance(value.get("userId"), str)
        or not 1 <= len(value["userId"]) <= 256
    ):
        fail("UNSUPPORTED_PROVIDER_SCHEMA")
    if resource == "dataRange":
        for kind in ("egvs", "events"):
            span = value.get(kind)
            if span is None:
                continue
            if not isinstance(span, dict):
                fail("UNSUPPORTED_PROVIDER_SCHEMA")
            try:
                if timestamp(span["start"]["systemTime"]) > timestamp(span["end"]["systemTime"]):
                    fail("INVALID_SOURCE_RANGE")
            except (KeyError, TypeError):
                fail("UNSUPPORTED_PROVIDER_SCHEMA")
    elif not isinstance(value.get("records"), list):
        fail("UNSUPPORTED_PROVIDER_SCHEMA")
    return value


def timestamp(value):
    try:
        if not isinstance(value, str) or len(value) > 45 or "T" not in value:
            raise ValueError()
        at = datetime.fromisoformat(value.replace("Z", "+00:00"))
        # Only documented provider SYSTEM clocks use this parser. Never displayTime.
        if at.tzinfo is None:
            at = at.replace(tzinfo=timezone.utc)
        return at.astimezone(timezone.utc)
    except (ValueError, TypeError):
        fail("INVALID_SOURCE_TIME")


def normalize(kind, raw):
    try:
        record_id = str(UUID(raw["recordId"]))
        at = timestamp(raw["systemTime"])
        display = raw.get("displayTime")
        if display is not None and (not isinstance(display, str) or len(display) > 45):
            raise ValueError()
        if kind == "egv":
            if raw.get("unit") != "mg/dL":
                fail("UNSUPPORTED_GLUCOSE_UNIT")
            v = raw.get("value")
            if v is not None and (
                isinstance(v, bool) or not isinstance(v, int) or not 39 <= v <= 401
            ):
                raise ValueError()
            status = raw.get("status")
            if status not in (None, "low", "high"):
                raise ValueError()
            if status and (
                (status == "low" and v not in (None, 39))
                or (status == "high" and v not in (None, 401))
            ):
                raise ValueError()
            quality = (
                "missing"
                if v is None
                else "censored_low"
                if v == 39
                else "censored_high"
                if v == 401
                else "exact"
            )
            normalized = dict(
                glucose_mg_dl=v,
                quality=quality,
                unit="mg/dL",
                status=status,
                display_value="Unavailable"
                if v is None
                else "<40"
                if v == 39
                else ">400"
                if v == 401
                else str(v),
                trend=raw.get("trend"),
                display_time=display,
            )
            deleted = False
        elif kind == "event":
            state = raw["eventStatus"]
            if state not in ("created", "updated", "deleted"):
                raise ValueError()
            v = raw.get("value")
            if v is not None:
                if isinstance(v, bool) or not isinstance(v, (int, float, str)):
                    raise ValueError()
                if isinstance(v, str) and len(v) > 64:
                    raise ValueError()
                if raw.get("eventType") in ("insulin", "carbs", "exercise", "bloodGlucose"):
                    if not math.isfinite(float(v)) or float(v) < 0:
                        raise ValueError()
            normalized = dict(
                event_type=raw.get("eventType"),
                subtype=raw.get("eventSubType"),
                value=v,
                unit=raw.get("unit"),
                event_status=state,
                display_time=display,
                coverage="user_entered_incomplete",
            )
            deleted = state == "deleted"
        else:
            raise ValueError()
        if len(canonical(raw).encode()) > 8192:
            fail("PROVIDER_RECORD_TOO_LARGE")
        # Keep documented fields only; no unbounded transport payload/log retention.
        safe_raw = {
            k: v
            for k, v in raw.items()
            if k
            in {
                "recordId",
                "systemTime",
                "displayTime",
                "value",
                "unit",
                "status",
                "trend",
                "trendRate",
                "rateUnit",
                "displayDevice",
                "transmitterGeneration",
                "transmitterGenerationVariant",
                "displayApp",
                "eventType",
                "eventSubType",
                "eventStatus",
                "recordedSystemTime",
                "recordedDisplayTime",
            }
        }
        return dict(
            kind=kind,
            provider_id=record_id,
            recorded_at=at.isoformat(),
            deleted=deleted,
            normalized=normalized,
            raw=safe_raw,
            content_hash=digest(canonical(safe_raw)),
        )
    except (KeyError, ValueError, TypeError, OverflowError):
        fail("INVALID_PROVIDER_RECORD")


def current_records(rows):
    latest = {}
    for r in sorted(rows, key=lambda r: (r.get("imported_at", ""), r.get("version", 0))):
        latest[(r["kind"], r["provider_id"])] = r
    return sorted(
        (r for r in latest.values() if not r["deleted"]),
        key=lambda r: (r["recorded_at"], r["provider_id"]),
    )


def eligibility(rows, origin):
    by_time = {}
    for row in rows:
        if row["kind"] == "egv" and timestamp(row["recorded_at"]) <= origin:
            by_time.setdefault(timestamp(row["recorded_at"]), []).append(row)
    result = {}
    for model, count in (("chronos", 24), ("lightgbm", 288)):
        grid = [origin - timedelta(minutes=5 * i) for i in range(count)]
        usable = sum(
            len(by_time.get(at, [])) == 1 and by_time[at][0]["normalized"]["quality"] == "exact"
            for at in grid
        )
        ready = usable == count
        reasons = ["ADAPTER_NOT_ENABLED", "INSULIN_COVERAGE_UNVERIFIED"]
        if not ready:
            reasons.append("REGULAR_HISTORY_INCOMPLETE")
        if model == "lightgbm":
            reasons.append("NATIVE_FEATURE_TRANSFER_NOT_REVIEWED")
        result[model] = dict(
            history_ready=ready,
            usable_samples=usable,
            required_samples=count,
            executable=False,
            reasons=reasons,
        )
    return result
