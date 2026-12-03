"""Failure fencing, API admission and privacy-safe comparison contracts."""

from contextlib import nullcontext
from types import SimpleNamespace
from unittest.mock import patch
from uuid import uuid4

import pytest
from fastapi import HTTPException
from fastapi.testclient import TestClient

from backend.app.db.client import user_session
from backend.app.main import app
from backend.app.services.inference.context_comparisons import service as s
from backend.tests.test_context_comparison_contracts import fixture, prepare, result


@pytest.mark.parametrize(
    "failure",
    [
        ValueError("malformed"),
        RuntimeError("provider payload must never escape"),
        HTTPException(429, "COMPUTE_BUDGET_EXCEEDED_RECONCILE_STATUS"),
        HTTPException(409, "MODEL_IDENTITY_CHANGED"),
    ],
)
def test_failed_computation_never_finishes_and_releases_local_lock(failure):
    session, _, _, _, _ = fixture()
    variant = prepare()["review"]["variants"][0]
    calls = []

    def storage(session, op, **kwargs):
        calls.append((op, kwargs))
        return (
            {"claimed": True, "variant_id": str(uuid4()), "variant": variant}
            if op == "claim"
            else {}
        )

    def predict(request):
        raise failure

    with (
        patch.object(s, "require_feature"),
        patch.object(s, "store", side_effect=storage),
        patch.object(s, "compute_budget", return_value=nullcontext()),
        patch.object(s, "sandbox_chronos_adapter", return_value=SimpleNamespace(predict=predict)),
    ):
        with pytest.raises(HTTPException) as exc:
            s.execute_next(session, str(uuid4()))
    assert [op for op, _ in calls] == ["claim", "fail"]
    assert not s.MODEL_LOCK.locked() and "provider payload" not in str(exc.value.detail)
    assert calls[-1][1]["final"] == (
        isinstance(failure, ValueError)
        or isinstance(failure, HTTPException)
        and failure.status_code == 409
    )


@pytest.mark.parametrize("failure", ["missing_checkpoint", "runtime_mismatch"])
def test_real_comparison_loader_fails_offline_without_caching_or_committing(monkeypatch, failure):
    from backend.app.services.inference import registry
    from research.models.adapters import chronos2

    session, _, _, _, _ = fixture()
    variant = prepare()["review"]["variants"][0]
    writes, loads = [], []
    original = chronos2._default_pipeline_loader
    monkeypatch.setattr(registry, "_CACHE", {})
    monkeypatch.setattr(chronos2, "_package_version", lambda: "unsupported-authored-version")

    def loader(model_id, **kwargs):
        loads.append((model_id, kwargs))
        if failure == "missing_checkpoint":
            raise FileNotFoundError("private-path-or-provider-body-must-not-escape")
        return original(model_id, **kwargs)

    def storage(session, op, **kwargs):
        writes.append(op)
        return (
            {"claimed": True, "variant_id": str(uuid4()), "variant": variant}
            if op == "claim"
            else {}
        )

    monkeypatch.setattr(chronos2, "_default_pipeline_loader", loader)
    with (
        patch.object(s, "require_feature"),
        patch.object(s, "store", side_effect=storage),
        patch.object(s, "compute_budget", return_value=nullcontext()),
    ):
        with pytest.raises(HTTPException) as error:
            s.execute_next(session, str(uuid4()))
    assert writes == ["claim", "fail"] and len(loads) == 1
    assert loads[0][1]["local_files_only"] is True
    assert loads[0][1]["revision"] == chronos2.CHRONOS2_MODEL_REVISION
    assert registry._CACHE == {} and not s.MODEL_LOCK.locked()
    assert "private-path" not in str(error.value.detail)


def test_no_claim_starts_no_model_and_only_reconciles():
    session, *_ = fixture()
    with (
        patch.object(s, "require_feature"),
        patch.object(s, "store", return_value={"claimed": False}),
        patch.object(s, "get_request", return_value={"state": "READY"}),
        patch.object(s, "sandbox_chronos_adapter") as adapter,
    ):
        assert s.execute_next(session, str(uuid4())) == {"state": "READY"}
        adapter.assert_not_called()


def test_identity_change_between_prediction_and_commit_is_final_not_success():
    session, *_ = fixture()
    variant = prepare()["review"]["variants"][0]
    calls = []

    def storage(session, op, **kwargs):
        calls.append(op)
        return {"claimed": True, "variant_id": str(uuid4()), "variant": variant}

    identities = [variant["identity"], dict(variant["identity"], model_version="changed")]
    with (
        patch.object(s, "require_feature"),
        patch.object(s, "store", side_effect=storage),
        patch.object(s, "identity", side_effect=identities),
        patch.object(s, "compute_budget", return_value=nullcontext()),
        patch.object(
            s,
            "sandbox_chronos_adapter",
            return_value=SimpleNamespace(predict=lambda _: result(variant)),
        ),
    ):
        with pytest.raises(HTTPException) as exc:
            s.execute_next(session, str(uuid4()))
    assert exc.value.status_code == 409 and calls == ["claim", "fail"]


@pytest.mark.parametrize(
    "change", ["untagged", "anonymous", "not_synthetic", "too_many", "malformed_metadata"]
)
def test_signed_disposable_scope_is_required(monkeypatch, change):
    session, *_ = fixture()
    claims = {
        "app_metadata": {
            "synthetic": True,
            "glycolens_disposable_test": "context-comparison-authored",
        }
    }
    monkeypatch.setenv("GLYCOLENS_CONTEXT_COMPARISON_USERS", session.user_id)
    with patch.object(s, "verified_claims", return_value=claims):
        assert s.allowed(session)
        if change == "untagged":
            claims["app_metadata"].pop("glycolens_disposable_test")
        if change == "anonymous":
            claims["is_anonymous"] = True
        if change == "not_synthetic":
            claims["app_metadata"]["synthetic"] = False
        if change == "too_many":
            monkeypatch.setenv(
                "GLYCOLENS_CONTEXT_COMPARISON_USERS",
                ",".join([session.user_id, str(uuid4()), str(uuid4())]),
            )
        if change == "malformed_metadata":
            claims["app_metadata"] = []
        assert not s.allowed(session)


def test_durable_control_denies_admission_even_with_environment_enabled(monkeypatch):
    session, *_ = fixture()
    monkeypatch.setenv("GLYCOLENS_CONTEXT_COMPARISON_ENABLED", "true")
    with (
        patch.object(s, "allowed", return_value=True),
        patch.object(s, "store", return_value={"enabled": False}),
    ):
        assert s.capabilities(session)["enabled"] is False
        with pytest.raises(HTTPException) as exc:
            s.require_feature(session)
        assert exc.value.status_code == 403


@pytest.fixture
def client(monkeypatch):
    monkeypatch.setenv("GLYCOLENS_CORS_ORIGINS", "http://localhost:3001")
    session, *_ = fixture()
    app.dependency_overrides[user_session] = lambda: session
    yield TestClient(app)
    app.dependency_overrides.clear()


@pytest.mark.parametrize(
    "change",
    [
        {"contexts": ["C4"]},
        {"models": ["arbitrary/path"]},
        {"user_id": "foreign"},
        {"schema_version": "sandbox-3"},
        {"execution_source_id": "not-a-uuid"},
    ],
)
def test_api_rejects_invalid_fields_without_reflecting_payload(client, change):
    _, body, *_ = fixture()
    response = client.post(
        "/api/v1/research/context-comparisons/previews",
        json=dict(body, **change),
        headers={"Origin": "http://localhost:3001"},
    )
    assert response.status_code == 422 and response.json() == {
        "detail": "Review the comparison request fields"
    }
    assert response.headers["cache-control"] == "private, no-store"


def test_api_cross_origin_never_builds_inputs_or_runs_model(client):
    _, body, *_ = fixture()
    with patch.object(s, "prepare") as prepare:
        response = client.post(
            "/api/v1/research/context-comparisons/previews",
            json=body,
            headers={"Origin": "https://untrusted.invalid"},
        )
        assert response.status_code == 403
        prepare.assert_not_called()


def test_history_reads_never_call_model_or_trusted_write(client):
    with (
        patch("backend.app.api.context_comparisons.database_call", return_value=[]),
        patch.object(s, "store") as store,
        patch.object(s, "execute_next") as compute,
    ):
        assert client.get("/api/v1/research/context-comparisons").json() == {
            "requests": [],
            "has_more": False,
        }
        store.assert_not_called()
        compute.assert_not_called()


@pytest.mark.parametrize("seconds,overrun", [(180, False), (180.000001, True)])
def test_soft_time_budget_boundary_is_enforced_without_claiming_cancellation(seconds, overrun):
    from backend.app.services.integrations.dexcom import forecast_resources as resources

    process = SimpleNamespace(memory_info=lambda: SimpleNamespace(rss=100))
    with (
        patch.object(resources.psutil, "Process", return_value=process),
        patch.object(resources, "monotonic", side_effect=[0, seconds]),
    ):
        if overrun:
            with pytest.raises(HTTPException, match="429"):
                with resources.compute_budget():
                    pass
        else:
            with resources.compute_budget():
                pass


@pytest.mark.parametrize("offset", [0, 1])
def test_rss_admission_includes_exact_limit_and_denies_one_byte_beyond(offset):
    from backend.app.services.integrations.dexcom import forecast_resources as resources

    process = SimpleNamespace(
        memory_info=lambda: SimpleNamespace(rss=resources.MAX_PROCESS_RSS + offset)
    )
    with patch.object(resources.psutil, "Process", return_value=process):
        if offset:
            with pytest.raises(HTTPException, match="429"):
                with resources.compute_budget():
                    pass
        else:
            with resources.compute_budget():
                pass


@pytest.mark.parametrize(
    "route,method",
    [
        ("", "GET"),
        ("/capabilities", "GET"),
        ("/previews", "POST"),
        ("/00000000-0000-4000-8000-000000000001", "GET"),
        ("/00000000-0000-4000-8000-000000000001/execute-next", "POST"),
    ],
)
@pytest.mark.parametrize("auth", ["missing", "expired", "revoked"])
def test_all_comparison_routes_deny_missing_expired_and_revoked_sessions(
    monkeypatch, route, method, auth
):
    from backend.app.db import client as db

    monkeypatch.setenv("SUPABASE_URL", "https://authored.invalid")
    monkeypatch.setenv("SUPABASE_ANON_KEY", "authored-public-placeholder")
    app.dependency_overrides.clear()
    owner, body, *_ = fixture()
    with (
        patch.object(
            db.httpx,
            "get",
            return_value=SimpleNamespace(
                status_code=401 if auth == "expired" else 200, json=lambda: {"id": owner.user_id}
            ),
        ),
        patch.object(
            db.httpx, "post", return_value=SimpleNamespace(status_code=200, json=lambda: False)
        ),
        patch.object(s, "store") as store,
    ):
        response = TestClient(app).request(
            method,
            "/api/v1/research/context-comparisons" + route,
            headers={}
            if auth == "missing"
            else {"Authorization": "Bearer authored", "Origin": "http://localhost:3001"},
            json=body if method == "POST" and route == "/previews" else None,
        )
        assert response.status_code == 401
        store.assert_not_called()
