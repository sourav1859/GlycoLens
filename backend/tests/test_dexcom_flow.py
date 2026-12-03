"""Authored HTTP/API/crypto failure oracles, independent of the provider dataset."""

import base64
import json
import logging
from datetime import timedelta
from unittest.mock import patch
from uuid import uuid4

import httpx
import pytest
from fastapi import HTTPException
from fastapi.testclient import TestClient

from backend.app.db.client import UserSession, user_session
from backend.app.main import app
from backend.app.services.integrations.dexcom import security, service
from backend.app.services.integrations.dexcom.provider import (
    Provider,
    authorization_url,
    Unauthorized,
)
from backend.app.services.integrations.dexcom.lifecycle import RedactCallback
from backend.app.api.integrations import Review


@pytest.fixture
def configured(monkeypatch):
    owner, sid = str(uuid4()), str(uuid4())
    for k, v in dict(
        GLYCOLENS_DEXCOM_SANDBOX_ENABLED="true",
        GLYCOLENS_DEXCOM_ALLOW_LOOPBACK_HTTP="true",
        GLYCOLENS_DEXCOM_TEST_USERS=owner,
        DEXCOM_CLIENT_ID="independently-authored-client",
        DEXCOM_CLIENT_SECRET="independently-authored-secret",
        DEXCOM_BASE_URL=security.BASE,
        DEXCOM_REDIRECT_URI=security.PREFIX + "/callback",
        GLYCOLENS_DEXCOM_WEB_ORIGIN="http://localhost:3001",
        GLYCOLENS_DEXCOM_KEY_ID="fixture",
        GLYCOLENS_DEXCOM_KEYS=json.dumps({"fixture": base64.urlsafe_b64encode(b"k" * 32).decode()}),
    ).items():
        monkeypatch.setenv(k, v)
    monkeypatch.setenv(
        "DEXCOM_REDIRECT_URI", "http://localhost:8000" + security.PREFIX + "/callback"
    )
    token = (
        "header."
        + base64.urlsafe_b64encode(json.dumps({"session_id": sid}).encode()).decode().rstrip("=")
        + ".authored"
    )
    return UserSession(token, owner)


def test_authorization_uri_has_scope_state_and_exact_registered_callback(configured):
    from urllib.parse import parse_qs, urlsplit

    conf = security.configuration()
    result = urlsplit(authorization_url(conf["callback"], "independent-state"))
    query = parse_qs(result.query)
    assert result.hostname == "sandbox-api.dexcom.com"
    assert query["redirect_uri"] == [conf["callback"]]
    assert query["scope"] == ["offline_access"] and query["state"] == ["independent-state"]
    assert "secret" not in result.query


@pytest.mark.parametrize(
    "name,value",
    [
        ("DEXCOM_BASE_URL", "https://api.dexcom.com"),
        ("DEXCOM_REDIRECT_URI", "http://evil.example/callback"),
        ("GLYCOLENS_DEXCOM_KEYS", "[]"),
        ("GLYCOLENS_DEXCOM_KEYS", "{}"),
        ("GLYCOLENS_DEXCOM_ALLOW_LOOPBACK_HTTP", "false"),
        ("GLYCOLENS_DEXCOM_SANDBOX_ENABLED", "false"),
    ],
)
def test_configuration_is_fail_closed(configured, monkeypatch, name, value):
    monkeypatch.setenv(name, value)
    with pytest.raises(HTTPException):
        security.configuration()


def test_allowlist_is_not_a_user_profile_field(configured, monkeypatch):
    assert security.session_id(configured)
    with pytest.raises(HTTPException):
        security.require_owner(UserSession(configured.token, str(uuid4())))
    monkeypatch.setenv("GLYCOLENS_DEXCOM_TEST_USERS", ",".join(str(uuid4()) for _ in range(3)))
    with pytest.raises(HTTPException):
        security.require_owner(configured)


def test_anonymous_owner_cannot_use_operator_allowlist(configured):
    claims = {"session_id": security.session_id(configured), "is_anonymous": True}
    token = (
        "header."
        + base64.urlsafe_b64encode(json.dumps(claims).encode()).decode().rstrip("=")
        + ".authored"
    )
    with pytest.raises(HTTPException) as failure:
        security.require_owner(UserSession(token, configured.user_id))
    assert failure.value.status_code == 403


def test_token_request_and_expiry_are_provider_metadata(configured):
    seen = []

    def reply(req):
        seen.append(req)
        return httpx.Response(
            200,
            json=dict(
                access_token="authored-access",
                refresh_token="authored-refresh",
                token_type="Bearer",
                expires_in=1234,
            ),
        )

    provider = Provider(httpx.Client(transport=httpx.MockTransport(reply)))
    token = provider.token(
        "authorization_code",
        code="authored-code",
        redirect_uri=security.configuration()["callback"],
    )
    assert token["expires_in"] == 1234 and len(seen) == 1
    assert seen[0].method == "POST" and not seen[0].url.query
    body = seen[0].content.decode()
    assert "grant_type=authorization_code" in body and "client_secret=" in body
    assert seen[0].headers["content-type"].startswith("application/x-www-form-urlencoded")


@pytest.mark.parametrize("status", [400, 401, 429, 500])
def test_token_failure_is_never_retried(configured, status):
    seen = []

    def reply(req):
        seen.append(req)
        return httpx.Response(status, json={"error": "authored-error"})

    p = Provider(httpx.Client(transport=httpx.MockTransport(reply)))
    with pytest.raises((HTTPException, Unauthorized)):
        p.token("refresh_token", refresh_token="authored-refresh")
    assert len(seen) == 1


def test_ambiguous_refresh_timeout_has_one_post(configured):
    seen = []

    def reply(req):
        seen.append(req)
        raise httpx.ReadTimeout("independently authored consumed-token timeout", request=req)

    p = Provider(httpx.Client(transport=httpx.MockTransport(reply)))
    with pytest.raises(HTTPException):
        p.token("refresh_token", refresh_token="authored-refresh")
    assert len(seen) == 1


@pytest.mark.parametrize("mode", ["retry_after", "bytes", "calls", "redirect", "schema"])
def test_transport_budgets_and_unsafe_responses(configured, mode):
    def reply(req):
        if mode == "retry_after":
            return httpx.Response(429, headers={"Retry-After": "500"})
        if mode == "bytes":
            return httpx.Response(200, content=b"x" * (5 * 1024 * 1024 + 1))
        if mode == "redirect":
            return httpx.Response(302, headers={"Location": "https://untrusted.example/"})
        if mode == "schema":
            return httpx.Response(200, json=[])
        return httpx.Response(200, json={"userId": "authored-subject"})

    p = Provider(httpx.Client(transport=httpx.MockTransport(reply)))
    if mode == "calls":
        p.calls = 10
    with pytest.raises(HTTPException):
        p.get("dataRange", "authored-access")
    assert p.calls <= 11


def test_callback_log_filter_drops_query_canaries():
    canary = "authored-secret-query-canary"
    r = logging.LogRecord(
        "uvicorn.access",
        logging.INFO,
        "",
        1,
        "%s %s %s %s %s",
        ("local", "GET", security.PREFIX + "/callback?code=" + canary, "1.1", 200),
        None,
    )
    assert RedactCallback().filter(r)
    assert canary not in r.getMessage()


@pytest.fixture
def client(configured):
    app.dependency_overrides[user_session] = lambda: configured
    with TestClient(app, base_url="http://localhost:8000") as result:
        yield result
    app.dependency_overrides.clear()


def test_connect_requires_exact_frontend_origin(client, configured):
    with patch.object(service, "begin") as begin:
        result = client.post(
            security.PREFIX + "/connect", headers={"Origin": "https://other.example"}
        )
        assert result.status_code == 403
        begin.assert_not_called()


def test_connect_issues_httponly_cookie_without_tokens(client, configured):
    with patch.object(
        service,
        "begin",
        return_value=(
            "https://sandbox-api.dexcom.com/v3/oauth2/login?state=authored",
            "authored-cookie",
        ),
    ):
        result = client.post(
            security.PREFIX + "/connect", headers={"Origin": "http://localhost:3001"}
        )
    assert result.status_code == 200
    assert (
        "HttpOnly" in result.headers["set-cookie"]
        and "SameSite=lax" in result.headers["set-cookie"]
    )
    assert "refresh_token" not in result.text and "client_secret" not in result.text


def test_callback_failure_has_fixed_redirect_no_code_or_provider_error(client, configured):
    result = client.get(
        security.PREFIX + "/callback?error=access_denied&code=authored-canary",
        follow_redirects=False,
    )
    assert result.status_code == 303
    assert result.headers["location"] == "http://localhost:3001/settings/connections?dexcom=failed"
    assert "authored-canary" not in str(result.headers)
    assert result.headers["referrer-policy"] == "no-referrer"


def test_callback_does_not_activate_or_log_in_an_account(client, configured):
    with patch.object(service, "callback") as callback:
        client.cookies.set(
            security.COOKIE, "independent-cookie", domain="localhost.local", path=security.PREFIX
        )
        result = client.get(
            security.PREFIX + "/callback?code=independent-code&state=independent-state",
            follow_redirects=False,
        )
    assert result.status_code == 303 and result.headers["location"].endswith("dexcom=pending")
    callback.assert_called_once()
    assert "Max-Age=120" in result.headers["set-cookie"]


def test_complete_requires_own_current_session_and_origin(client, configured):
    with patch.object(service, "complete") as complete:
        result = client.post(
            security.PREFIX + "/complete", headers={"Origin": "https://foreign.example"}
        )
        assert result.status_code == 403
        complete.assert_not_called()


def test_validation_errors_never_echo_input_secrets(client, configured):
    result = client.post(
        security.PREFIX + "/sync", json={"unexpected": "independent-secret-canary"}
    )
    assert result.status_code == 422 and "independent-secret-canary" not in result.text


def test_new_source_execution_is_explicitly_disabled(client, configured):
    result = client.post(security.PREFIX + "/execute")
    assert result.status_code == 422 and "CONTEXT_INELIGIBLE" in result.text


def test_flag_off_does_not_offer_connection(client, configured, monkeypatch):
    monkeypatch.setenv("GLYCOLENS_DEXCOM_SANDBOX_ENABLED", "false")
    result = client.get(security.PREFIX + "/status")
    assert result.status_code == 200 and result.json()["enabled"] is False
    assert result.json()["personal_source_available"] is False


def test_refresh_busy_does_not_consume_another_token(configured):
    value = dict(
        connection={"state": "refreshing"},
        expires_at=(service.now() - timedelta(seconds=1)).isoformat(),
    )
    provider = Provider(
        httpx.Client(
            transport=httpx.MockTransport(
                lambda _: (_ for _ in ()).throw(AssertionError("must not call provider"))
            )
        )
    )
    with patch.object(service, "store", side_effect=[value, {"busy": True}]):
        with pytest.raises(HTTPException) as failure:
            service.active_token(configured, str(uuid4()), provider)
    assert failure.value.status_code == 409 and provider.calls == 0


def test_dynamic_saved_portions_and_revision_checks(configured):
    cid = str(uuid4())
    meals = [
        dict(
            id=str(uuid4()),
            name="Authored food " + str(i),
            revision=1,
            state="logged",
            workspace="personal",
            recorded_at="2026-11-30T12:00:00Z",
            consumed_at="2026-11-30T12:00:00Z",
            calories=100,
            carbs_g=c,
            protein_g=1,
            fat_g=1,
            fiber_g=1,
        )
        for i, c in enumerate((15.4, 30.0))
    ]
    selection = Review(
        meals=[dict(meal_id=m["id"], expected_revision=1) for m in meals], confirmed_combined=True
    )
    context = dict(
        connected=True,
        source={"id": cid, "revision": 1, "generation": str(uuid4())},
        origin="2026-01-02T12:10:55Z",
        eligibility={},
    )
    with (
        patch.object(service, "database_call", return_value=meals),
        patch.object(service, "context", return_value=context),
        patch.object(service, "rows", return_value=[]),
    ):
        value = service.review(configured, selection)
        assert value["review"]["groups"][0]["totals"]["carbs_g"] == 45.4
        assert value["review"]["retrospective"] is True and value["review"]["executable"] is False
        original = value["digest"]
        selection.mode = "independent"
        separate = service.review(configured, selection)
        assert [g["totals"]["carbs_g"] for g in separate["review"]["groups"]] == [15.4, 30.0]
        assert separate["digest"] != original
        meals[0]["revision"] = 2
        with pytest.raises(HTTPException) as failure:
            service.review(configured, selection)
        assert failure.value.status_code == 409


@pytest.mark.parametrize(
    "failure", [None, "subject", "chunk", "outside_window", "disabled", "identity"]
)
def test_atomic_sync_windows_refresh_and_failure_watermarks(configured, monkeypatch, failure):
    from datetime import datetime, timezone

    clock = datetime(2026, 1, 3, 12, 0, 55, tzinfo=timezone.utc)
    cid, key = str(uuid4()), uuid4()
    calls, writes = [], []
    current = dict(id=cid, provider_subject="authored-subject", last_sync_at=clock.isoformat())
    refreshed = []

    class AuthoredProvider:
        def close(self):
            pass

        def get(self, resource, access, **params):
            calls.append((resource, access, params))
            if resource == "dataRange" and not refreshed:
                refreshed.append(True)
                raise Unauthorized()
            if failure == "chunk" and len(calls) == 5:
                raise HTTPException(503, "AUTHORED_CHUNK_FAILURE")
            subject = "foreign" if failure == "subject" else current["provider_subject"]
            if resource == "dataRange":
                start = clock - timedelta(hours=49 if failure == "outside_window" else 1)
                return dict(
                    recordType="dataRange",
                    recordVersion="3.0",
                    userId=subject,
                    egvs=dict(
                        start=dict(systemTime=start.isoformat()),
                        end=dict(systemTime=clock.isoformat()),
                    ),
                )
            if failure == "disabled":
                monkeypatch.setenv("GLYCOLENS_DEXCOM_SANDBOX_ENABLED", "false")
            if failure == "identity" and resource == "egvs":
                point = dict(
                    recordId=str(uuid4()), systemTime=params["startDate"], unit="mg/dL", value=110
                )
                return dict(
                    userId=subject,
                    recordType=resource,
                    recordVersion="3.0",
                    records=[point, dict(point, value=120)],
                )
            return dict(userId=subject, recordType=resource, recordVersion="3.0", records=[])

    def storage(op, session=None, **values):
        writes.append((op, values))
        if op == "sync_claim":
            return dict(connection=current, run=dict(started_at=clock.isoformat()))
        if op == "sync_finish":
            return dict(state="succeeded")
        return {}

    monkeypatch.setattr(service, "Provider", AuthoredProvider)
    monkeypatch.setattr(service, "cleanup", lambda: None)
    monkeypatch.setattr(service, "connection", lambda _: current)
    monkeypatch.setattr(service, "rows", lambda *_: [])
    monkeypatch.setattr(service, "store", storage)
    token_calls = []
    monkeypatch.setattr(
        service, "active_token", lambda *a, **kw: token_calls.append(kw) or "authored-access"
    )
    if failure:
        with pytest.raises(HTTPException):
            service.sync(configured, key)
        assert not any(op == "sync_finish" for op, _ in writes)
        assert any(op == "sync_fail" for op, _ in writes)
    else:
        assert service.sync(configured, key)["state"] == "succeeded"
        windows = [p for resource, _, p in calls if resource == "egvs"]
        assert len(windows) == 2 and windows[0]["endDate"] == windows[1]["startDate"]
        # Unlike offset-free provider range fields, the request watermark must
        # identify UTC explicitly; Dexcom rejects an unqualified lastSyncTime.
        assert calls[0][2]["lastSyncTime"] == "2026-01-03T12:00:55Z"
        assert len(token_calls) == 2 and token_calls[-1] == {"force": True}


def test_failed_saved_receipt_is_returned_without_provider_refetch(configured):
    c = dict(id=str(uuid4()))
    receipt = dict(state="failed", error_code="SYNC_FAILED")
    with (
        patch.object(service, "cleanup"),
        patch.object(service, "connection", return_value=c),
        patch.object(service, "active_token", return_value="authored"),
        patch.object(service, "store", return_value=dict(reused=True, run=receipt)),
        patch.object(service, "Provider") as provider,
    ):
        assert service.sync(configured, uuid4()) == receipt
        provider.return_value.get.assert_not_called()


def test_get_timeout_retries_have_bounded_backoff(configured):
    attempts = []

    def reply(req):
        attempts.append(req)
        if len(attempts) < 3:
            raise httpx.ReadTimeout("authored timeout", request=req)
        return httpx.Response(200, json={"userId": "authored"})

    p = Provider(httpx.Client(transport=httpx.MockTransport(reply)))
    with patch("backend.app.services.integrations.dexcom.provider.time.sleep") as sleep:
        assert p.get("dataRange", "authored")["userId"] == "authored"
        assert len(attempts) == 3
        assert all(1 <= c.args[0] < 3 for c in sleep.call_args_list)
