"""Authenticated full discovery API, cursor and feature-flag boundaries."""

from uuid import uuid4

from fastapi import FastAPI
from fastapi.testclient import TestClient
import pytest

from backend.app.api import catalog
from backend.app.db.client import UserSession, user_session


@pytest.fixture
def client(monkeypatch):
    monkeypatch.setenv("GLYCOLENS_FULL_CATALOG_ENABLED", "true")
    monkeypatch.setenv("SUPABASE_SECRET_KEY", "synthetic-server-key-for-cursor-tests")
    app = FastAPI()
    app.include_router(catalog.router)
    app.dependency_overrides[user_session] = lambda: UserSession("synthetic", str(uuid4()))
    return TestClient(app)


@pytest.mark.parametrize(
    "path", ["status", "browse?kind=recipe", "favorites/v2", "lookup/00000000000000"]
)
def test_new_endpoints_require_auth(path):
    app = FastAPI()
    app.include_router(catalog.router)
    assert TestClient(app).get("/api/v1/catalog/" + path).status_code == 401


def test_feature_flag_off_has_no_storage_dispatch(client, monkeypatch):
    monkeypatch.setenv("GLYCOLENS_FULL_CATALOG_ENABLED", "false")
    monkeypatch.setattr(
        catalog, "catalog_read", lambda *args: pytest.fail("Unexpected storage dispatch")
    )
    assert client.get("/api/v1/catalog/status").json() == {"enabled": False}
    assert client.get("/api/v1/catalog/browse?kind=recipe").status_code == 404


@pytest.mark.parametrize(
    "query",
    [
        "kind=unknown",
        "kind=recipe&q=x",
        "kind=product&cuisine=" + str(uuid4()),
        "kind=recipe&category=" + str(uuid4()),
        "kind=recipe&after=bad",
        "kind=recipe&q=" + "x" * 101,
    ],
)
def test_invalid_browse_fails_before_storage(client, monkeypatch, query):
    monkeypatch.setattr(
        catalog, "catalog_read", lambda *args: pytest.fail("Unexpected storage dispatch")
    )
    assert client.get("/api/v1/catalog/browse?" + query).status_code == 422


def test_cursor_binds_search_and_keeps_raw_pagination_private(client, monkeypatch):
    release = str(uuid4())
    calls = []

    def read(session, name, payload):
        calls.append((name, payload))
        return {
            "release_id": release,
            "entries": [],
            "next_after": {"bucket": 1, "name": "rice", "id": str(uuid4())},
        }

    monkeypatch.setattr(catalog, "catalog_read", read)
    result = client.get("/api/v1/catalog/browse?kind=recipe&q=rice").json()
    assert "next_after" not in result and result["next_cursor"]
    assert (
        client.get(
            "/api/v1/catalog/browse",
            params={"kind": "recipe", "q": "rice", "after": result["next_cursor"]},
        ).status_code
        == 200
    )
    assert calls[-1][1]["p_release"] == release
    assert (
        client.get(
            "/api/v1/catalog/browse",
            params={"kind": "product", "q": "rice", "after": result["next_cursor"]},
        ).status_code
        == 422
    )


def test_details_preserve_unknown_and_remove_unsafe_link(client, monkeypatch):
    monkeypatch.setattr(
        catalog,
        "catalog_read",
        lambda *a: {
            "flags": 8,
            "reported_nutrition": {"fiber_g": None},
            "source_url": "https://user:secret@example.invalid",
        },
    )
    result = client.get(f"/api/v1/catalog/discovery/{uuid4()}/recipe/{uuid4()}").json()
    assert result["reported_nutrition"]["fiber_g"] is None
    assert (
        result["source_url"] is None
        and result["reason_codes"] == ["NUTRIENT_MISSING"]
        and "flags" not in result
    )


def test_no_match_and_invalid_barcode_are_distinct(client, monkeypatch):
    monkeypatch.setattr(catalog, "catalog_read", lambda *a: None)
    assert client.get("/api/v1/catalog/lookup/00000000000000").status_code == 404
    assert client.get("/api/v1/catalog/lookup/00000000000001").status_code == 422


def test_v2_favorite_payload_cannot_supply_owner_or_capability(client):
    body = {
        "release_id": str(uuid4()),
        "kind": "recipe",
        "source_id": str(uuid4()),
        "enabled": True,
        "user_id": str(uuid4()),
        "can_log": True,
    }
    assert client.post("/api/v1/catalog/favorites/v2", json=body).status_code == 422


def test_component_pages_bind_the_source_and_hide_internal_offsets(client, monkeypatch):
    release, source = uuid4(), uuid4()
    calls = []

    def read(session, name, payload):
        calls.append(payload)
        return {
            "entries": [{"id": str(uuid4())} for _ in range(25)],
            "next_offset": 25 if payload["p_offset"] == 0 else None,
        }

    monkeypatch.setattr(catalog, "catalog_read", read)
    path = f"/api/v1/catalog/discovery/{release}/recipe/{source}/components"
    first = client.get(path).json()
    assert len(first["entries"]) == 25 and "next_offset" not in first
    assert client.get(path, params={"after": first["next_cursor"]}).status_code == 200
    assert calls[-1]["p_offset"] == 25
    assert (
        client.get(
            f"/api/v1/catalog/discovery/{release}/recipe/{uuid4()}/components",
            params={"after": first["next_cursor"]},
        ).status_code
        == 422
    )
