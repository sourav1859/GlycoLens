import httpx
from backend.app.db import transport


def test_pooled_transport_never_merges_prior_auth_or_cookies(monkeypatch):
    calls = []

    def handle(request):
        calls.append(request)
        return httpx.Response(200, json=True, headers={"set-cookie": "private=owner-a; Path=/"})

    with httpx.Client(
        transport=httpx.MockTransport(handle),
        headers={"Authorization": "must-not-merge"},
        cookies={"stale": "must-not-send"},
    ) as pool:
        monkeypatch.setattr(transport, "_client", pool)
        transport.get(
            "https://synthetic.invalid/auth/v1/user",
            headers={"Authorization": "Bearer owner-a"},
            timeout=10,
        )
        transport.post(
            "https://synthetic.invalid/rest/v1/rpc/read",
            headers={"Authorization": "Bearer owner-b"},
            json={},
        )
        transport.get("https://synthetic.invalid/public", headers={})
    assert [r.headers.get("Authorization") for r in calls] == [
        "Bearer owner-a",
        "Bearer owner-b",
        None,
    ]
    assert all("cookie" not in r.headers for r in calls)
    assert calls[0].extensions["timeout"]["read"] == 10


def test_redirects_never_forward_credentials(monkeypatch):
    calls = []

    def handle(request):
        calls.append(request)
        return httpx.Response(302, headers={"location": "https://other.invalid/"})

    with httpx.Client(transport=httpx.MockTransport(handle)) as pool:
        monkeypatch.setattr(transport, "_client", pool)
        assert (
            transport.get(
                "https://synthetic.invalid/", headers={"Authorization": "Bearer synthetic"}
            ).status_code
            == 302
        )
    assert len(calls) == 1
