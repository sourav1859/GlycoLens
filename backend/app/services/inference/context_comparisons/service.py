"""Owned virtual research comparisons; no source fallback or outcome scoring."""

from contextlib import suppress
from datetime import timedelta
from decimal import Decimal
import os
from math import isfinite
from urllib.parse import quote
from uuid import UUID, uuid4

from fastapi import HTTPException

from backend.app.db.client import database_call
from backend.app.db.trusted import trusted_call
from backend.app.models.context_comparison import ComparisonSelection
from backend.app.services.inference.application import MODEL_LOCK
from backend.app.services.inference.registry import sandbox_chronos_adapter, resolve_model
from backend.app.services.inference.selections import MEAL_FIELDS, NUTRIENTS
from backend.app.services.inference.tabular_context import PROTOCOL, build_tabular_request
from backend.app.services.integrations.dexcom.forecast_resources import compute_budget
from backend.app.services.integrations.dexcom.security import (
    canonical,
    digest,
    session_id,
    verified_claims,
)
from research.models.adapters.chronos2 import Chronos2ForecastAdapter
from research.models.adapters.context_profiles import withhold_events
from .context import (
    CONTEXTS,
    LEVELS,
    POLICY,
    ContextUnavailable,
    build_chronos,
    freeze_request,
    stamp,
    thaw_request,
)

SCHEMA = "context-comparison-1"
MAX_VARIANTS = 8
LIMITATIONS = [
    "Virtual-patient research; not personal glucose or treatment guidance.",
    "Additional inputs may leave the curve unchanged or worsen accuracy.",
    "Chronos meal-response diagnostic failed; useful meal effects are unproven.",
    "Hypothetical food mapping does not provide matching future glucose truth.",
    "Assumes no unmodelled follow-up meal; not a continuous-day simulation.",
    "Retrospective diagnostic: occurrence time is a proxy when publication time is unknown.",
    "Recorded insulin observations do not establish complete insulin coverage or active insulin.",
]


def fail(code, status=422):
    raise HTTPException(status, code)


def enabled():
    return os.environ.get("GLYCOLENS_CONTEXT_COMPARISON_ENABLED", "false").lower() == "true"


def allowed(session):
    claims = verified_claims(session)
    owners = {
        v.strip()
        for v in os.environ.get("GLYCOLENS_CONTEXT_COMPARISON_USERS", "").split(",")
        if v.strip()
    }
    metadata = claims.get("app_metadata", {})
    metadata = metadata if isinstance(metadata, dict) else {}
    tag = metadata.get("glycolens_disposable_test", "")
    return bool(
        len(owners) <= 2
        and session.user_id in owners
        and claims.get("is_anonymous") is not True
        and metadata.get("synthetic") is True
        and isinstance(tag, str)
        and tag.startswith(("dexcom-sandbox-", "context-comparison-"))
    )


def require_feature(session):
    if not enabled() or not allowed(session) or not store(session, "capabilities").get("enabled"):
        fail("COMPARISON_PILOT_UNAVAILABLE", 403)


def store(session, operation, **value):
    return trusted_call(
        session,
        "rpc/app_context_comparison",
        payload={"p_op": operation, "p_value": {**value, "session_id": session_id(session)}},
    )


def capabilities(session):
    permitted = (
        enabled() and allowed(session) and store(session, "capabilities").get("enabled") is True
    )
    _, diagnostic_blocker = checked_identity("lightgbm_withholding")
    return dict(
        schema_version=SCHEMA,
        enabled=permitted,
        source_kinds=["virtual"],
        contexts=[dict(key=k, label=CONTEXTS[k]) for k in LEVELS],
        models=[
            dict(
                key="chronos",
                label="Chronos · frozen context comparison",
                available=True,
                history_samples=24,
            ),
            dict(
                key="lightgbm_withholding",
                label="LightGBM · frozen event-model diagnostic",
                available=diagnostic_blocker is None,
                reason=diagnostic_blocker,
                history_samples=288,
            ),
            dict(
                key="lightgbm_profiles",
                label="LightGBM · separately trained profiles",
                available=False,
                history_samples=288,
                reason="NO_ADMITTED_CONTEXT_PROFILE_ARTIFACTS",
            ),
        ],
        max_unique_variants=MAX_VARIANTS,
        limitations=LIMITATIONS,
    )


def identity(option):
    if option == "chronos":
        return dict(
            option=option,
            model_id=Chronos2ForecastAdapter.model_id,
            model_version=Chronos2ForecastAdapter.model_version,
            feature_version="recorded_events_v1",
            experiment="frozen_context",
            history_samples=24,
            interval_kind="model_quantiles",
            bundle_sha256=None,
            calibration_sha256=None,
        )
    if option == "lightgbm_profiles":
        raise ContextUnavailable("NO_ADMITTED_CONTEXT_PROFILE_ARTIFACTS")
    if option != "lightgbm_withholding":
        raise ContextUnavailable("UNSUPPORTED_MODEL")
    if os.environ.get("GLYCOLENS_CONTEXT_LIGHTGBM_DIAGNOSTIC", "false").lower() != "true":
        raise ContextUnavailable("FROZEN_LIGHTGBM_DIAGNOSTIC_NOT_ADMITTED")
    ident = dict(resolve_model("lightgbm").identity)
    ident.update(
        option=option,
        experiment="frozen_information_withholding",
        interval_kind="legacy_bands_unvalidated_transfer",
    )
    return ident


def checked_identity(option):
    try:
        return identity(option), None
    except ContextUnavailable as exc:
        return dict(
            option=option,
            experiment="trained_profiles"
            if option == "lightgbm_profiles"
            else "frozen_information_withholding",
        ), str(exc)
    except HTTPException:
        return dict(
            option=option, experiment="frozen_information_withholding"
        ), "VERIFIED_ARTIFACT_UNAVAILABLE"


def totals(meals):
    return {
        n: None
        if any(m.get(n) is None for m in meals)
        else float(sum((Decimal(str(m[n])) for m in meals), Decimal(0)))
        for n in NUTRIENTS
    }


def prepare(session, selection):
    require_feature(session)
    ids = sorted(str(m.meal_id) for m in selection.meals)
    meals = database_call(session, "meals?id=in.(" + ",".join(ids) + ")&select=" + MEAL_FIELDS)
    if len(meals) != len(ids) or {m["id"] for m in meals} != set(ids):
        fail("MEAL_NOT_FOUND", 404)
    expected = {str(m.meal_id): m.expected_revision for m in selection.meals}
    meals = sorted(meals, key=lambda m: m["id"])
    for meal in meals:
        if meal["revision"] != expected[meal["id"]]:
            fail("STALE_MEAL_REVISION", 409)
        if meal["state"] == "cancelled":
            fail("CANCELLED_MEAL")
        if meal["workspace"] != selection.input_workspace:
            fail("MIXED_WORKSPACE")
        if selection.source_policy == "original_simulation" and (
            meal["workspace"] != "simulation"
            or meal["source_session_id"] != str(selection.execution_source_id)
        ):
            fail("MIXED_SOURCE")
    if selection.source_policy == "virtual_scenario" and selection.input_workspace != "personal":
        fail("INVALID_SCENARIO_WORKSPACE")
    sources = database_call(
        session, f"source_sessions?id=eq.{selection.execution_source_id}&select=*"
    )
    if not sources:
        fail("SOURCE_NOT_FOUND", 404)
    source = sources[0]
    if source.get("mode") not in {"simulation", "replay"}:
        fail("VIRTUAL_SOURCE_REQUIRED")
    prefs = database_call(session, "user_preferences?select=timezone&limit=1")
    models = {key: checked_identity(key) for key in sorted(selection.models)}
    groups, variants, contexts = {}, {}, {}
    for ordinal, members in enumerate(
        [meals] if selection.mode == "combined_meal" else [[m] for m in meals]
    ):
        times = {
            stamp(m["consumed_at"] if m["state"] == "logged" else m["recorded_at"]) for m in members
        }
        if selection.source_policy == "original_simulation":
            if len(times) != 1:
                fail("COMBINED_ORIGIN_MISMATCH")
            origin = next(iter(times))
            if selection.origin is not None and stamp(selection.origin) != origin:
                fail("ORIGIN_MISMATCH")
        else:
            origin = stamp(selection.origin or source["clock_at"])
        coverage = source["metadata"].get("inference_context_end")
        if origin.second or origin.microsecond or origin.minute % 5:
            fail("FIVE_MINUTE_ORIGIN_REQUIRED")
        if not coverage or origin > stamp(coverage) or origin > stamp(source["clock_at"]):
            fail("SOURCE_CONTEXT_UNAVAILABLE")
        at = origin.isoformat()
        if at not in contexts:
            # Use an explicit lower bound; a truncated event page must never imply zero.
            earliest = origin - timedelta(hours=24)
            cgm = database_call(
                session,
                f"cgm_readings?source_session_id=eq.{selection.execution_source_id}&source=eq.simulation&recorded_at=gte.{quote(earliest.isoformat(), safe='')}&recorded_at=lte.{quote(at, safe='')}&order=recorded_at,id&limit=601",
            )
            insulin = database_call(
                session,
                f"insulin_events?source_session_id=eq.{selection.execution_source_id}&source=eq.simulation&recorded_at=lte.{quote(at, safe='')}&order=recorded_at,id&limit=601",
            )
            if len(cgm) > 600 or len(insulin) > 600:
                fail("SOURCE_EVENT_LIMIT")
            contexts[at] = (cgm, insulin)
        cgm, insulin = contexts[at]
        nutrition = totals(members)
        group = dict(ordinal=ordinal, origin=at, meals=members, totals=nutrition, variant_keys=[])
        for option, (ident, blocked) in models.items():
            for level in sorted(selection.contexts):
                payload = None
                reason = blocked
                if reason is None:
                    try:
                        if option == "chronos":
                            request = build_chronos(level, origin, nutrition, cgm, insulin)
                        else:
                            if level == "C3":
                                raise ContextUnavailable("C3_UNSUPPORTED_BY_FROZEN_EVENT_WEIGHTS")
                            if source["metadata"].get("scenario") != PROTOCOL:
                                raise ContextUnavailable("PREPARE_REVIEWED_48_HOUR_SOURCE")
                            if level == "C2" and nutrition.get("carbs_g") is None:
                                raise ContextUnavailable("INCOMPLETE_NUTRITION_CARBS_G")
                            # Build only independently verified source events, then deliberately withhold.
                            request = withhold_events(
                                build_tabular_request(
                                    dict(nutrition, recorded_at=at),
                                    cgm,
                                    insulin,
                                    source["metadata"],
                                    context_level=level,
                                ),
                                level,
                            )
                        payload = freeze_request(request)
                    except ContextUnavailable as exc:
                        reason = str(exc)
                    except (HTTPException, ValueError, KeyError, TypeError):
                        reason = "VERIFIED_MODEL_CONTEXT_UNAVAILABLE"
                item = dict(
                    option=option,
                    context=level,
                    context_configuration=CONTEXTS[level],
                    identity=ident,
                    origin=at,
                    input=payload,
                    reason=reason,
                    policy=POLICY,
                    meal_inputs_used=level in {"C2", "C3"},
                    feature_inputs=["glucose"]
                    + (["recorded insulin"] if level != "C0" else [])
                    + (["carbohydrates"] if level in {"C2", "C3"} else [])
                    + (["protein", "fat", "fiber"] if level == "C3" else []),
                )
                key = digest(canonical(item))
                variants.setdefault(key, dict(item, key=key))
                group["variant_keys"].append(key)
        groups[ordinal] = group
    if len(variants) > 80 or sum(v["reason"] is None for v in variants.values()) > MAX_VARIANTS:
        fail("COMPARISON_VARIANT_LIMIT")
    body = selection.model_dump(mode="json")
    body["meals"] = sorted(body["meals"], key=lambda m: m["meal_id"])
    body["contexts"] = sorted(body["contexts"])
    body["models"] = sorted(body["models"])
    review = dict(
        schema_version=SCHEMA,
        availability_policy="known_when_present_else_occurrence_proxy",
        selection=body,
        timezone=prefs[0]["timezone"] if prefs else "UTC",
        source={k: source[k] for k in ("id", "mode", "clock_at", "metadata")},
        groups=list(groups.values()),
        variants=list(variants.values()),
        limitations=LIMITATIONS,
    )
    if len(canonical(review).encode()) > 4 * 1024**2:
        fail("COMPARISON_INPUT_BYTE_LIMIT")
    return dict(review=review, digest=digest(canonical(review)))


def public_preview(value):
    review = value["review"]
    return dict(
        digest=value["digest"],
        schema_version=SCHEMA,
        review={
            **review,
            "source": {k: review["source"][k] for k in ("id", "mode", "clock_at")},
            "variants": [
                {k: v for k, v in variant.items() if k != "input"} for variant in review["variants"]
            ],
        },
    )


def create(session, body):
    selection = ComparisonSelection.model_validate(
        body.model_dump(exclude={"expected_digest", "idempotency_key", "confirmed_research"})
    )
    prepared = prepare(session, selection)
    if body.expected_digest != prepared["digest"]:
        fail("STALE_COMPARISON_REVIEW", 409)
    return store(session, "create", value=prepared, key=str(body.idempotency_key))


def get_request(session, request_id):
    rid = str(UUID(str(request_id)))
    rows = database_call(session, f"context_comparison_requests?id=eq.{rid}&select=*")
    if not rows:
        fail("COMPARISON_NOT_FOUND", 404)
    variants = database_call(
        session, f"context_comparison_variants?request_id=eq.{rid}&select=*&order=id"
    )
    groups = database_call(
        session, f"context_comparison_groups?request_id=eq.{rid}&select=*&order=ordinal"
    )
    links = database_call(
        session, f"context_comparison_group_variants?request_id=eq.{rid}&select=*"
    )
    return dict(**rows[0], variants=variants, groups=groups, links=links)


def result_value(variant, result):
    request = thaw_request(variant["input"])
    ident = variant["identity"]
    if (
        result.model_id != ident["model_id"]
        or result.model_version != ident["model_version"]
        or result.context_start != request.context_start
        or result.context_end != request.context_end
        or result.forecast_timestamps != request.forecast_timestamps
        or tuple(q.level for q in result.quantiles) != (0.1, 0.5, 0.9)
    ):
        raise ValueError("INVALID_COMPARISON_RESULT")
    if any(not 0 < v <= 1000 for v in result.median):
        raise ValueError("INVALID_MODEL_MEDIAN")
    low, high = result.quantile_values(0.1), result.quantile_values(0.9)
    if (
        len(low) != 24
        or len(high) != 24
        or len(result.median) != 24
        or not isfinite(result.latency_ms)
        or result.latency_ms < 0
    ):
        raise ValueError("INVALID_MODEL_OUTPUT_SHAPE")
    if any(
        not all(isfinite(v) for v in values) or not values[0] <= values[1] <= values[2]
        for values in zip(low, result.median, high)
    ):
        raise ValueError("INVALID_MODEL_INTERVAL")
    return dict(
        schema_version=SCHEMA,
        model_identity=ident,
        context=variant["context"],
        origin=variant["origin"],
        context_configuration=variant["context_configuration"],
        meal_inputs_used=variant["meal_inputs_used"],
        interval_kind=ident["interval_kind"],
        unit="mg/dL",
        history=variant["input"]["history"],
        forecast=[
            dict(
                minute=(i + 1) * 5,
                q10_mg_dl=result.quantile_values(0.1)[i],
                q50_mg_dl=result.median[i],
                q90_mg_dl=result.quantile_values(0.9)[i],
            )
            for i in range(24)
        ],
        latency_ms=result.latency_ms,
        accuracy_status="NO_MATCHED_OUTCOME",
        limitations=LIMITATIONS,
    )


def execute_next(session, request_id):
    require_feature(session)
    if not MODEL_LOCK.acquire(blocking=False):
        fail("MODEL_BUSY_RECONCILE_STATUS", 429)
    attempt = str(uuid4())
    claimed = None
    try:
        claimed = store(session, "claim", request_id=str(request_id), attempt=attempt)
        if not claimed.get("claimed"):
            return get_request(session, request_id)
        variant = claimed["variant"]
        ident = identity(variant["option"])
        if ident != variant["identity"]:
            fail("MODEL_IDENTITY_CHANGED", 409)
        with compute_budget():
            adapter = (
                sandbox_chronos_adapter()
                if variant["option"] == "chronos"
                else resolve_model("lightgbm")
            )
            response = result_value(variant, adapter.predict(thaw_request(variant["input"])))
        require_feature(session)
        if identity(variant["option"]) != ident:
            fail("MODEL_IDENTITY_CHANGED", 409)
        store(
            session,
            "finish",
            request_id=str(request_id),
            variant_id=claimed["variant_id"],
            attempt=attempt,
            response=response,
        )
        return get_request(session, request_id)
    except Exception as exc:
        if claimed and claimed.get("claimed"):
            with suppress(Exception):
                store(
                    session,
                    "fail",
                    request_id=str(request_id),
                    variant_id=claimed["variant_id"],
                    attempt=attempt,
                    final=isinstance(exc, (ValueError, ContextUnavailable))
                    or isinstance(exc, HTTPException)
                    and exc.status_code in {403, 409, 422},
                )
        if isinstance(exc, HTTPException):
            raise
        fail("MODEL_EXECUTION_FAILED_RECONCILE_STATUS", 503)
    finally:
        MODEL_LOCK.release()
