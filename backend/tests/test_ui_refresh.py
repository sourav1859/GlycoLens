from datetime import date
from uuid import uuid4
import pytest
from pydantic import ValidationError
from fastapi import HTTPException
from backend.app.api.nutrition import GoalSave, GoalValue, calendar
from backend.app.api import nutrition
from backend.app.services.catalog.discovery import safe_image_url, cursor_encode, cursor_decode
from backend.app.services.catalog.contracts import CatalogError


def test_refresh_http_numeric_time_filters_and_server_predicates(monkeypatch):
    from fastapi import FastAPI
    from fastapi.testclient import TestClient
    from backend.app.api import catalog
    from backend.app.db.client import user_session, UserSession

    monkeypatch.setenv("GLYCOLENS_UI_REFRESH_ENABLED", "true")
    monkeypatch.setenv("GLYCOLENS_FULL_CATALOG_ENABLED", "true")
    calls = []

    def read(session, name, payload):
        calls.append((name, payload))
        return {"release_id": str(uuid4()), "entries": [], "next_after": None, "match_count": 0}

    monkeypatch.setattr(catalog, "catalog_read", read)
    app = FastAPI()
    app.include_router(catalog.router)
    app.dependency_overrides[user_session] = lambda: UserSession("synthetic", str(uuid4()))
    with TestClient(app) as client:
        for minutes in [15, 30]:
            assert (
                client.get(
                    f"/api/v1/catalog/browse?kind=recipe&max_minutes={minutes}&meal_type=dinner&meal_type=breakfast"
                ).status_code
                == 200
            )
            assert calls[-1][0] == "catalog_discovery_search_v2"
            assert calls[-1][1]["p_filters"] == {
                "max_minutes": minutes,
                "meal_types": ["breakfast", "dinner"],
            }
        for minutes in [0, 16, 31, -1, "invalid"]:
            assert (
                client.get(f"/api/v1/catalog/browse?kind=recipe&max_minutes={minutes}").status_code
                == 422
            )


def test_target_schema_rejects_forged_owner_duplicates_units_and_bounds():
    base = {
        "effective_date": "2026-11-30",
        "idempotency_key": str(uuid4()),
        "values": [{"nutrient": "calories", "target": 2000, "unit": "kcal"}],
        "expected": [],
    }
    assert GoalSave.model_validate(base).values[0].target == 2000
    for changes in [
        {"user_id": str(uuid4())},
        {"values": base["values"] * 2},
        {"values": [{**base["values"][0], "unit": "g"}]},
    ]:
        with pytest.raises(ValidationError):
            GoalSave.model_validate({**base, **changes})
    for value in [0, -1, 10001, "NaN", "Infinity"]:
        with pytest.raises(ValidationError):
            GoalValue(nutrient="protein_g", target=value, unit="g")


def test_image_allowlist_strips_tracking_and_rejects_credentials():
    assert (
        safe_image_url("https://i5.walmartimages.com/test.png?tracking=a#x")
        == "https://i5.walmartimages.com/test.png"
    )
    for value in [
        "http://i5.walmartimages.com/test.png",
        "https://i5.walmartimages.com.evil.invalid/test.png",
        "https://name:password@i5.walmartimages.com/test.png",
        "javascript:alert(1)",
        None,
        "https://localhost/test.png",
    ]:
        assert safe_image_url(value) is None


def test_cursor_binds_all_filter_and_sort_context(monkeypatch):
    monkeypatch.setenv("SUPABASE_SECRET_KEY", "synthetic-private-test-key")
    context = {
        "version": 2,
        "kind": "recipe",
        "q": "paneer",
        "filters": {"meal_types": ["dinner"], "nutrition": ["high_protein"]},
        "sort": "time_asc",
    }
    token = cursor_encode(
        context, str(uuid4()), {"time": 30, "name": "synthetic", "id": str(uuid4()), "bucket": 0}
    )
    assert cursor_decode(token, context)["position"]["time"] == 30
    for changed in [
        {**context, "sort": "name_asc"},
        {**context, "filters": {}},
        {**context, "kind": "product"},
        {**context, "q": "other"},
    ]:
        with pytest.raises(CatalogError):
            cursor_decode(token, changed)


def test_period_api_bounds_and_timezone_derived_from_profile(monkeypatch):
    monkeypatch.setenv("GLYCOLENS_UI_REFRESH_ENABLED", "true")
    calls = []

    def db(session, path, **kw):
        calls.append((path, kw))
        return (
            [{"timezone": "America/New_York"}]
            if path.startswith("user_preferences")
            else {"days": []}
        )

    monkeypatch.setattr(nutrition, "database_call", db)
    assert calendar(date(2026, 3, 1), date(2026, 4, 12), object()) == {"days": []}
    assert calls[-1][1]["payload"]["p_timezone"] == "America/New_York"
    with pytest.raises(HTTPException) as error:
        calendar(date(2026, 3, 1), date(2026, 4, 13), object())
    assert error.value.status_code == 422
    monkeypatch.setenv("GLYCOLENS_UI_REFRESH_ENABLED", "false")
    with pytest.raises(HTTPException) as error:
        calendar(date(2026, 3, 1), date(2026, 3, 2), object())
    assert error.value.status_code == 404
