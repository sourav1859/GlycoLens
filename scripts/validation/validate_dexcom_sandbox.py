"""Opt-in development integration oracle using independently authored provider data.

Requires exactly two pre-created, tagged disposable owners in an ignored JSON
receipt, explicit deletion authorization, and a stopped local API cleanup worker.
Never contacts Dexcom: only the provider transport is replaced. App Auth, HTTP
contracts, encryption, trusted RPCs, RLS, export and deletion use the managed dev DB.
No credentials, JWTs or record contents are printed or written to the report.
"""

import argparse
from contextlib import ExitStack
from datetime import datetime, timedelta, timezone
import json
import os
from pathlib import Path
from urllib.parse import parse_qs, urlsplit
from unittest.mock import patch
from uuid import uuid4

import httpx
from fastapi.testclient import TestClient

from backend.app.core.settings import load_local_configuration
from backend.app.db.trusted import server_headers


def require(value, message):
    if not value:
        raise RuntimeError(message)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--private-owners", type=Path, required=True)
    parser.add_argument("--delete-second-disposable-owner", action="store_true", required=True)
    parser.add_argument("--api-worker-stopped", action="store_true", required=True)
    parser.add_argument("--report", type=Path, required=True)
    parser.add_argument("--contention-attempts", type=int, choices=(0, 100), default=0)
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[2]
    require(
        args.private_owners.resolve().is_relative_to(root / ".cache"),
        "Owner receipt must stay ignored",
    )
    load_local_configuration()
    url = os.environ["SUPABASE_URL"].rstrip("/")
    require(
        url == "https://ecynkzptuslkuhjikzfc.supabase.co", "Unexpected managed development project"
    )
    owners = json.loads(args.private_owners.read_text(encoding="utf-8"))
    require(
        len(owners) == 2 and not owners[1].get("deleted"), "Two live disposable owners required"
    )
    with httpx.Client(timeout=20) as remote:
        for owner in owners:
            admin = remote.get(
                url + "/auth/v1/admin/users/" + owner["id"], headers=server_headers()
            )
            require(admin.status_code == 200, "Disposable owner unavailable")
            user = admin.json()
            require(
                user["email"] == owner["email"]
                and user.get("app_metadata", {})
                .get("glycolens_disposable_test", "")
                .startswith("dexcom-sandbox-"),
                "Disposable-owner tag mismatch",
            )
            login = remote.post(
                url + "/auth/v1/token?grant_type=password",
                headers={"apikey": os.environ["SUPABASE_ANON_KEY"]},
                json={"email": owner["email"], "password": owner["password"]},
            )
            require(
                login.status_code == 200 and login.json()["user"]["id"] == owner["id"],
                "Disposable login failed",
            )
            owner["access_token"] = login.json()["access_token"]

        from backend.app.main import app
        from backend.app.services.integrations.dexcom import service
        from backend.app.services.integrations.dexcom.security import PREFIX

        origin = datetime(2026, 1, 2, 12, 10, 55, tzinfo=timezone.utc)
        values = [
            dict(
                recordId=str(uuid4()),
                systemTime=(origin - timedelta(minutes=5 * i)).isoformat(),
                displayTime="2026-01-02T07:10:55",
                unit="mg/dL",
                value=110 + i % 3,
                status=None,
                trend="flat",
            )
            for i in range(24)
        ]
        provider_calls = []

        class AuthoredProvider:
            def close(self):
                pass

            def token(self, grant_type, **_):
                provider_calls.append("token:" + grant_type)
                return dict(
                    access_token="independently-authored-access",
                    refresh_token="independently-authored-refresh",
                    token_type="Bearer",
                    expires_in=3600,
                )

            def get(self, resource, token, **params):
                require(token == "independently-authored-access", "Unexpected provider token")
                provider_calls.append(resource)
                if resource == "dataRange":
                    return dict(
                        recordType="dataRange",
                        recordVersion="3.0",
                        userId="independently-authored-subject",
                        egvs=dict(
                            start=dict(systemTime=values[-1]["systemTime"]),
                            end=dict(systemTime=origin.isoformat()),
                        ),
                    )
                start = datetime.fromisoformat(params["startDate"]).replace(tzinfo=timezone.utc)
                end = datetime.fromisoformat(params["endDate"]).replace(tzinfo=timezone.utc)
                records = (
                    [v for v in values if start <= datetime.fromisoformat(v["systemTime"]) < end]
                    if resource == "egvs"
                    else []
                )
                return dict(
                    userId="independently-authored-subject",
                    recordType=resource,
                    recordVersion="3.0",
                    records=records,
                )

        report = {
            "fixture_provenance": "independently authored; no captured Dexcom dataset",
            "provider_network_calls": 0,
            "checks": [],
        }

        def passed(name):
            report["checks"].append(name)

        with ExitStack() as stack:
            stack.enter_context(
                patch.dict(
                    os.environ,
                    GLYCOLENS_DEXCOM_SANDBOX_ENABLED="true",
                    GLYCOLENS_DEXCOM_TEST_USERS=",".join(o["id"] for o in owners),
                )
            )
            stack.enter_context(patch.object(service, "Provider", AuthoredProvider))
            client = stack.enter_context(TestClient(app, base_url="http://localhost:8000"))

            def call(owner, method, path, expected=200, **kwargs):
                headers = {
                    "Authorization": "Bearer " + owner["access_token"],
                    "Origin": "http://localhost:3001",
                }
                response = client.request(method, "/api/v1" + path, headers=headers, **kwargs)
                require(
                    response.status_code == expected,
                    f"Fixture request failed: {method} {path}, HTTP {response.status_code}; body omitted",
                )
                return response

            for owner in owners:
                profile = call(owner, "POST", "/me/bootstrap").json()
                if profile["onboarding"]["completed_at"]:
                    continue
                for step, preferences in [
                    ("preferences", dict(timezone="UTC", glucose_unit="mg/dL")),
                    ("source", dict(source_mode="personal")),
                    ("optional", {}),
                ]:
                    profile = call(
                        owner,
                        "PATCH",
                        "/me/onboarding",
                        json=dict(
                            revision=profile["onboarding"]["revision"],
                            step=step,
                            values=preferences,
                        ),
                    ).json()
                call(
                    owner,
                    "POST",
                    "/me/onboarding/complete",
                    json=dict(
                        revision=profile["onboarding"]["revision"],
                        notice_version="research-v1",
                        acknowledged=True,
                    ),
                )
            passed("real managed Auth and app onboarding for two tagged owners")
            a, b = owners
            base = PREFIX.removeprefix("/api/v1")
            authorization = call(b, "POST", base + "/connect").json()["authorization_url"]
            state = parse_qs(urlsplit(authorization).query)["state"][0]
            callback = client.get(
                PREFIX + "/callback",
                params=dict(state=state, code="independently-authored-code-" + str(uuid4())),
                follow_redirects=False,
            )
            require(
                callback.status_code == 303
                and callback.headers["location"].endswith("dexcom=pending"),
                "Owner-bound callback failed",
            )
            call(a, "POST", base + "/complete", expected=422, json={})
            cid = call(b, "POST", base + "/complete", json={}).json()["connection_id"]
            passed("callback exchange and handoff; wrong app owner denied")
            require(
                call(a, "GET", base + "/timeline").json()["points"] == [],
                "Foreign timeline exposure",
            )
            call(a, "POST", base + "/disconnect", expected=404, json=dict(connection_id=cid))
            extra_connection = None
            key = str(uuid4())
            if args.contention_attempts:
                from concurrent.futures import ThreadPoolExecutor
                import time
                import tracemalloc

                authorization = call(a, "POST", base + "/connect").json()["authorization_url"]
                state = parse_qs(urlsplit(authorization).query)["state"][0]
                callback = client.get(
                    PREFIX + "/callback",
                    params=dict(state=state, code="independently-authored-code-" + str(uuid4())),
                    follow_redirects=False,
                )
                require(
                    callback.status_code == 303
                    and callback.headers["location"].endswith("dexcom=pending"),
                    "Second-owner fixture callback failed",
                )
                extra_connection = call(a, "POST", base + "/complete", json={}).json()[
                    "connection_id"
                ]
                count_before = len(provider_calls)
                started = time.monotonic()
                tracemalloc.start()

                def attempt(index):
                    owner = owners[index % 2]
                    before = time.monotonic()
                    result = client.post(
                        PREFIX + "/sync",
                        headers={"Authorization": "Bearer " + owner["access_token"]},
                        json=dict(idempotency_key=str(uuid4()), hours=24),
                    )
                    return (
                        owner["id"],
                        result.status_code,
                        result.json() if result.status_code == 200 else None,
                        time.monotonic() - before,
                    )

                with ThreadPoolExecutor(max_workers=8) as pool:
                    results = list(pool.map(attempt, range(args.contention_attempts)))
                elapsed = time.monotonic() - started
                _, peak = tracemalloc.get_traced_memory()
                tracemalloc.stop()
                successes = [r for r in results if r[1] == 200]
                require(
                    len(successes) == 2 and all(r[1] in (200, 409) for r in results),
                    "Unexpected concurrent sync admission",
                )
                require(
                    {r[0] for r in successes} == {o["id"] for o in owners},
                    "One active sync per owner not preserved",
                )
                require(
                    len(provider_calls) - count_before == 10,
                    "Rejected jobs called provider or retried unboundedly",
                )
                require(
                    elapsed < 60 and peak < 128 * 1024 * 1024,
                    "Fixture contention latency/allocation budget exceeded",
                )
                receipt = next(r[2] for r in successes if r[0] == b["id"])
                key = receipt["id"]
                report["contention"] = dict(
                    attempts=100,
                    owners=2,
                    concurrency=8,
                    succeeded=2,
                    rejected_busy_or_cooldown=98,
                    seconds=round(elapsed, 3),
                    p95_request_seconds=round(sorted(r[3] for r in results)[94], 3),
                    peak_python_traced_bytes=peak,
                    provider_calls=10,
                    scope="authored 24-point workload; traced Python allocations are not full process RSS",
                )
                passed(
                    "100 concurrent authored sync attempts across two real Auth owners admit one job each; rejected jobs make no provider calls"
                )
            else:
                receipt = call(
                    b, "POST", base + "/sync", json=dict(idempotency_key=key, hours=24)
                ).json()
            require(
                receipt["state"] == "succeeded" and receipt["record_count"] == 24,
                "Atomic authored sync failed",
            )
            call_count = len(provider_calls)
            call(b, "POST", base + "/sync", json=dict(idempotency_key=key, hours=24))
            require(len(provider_calls) == call_count, "Idempotency refetched provider data")
            require(
                len(call(b, "GET", base + "/timeline").json()["points"]) == 24,
                "Timeline count mismatch",
            )
            if extra_connection:
                require(
                    call(a, "GET", base + "/status").json()["source"]["id"] == extra_connection,
                    "Owner source isolation failed",
                )
            call(a, "POST", base + "/disconnect", expected=404, json=dict(connection_id=cid))
            passed("atomic 24-point sync, receipt replay, owned timeline and foreign-ID denial")
            meals = [
                dict(
                    id=str(uuid4()),
                    user_id=b["id"],
                    name="Independently authored portion " + str(i),
                    recorded_at=origin.isoformat(),
                    workspace="personal",
                    carbs_g=v,
                    calories=100,
                    protein_g=1,
                    fat_g=1,
                    fiber_g=1,
                )
                for i, v in enumerate((15.4, 30.0))
            ]
            inserted = remote.post(url + "/rest/v1/meals", headers=server_headers(), json=meals)
            require(inserted.status_code == 201, "Authored meal fixture insertion failed")
            selection = dict(
                meals=[dict(meal_id=m["id"], expected_revision=1) for m in meals],
                mode="combined_meal",
                confirmed_combined=True,
            )
            preview = call(b, "POST", base + "/review", json=selection).json()
            require(
                preview["review"]["groups"][0]["totals"]["carbs_g"] == 45.4
                and preview["review"]["executable"] is False,
                "Combined review mismatch",
            )
            only = call(
                b, "POST", base + "/review", json={**selection, "meals": selection["meals"][1:]}
            ).json()
            require(
                only["review"]["groups"][0]["totals"]["carbs_g"] == 30.0,
                "Removed portion counted twice",
            )
            snapshot = call(
                b,
                "POST",
                base + "/snapshots",
                json={
                    **selection,
                    "expected_digest": preview["digest"],
                    "confirmed_hypothetical": True,
                },
            ).json()
            call(b, "POST", base + "/execute", expected=422)
            require(
                remote.patch(
                    url + "/rest/v1/meals?id=eq." + meals[0]["id"],
                    headers=server_headers(),
                    json=dict(revision=2, carbs_g=20),
                ).status_code
                in (200, 204),
                "Fixture revision correction failed",
            )
            call(
                b,
                "POST",
                base + "/snapshots",
                expected=409,
                json={
                    **selection,
                    "expected_digest": preview["digest"],
                    "confirmed_hypothetical": True,
                },
            )
            frozen = call(b, "GET", base + "/snapshots").json()["snapshots"]
            require(
                frozen[0]["id"] == snapshot["snapshot_id"]
                and frozen[0]["review"]["groups"][0]["totals"]["carbs_g"] == 45.4,
                "Saved context was rewritten",
            )
            passed(
                "45.4 to 30.0 g dynamic review, explicit snapshot, stale-revision denial and immutable history"
            )
            call(b, "POST", base + "/disconnect", json=dict(connection_id=cid))
            exported = call(b, "GET", "/me/export").json()
            encoded = json.dumps(exported)
            require(
                len(
                    [
                        r
                        for r in exported["records"]["integration_records"]
                        if r["connection_id"] == cid
                    ]
                )
                == 24
                and any(
                    s["id"] == snapshot["snapshot_id"]
                    for s in exported["records"]["glucose_context_snapshots"]
                ),
                "Disconnect/export retention mismatch",
            )
            require(
                not any(
                    s in encoded
                    for s in (
                        "independently-authored-access",
                        "independently-authored-refresh",
                        "ciphertext",
                        "dexcom_credentials",
                    )
                ),
                "Export exposed private credentials",
            )
            passed(
                "disconnect preserves research copies; export excludes tokens and private storage"
            )
            call(b, "DELETE", "/me", json=dict(password=b["password"], confirmation="DELETE"))
            call(b, "GET", "/me", expected=401)
            call(a, "GET", "/me")
            for table in (
                "integration_connections",
                "integration_sync_runs",
                "integration_records",
                "glucose_context_snapshots",
                "meals",
            ):
                remaining = remote.get(
                    url + "/rest/v1/" + table,
                    headers=server_headers(),
                    params=dict(user_id="eq." + b["id"], select="id"),
                )
                require(
                    remaining.status_code == 200 and remaining.json() == [],
                    "Deleted fixture owner retained rows",
                )
            passed(
                "fresh-password hard deletion removes fixture tree, rejects stale session and preserves other owner"
            )
            b["deleted"] = True
            if extra_connection:
                call(a, "POST", base + "/disconnect", json=dict(connection_id=extra_connection))
                # Exact run-created connection of the verified disposable owner only.
                removed = remote.delete(
                    url + "/rest/v1/integration_connections",
                    headers=server_headers(),
                    params=dict(id="eq." + extra_connection, user_id="eq." + a["id"]),
                )
                require(
                    removed.status_code in (200, 204), "Scoped contention fixture cleanup failed"
                )
                passed(
                    "exact first-owner contention fixture removed without deleting its app account or unrelated records"
                )
            logout = remote.post(
                url + "/auth/v1/logout?scope=local",
                headers={
                    "apikey": os.environ["SUPABASE_ANON_KEY"],
                    "Authorization": "Bearer " + a["access_token"],
                },
            )
            require(logout.status_code in (200, 204), "Temporary fixture session cleanup failed")
        # Persist no JWTs in the private receipt either; the remaining owner can log in normally.
        for owner in owners:
            owner.pop("access_token", None)
        args.private_owners.write_text(json.dumps(owners, indent=2) + "\n", encoding="utf-8")
        report.update(
            status="PASS",
            formal_scope="selected integration variants, not all 100 plan cases",
            authored_provider_calls=len(provider_calls),
        )
        args.report.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
        print(json.dumps(report))


if __name__ == "__main__":
    try:
        main()
    except Exception as error:
        # A stack trace can contain private requests/credentials. Print only class.
        print(
            json.dumps(
                {
                    "status": "FAIL",
                    "error_class": type(error).__name__,
                    "detail": str(error)
                    if isinstance(error, RuntimeError)
                    else "Private response omitted",
                }
            )
        )
        raise SystemExit(1) from None
