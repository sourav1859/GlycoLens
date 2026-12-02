"""Bounded claim contention against one operator-prepared authored DB fixture.

This never calls a model or Dexcom. Fixture creation/deletion and durable control
restoration belong to the surrounding guarded operator transaction/run wrapper.
No login credentials are created, printed or retained by this script.
"""

import argparse
from concurrent.futures import ThreadPoolExecutor
import json
import os
from time import perf_counter
from uuid import UUID, uuid4

import httpx

from backend.app.core.settings import load_local_configuration
from backend.app.db.trusted import server_headers


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--owner", type=UUID, required=True)
    parser.add_argument("--session", type=UUID, required=True)
    parser.add_argument("--request", type=UUID, required=True)
    parser.add_argument("--create-admission", action="store_true",
                        help="Also race 24 authored creates against the five-request owner cap")
    args = parser.parse_args()
    load_local_configuration()
    base = os.environ["SUPABASE_URL"].rstrip("/")
    assert base == "https://ecynkzptuslkuhjikzfc.supabase.co"
    assert os.environ.get("GLYCOLENS_DEXCOM_FORECAST_ENABLED", "false").lower() != "true"
    url = base + "/rest/v1/rpc/app_sandbox_forecast"

    def call(index):
        started = perf_counter()
        response = httpx.post(
            url,
            headers=server_headers(),
            timeout=20,
            json={
                "p_user": str(args.owner),
                "p_op": "claim",
                "p_value": {
                    "session_id": str(args.session),
                    "request_id": str(args.request),
                    "attempt": str(uuid4()),
                },
            },
        )
        assert response.status_code == 200, "Claim transport failed"
        return bool(response.json().get("claimed")), perf_counter() - started

    started = perf_counter()
    with ThreadPoolExecutor(max_workers=8) as pool:
        values = list(pool.map(call, range(24)))
    assert sum(won for won, _ in values) == 1, "Durable single-flight violated"
    admission = None
    if args.create_admission:
        existing = httpx.get(base + f"/rest/v1/sandbox_forecast_requests?id=eq.{args.request}&user_id=eq.{args.owner}&select=context_id,review,digest",
                             headers=server_headers(), timeout=20)
        assert existing.status_code == 200 and len(existing.json()) == 1
        seed = existing.json()[0]
        def create(index):
            response = httpx.post(url, headers=server_headers(), timeout=20, json=dict(
                p_user=str(args.owner), p_op="create", p_value=dict(
                    session_id=str(args.session), context_id=seed["context_id"],
                    idempotency_key=str(uuid4()), digest=seed["digest"], review=seed["review"])))
            assert response.status_code == 200 or (response.status_code == 429 and response.json().get("code") == "PT429")
            return response.status_code == 200
        with ThreadPoolExecutor(max_workers=8) as pool:
            accepted = sum(pool.map(create, range(24)))
        assert accepted == 4, "Concurrent admission bypassed five-request owner cap"
        after = httpx.get(base + f"/rest/v1/sandbox_forecast_requests?user_id=eq.{args.owner}&select=id",
                          headers=server_headers(), timeout=20)
        assert after.status_code == 200 and len(after.json()) == 5
        admission = dict(attempts=24, accepted=4, rejected=20, retained_requests=5)
    print(
        json.dumps(
            dict(
                status="PASS_DURABLE_CLAIM_CONTENTION",
                attempts=24,
                workers=8,
                claims=1,
                reconciled_without_claim=23,
                elapsed_seconds=perf_counter() - started,
                maximum_latency_seconds=max(elapsed for _, elapsed in values),
                model_calls=0,
                provider_calls=0,
                login_credentials_created=False,
                create_admission=admission,
            )
        )
    )


if __name__ == "__main__":
    main()
