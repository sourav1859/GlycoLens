"""Owner-scoped retrospective observation adapter, never a model input adapter.

Source occurrence is bounded by the latest eligible glucose origin; availability
is bounded by capture. Delayed imports do not become prospective observations.
No missing dose/rate/nutrient is filled, and no assessment admits execution.
"""

from datetime import datetime
import math

from fastapi import HTTPException

from . import service
from .forecast_alignment import prepare_history, TOLERANCE_SECONDS, MAX_SOURCE_AGE_SECONDS
from .forecasting import tagged
from .normalization import timestamp
from .security import fail, require_owner

TIMING_POLICY = "dexcom_source_origin_capture_cutoff_v1"


def adapt_records(records, *, owner, connection_id, captured_at):
    """Keep source identity/times internally; public responses expose only counts.

    Resolve available revisions before the occurrence cutoff so a moved/deleted
    newer event cannot resurrect an old dose. Conflicting identities fail closed.
    Long-acting insulin remains a dose in U, never a basal delivery rate in U/h.
    """
    if captured_at.tzinfo is None:
        fail("INVALID_CAPTURE_TIME")
    if len(records) > 3000:
        fail("RECORD_RETENTION_LIMIT", 429)
    excluded = dict(
        foreign_scope=0,
        invalid_record=0,
        not_available_at_capture=0,
        identity_conflict=0,
        after_source_origin=0,
    )
    revisions, conflicts = {}, set()
    for row in records:
        if row.get("user_id") != owner or row.get("connection_id") != connection_id:
            excluded["foreign_scope"] += 1
            continue
        try:
            if any(
                datetime.fromisoformat(str(row[k]).replace("Z", "+00:00")).utcoffset() is None
                for k in ("recorded_at", "imported_at", "first_seen_at")
            ):
                raise ValueError()
            at, imported, first_seen = (
                timestamp(row[k]) for k in ("recorded_at", "imported_at", "first_seen_at")
            )
            if (
                row["kind"] not in {"egv", "event"}
                or not isinstance(row["provider_id"], str)
                or not row["provider_id"]
                or type(row["version"]) is not int
                or row["version"] < 1
                or not isinstance(row["id"], str)
                or not row["id"]
                or not isinstance(row["content_hash"], str)
                or not row["content_hash"]
                or type(row["deleted"]) is not bool
                or not isinstance(row["normalized"], dict)
            ):
                raise ValueError()
        except (KeyError, TypeError, ValueError, HTTPException):
            excluded["invalid_record"] += 1
            continue
        if imported > captured_at or first_seen > captured_at:
            excluded["not_available_at_capture"] += 1
            continue
        if first_seen > imported:
            excluded["invalid_record"] += 1
            continue
        key = (row["kind"], row["provider_id"])
        identity = (*key, row["version"])
        previous = revisions.get(identity)
        if previous and any(
            previous[k] != row[k]
            for k in ("id", "content_hash", "recorded_at", "deleted", "normalized")
        ):
            conflicts.add(key)
        revisions[identity] = dict(row)
    excluded["identity_conflict"] = len(conflicts)
    latest = {}
    for identity, row in sorted(revisions.items(), key=lambda item: item[0][2]):
        if identity[:2] not in conflicts:
            latest[identity[:2]] = row
    observations = []
    for row in latest.values():
        if row["deleted"]:
            continue
        if row["kind"] == "event":
            n = row["normalized"]
            value = n.get("value")
            insulin = (
                n.get("event_type") == "insulin"
                and n.get("unit") == "units"
                and n.get("subtype") in {"fastActing", "longActing"}
            )
            carbs = n.get("event_type") == "carbs" and n.get("unit") == "grams"
            if not (insulin or carbs):
                # Other provider event kinds do not provide model dose/nutrition inputs.
                continue
            if type(value) not in (int, float) or not math.isfinite(value) or value < 0:
                excluded["invalid_record"] += 1
                continue
            row["canonical_unit"] = "U" if insulin else "g"
        observations.append(row)
    return observations, excluded


def _native_history_count(rows, origin):
    if origin is None:
        return 0
    slots = {}
    for row in rows:
        if row["kind"] != "egv":
            continue
        seconds = (origin - timestamp(row["recorded_at"])).total_seconds()
        index = round(seconds / 300)
        if seconds >= 0 and 0 <= index < 288 and abs(seconds - index * 300) <= TOLERANCE_SECONDS:
            slots.setdefault(index, []).append(row)
    used, count = set(), 0
    for candidates in slots.values():
        if len(candidates) != 1:
            continue
        row = candidates[0]
        n, identity = row["normalized"], (row["provider_id"], row["version"])
        v = n.get("glucose_mg_dl")
        if (
            identity not in used
            and n.get("quality") == "exact"
            and n.get("unit") == "mg/dL"
            and type(v) in (int, float)
            and math.isfinite(v)
            and 40 <= v <= 400
        ):
            count += 1
            used.add(identity)
    return count


def assess_records(records, *, owner, connection_id, captured_at, connection_state):
    observations, excluded = adapt_records(
        records, owner=owner, connection_id=connection_id, captured_at=captured_at
    )
    history = prepare_history(observations, captured_at)
    origin = timestamp(history["origin"]) if history["origin"] else None
    counts = dict(
        insulin_2h=0, insulin_6h=0, carbs_2h=0, carbs_6h=0, fast_acting_6h=0, long_acting_6h=0
    )
    labels = set()
    for row in observations:
        if row["kind"] != "event":
            continue
        at = timestamp(row["recorded_at"])
        if origin is None or at > origin:
            excluded["after_source_origin"] += 1
            continue
        minutes = (origin - at).total_seconds() / 60
        if minutes > 360:
            continue
        # Imported provider events are user-entered; self-declared coverage is not evidence.
        labels.add("user_entered_incomplete")
        kind = row["normalized"]["event_type"]
        counts[kind + "_6h"] += 1
        if minutes <= 120:
            counts[kind + "_2h"] += 1
        if kind == "insulin":
            subtype = row["normalized"]["subtype"]
            counts["fast_acting_6h" if subtype == "fastActing" else "long_acting_6h"] += 1
    native_count = _native_history_count(observations, origin)
    common = [] if connection_state == "active" else ["ACTIVE_CONNECTION_REQUIRED"]
    if origin is None:
        common.append("NO_EXACT_SOURCE")
    if history["lag_seconds"] is not None and history["lag_seconds"] > MAX_SOURCE_AGE_SECONDS:
        common.append("SOURCE_TOO_OLD")
    contexts = []
    for level in ("C1", "C2", "C3"):
        reasons = common + [
            "INSULIN_COVERAGE_UNVERIFIED",
            "BASAL_DELIVERY_STREAM_UNVERIFIED",
            "SOURCE_SPECIFIC_MODEL_ADAPTER_NOT_ADMITTED",
        ]
        if level in {"C2", "C3"}:
            reasons += ["SOURCE_MATCHED_MEAL_CONTEXT_UNVERIFIED"]
            if not counts["carbs_6h"]:
                reasons.append("NO_IMPORTED_CARBOHYDRATE_EVENTS")
        if level == "C3":
            reasons += [
                "SOURCE_MATCHED_FULL_NUTRITION_UNAVAILABLE",
                "FROZEN_LIGHTGBM_C3_UNSUPPORTED",
            ]
        contexts.append(dict(level=level, executable=False, reasons=reasons))
    native_reasons = common + ([] if native_count == 288 else ["REGULAR_HISTORY_INCOMPLETE"])
    return dict(
        schema_version="dexcom_context_readiness_2",
        assessment_only=True,
        executable=False,
        retrospective=True,
        timing_policy=TIMING_POLICY,
        connection_state=connection_state,
        origin=history["origin"],
        captured_at=captured_at.isoformat(),
        source_age_seconds=history["lag_seconds"],
        histories=dict(
            chronos=dict(
                usable_samples=history["usable_samples"],
                required_samples=24,
                ready=history["history_ready"] and not common,
                reasons=sorted(set(history["reasons"] + common)),
            ),
            native_lightgbm=dict(
                usable_samples=native_count,
                required_samples=288,
                ready=not native_reasons,
                reasons=native_reasons,
            ),
        ),
        events=counts,
        excluded=excluded,
        coverage_labels=sorted(labels),
        insulin_coverage_verified=False,
        basal_delivery_stream_verified=False,
        source_meal_link_verified=False,
        native_lightgbm_transfer_reviewed=False,
        frozen_lightgbm_C3_supported=False,
        contexts=contexts,
    )


def readiness(session):
    require_owner(session)
    if not tagged(session):
        fail("TAGGED_TEST_ACCOUNT_REQUIRED", 403)
    captured = service.now()
    connection = service.connection(session)
    records = service.rows(session, connection["id"]) if connection else []
    # An in-flight sync/reconnect must not combine rows with another source revision.
    current = service.connection(session)

    def identity(c):
        return tuple(c.get(k) for k in ("id", "generation", "revision", "state")) if c else None

    if identity(connection) != identity(current):
        fail("SOURCE_CHANGED_RECHECK_READINESS", 409)
    return assess_records(
        records,
        owner=session.user_id,
        connection_id=connection["id"] if connection else None,
        captured_at=captured,
        connection_state=connection["state"] if connection else "none",
    )
