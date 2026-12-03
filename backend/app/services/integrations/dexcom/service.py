"""Owner-bound orchestration; database claims protect multi-process operations."""

from contextlib import suppress
from datetime import datetime, timedelta, timezone
from decimal import Decimal
import os
import secrets
from uuid import uuid4

from fastapi import HTTPException
from backend.app.db.client import database_call
from backend.app.db.trusted import server_headers
from backend.app.db import transport
from backend.app.core.settings import required_setting
from .security import digest, canonical, encrypt, decrypt, fail, require_owner, session_id
from .normalization import timestamp, normalize, current_records, eligibility, provider_envelope
from .provider import Provider, Unauthorized, authorization_url


def now():
    return datetime.now(timezone.utc)


def store(op, session=None, **value):
    if session:
        value["session_id"] = session_id(session)
    try:
        r = transport.request(
            "POST",
            required_setting("SUPABASE_URL").rstrip("/") + "/rest/v1/rpc/app_dexcom",
            headers=server_headers(),
            json={"p_user": session.user_id if session else None, "p_op": op, "p_value": value},
            timeout=20,
        )
        if r.is_error:
            code = r.json().get("code", "")
            message = r.json().get("message", "")
            if code in ("23505", "PT409"):
                fail("STALE_CONNECTION_OR_REVIEW", 409)
            if code == "PT429":
                fail("CAPACITY_OR_PILOT_LIMIT", 429)
            if code == "PT401":
                fail("ACTIVE_SESSION_REQUIRED", 401)
            if code == "P0002":
                fail("SOURCE_NOT_FOUND", 404)
            allowed = {
                "OAUTH_STATE_INVALID",
                "REAUTH_REQUIRED",
                "INVALID_PROVIDER_BATCH",
                "IDENTITY_TIME_CONFLICT",
                "FUTURE_SOURCE_TIME",
                "INVALID_MEALS",
            }
            fail(
                message if message in allowed else "INTEGRATION_STORAGE_UNAVAILABLE",
                422 if code == "22023" else 503,
            )
        return r.json()
    except (transport.HTTPError, ValueError, RuntimeError):
        fail("INTEGRATION_STORAGE_UNAVAILABLE", 503)


def cleanup():
    store(
        "cleanup"
        if os.environ.get("GLYCOLENS_DEXCOM_SANDBOX_ENABLED", "false").lower() == "true"
        else "disable"
    )


def begin(session):
    config = require_owner(session)
    cleanup()
    state, cookie = secrets.token_urlsafe(32), secrets.token_urlsafe(32)
    connection = str(uuid4())
    store(
        "begin",
        session,
        connection_id=connection,
        state_hash=digest(state),
        cookie_hash=digest(cookie),
        client_identity=digest(os.environ["DEXCOM_CLIENT_ID"]),
    )
    return authorization_url(config["callback"], state), cookie


def callback(state, cookie, code):
    from .security import configuration

    config = configuration()
    if not all(isinstance(v, str) and 20 <= len(v) <= 2048 for v in (state, cookie, code)):
        fail("OAUTH_STATE_INVALID")
    binding = dict(state_hash=digest(state), cookie_hash=digest(cookie))
    transaction = store("callback_claim", **binding)
    provider = Provider()
    try:
        token = provider.token("authorization_code", code=code, redirect_uri=config["callback"])
        configuration()
        store(
            "callback_store",
            **binding,
            box=encrypt(transaction["user_id"], transaction["connection_id"], token),
            expires_at=(now() + timedelta(seconds=token["expires_in"])).isoformat(),
        )
    finally:
        provider.close()


def complete(session, cookie):
    require_owner(session)
    cleanup()
    if not cookie:
        fail("OAUTH_STATE_INVALID")
    pending = store("pending", session, cookie_hash=digest(cookie))
    c = pending["connection"]
    token = decrypt(session.user_id, c["id"], pending["box"])
    provider = Provider()
    try:
        data = provider_envelope("dataRange", provider.get("dataRange", token["access_token"]))
        subject = data.get("userId")
        if not isinstance(subject, str) or not 1 <= len(subject) <= 256:
            fail("PROVIDER_SUBJECT_INVALID", 503)
        return store("complete", session, cookie_hash=digest(cookie), provider_subject=subject)
    except Unauthorized:
        fail("REAUTH_REQUIRED")
    finally:
        provider.close()


SAFE_CONNECTION = (
    "id,state,generation,revision,created_at,last_sync_at,provider,environment,data_kind"
)


def connection(session, connection_id=None):
    suffix = (
        "&id=eq." + str(connection_id)
        if connection_id
        else "&state=in.(active,refreshing,reauth_required)"
    )
    rows = database_call(
        session,
        "integration_connections?select="
        + SAFE_CONNECTION
        + suffix
        + "&order=created_at.desc&limit=1",
    )
    return rows[0] if rows else None


def rows(session, cid):
    result = []
    for offset in range(0, 3001, 1000):
        page = database_call(
            session,
            f"integration_records?connection_id=eq.{cid}&select=*&order=imported_at,id&limit=1000&offset={offset}",
        )
        result.extend(page)
        if len(result) > 3000:
            fail("RECORD_RETENTION_LIMIT", 429)
        if len(page) < 1000:
            break
    return current_records(result)


def context(session):
    c = connection(session)
    if not c:
        return dict(
            connected=False,
            data_kind="synthetic",
            provider="dexcom",
            environment="sandbox",
            personal_source_available=False,
        )
    data = rows(session, c["id"])
    glucose = [r for r in data if r["kind"] == "egv" and timestamp(r["recorded_at"]) <= now()]
    origin = timestamp(glucose[-1]["recorded_at"]) if glucose else None
    return dict(
        connected=c["state"] in ("active", "refreshing"),
        source=c,
        data_kind="synthetic",
        provider="dexcom",
        environment="sandbox",
        personal_source_available=False,
        origin=origin.isoformat() if origin else None,
        lag_seconds=max(0, int((now() - origin).total_seconds())) if origin else None,
        eligibility=eligibility(data, origin) if origin else {},
        record_count=len(data),
    )


def status(session):
    try:
        require_owner(session)
    except HTTPException as e:
        if e.status_code in (403, 503):
            return dict(enabled=False, connected=False, personal_source_available=False)
        raise
    return dict(enabled=True, **context(session))


def active_token(session, cid, provider, force=False):
    value = store("credentials", session, connection_id=cid)
    if (
        not force
        and timestamp(value["expires_at"]) > now() + timedelta(seconds=30)
        and value["connection"]["state"] == "active"
    ):
        return decrypt(session.user_id, cid, value["box"])["access_token"]
    attempt = str(uuid4())
    claim = store("refresh_claim", session, connection_id=cid, attempt=attempt)
    if claim.get("busy"):
        fail("REFRESH_BUSY", 409)
    if claim.get("reauth"):
        fail("REAUTH_REQUIRED")
    try:
        old = decrypt(session.user_id, cid, claim["box"])
        replacement = provider.token("refresh_token", refresh_token=old["refresh_token"])
        require_owner(session)
        store(
            "refresh_finish",
            session,
            connection_id=cid,
            attempt=attempt,
            generation=claim["generation"],
            box=encrypt(session.user_id, cid, replacement),
            expires_at=(now() + timedelta(seconds=replacement["expires_in"])).isoformat(),
        )
        return replacement["access_token"]
    except Exception:
        # Best effort invalidation; an expired ambiguous lease also requires reauth.
        with suppress(Exception):
            store(
                "refresh_finish",
                session,
                connection_id=cid,
                attempt=attempt,
                generation=claim["generation"],
                error="REAUTH_REQUIRED",
            )
        fail("REAUTH_REQUIRED")


def sync(session, key, hours=24):
    require_owner(session)
    cleanup()
    c = connection(session)
    if not c:
        fail("CONNECTION_REQUIRED")
    provider = Provider()
    claimed = None
    try:
        access = active_token(session, c["id"], provider)
        claimed = store("sync_claim", session, connection_id=c["id"], run_id=str(key))
        if claimed.get("reused"):
            return claimed["run"]
        current = claimed["connection"]
        refreshed = False

        def get(resource, **params):
            nonlocal access, refreshed
            try:
                response = provider.get(resource, access, **params)
            except Unauthorized:
                if refreshed:
                    fail("REAUTH_REQUIRED")
                access = active_token(session, c["id"], provider, force=True)
                refreshed = True
                try:
                    response = provider.get(resource, access, **params)
                except Unauthorized:
                    fail("REAUTH_REQUIRED")
            provider_envelope(resource, response)
            if response.get("userId") != current["provider_subject"]:
                fail("PROVIDER_SUBJECT_CHANGED")
            return response

        changed = get(
            "dataRange",
            **(
                # The incremental request watermark needs an explicit UTC zone.
                # Offset-free dataRange response clocks use a different contract.
                {"lastSyncTime": timestamp(current["last_sync_at"]).strftime("%Y-%m-%dT%H:%M:%SZ")}
                if current["last_sync_at"]
                else {}
            ),
        )
        ranges = [
            v
            for k, v in changed.items()
            if k in ("egvs", "events") and isinstance(v, dict) and v.get("end")
        ]
        if ranges:
            latest = max(timestamp(v["end"]["systemTime"]) for v in ranges)
            if latest > timestamp(claimed["run"]["started_at"]):
                fail("FUTURE_SOURCE_TIME")
            if current["last_sync_at"]:
                saved = [
                    timestamp(r["recorded_at"])
                    for r in rows(session, c["id"])
                    if r["kind"] == "egv"
                ]
                if saved:
                    latest = max(latest, max(saved))
            end = min(latest + timedelta(seconds=1), timestamp(claimed["run"]["started_at"]))
            start = end - timedelta(hours=hours)
            if current["last_sync_at"] and any(
                not v.get("start") or timestamp(v["start"]["systemTime"]) < start for v in ranges
            ):
                # Do not acknowledge unseen corrections by advancing lastSyncTime.
                fail("BACKFILL_OUTSIDE_SELECTED_WINDOW")
        else:
            end = timestamp(claimed["run"]["started_at"])
            start = end  # No changed range must not erase previous records.
        collected = []
        counts = {"egv": 0, "event": 0}
        identities = {}
        cursor = start
        while cursor < end:
            until = min(cursor + timedelta(hours=12), end)
            params = dict(
                startDate=cursor.strftime("%Y-%m-%dT%H:%M:%S"),
                endDate=until.strftime("%Y-%m-%dT%H:%M:%S"),
            )
            for resource, kind, limit in (("egvs", "egv", 1000), ("events", "event", 600)):
                payload = get(resource, **params)
                records = payload.get("records")
                if payload.get("recordVersion") not in ("3.0", "3") or not isinstance(
                    records, list
                ):
                    fail("UNSUPPORTED_PROVIDER_SCHEMA")
                counts[kind] += len(records)
                if counts[kind] > limit:
                    fail("PROVIDER_ROW_BUDGET_EXCEEDED", 429)
                for raw in records:
                    row = normalize(kind, raw)
                    if not cursor <= timestamp(row["recorded_at"]) < until:
                        fail("PROVIDER_WINDOW_MISMATCH")
                    identity = (kind, row["provider_id"])
                    previous_hash = identities.get(identity)
                    if previous_hash and previous_hash != row["content_hash"]:
                        fail("PROVIDER_IDENTITY_CONFLICT")
                    if not previous_hash:
                        collected.append(row)
                        identities[identity] = row["content_hash"]
            cursor = until
        require_owner(session)
        return store(
            "sync_finish",
            session,
            connection_id=c["id"],
            run_id=str(key),
            provider_subject=current["provider_subject"],
            records=collected,
        )
    except Exception:
        if claimed and not claimed.get("reused"):
            with suppress(Exception):
                store("sync_fail", session, connection_id=c["id"], run_id=str(key))
        raise
    finally:
        provider.close()


NUTRIENTS = ("calories", "carbs_g", "protein_g", "fat_g", "fiber_g")


def review(session, selection):
    require_owner(session)
    ids = [str(m.meal_id) for m in selection.meals]
    if len(set(ids)) != len(ids):
        fail("DUPLICATE_MEALS")
    if selection.mode == "independent" and len(ids) > 10:
        fail("GROUP_LIMIT")
    if selection.mode == "combined_meal" and not selection.confirmed_combined:
        fail("COMBINED_REVIEW_REQUIRED")
    meals = database_call(session, "meals?select=*&id=in.(" + ",".join(ids) + ")")
    by_id = {m["id"]: m for m in meals}
    if set(by_id) != set(ids):
        fail("MEAL_NOT_FOUND", 404)
    safe = []
    for m in selection.meals:
        meal = by_id[str(m.meal_id)]
        if meal["revision"] != m.expected_revision:
            fail("STALE_MEAL_REVISION", 409)
        if meal["state"] == "cancelled" or meal["workspace"] != "personal":
            fail("PERSONAL_FOOD_SNAPSHOT_REQUIRED")
        safe.append(
            {
                k: meal.get(k)
                for k in (
                    "id",
                    "name",
                    "revision",
                    "state",
                    "workspace",
                    "recorded_at",
                    "consumed_at",
                    *NUTRIENTS,
                )
            }
        )
    ctx = context(session)
    if not ctx.get("connected") or not ctx.get("origin"):
        fail("SOURCE_NOT_READY")
    history = rows(session, ctx["source"]["id"])
    groups = []
    for i, group in enumerate([safe] if selection.mode == "combined_meal" else [[m] for m in safe]):
        totals = {
            n: None
            if any(m[n] is None for m in group)
            else float(sum(Decimal(str(m[n])) for m in group))
            for n in NUTRIENTS
        }
        groups.append(dict(ordinal=i, origin=ctx["origin"], meals=group, totals=totals))
    value = dict(
        schema_version="dexcom-sandbox-review-1",
        data_kind="synthetic",
        provider="dexcom",
        environment="sandbox",
        interpretation=selection.mode,
        retrospective=True,
        source=ctx["source"],
        origin=ctx["origin"],
        capture_time_policy="retrospective_snapshot; not availability at the historic origin",
        mapping_version="dexcom-v3-strict-1",
        history=history,
        meals=safe,
        groups=groups,
        eligibility=ctx["eligibility"],
        executable=False,
    )
    return dict(review=value, digest=digest(canonical(value)))
