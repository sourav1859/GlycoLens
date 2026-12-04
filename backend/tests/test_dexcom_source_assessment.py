"""Authored retrospective assessment oracles; never provider or clinical captures."""

from copy import deepcopy
from datetime import timedelta
from unittest.mock import Mock
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient

from backend.app.db.client import user_session
from backend.app.main import app
from backend.app.services.integrations.dexcom import source_assessment as a
from backend.tests.test_dexcom_forecast_alignment import authored, ORIGIN, CAPTURE
from backend.tests import test_dexcom_forecasting as fixture_forecasting
from backend.tests import test_dexcom_flow as fixture_flow
from backend.app.services.integrations.dexcom.security import PREFIX

scenario = fixture_forecasting.scenario
configured = fixture_flow.configured

OWNER, CONNECTION = str(uuid4()), str(uuid4())


def scoped(rows=None):
    return [dict(r, user_id=OWNER, connection_id=CONNECTION) for r in (rows or authored())]


def event(minutes=0, *, event_type="insulin", subtype="fastActing", unit="units", value=2):
    return dict(
        id=str(uuid4()),
        user_id=OWNER,
        connection_id=CONNECTION,
        kind="event",
        provider_id=str(uuid4()),
        version=1,
        deleted=False,
        content_hash="authored-event",
        recorded_at=(ORIGIN + timedelta(minutes=minutes)).isoformat(),
        imported_at=CAPTURE.isoformat(),
        first_seen_at=CAPTURE.isoformat(),
        normalized=dict(
            event_type=event_type,
            subtype=subtype,
            unit=unit,
            value=value,
            coverage="user_entered_incomplete",
        ),
    )


def assess(rows):
    return a.assess_records(
        rows, owner=OWNER, connection_id=CONNECTION, captured_at=CAPTURE, connection_state="active"
    )


def test_delayed_import_is_explicitly_retrospective_and_never_admits_execution():
    rows = scoped() + [
        event(-5),
        event(-300, subtype="longActing"),
        event(0, event_type="carbs", unit="grams", value=0),
    ]
    before = deepcopy(rows)
    result = assess(rows)
    assert result["origin"] == ORIGIN.isoformat()
    assert result["captured_at"] == CAPTURE.isoformat()
    assert result["retrospective"] and result["assessment_only"]
    assert result["events"]["insulin_2h"] == 1
    assert result["events"]["insulin_6h"] == 2
    assert result["events"]["carbs_2h"] == 1
    assert not result["basal_delivery_stream_verified"]
    assert all(not c["executable"] for c in result["contexts"])
    assert "INSULIN_COVERAGE_UNVERIFIED" in result["contexts"][0]["reasons"]
    assert rows == before


@pytest.mark.parametrize("field", ["imported_at", "first_seen_at"])
def test_not_yet_available_records_and_events_after_source_origin_are_excluded(field):
    late = event(-5)
    late[field] = (CAPTURE + timedelta(seconds=1)).isoformat()
    future = event(5)
    result = assess(scoped() + [late, future])
    assert result["events"]["insulin_6h"] == 0
    assert result["excluded"]["not_available_at_capture"] == 1
    assert result["excluded"]["after_source_origin"] == 1


@pytest.mark.parametrize(
    "mutation", ["owner", "connection", "deleted", "nan", "bool", "rate", "subtype", "naive"]
)
def test_foreign_deleted_invalid_or_wrong_unit_events_do_not_count(mutation):
    row = event(-5)
    if mutation == "owner":
        row["user_id"] = str(uuid4())
    if mutation == "connection":
        row["connection_id"] = str(uuid4())
    if mutation == "deleted":
        row["deleted"] = True
    if mutation == "nan":
        row["normalized"]["value"] = float("nan")
    if mutation == "bool":
        row["normalized"]["value"] = True
    if mutation == "rate":
        row["normalized"]["unit"] = "U/h"
    if mutation == "subtype":
        row["normalized"]["subtype"] = "unknown"
    if mutation == "naive":
        row["recorded_at"] = "2026-10-12T18:55:00"
    result = assess(scoped() + [row])
    assert result["events"]["insulin_6h"] == 0
    assert not result["insulin_coverage_verified"]


def test_versions_are_resolved_before_origin_cutoff_and_deletes_do_not_resurrect():
    first = event(-5)
    moved = dict(
        first,
        version=2,
        recorded_at=(ORIGIN + timedelta(minutes=5)).isoformat(),
        content_hash="changed",
    )
    assert assess(scoped() + [first, moved])["events"]["insulin_6h"] == 0
    assert (
        assess(scoped() + [first, dict(first, version=2, deleted=True)])["events"]["insulin_6h"]
        == 0
    )
    conflict = dict(first, content_hash="conflict")
    assert assess(scoped() + [first, conflict])["excluded"]["identity_conflict"] == 1


def test_window_edges_and_canonical_dose_units_do_not_create_basal_rates():
    observations, _ = a.adapt_records(
        scoped()
        + [event(-120, value=0), event(-360), event(-361), event(-5, subtype="longActing")],
        owner=OWNER,
        connection_id=CONNECTION,
        captured_at=CAPTURE,
    )
    doses = [r for r in observations if r["kind"] == "event"]
    assert all(r["canonical_unit"] == "U" for r in doses)
    assert {r["normalized"]["subtype"] for r in doses} == {"fastActing", "longActing"}
    result = assess(scoped() + [event(-120, value=0), event(-360), event(-361)])
    assert result["events"]["insulin_2h"] == 1
    assert result["events"]["insulin_6h"] == 2
    assert not result["basal_delivery_stream_verified"]


def test_missing_glucose_and_full_native_history_are_distinct():
    empty = a.assess_records(
        [], owner=OWNER, connection_id=CONNECTION, captured_at=CAPTURE, connection_state="none"
    )
    assert empty["origin"] is None and not empty["histories"]["chronos"]["ready"]
    result = assess(scoped())
    assert result["histories"]["chronos"]["ready"]
    assert result["histories"]["native_lightgbm"]["usable_samples"] == 24
    assert not result["histories"]["native_lightgbm"]["ready"]
    assert not result["frozen_lightgbm_C3_supported"]
    assert "SOURCE_MATCHED_FULL_NUTRITION_UNAVAILABLE" in result["contexts"][2]["reasons"]


def test_api_is_owner_scoped_read_only_and_does_not_load_or_execute_models(scenario, monkeypatch):
    from backend.app.services.integrations.dexcom import forecasting as f

    data = [
        dict(r, user_id=scenario.session.user_id, connection_id=scenario.source["id"])
        for r in scenario.records
    ]
    monkeypatch.setattr(a.service, "rows", Mock(return_value=data))
    monkeypatch.setattr(f, "loader_available", Mock(side_effect=AssertionError("no model load")))
    app.dependency_overrides[user_session] = lambda: scenario.session
    try:
        response = TestClient(app).get(PREFIX + "/context-readiness")
        assert response.status_code == 200, response.text
        value = response.json()
        assert value["histories"]["chronos"]["ready"]
        assert all(not c["executable"] for c in value["contexts"])
        a.service.rows.assert_called_once_with(scenario.session, scenario.source["id"])
        scenario.store.assert_not_called()
        assert "provider_id" not in response.text and "user_id" not in response.text
        assert "content_hash" not in response.text and "normalized" not in response.text
        assert response.headers["cache-control"] == "private, no-store"
    finally:
        app.dependency_overrides.clear()


def test_api_requires_tag_and_allowlist_before_reading(configured, monkeypatch):
    monkeypatch.setattr(a.service, "rows", Mock(side_effect=AssertionError("no data read")))
    app.dependency_overrides[user_session] = lambda: configured
    try:
        client = TestClient(app)
        assert client.get(PREFIX + "/context-readiness").status_code == 403
        monkeypatch.setenv("GLYCOLENS_DEXCOM_TEST_USERS", str(uuid4()))
        assert client.get(PREFIX + "/context-readiness").status_code == 403
        a.service.rows.assert_not_called()
    finally:
        app.dependency_overrides.clear()


def test_readiness_requires_an_authenticated_session():
    assert TestClient(app).get(PREFIX + "/context-readiness").status_code == 401


def test_changed_connection_during_read_fails_closed(scenario, monkeypatch):
    changed = dict(scenario.source, revision=2)
    monkeypatch.setattr(a.service, "connection", Mock(side_effect=[scenario.source, changed]))
    app.dependency_overrides[user_session] = lambda: scenario.session
    try:
        response = TestClient(app).get(PREFIX + "/context-readiness")
        assert response.status_code == 409
        assert response.json()["detail"] == "SOURCE_CHANGED_RECHECK_READINESS"
    finally:
        app.dependency_overrides.clear()


def test_full_native_grid_is_only_history_evidence_and_stale_origin_blocks_both():
    rows = scoped()
    for i in range(24, 288):
        rows.append(
            dict(
                rows[0],
                id=str(uuid4()),
                provider_id=str(uuid4()),
                recorded_at=(ORIGIN - timedelta(minutes=5 * i)).isoformat(),
            )
        )
    result = assess(rows)
    assert result["histories"]["native_lightgbm"]["ready"]
    assert all(not c["executable"] for c in result["contexts"])
    result = a.assess_records(
        rows,
        owner=OWNER,
        connection_id=CONNECTION,
        captured_at=ORIGIN + timedelta(hours=48, seconds=1),
        connection_state="active",
    )
    assert all(not h["ready"] for h in result["histories"].values())
    assert all("SOURCE_TOO_OLD" in c["reasons"] for c in result["contexts"])


def test_response_contract_rejects_executable_contexts():
    from backend.app.models.dexcom_readiness import ContextReadiness
    from pydantic import ValidationError

    result = assess(scoped())
    result["contexts"][0]["executable"] = True
    with pytest.raises(ValidationError):
        ContextReadiness.model_validate(result)


@pytest.mark.parametrize("offset,expected", [(30, 24), (30.001, 23)])
def test_native_readiness_preserves_tolerance_and_conflicts(offset, expected):
    rows = scoped()
    rows[0]["recorded_at"] = (
        ORIGIN - timedelta(minutes=115) + timedelta(seconds=offset)
    ).isoformat()
    assert assess(rows)["histories"]["native_lightgbm"]["usable_samples"] == expected
    duplicate = dict(rows[2], id=str(uuid4()), provider_id=str(uuid4()))
    assert (
        assess(rows + [duplicate])["histories"]["native_lightgbm"]["usable_samples"] == expected - 1
    )


def test_empty_connection_returns_blockers_without_querying_records(scenario, monkeypatch):
    monkeypatch.setattr(a.service, "connection", lambda s: None)
    monkeypatch.setattr(a.service, "rows", Mock(side_effect=AssertionError("no source")))
    value = a.readiness(scenario.session)
    assert value["connection_state"] == "none" and value["origin"] is None
    assert all("ACTIVE_CONNECTION_REQUIRED" in c["reasons"] for c in value["contexts"])
    a.service.rows.assert_not_called()
