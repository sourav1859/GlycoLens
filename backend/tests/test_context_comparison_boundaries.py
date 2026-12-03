"""Plan 26 boundary matrix: authored inputs only, no provider or model calls.

CA-P1-002/003/006/007/009/010, CA-P2-005, CA-P4-004/006.
"""

from copy import deepcopy
from datetime import timedelta
from types import SimpleNamespace
from unittest.mock import patch

import pytest
from fastapi import HTTPException

from backend.app.models.context_comparison import ComparisonSelection
from backend.app.services.inference.context_comparisons import service as s
from backend.app.services.inference.context_comparisons.context import (
    ContextUnavailable,
    build_chronos,
    freeze_request,
)
from backend.tests.test_context_comparison_contexts import authored
from backend.tests.test_context_comparison_contracts import fixture, prepare, result


@pytest.mark.parametrize("level", ["C0", "C1", "C2", "C3"])
@pytest.mark.parametrize("offset", [timedelta(microseconds=1), timedelta(minutes=5)])
def test_future_glucose_and_insulin_canaries_never_enter_inputs(level, offset):
    origin, glucose, insulin, meal = authored()
    expected = build_chronos(level, origin, meal, glucose, insulin)
    glucose.append(dict(glucose[-1], recorded_at=(origin + offset).isoformat(), glucose_mg_dl=599))
    insulin.append(dict(insulin[0], recorded_at=(origin + offset).isoformat(), units=999))
    assert build_chronos(level, origin, meal, glucose, insulin) == expected


@pytest.mark.parametrize("kind", ["glucose", "insulin"])
def test_available_one_microsecond_late_is_excluded(kind):
    origin, glucose, insulin, meal = authored()
    if kind == "glucose":
        glucose[-1]["available_at"] = (origin + timedelta(microseconds=1)).isoformat()
        with pytest.raises(ContextUnavailable, match="INSUFFICIENT"):
            build_chronos("C0", origin, meal, glucose, insulin)
    else:
        insulin[0]["available_at"] = (origin + timedelta(microseconds=1)).isoformat()
        with pytest.raises(ContextUnavailable, match="INSULIN"):
            build_chronos("C1", origin, meal, glucose, insulin)


@pytest.mark.parametrize(
    "mutation", ["duplicate", "jitter", "missing", "censored", "nan", "inf", "boolean", "dexcom"]
)
def test_invalid_virtual_history_cannot_silently_become_a_regular_grid(mutation):
    origin, glucose, insulin, meal = authored()
    if mutation == "duplicate":
        glucose.append(deepcopy(glucose[-1]))
    elif mutation == "missing":
        glucose.pop()
    elif mutation == "jitter":
        glucose[-1]["recorded_at"] = (origin - timedelta(microseconds=1)).isoformat()
    elif mutation == "dexcom":
        glucose[-1]["source"] = "dexcom_sandbox"
    else:
        glucose[-1]["glucose_mg_dl"] = {
            "censored": None,
            "nan": float("nan"),
            "inf": float("inf"),
            "boolean": True,
        }[mutation]
    with pytest.raises(ContextUnavailable):
        build_chronos("C0", origin, meal, glucose, insulin)


@pytest.mark.parametrize(
    "field,value",
    [
        ("source_unit", "mU"),
        ("insulin_kind", ""),
        ("source", "dexcom_sandbox"),
        ("units", -1),
        ("units", True),
    ],
)
def test_unverified_insulin_cannot_enter_recorded_context(field, value):
    origin, glucose, insulin, meal = authored()
    insulin[0][field] = value
    with pytest.raises(ContextUnavailable):
        build_chronos("C1", origin, meal, glucose, insulin)
    assert build_chronos("C0", origin, {}, glucose, insulin).past_covariates == ()


@pytest.mark.parametrize("field", ["carbs_g", "protein_g", "fat_g", "fiber_g"])
def test_unknown_nutrition_is_distinct_from_a_reviewed_zero(field):
    origin, glucose, insulin, meal = authored()
    meal[field] = None
    with pytest.raises(ContextUnavailable, match="INCOMPLETE_NUTRITION"):
        build_chronos("C3", origin, meal, glucose, insulin)
    meal[field] = 0
    request = build_chronos("C3", origin, meal, glucose, insulin)
    assert any(series.points[0].value == 0 for series in request.known_covariates)


@pytest.mark.parametrize(
    "mutation", ["unit", "value", "nutrient", "generation", "timezone", "mask", "profile_hash"]
)
def test_review_digest_binds_units_values_nutrients_generation_and_account_zone(mutation):
    session, body, meals, source, db = fixture()
    origin, glucose, insulin, _ = authored()
    zone = ["America/New_York"]

    def database(session, path, **kwargs):
        if path.startswith("cgm_readings?"):
            return deepcopy(glucose)
        if path.startswith("insulin_events?"):
            return deepcopy(insulin)
        if path.startswith("user_preferences?"):
            return [{"timezone": zone[0]}]
        return db(session, path, **kwargs)

    original_identity = s.identity
    profile_hash = ["authored-profile-v1"]

    def identity(option):
        return dict(original_identity(option), authored_profile_hash=profile_hash[0])

    with (
        patch.object(s, "require_feature"),
        patch.object(s, "database_call", side_effect=database),
        patch.object(s, "identity", side_effect=identity),
    ):
        command = ComparisonSelection.model_validate(body)
        before = s.prepare(session, command)
        if mutation == "unit":
            insulin[0]["source_unit"] = "mU"
        elif mutation == "value":
            glucose[-1]["glucose_mg_dl"] += 1
        elif mutation == "nutrient":
            meals[0]["protein_g"] += 1
        elif mutation == "generation":
            source["metadata"]["generation"] = "authored-next"
        elif mutation == "timezone":
            zone[0] = "America/Los_Angeles"
        elif mutation == "mask":
            insulin[0]["available_at"] = (origin + timedelta(microseconds=1)).isoformat()
        else:
            profile_hash[0] = "authored-profile-v2"
        assert s.prepare(session, command)["digest"] != before["digest"]


@pytest.mark.parametrize("mode", ["dexcom_sandbox", "personal", "unknown"])
def test_comparison_preview_rejects_nonvirtual_sources(mode):
    session, body, _, source, db = fixture()
    source["mode"] = mode
    with patch.object(s, "require_feature"), patch.object(s, "database_call", side_effect=db):
        with pytest.raises(HTTPException) as error:
            s.prepare(session, ComparisonSelection.model_validate(body))
        assert error.value.status_code == 422
        assert error.value.detail == "VIRTUAL_SOURCE_REQUIRED"


@pytest.mark.parametrize(
    "mutation", ["23", "25", "nan", "inf", "crossed", "negative_latency", "nan_latency"]
)
def test_service_rejects_malformed_adapter_outputs_before_storage(mutation):
    variant = prepare()["review"]["variants"][0]
    valid = result(variant)
    low, high, median = [90.0] * 24, [110.0] * 24, [100.0] * 24
    latency = 1.0
    if mutation in {"23", "25"}:
        median = [100.0] * int(mutation)
    elif mutation in {"nan", "inf"}:
        high[-1] = float(mutation)
    elif mutation == "crossed":
        low[-1] = 101
    else:
        latency = -1 if mutation == "negative_latency" else float("nan")
    altered = SimpleNamespace(
        **{
            name: getattr(valid, name)
            for name in (
                "model_id",
                "model_version",
                "context_start",
                "context_end",
                "forecast_timestamps",
                "quantiles",
            )
        },
        median=tuple(median),
        latency_ms=latency,
        quantile_values=lambda q: tuple(low if q == 0.1 else high),
    )
    with pytest.raises(ValueError):
        s.result_value(variant, altered)


@pytest.mark.parametrize("origin", ["2026-03-08T07:00:00+00:00", "2026-11-01T06:00:00+00:00"])
def test_dst_changes_never_change_the_absolute_five_minute_grid(origin):
    from datetime import datetime

    end = datetime.fromisoformat(origin)
    _, glucose, insulin, meal = authored()
    for index, row in enumerate(glucose):
        row["recorded_at"] = (end - timedelta(minutes=5 * (23 - index))).isoformat()
    insulin[0]["recorded_at"] = (end - timedelta(minutes=15)).isoformat()
    request = build_chronos("C3", end, meal, glucose, insulin)
    assert request.forecast_timestamps[-1] - end == timedelta(hours=2)
    assert len(freeze_request(request)["history"]) == 24


@pytest.mark.parametrize(
    "mutation", ["252_samples", "287_samples", "long_gap", "microsecond_jitter"]
)
def test_frozen_native_source_never_borrows_or_interpolates_incomplete_history(mutation):
    from backend.tests.test_lightgbm_context import fixture as native_fixture
    from backend.app.services.inference.tabular_context import build_tabular_request
    from datetime import datetime

    _, meal, cgm, insulin, metadata = native_fixture()
    if mutation == "252_samples":
        cgm = cgm[-252:]
    elif mutation == "287_samples":
        cgm.pop()
    elif mutation == "long_gap":
        del cgm[100:112]
    else:
        cgm[100]["recorded_at"] = (
            datetime.fromisoformat(cgm[100]["recorded_at"]) + timedelta(microseconds=1)
        ).isoformat()
    with pytest.raises(HTTPException):
        build_tabular_request(meal, cgm, insulin, metadata)


@pytest.mark.parametrize("offset", [-30.000001, 30.000001])
def test_dexcom_tolerance_one_microsecond_beyond_is_not_silently_interpolated(offset):
    from backend.tests.test_dexcom_forecast_alignment import authored as readings, CAPTURE
    from backend.app.services.integrations.dexcom.forecast_alignment import prepare_history

    assert not prepare_history(readings(offset), CAPTURE)["history_ready"]


def test_dexcom_age_one_microsecond_beyond_limit_is_not_admitted():
    from backend.tests.test_dexcom_forecast_alignment import authored as readings, ORIGIN
    from backend.app.services.integrations.dexcom.forecast_alignment import prepare_history

    assert (
        "SOURCE_TOO_OLD"
        in prepare_history(readings(), ORIGIN + timedelta(hours=48, microseconds=1))["reasons"]
    )


def test_overlapping_owned_virtual_sessions_are_resolved_by_explicit_source_only():
    from uuid import uuid4

    session, body, _, source, original = fixture()
    other = str(uuid4())
    calls = []

    def database(current, path, **kwargs):
        assert current is session
        calls.append(path)
        rows = original(current, path, **kwargs)
        if path.startswith(("cgm_readings?", "insulin_events?")):
            if f"source_session_id=eq.{source['id']}" not in path:
                return [dict(row, source_session_id=other, glucose_mg_dl=444) for row in rows]
            assert "source=eq.simulation" in path
        return rows

    with patch.object(s, "require_feature"), patch.object(s, "database_call", side_effect=database):
        value = s.prepare(session, ComparisonSelection.model_validate(body))
    c0 = next(v for v in value["review"]["variants"] if v["context"] == "C0")
    assert c0["input"]["history"][-1]["value"] == 120
    assert len([p for p in calls if p.startswith("cgm_readings?")]) == 1


@pytest.mark.parametrize(
    "change,reason", [("session", "MIXED_SOURCE"), ("workspace", "MIXED_WORKSPACE")]
)
def test_mixed_virtual_session_or_workspace_is_rejected_before_glucose_reads(change, reason):
    from uuid import uuid4

    session, body, meals, _, original = fixture()
    if change == "session":
        meals[0]["source_session_id"] = str(uuid4())
    else:
        meals[0]["workspace"] = "personal"
    calls = []

    def database(current, path, **kwargs):
        calls.append(path)
        return original(current, path, **kwargs)

    with patch.object(s, "require_feature"), patch.object(s, "database_call", side_effect=database):
        with pytest.raises(HTTPException) as error:
            s.prepare(session, ComparisonSelection.model_validate(body))
    assert error.value.detail == reason
    assert not any(path.startswith(("cgm_readings?", "insulin_events?")) for path in calls)
