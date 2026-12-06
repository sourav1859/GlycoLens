"""Opt-in metadata-only managed-dev read smoke with one generated disposable owner.

No model, provider, meal, history, execution-control or database-schema mutation.
The generated Auth owner is deleted by exact ID in finally; credentials stay in memory.
"""

import argparse
import json
import os
import secrets
from uuid import uuid4
from fastapi.testclient import TestClient
from backend.app.main import app
from backend.app.db import transport
from backend.app.db.trusted import server_headers

TARGET = "https://ecynkzptuslkuhjikzfc.supabase.co"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--managed-dev-synthetic-acceptance", action="store_true", required=True)
    parser.parse_args()
    if os.environ.get("SUPABASE_URL", "").rstrip("/") != TARGET:
        raise RuntimeError("Unexpected managed development target")
    owner = None
    checks = []

    def remote(method, path, body=None, headers=None):
        response = transport.request(
            method, TARGET + path, headers=headers or server_headers(), json=body, timeout=30
        )
        if response.status_code not in {200, 201, 204}:
            raise RuntimeError(
                f"Synthetic cloud transport rejected ({response.status_code}); payload omitted"
            )
        return response.json() if response.content else None

    try:
        tag = "forecast-activity-" + uuid4().hex
        password = secrets.token_urlsafe(36)
        created = remote(
            "POST",
            "/auth/v1/admin/users",
            dict(
                email=tag + "@example.invalid",
                password=password,
                email_confirm=True,
                app_metadata=dict(synthetic=True, glycolens_disposable_test=tag),
            ),
        )
        owner = created["id"]
        remote("POST", "/rest/v1/rpc/app_initialize_user", dict(p_user=owner))
        login = remote(
            "POST",
            "/auth/v1/token?grant_type=password",
            dict(email=created["email"], password=password),
            headers={"apikey": os.environ["SUPABASE_ANON_KEY"]},
        )
        with TestClient(app) as client:
            headers = {"Authorization": "Bearer " + login["access_token"]}
            for path in (
                "/forecast-activity",
                "/forecast-activity?source=dexcom",
                "/forecast-activity?kind=comparison",
                "/research/context-comparisons?compact=true",
                "/forecast-requests",
                "/integrations/dexcom/sandbox/forecast-requests",
            ):
                response = client.get("/api/v1" + path, headers=headers)
                if response.status_code != 200:
                    raise RuntimeError(
                        f"Synthetic read contract rejected ({response.status_code}); payload omitted"
                    )
                payload = response.json()
                if payload.get("activities", payload.get("requests", [])):
                    raise RuntimeError("Fresh synthetic owner unexpectedly received saved activity")
                assert response.headers["cache-control"] == "private, no-store"
                checks.append(path)
            assert client.get("/api/v1/forecast-activity").status_code == 401
            checks.append("unauthenticated-denied")
    finally:
        if owner:
            remote("DELETE", "/auth/v1/admin/users/" + owner)
    print(
        json.dumps(
            dict(
                checks=checks,
                generated_owner_deleted=bool(owner),
                existing_records_read=False,
                inference_calls=0,
                schema_changes=0,
            )
        )
    )


if __name__ == "__main__":
    main()
