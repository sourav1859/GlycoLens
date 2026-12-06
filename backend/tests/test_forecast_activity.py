"""Authored read-model oracles independent of inference and provider services."""

import json
import re
from datetime import datetime, timedelta, timezone
from urllib.parse import unquote
from uuid import UUID

import pytest
from fastapi import HTTPException
from fastapi.testclient import TestClient
from backend.app.db.client import UserSession, user_session
from backend.app.main import app
from backend.app.models.forecast_activity import ActivityPage
from backend.app.services.inference import activity as s

OWNER = UserSession("authored-not-a-token", "owner-a")
AT = "2026-12-06T17:00:00+00:00"


def uid(i):
    return str(UUID(int=i + 1))


def meal():
    return dict(
        id=uid(900),
        name="Lunch",
        workspace="personal",
        revision=2,
        nutrition_provenance=dict(
            catalog_snapshots=[
                dict(
                    entry=dict(name="Chicken a La Impress Me", instructions="PRIVATE LARGE TEXT"),
                    amount=1,
                    unit="servings",
                )
            ],
            food_snapshots=[],
        ),
    )


def row(kind, i, at=AT):
    value = dict(id=uid(i), created_at=at)
    if kind == "forecast":
        return dict(
            value,
            forecast_origin="2026-01-02T12:00:00Z",
            meal=meal(),
            model_id="amazon/chronos-2",
            context_config="C3",
        )
    return dict(
        value,
        state="SUCCEEDED",
        groups=[dict(origin="2026-01-02T12:00:00Z", meals=[meal()])],
        selection=dict(mode="combined_meal", input_workspace="personal", model_key="chronos"),
        model=dict(option="chronos_dexcom_trend_v1", model_id="amazon/chronos-2"),
    )


@pytest.fixture
def storage(monkeypatch):
    records = {kind: [] for kind in s.KINDS}
    calls = []

    def read(session, path):
        assert session is OWNER
        calls.append(path)
        table = path.split("?")[0]
        if table in {"forecast_request_groups", "context_comparison_variants"}:
            ids = re.search(r"request_id=in\.\(([^)]+)\)", path).group(1).split(",")
            if table == "forecast_request_groups":
                return [
                    dict(
                        request_id=rid,
                        origin="2026-01-02T12:00:00Z",
                        state="SUCCEEDED",
                        meals=[meal()],
                        model=dict(option="chronos"),
                    )
                    for rid in ids
                ]
            return [
                dict(
                    request_id=rid,
                    state="SUCCEEDED",
                    definition=dict(
                        option="chronos",
                        context="C0",
                        identity=dict(model_id="amazon/chronos-2", model_version="authored-v1"),
                    ),
                )
                for rid in ids
            ]
        family = next(k for k, (name, _) in s.TABLES.items() if name == table)
        result = records[family]
        decoded = unquote(path)
        match = re.search(r"created_at=(lt|lte)\.([^&]+)", decoded)
        if match:
            at = s.timestamp(match.group(2))
            result = [
                r
                for r in result
                if s.timestamp(r["created_at"]) < at
                or match.group(1) == "lte"
                and s.timestamp(r["created_at"]) == at
            ]
        match = re.search(
            r"or=\(created_at.lt.([^,]+),and\(created_at.eq.[^,]+,id.lt.([^)]+)\)\)", decoded
        )
        if match:
            at, rid = s.timestamp(match.group(1)), match.group(2)
            result = [r for r in result if (s.timestamp(r["created_at"]), r["id"]) < (at, rid)]
        return sorted(result, key=lambda r: (s.timestamp(r["created_at"]), r["id"]), reverse=True)[
            :21
        ]

    monkeypatch.setattr(s, "database_call", read)
    return records, calls


def test_frozen_recipe_title_amount_and_unknown_legacy():
    saved = s.summarize("forecast", row("forecast", 1))
    assert saved["meals"][0] == dict(
        name="Lunch",
        revision=2,
        items=[dict(name="Chicken a La Impress Me", amount=1, unit="servings")],
        more_items=0,
    )
    assert "PRIVATE" not in json.dumps(saved)
    assert s.summarize("forecast", dict(id=uid(2), created_at=AT))["meals"] == []


def test_comparison_projection_uses_frozen_child_rows_not_removed_review_fields(storage):
    records, calls = storage
    saved = row("comparison", 1)
    saved["variants"] = [
        dict(
            state="SUCCEEDED",
            definition=dict(
                option="chronos", context="C0", identity=dict(model_id="amazon/chronos-2")
            ),
        )
    ]
    records["comparison"] = [saved]
    page = s.activity_page(OWNER, kind="comparison")
    assert "groups:context_comparison_groups(" in calls[0]
    assert "variants:context_comparison_variants(" in calls[0]
    assert "groups:review->groups" not in calls[0]
    assert page["activities"][0]["meals"][0]["items"][0]["name"] == "Chicken a La Impress Me"
    assert page["activities"][0]["models"][0]["context"] == "C0"


def test_customized_product_manual_and_zero_are_not_recomputed():
    m = meal()
    m["nutrition_provenance"] = dict(
        customization_snapshots=[
            dict(parent_entry=dict(name="Frozen parent"), consumed_servings=0)
        ],
        food_snapshots=[dict(name="Provider food", grams=12.5)],
    )
    actual = s.meal_summary(m)
    assert actual["items"] == [
        dict(name="Frozen parent (customized)", amount=0, unit="servings"),
        dict(name="Provider food", amount=12.5, unit="g"),
    ]


def test_shared_variants_do_not_hide_a_second_model_in_history():
    variants = [
        dict(
            state="SUCCEEDED",
            definition=dict(
                option="chronos", context="C0", identity=dict(model_id="amazon/chronos-2")
            ),
        )
        for _ in range(12)
    ]
    variants.append(
        dict(
            state="BLOCKED",
            definition=dict(
                option="lightgbm_withholding", context="C3", identity=dict(model_id="lightgbm")
            ),
        )
    )
    result = s.summarize("comparison", row("comparison", 1), variants=variants)
    assert {(m["option"], m["context"]) for m in result["models"]} == {
        ("chronos", "C0"),
        ("lightgbm_withholding", "C3"),
    }
    assert result["completed"] == 12 and result["blocked"] == 1 and result["total"] == 13


def test_all_families_equal_timestamp_cursor_no_gaps_duplicates(storage):
    records, calls = storage
    expected = []
    for family in s.KINDS:
        records[family] = [row(family, i) for i in range(13)]
        expected.extend((AT, family, uid(i)) for i in range(13))
    seen, cursor = [], None
    while True:
        page = s.activity_page(OWNER, cursor=cursor)
        ActivityPage.model_validate(page)
        seen.extend((r["created_at"], r["kind"], r["id"]) for r in page["activities"])
        if not page["has_more"]:
            break
        cursor = page["next_cursor"]
    assert seen == sorted(expected, reverse=True)
    assert len(seen) == len(set(seen)) == 52
    assert all("request_group_id=is.null" in p for p in calls if p.startswith("forecasts?"))


def test_filter_precedes_limit_and_scans_additional_native_page(storage):
    records, calls = storage
    records["dexcom"] = [
        row(
            "dexcom",
            i,
            (datetime(2026, 12, 6, tzinfo=timezone.utc) - timedelta(minutes=i)).isoformat(),
        )
        for i in range(45)
    ]
    for r in records["dexcom"][:25]:
        r["state"] = "READY"
    page = s.activity_page(OWNER, source="dexcom", state="SUCCEEDED")
    assert len(page["activities"]) == 20 and not page["has_more"]
    assert len(calls) == 3


@pytest.mark.parametrize(
    "change", [dict(kind="forecast"), dict(source="dexcom"), dict(model="lightgbm")]
)
def test_cursor_binds_owner_and_filters(storage, change):
    records, _ = storage
    records["forecast"] = [row("forecast", i) for i in range(22)]
    cursor = s.activity_page(OWNER)["next_cursor"]
    with pytest.raises(HTTPException) as error:
        s.activity_page(OWNER, cursor=cursor, **change)
    assert error.value.status_code == 422
    with pytest.raises(HTTPException):
        s.activity_page(UserSession("other", "owner-b"), cursor=cursor)


@pytest.mark.parametrize("cursor", ["bad", "e30", "!!!!", "W10"])
def test_malformed_cursors_are_bounded_validation_errors(cursor):
    with pytest.raises(HTTPException) as error:
        s.activity_page(OWNER, cursor=cursor)
    assert error.value.status_code == 422


def test_model_filter_and_dexcom_no_meal_effect(storage):
    records, _ = storage
    records["dexcom"] = [row("dexcom", 1)]
    page = s.activity_page(OWNER, source="dexcom", model="chronos")
    assert page["activities"][0]["meal_inputs_used"] is False
    assert s.activity_page(OWNER, model="lightgbm")["activities"] == []


def test_newer_insert_does_not_shift_a_saved_history_cursor(storage):
    records, _ = storage
    records["forecast"] = [row("forecast", i) for i in range(45)]
    first = s.activity_page(OWNER, kind="forecast")
    records["forecast"].append(row("forecast", 100, "2026-12-07T17:00:00Z"))
    second = s.activity_page(OWNER, kind="forecast", cursor=first["next_cursor"])
    third = s.activity_page(OWNER, kind="forecast", cursor=second["next_cursor"])
    ids = [r["id"] for p in (first, second, third) for r in p["activities"]]
    assert ids == sorted((uid(i) for i in range(45)), reverse=True)
    assert uid(100) not in ids and not third["has_more"]


def test_family_failure_never_silently_returns_incomplete_history(monkeypatch):
    def fail(*args):
        raise HTTPException(503, "Application database is unavailable")

    monkeypatch.setattr(s, "database_call", fail)
    with pytest.raises(HTTPException):
        s.activity_page(OWNER)


def test_unfiltered_page_query_and_output_budget(storage):
    records, calls = storage
    for family in s.KINDS:
        records[family] = [row(family, i) for i in range(10)]
    page = s.activity_page(OWNER)
    assert len(calls) <= 8
    assert len(json.dumps(page).encode()) < 128 * 1024
    assert all("history" not in path and "response" not in path for path in calls)


def test_route_owner_dependency_private_cache_and_strict_filters(storage):
    app.dependency_overrides[user_session] = lambda: OWNER
    try:
        with TestClient(app) as client:
            response = client.get("/api/v1/forecast-activity")
            assert response.status_code == 200
            assert response.headers["cache-control"] == "private, no-store"
            assert client.get("/api/v1/forecast-activity?model=arbitrary").status_code == 422
    finally:
        app.dependency_overrides.clear()


def test_native_compact_history_keeps_frozen_child_recipe_without_raw_review(monkeypatch):
    from backend.app.api import context_comparisons

    saved = row("comparison", 1)
    saved["review"] = dict(selection=saved["selection"], source=dict(mode="simulation"))
    saved["variants"] = [
        dict(state="SUCCEEDED", definition=dict(option="chronos", context="C0", identity={}))
    ]
    monkeypatch.setattr(context_comparisons, "database_call", lambda *args: [saved])
    app.dependency_overrides[user_session] = lambda: OWNER
    try:
        with TestClient(app) as client:
            compact = client.get("/api/v1/research/context-comparisons?compact=true").json()[
                "requests"
            ][0]
            assert "review" not in compact and "groups" not in compact and "variants" not in compact
            assert compact["summary"]["meals"][0]["items"][0]["name"] == "Chicken a La Impress Me"
            legacy = client.get("/api/v1/research/context-comparisons").json()["requests"][0]
            assert legacy["review"] == saved["review"]
    finally:
        app.dependency_overrides.clear()


def test_no_session_cannot_read_activity():
    with TestClient(app) as client:
        assert client.get("/api/v1/forecast-activity").status_code == 401
