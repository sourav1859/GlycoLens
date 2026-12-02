"""Bounded TLS-verified provider transport; no token retries or body logging."""

import json
import os
import random
import ssl
import time
from urllib.parse import parse_qsl

import httpx
from authlib.oauth2.rfc6749.parameters import prepare_grant_uri, prepare_token_request
from .security import BASE, fail


class Unauthorized(Exception):
    pass


def authorization_url(callback, state):
    return prepare_grant_uri(
        BASE + "/v3/oauth2/login",
        os.environ["DEXCOM_CLIENT_ID"],
        response_type="code",
        redirect_uri=callback,
        scope="offline_access",
        state=state,
    )


class Provider:
    def __init__(self, client=None):
        context = ssl.create_default_context()
        context.minimum_version = ssl.TLSVersion.TLSv1_3
        self.client = client or httpx.Client(verify=context, timeout=10, follow_redirects=False)
        self.calls = 0
        self.bytes = 0
        self.deadline = time.monotonic() + 120

    def close(self):
        self.client.close()

    def request(self, method, path, **kwargs):
        if path not in (
            "/v3/oauth2/token",
            "/v3/users/self/dataRange",
            "/v3/users/self/egvs",
            "/v3/users/self/events",
        ):
            fail("UNSUPPORTED_PROVIDER_PATH")
        for attempt in range(3 if method == "GET" else 1):
            self.calls += 1
            if self.calls > 10 or time.monotonic() >= self.deadline:
                fail("PROVIDER_BUDGET_EXCEEDED", 503)
            try:
                with self.client.stream(method, BASE + path, **kwargs) as r:
                    data = bytearray()
                    for chunk in r.iter_bytes():
                        self.bytes += len(chunk)
                        if self.bytes > 5 * 1024 * 1024 or time.monotonic() >= self.deadline:
                            fail("PROVIDER_BUDGET_EXCEEDED", 503)
                        data.extend(chunk)
                    status = r.status_code
                    retry = r.headers.get("Retry-After", "")
                if status == 401:
                    raise Unauthorized()
                if method == "GET" and (status == 429 or status >= 500) and attempt < 2:
                    try:
                        delay = max(float(retry), 0) if retry else (2**attempt) + random.random()
                    except ValueError:
                        delay = 120
                    if delay > min(10, self.deadline - time.monotonic()):
                        fail("PROVIDER_RETRY_DEFERRED", 503)
                    time.sleep(delay)
                    continue
                if status != 200:
                    fail(
                        "REAUTH_REQUIRED" if path.endswith("token") else "PROVIDER_UNAVAILABLE",
                        422 if path.endswith("token") else 503,
                    )
                value = json.loads(data)
                if not isinstance(value, dict):
                    raise ValueError()
                return value
            except (httpx.HTTPError, ValueError):
                # A POST may have consumed a code or refresh token; never retry.
                if method == "GET" and attempt < 2:
                    delay = (2**attempt) + random.random()
                    if delay > self.deadline - time.monotonic():
                        fail("PROVIDER_RETRY_DEFERRED", 503)
                    time.sleep(delay)
                    continue
                fail("PROVIDER_UNAVAILABLE", 503)
        fail("PROVIDER_UNAVAILABLE", 503)

    def token(self, grant_type, **values):
        body = prepare_token_request(
            grant_type,
            **values,
            client_id=os.environ["DEXCOM_CLIENT_ID"],
            client_secret=os.environ["DEXCOM_CLIENT_SECRET"],
        )
        try:
            result = self.request("POST", "/v3/oauth2/token", data=dict(parse_qsl(body)))
        except Unauthorized:
            fail("REAUTH_REQUIRED")
        if (
            not all(
                isinstance(result.get(k), str) and 0 < len(result[k]) <= 8192
                for k in ("access_token", "refresh_token")
            )
            or str(result.get("token_type", "")).lower() != "bearer"
            or isinstance(result.get("expires_in"), bool)
            or not isinstance(result.get("expires_in"), (int, float))
            or not 0 < result["expires_in"] <= 86400
        ):
            fail("INVALID_TOKEN_RESPONSE", 503)
        return {k: result[k] for k in ("access_token", "refresh_token", "token_type", "expires_in")}

    def get(self, resource, token, **params):
        return self.request(
            "GET",
            "/v3/users/self/" + resource,
            headers={"Authorization": "Bearer " + token},
            params=params,
        )
