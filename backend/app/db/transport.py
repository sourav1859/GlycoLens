"""Pooled sockets, explicitly constructed per-request headers, no cookie/session cache."""

import atexit
from http.cookiejar import CookieJar, DefaultCookiePolicy
import httpx

HTTPError = httpx.HTTPError


class _NoCookies(DefaultCookiePolicy):
    def set_ok(self, cookie, request):
        return False


_client = httpx.Client(
    cookies=CookieJar(policy=_NoCookies()),
    limits=httpx.Limits(max_connections=20, max_keepalive_connections=10, keepalive_expiry=30),
    follow_redirects=False,
)
atexit.register(_client.close)


def request(method, url, *, headers=None, json=None, timeout=20):
    # Request(), unlike Client.build_request(), merges no client cookies/auth/headers.
    outgoing = httpx.Request(
        method,
        url,
        headers=headers,
        json=json,
        extensions={"timeout": httpx.Timeout(timeout).as_dict()},
    )
    return _client.send(outgoing, follow_redirects=False)


def get(url, **kwargs):
    return request("GET", url, **kwargs)


def post(url, **kwargs):
    return request("POST", url, **kwargs)
