"""Explicit managed-dev synthetic acceptance; no existing owner/meal/provider reads.

Creates at most two tagged disposable Auth owners in memory, writes only authored
synthetic context, enables a child-process-only comparison test, and deletes those
exact generated owners in finally. The running API environment remains default-off.
Never writes login credentials, JWTs or raw rows to evidence.
"""

import argparse
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
from datetime import datetime, timedelta, timezone
import json
import os
import secrets
from time import monotonic
from threading import Barrier, Event
from unittest.mock import patch
from uuid import uuid4

from fastapi.testclient import TestClient
from backend.app.db import transport
from backend.app.db.trusted import server_headers

TARGET = "https://ecynkzptuslkuhjikzfc.supabase.co"
BASE = "/api/v1/research/context-comparisons"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--managed-dev-synthetic-acceptance", action="store_true", required=True)
    parser.parse_args()
    if os.environ.get("SUPABASE_URL", "").rstrip("/") != TARGET:
        raise RuntimeError("Unexpected managed development target")
    if os.environ.get("GLYCOLENS_CONTEXT_COMPARISON_ENABLED", "false").lower() == "true":
        raise RuntimeError("Use a child of the default-off runtime, not an active new pilot")
    owners = []
    checks = []
    calls = [0]
    control_changed = False
    failed = False
    report = {}

    def remote(method, path, payload=None, headers=None, expected=(200, 201, 204)):
        calls[0] += 1
        if calls[0] > 80:
            raise RuntimeError("Direct fixture request budget exceeded")
        response = transport.request(
            method, TARGET + path, headers=headers or server_headers(), json=payload, timeout=30
        )
        if response.status_code not in expected:
            raise RuntimeError(
                f"Synthetic fixture transport rejected ({response.status_code}); response body omitted"
            )
        return response.json() if response.content else None

    def operator(enabled, users):
        return remote(
            "POST",
            "/rest/v1/rpc/app_set_context_comparison_control",
            {"p_enabled": enabled, "p_users": users},
        )

    started = monotonic()
    try:
        tag = "context-comparison-" + uuid4().hex
        for i in range(2):
            password = secrets.token_urlsafe(36)
            user = remote(
                "POST",
                "/auth/v1/admin/users",
                {
                    "email": f"{tag}-{i}@example.invalid",
                    "password": password,
                    "email_confirm": True,
                    "app_metadata": {"synthetic": True, "glycolens_disposable_test": tag},
                },
            )
            owners.append(
                {"id": user["id"], "password": password, "email": user["email"], "deleted": False}
            )
            remote("POST", "/rest/v1/rpc/app_initialize_user", {"p_user": user["id"]})
            login = remote(
                "POST",
                "/auth/v1/token?grant_type=password",
                {"email": user["email"], "password": password},
                headers={"apikey": os.environ["SUPABASE_ANON_KEY"]},
            )
            owners[-1]["token"] = login["access_token"]
        owner = owners[0]
        uid = owner["id"]
        source = str(uuid4())
        meal = str(uuid4())
        origin = datetime(2026, 1, 2, 12, tzinfo=timezone.utc)
        at = origin.isoformat()
        metadata = dict(
            scenario="lightgbm_warmup_48h_v1",
            inference_context_end=at,
            event_coverage_start=(origin - timedelta(hours=7)).isoformat(),
            event_coverage_end=at,
            meal_events=[],
        )
        remote(
            "POST",
            "/rest/v1/source_sessions",
            {
                "id": source,
                "user_id": uid,
                "mode": "simulation",
                "clock_at": at,
                "metadata": metadata,
            },
        )
        remote(
            "POST",
            "/rest/v1/cgm_readings",
            [
                {
                    "user_id": uid,
                    "source_session_id": source,
                    "source": "simulation",
                    "recorded_at": (origin - timedelta(minutes=5 * i)).isoformat(),
                    "glucose_mg_dl": 120 + i % 5,
                }
                for i in range(287, -1, -1)
            ],
        )
        remote(
            "POST",
            "/rest/v1/insulin_events",
            [
                {
                    "user_id": uid,
                    "source_session_id": source,
                    "source": "simulation",
                    "recorded_at": (origin - timedelta(hours=h)).isoformat(),
                    "event_type": kind,
                    "units": amount,
                    "source_unit": unit,
                    "insulin_kind": "R",
                }
                for h, kind, amount, unit in [(7, "basal", 1, "U/h"), (1, "bolus", 2, "U")]
            ],
        )
        remote(
            "POST",
            "/rest/v1/meals",
            {
                "id": meal,
                "user_id": uid,
                "name": "Authored managed-dev comparison dinner",
                "workspace": "simulation",
                "source_session_id": source,
                "meal_type": "dinner",
                "recorded_at": at,
                "consumed_at": at,
                "state": "logged",
                "calories": 300,
                "carbs_g": 40,
                "protein_g": 12,
                "fat_g": 8,
                "fiber_g": 3,
            },
        )
        os.environ["GLYCOLENS_CONTEXT_COMPARISON_ENABLED"] = "true"
        os.environ["GLYCOLENS_CONTEXT_COMPARISON_USERS"] = uid
        os.environ["GLYCOLENS_CONTEXT_LIGHTGBM_DIAGNOSTIC"] = "true"
        os.environ["GLYCOLENS_CORS_ORIGINS"] = "http://localhost:3001"
        from backend.app.main import app

        client = TestClient(app)
        auth = {"Authorization": "Bearer " + owner["token"], "Origin": "http://localhost:3001"}

        def api(method, path, payload=None, expected=200, headers=None):
            response = client.request(method, path, json=payload, headers=headers or auth)
            if response.status_code != expected:
                detail = response.json().get("detail", "")
                safe = (
                    detail
                    if detail
                    in {
                        "Application storage is unavailable",
                        "Session validation is unavailable",
                        "Session service is unavailable",
                        "Session is invalid or expired",
                        "Application database is unavailable",
                    }
                    else "bounded domain error"
                )
                raise RuntimeError(
                    f"Comparison API rejected {method} ({response.status_code}, {safe}); response body omitted"
                )
            return response.json()

        assert not api("GET", BASE + "/capabilities")["enabled"]
        checks.append("durable-default-off")
        operator(True, [uid])
        control_changed = True
        assert api("GET", BASE + "/capabilities")["enabled"]
        checks.append("real-auth-admission")
        selection = dict(
            meals=[dict(meal_id=meal, expected_revision=1)],
            input_workspace="simulation",
            source_policy="original_simulation",
            execution_source_id=source,
            mode="combined_meal",
            confirmed_combined=True,
            contexts=["C0", "C1", "C2", "C3"],
            models=["chronos", "lightgbm_withholding"],
        )
        preview = api("POST", BASE + "/previews", selection)
        assert len(preview["review"]["variants"]) == 8 and all(
            "input" not in v for v in preview["review"]["variants"]
        )
        checks.append("owned-authoritative-preview")
        command = dict(
            selection,
            expected_digest=preview["digest"],
            idempotency_key=str(uuid4()),
            confirmed_research=True,
        )
        creation_gate = Barrier(2)

        def concurrent_create(_):
            creation_gate.wait(timeout=20)
            return api("POST", BASE, command)

        with ThreadPoolExecutor(max_workers=2) as pool:
            creations = list(pool.map(concurrent_create, range(2)))
        assert (
            len({v["request_id"] for v in creations}) == 1
            and sum(v["reused"] for v in creations) == 1
        )
        rid = creations[0]["request_id"]
        checks.append("simultaneous-create-single-batch")
        assert api("POST", BASE, command) == {"request_id": rid, "reused": True}
        checks.append("real-create-idempotency")
        other = {"Authorization": "Bearer " + owners[1]["token"], "Origin": "http://localhost:3001"}
        api("GET", BASE + "/" + rid, expected=404, headers=other)
        api("POST", BASE + "/" + rid + "/execute-next", {}, expected=403, headers=other)
        checks.append("other-owner-api-denial")
        from backend.app.services.inference.context_comparisons import service

        original_budget = service.compute_budget
        entered, release = Event(), Event()

        @contextmanager
        def held_budget():
            # Hold the real budget/model lock at a deterministic fixture boundary.
            # No model or result is replaced; the second actual HTTP request must fail busy.
            with original_budget():
                entered.set()
                if not release.wait(timeout=30):
                    raise RuntimeError("Fixture lock probe timed out")
                yield

        with (
            patch.object(service, "compute_budget", held_budget),
            ThreadPoolExecutor(max_workers=2) as pool,
        ):
            first = pool.submit(api, "POST", BASE + "/" + rid + "/execute-next", {})
            try:
                assert entered.wait(timeout=30)
                api("POST", BASE + "/" + rid + "/execute-next", {}, expected=429)
            finally:
                release.set()
            value = first.result()
        checks.append("concurrent-execution-model-busy-single-commit")
        for _ in range(6):
            value = api("POST", BASE + "/" + rid + "/execute-next", {})
        assert (
            value["state"] == "PARTIAL"
            and sum(v["state"] == "SUCCEEDED" for v in value["variants"]) == 7
            and sum(v["state"] == "BLOCKED" for v in value["variants"]) == 1
        )
        assert all(v["attempt_count"] == 1 for v in value["variants"] if v["state"] == "SUCCEEDED")
        checks.append("seven-real-model-results-one-unsupported-C3")
        before = [(v["id"], v["attempt_count"]) for v in value["variants"]]
        api("POST", BASE + "/" + rid + "/execute-next", {})
        value = api("GET", BASE + "/" + rid)
        assert before == [(v["id"], v["attempt_count"]) for v in value["variants"]]
        checks.append("successful-variants-not-repeated")
        exported = api("GET", "/api/v1/me/export")["records"]
        for name in ("requests", "groups", "inputs", "variants", "group_variants"):
            assert exported["context_comparison_" + name]
        checks.append("owned-export-includes-comparison")
        unfinished = api("POST", BASE, dict(command, idempotency_key=str(uuid4())))["request_id"]
        api("POST", BASE + "/" + unfinished + "/invalidate", {"confirmed": True})
        assert api("GET", BASE + "/" + unfinished)["state"] == "INVALIDATED"
        assert api("GET", BASE + "/" + rid)["state"] == "PARTIAL"
        checks.append("explicit-close-affects-only-owned-unfinished-batch")
        operator(False, [])
        control_changed = False
        api("POST", BASE + "/" + rid + "/execute-next", {}, expected=403)
        assert api("GET", BASE + "/" + rid)["state"] == "PARTIAL"
        checks.append("disabled-execution-readable-results")
        api("DELETE", "/api/v1/me", {"password": owner["password"], "confirmation": "DELETE"})
        owner["deleted"] = True
        rows = remote("GET", f"/rest/v1/context_comparison_requests?user_id=eq.{uid}&select=id")
        assert not rows
        assert remote("GET", "/auth/v1/admin/users/" + owners[1]["id"])["id"] == owners[1]["id"]
        checks.append("fresh-password-deletion-cascades-comparison")
        report = dict(
            result="PASS",
            fixture="generated-tagged-owners-only",
            checks=checks,
            real_model_variants=7,
            unsupported_variants=1,
            provider_calls=0,
            existing_meal_reads=0,
            credentials_written=False,
            accuracy="NOT_EVALUATED",
            duration_seconds=round(monotonic() - started, 3),
        )
    except Exception:
        failed = True
        raise
    finally:
        if control_changed:
            operator(False, [])
        for owner in reversed(owners):
            if not owner["deleted"]:
                remote(
                    "DELETE",
                    "/auth/v1/admin/users/" + owner["id"],
                    {"should_soft_delete": False},
                    expected=(200, 204, 404),
                )
                owner["deleted"] = True
        if not failed:
            report["cleanup"] = dict(
                generated_owners_deleted=len(owners),
                durable_comparison_control="disabled",
                running_api_environment_unchanged=True,
            )
            print(json.dumps(report, sort_keys=True))


if __name__ == "__main__":
    main()
