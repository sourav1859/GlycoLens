"""Server-only configuration and owner-bound authenticated encryption."""

import base64
import hashlib
import json
import os
import secrets
from urllib.parse import urlsplit
from uuid import UUID

from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from fastapi import HTTPException

PREFIX = "/api/v1/integrations/dexcom/sandbox"
BASE = "https://sandbox-api.dexcom.com"
COOKIE = "gl_dexcom_transaction"


def fail(code, status=422):
    raise HTTPException(status, code)


def digest(value):
    return hashlib.sha256(value.encode()).hexdigest()


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False)


def keyring():
    try:
        values = json.loads(os.environ.get("GLYCOLENS_DEXCOM_KEYS", "{}"))
        keys = {k: base64.urlsafe_b64decode(v) for k, v in values.items()}
        selected = os.environ["GLYCOLENS_DEXCOM_KEY_ID"]
        if selected not in keys or any(len(v) != 32 for v in keys.values()):
            raise ValueError()
        return selected, keys
    except (KeyError, ValueError, TypeError, AttributeError):
        fail("ENCRYPTION_UNAVAILABLE", 503)


def encrypt(owner, connection, value):
    selected, keys = keyring()
    nonce = secrets.token_bytes(12)
    aad = f"{owner}:{connection}:dexcom:sandbox:{selected}".encode()
    ciphertext = AESGCM(keys[selected]).encrypt(nonce, canonical(value).encode(), aad)
    return dict(
        key_id=selected,
        nonce=base64.urlsafe_b64encode(nonce).decode(),
        ciphertext=base64.urlsafe_b64encode(ciphertext).decode(),
    )


def decrypt(owner, connection, value):
    try:
        _, keys = keyring()
        selected = value["key_id"]
        aad = f"{owner}:{connection}:dexcom:sandbox:{selected}".encode()
        raw = AESGCM(keys[selected]).decrypt(
            base64.urlsafe_b64decode(value["nonce"]),
            base64.urlsafe_b64decode(value["ciphertext"]),
            aad,
        )
        return json.loads(raw)
    except HTTPException:
        raise
    except Exception:
        fail("ENCRYPTION_UNAVAILABLE", 503)


def configuration():
    if os.environ.get("GLYCOLENS_DEXCOM_SANDBOX_ENABLED", "false").lower() != "true":
        fail("SANDBOX_DISABLED", 503)
    if os.environ.get("DEXCOM_BASE_URL", BASE) != BASE:
        fail("SANDBOX_CONFIGURATION_INVALID", 503)
    callback = os.environ.get("DEXCOM_REDIRECT_URI", "")
    web = os.environ.get("GLYCOLENS_DEXCOM_WEB_ORIGIN", "")
    for address in (callback, web):
        parsed = urlsplit(address)
        loopback = (
            parsed.hostname == "localhost"
            and os.environ.get("GLYCOLENS_DEXCOM_ALLOW_LOOPBACK_HTTP") == "true"
        )
        if (
            parsed.username
            or parsed.password
            or parsed.query
            or parsed.fragment
            or not parsed.netloc
        ):
            fail("SANDBOX_CONFIGURATION_INVALID", 503)
        if parsed.scheme != "https" and not (parsed.scheme == "http" and loopback):
            fail("SANDBOX_CONFIGURATION_INVALID", 503)
    if urlsplit(callback).path != PREFIX + "/callback" or urlsplit(web).path not in ("", "/"):
        fail("SANDBOX_CONFIGURATION_INVALID", 503)
    if not all(os.environ.get(k) for k in ("DEXCOM_CLIENT_ID", "DEXCOM_CLIENT_SECRET")):
        fail("SANDBOX_CONFIGURATION_INVALID", 503)
    keyring()
    return dict(
        callback=callback, web_origin=web.rstrip("/"), secure=urlsplit(callback).scheme == "https"
    )


def require_owner(session, *, enabled=True):
    try:
        owner = str(UUID(session.user_id))
        allowed = {
            str(UUID(x.strip()))
            for x in os.environ.get("GLYCOLENS_DEXCOM_TEST_USERS", "").split(",")
            if x.strip()
        }
        if len(allowed) > 2:
            fail("PILOT_ALLOWLIST_LIMIT", 503)
    except ValueError:
        fail("TEST_ACCOUNT_ONLY", 403)
    if owner not in allowed:
        fail("TEST_ACCOUNT_ONLY", 403)
    if verified_claims(session).get("is_anonymous") is True:
        fail("TEST_ACCOUNT_ONLY", 403)
    return configuration() if enabled else None


def verified_claims(session):
    # user_session has verified this token with managed Auth AND current_session_active.
    try:
        token_part = session.token.split(".")[1]
        claims = json.loads(base64.urlsafe_b64decode(token_part + "=" * (-len(token_part) % 4)))
        if not isinstance(claims, dict):
            raise ValueError()
        return claims
    except (ValueError, KeyError, IndexError, TypeError):
        fail("ACTIVE_SESSION_REQUIRED", 401)


def session_id(session):
    try:
        return str(UUID(verified_claims(session)["session_id"]))
    except (ValueError, KeyError, TypeError):
        fail("ACTIVE_SESSION_REQUIRED", 401)
