"""Offline HTTP contract checks; cloud storage is tested separately."""

from uuid import uuid4

from fastapi import FastAPI
from fastapi.testclient import TestClient
import pytest

from backend.app.api import catalog
from backend.app.db.client import UserSession, user_session
from backend.app.services.catalog.contracts import NUTRIENTS


@pytest.fixture
def client(monkeypatch):
    app = FastAPI()
    app.include_router(catalog.router)
    app.dependency_overrides[user_session] = lambda: UserSession("synthetic", str(uuid4()))
    row = {
        "basis": "per_recipe",
        "yield_servings": "4",
        "fingerprint": "a" * 64,
        "nutrients": {k: "800" for k in NUTRIENTS},
    }
    monkeypatch.setattr(
        catalog,
        "catalog_read",
        lambda session, name, payload: [] if name == "catalog_search" else row,
    )
    return TestClient(app)


def test_requires_authentication():
    app = FastAPI()
    app.include_router(catalog.router)
    assert TestClient(app).get("/api/v1/catalog/search?kind=recipe&q=test").status_code == 401


def test_empty_catalog_is_valid(client):
    assert client.get("/api/v1/catalog/search?kind=recipe&q=test").json() == {"entries": []}


@pytest.mark.parametrize(
    "query", ["kind=unknown&q=test", "kind=recipe&q=x", "kind=recipe&q=test&after=bad"]
)
def test_bounded_search_parameters(client, query):
    assert client.get("/api/v1/catalog/search?" + query).status_code == 422


def url():
    return f"/api/v1/catalog/{uuid4()}/recipe/{uuid4()}/portion"


def test_preview_has_independent_fraction_oracle(client):
    response = client.post(
        url(), json={"amount": "1.5", "unit": "servings", "entry_fingerprint": "a" * 64}
    )
    assert response.status_code == 200
    assert float(response.json()["nutrients"]["calories"]) == 300


@pytest.mark.parametrize("value", ["NaN", "Infinity", "-Infinity", "0", "-1", "10001"])
def test_rejects_invalid_portion_before_storage(client, value):
    assert (
        client.post(
            url(), json={"amount": value, "unit": "servings", "entry_fingerprint": "a" * 64}
        ).status_code
        == 422
    )


def test_stale_facts_require_review(client):
    assert (
        client.post(
            url(), json={"amount": "1", "unit": "servings", "entry_fingerprint": "b" * 64}
        ).status_code
        == 409
    )


def test_recipe_grams_are_not_invented(client):
    assert (
        client.post(
            url(), json={"amount": "100", "unit": "g", "entry_fingerprint": "a" * 64}
        ).status_code
        == 422
    )


def test_client_cannot_supply_nutrients(client):
    assert (
        client.post(
            url(),
            json={
                "amount": "1",
                "unit": "servings",
                "entry_fingerprint": "a" * 64,
                "nutrients": {"calories": 0},
            },
        ).status_code
        == 422
    )


def test_removed_release_is_unavailable(client, monkeypatch):
    monkeypatch.setattr(catalog, "catalog_read", lambda *args: None)
    assert client.get(f"/api/v1/catalog/{uuid4()}/recipe/{uuid4()}").status_code == 404
