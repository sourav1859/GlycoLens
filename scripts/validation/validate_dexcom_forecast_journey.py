"""Opt-in authored meal/trend acceptance against dedicated managed development.

Real managed Auth, RLS, meals, RPC, export and hard deletion; an explicitly
substituted deterministic adapter tests plumbing, never model accuracy. The live
Docker execution flag stays off. Only this process permits two run-tagged owners.
Passwords/tokens remain in memory. The ignored report contains outcomes only.
"""

import argparse
from contextlib import ExitStack
from datetime import datetime, timedelta, timezone
import json
import os
from pathlib import Path
import secrets
import socket
import subprocess
import sys
import time
from unittest.mock import patch
from uuid import uuid4

import httpx
from fastapi.testclient import TestClient

from backend.app.core.settings import load_local_configuration
from backend.app.db.trusted import server_headers

ROOT = Path(__file__).resolve().parents[2]
TARGET = "https://ecynkzptuslkuhjikzfc.supabase.co"
BASE = "/integrations/dexcom/sandbox"


def worker_model(mode, port, receipt):
    """Isolated real HTTP worker; process kill/restart is real, model is authored."""
    from backend.app.main import app
    from backend.app.services.integrations.dexcom import forecasting as f, service
    from research.models.adapters import ForecastResult, QuantileForecast
    import uvicorn

    def predict(spec, request):
        receipt.write_text('{"entered_model":true}\n', encoding="utf-8")
        time.sleep(600 if mode == "hung" else 8)
        return ForecastResult(
            model_id=spec.identity["model_id"], model_version=spec.identity["model_version"],
            context_start=request.context_start, context_end=request.context_end,
            forecast_timestamps=request.forecast_timestamps, median=(110.,)*24,
            quantiles=tuple(QuantileForecast(q, (v,)*24) for q, v in ((.1, 90.), (.5, 110.), (.9, 130.))),
            latency_ms=4000)

    with patch.object(f, "loader_available", return_value=True), \
         patch.object(f.TrendSpec, "predict", predict), \
         patch.object(service, "Provider", side_effect=AssertionError("Provider called")):
        uvicorn.run(app, host="127.0.0.1", port=port, workers=1, access_log=False, log_level="error")


def run(report_path, *, process_recovery=True, skip_hung=False, real_model=True):
    load_local_configuration()
    assert os.environ["SUPABASE_URL"].rstrip("/") == TARGET
    assert os.environ.get("GLYCOLENS_DEXCOM_FORECAST_ENABLED", "false").lower() != "true"
    assert report_path.resolve().is_relative_to(ROOT / ".cache")
    tag = "dexcom-sandbox-df25-" + uuid4().hex[:12]
    owners, foods = [], []
    report = dict(status="RUNNING", fixture_tag=tag, checks=[], provider_calls=0,
                  real_model_calls=0, stub_model_calls=0, credentials_persisted=False)
    stage = "preflight"
    client = httpx.Client(timeout=25)

    def remote(method, path, body=None, token=None, expected=(200,)):
        headers = server_headers() if token is None else {
            "apikey": os.environ["SUPABASE_ANON_KEY"], "Authorization": "Bearer " + token}
        headers = {**headers, "Prefer": "return=representation"}
        r = client.request(method, TARGET + path, headers=headers, json=body)
        assert r.status_code in expected, f"Managed transport {method} {path.split('?')[0]} failed ({r.status_code}); body omitted"
        return r.json() if r.content else None

    def control(enabled):
        return remote("POST", "/rest/v1/rpc/app_set_sandbox_forecast_control", {"p_enabled": enabled})

    def check(name):
        report["checks"].append(name)

    def login(owner):
        value = remote("POST", "/auth/v1/token?grant_type=password",
                       dict(email=owner["email"], password=owner["password"]))
        assert value["user"]["id"] == owner["id"]
        owner["token"] = value["access_token"]

    try:
        state = remote("POST", "/rest/v1/rpc/app_sandbox_forecast",
                       dict(p_user=str(uuid4()), p_op="control", p_value={}), expected=(401, 403, 400))
        del state
        for alias in ("a", "b"):
            stage = "auth fixture " + alias
            owner = dict(email=f"{tag}-{alias}@example.invalid", password=secrets.token_urlsafe(32))
            user = remote("POST", "/auth/v1/admin/users", {
                **owner, "email_confirm": True, "app_metadata": {
                    "glycolens_disposable_test": tag, "synthetic": True}}, expected=(200, 201))
            owner["id"] = user["id"]
            owners.append(owner)
            login(owner)
        from backend.app.main import app
        from backend.app.services.integrations.dexcom import forecasting as f, service
        from research.models.adapters import ForecastResult, QuantileForecast
        pinned_predict = f.TrendSpec.predict

        origin = datetime.now(timezone.utc).replace(microsecond=154000) - timedelta(minutes=10)

        def authored_prediction(spec, request):
            report["stub_model_calls"] += 1
            assert not request.past_covariates and not request.known_covariates
            return ForecastResult(
                model_id=spec.identity["model_id"], model_version=spec.identity["model_version"],
                context_start=request.context_start, context_end=request.context_end,
                forecast_timestamps=request.forecast_timestamps, median=(110.0,) * 24,
                quantiles=tuple(QuantileForecast(q, (v,) * 24)
                               for q, v in ((.1, 90.), (.5, 110.), (.9, 130.))), latency_ms=1)

        with ExitStack() as stack:
            stack.enter_context(patch.dict(os.environ, {
                "GLYCOLENS_DEXCOM_FORECAST_ENABLED": "true",
                "GLYCOLENS_DEXCOM_SANDBOX_ENABLED": "true",
                "GLYCOLENS_DEXCOM_TEST_USERS": ",".join(o["id"] for o in owners),
                "GLYCOLENS_DELETION_CLEANUP_WORKER": "0"}))
            stack.enter_context(patch.object(f, "loader_available", return_value=True))
            stack.enter_context(patch.object(f.TrendSpec, "predict", authored_prediction))
            stack.enter_context(patch.object(service, "Provider", side_effect=AssertionError("Provider called")))
            api = stack.enter_context(TestClient(app, base_url="http://localhost:8000"))

            def call(owner, method, path, body=None, expected=200, origin_header="http://localhost:3001"):
                headers = {"Origin": origin_header}
                if owner:
                    headers["Authorization"] = "Bearer " + owner["token"]
                r = api.request(method, "/api/v1" + path, json=body, headers=headers)
                assert r.status_code == expected, f"API {method} {path} returned {r.status_code}, expected {expected}; body omitted"
                return r.json()

            stage = "bootstrap and authored imported history"
            for owner in owners:
                profile = call(owner, "POST", "/me/bootstrap", {})
                for step, values in (("preferences", {"timezone": "America/New_York", "glucose_unit": "mg/dL"}),
                                     ("source", {"source_mode": "personal"}), ("optional", {})):
                    profile = call(owner, "PATCH", "/me/onboarding", {
                        "revision": profile["onboarding"]["revision"], "step": step, "values": values})
                call(owner, "POST", "/me/onboarding/complete", {
                    "revision": profile["onboarding"]["revision"], "notice_version": "research-v1", "acknowledged": True})
                cid = str(uuid4())
                owner["connection"] = cid
                remote("POST", "/rest/v1/integration_connections", dict(
                    id=cid, user_id=owner["id"], state="active", client_identity=tag,
                    generation=str(uuid4()), revision=1), expected=(201,))
                points = []
                for i in range(24):
                    at = (origin - timedelta(minutes=5 * (23-i))).isoformat()
                    points.append(dict(id=str(uuid4()), user_id=owner["id"], connection_id=cid,
                        kind="egv", provider_id=str(uuid4()), recorded_at=at,
                        imported_at=datetime.now(timezone.utc).isoformat(),
                        first_seen_at=datetime.now(timezone.utc).isoformat(),
                        content_hash=f"authored-{tag}-{i}", version=1, raw={},
                        normalized=dict(quality="exact", unit="mg/dL", glucose_mg_dl=110)))
                remote("POST", "/rest/v1/integration_records", points, expected=(201,))
            a, b = owners
            control(True)
            check("two real managed Auth owners onboarded; independently authored imported CGM")

            stage = "save dinner and independent food entry"
            meal_bodies, refs = [], []
            for i, carbs in enumerate((15.4, 30.0)):
                food = str(uuid4())
                foods.append(food)
                remote("POST", "/rest/v1/foods", dict(id=food, name="Authored dinner food",
                    source="synthetic_test", source_food_id=tag + "-" + str(i), nutrient_basis_g=100,
                    calories=100, carbs_g=carbs, protein_g=5, fat_g=3, fiber_g=1), expected=(201,))
                body = dict(workspace="personal", name="Authored dinner " + str(i),
                    recorded_at=datetime.now(timezone.utc).isoformat(), state="logged",
                    consumed_at=datetime.now(timezone.utc).isoformat(), meal_type="dinner",
                    confirmed=True, idempotency_key=str(uuid4()), items=[dict(food_id=food, grams=100)])
                saved = call(a, "POST", "/meals", body)
                meal_bodies.append(body)
                refs.append(dict(meal_id=saved["meal_id"], expected_revision=1))
            untouched_b = call(b, "GET", "/meals?workspace=personal")
            assert not untouched_b["meals"]
            original_meals = [call(a, "GET", "/meals/" + ref["meal_id"]) for ref in refs]
            original_nutrition = call(a, "GET", "/nutrition?workspace=personal")
            check("real dinner saves retain personal dates, dinner type and authoritative 15.4g/30g")

            selection = dict(meals=refs, mode="combined_meal", confirmed_combined=True)

            def create(owner=a, **changes):
                selected = {**selection, **changes}
                pre = call(owner, "POST", BASE + "/forecast-previews", selected)
                body = {**selected, "context_id": pre["review"]["context_id"],
                        "expected_digest": pre["digest"], "idempotency_key": str(uuid4()),
                        "confirmed_hypothetical": True}
                receipt = call(owner, "POST", BASE + "/forecast-requests", body)
                return receipt["request_id"], body, pre

            stage = "authenticated capabilities and tampering"
            caps = call(a, "GET", BASE + "/forecast-capabilities")
            assert caps["history_ready"] and caps["options"][0]["available"]
            assert not any(x["available"] for x in caps["options"][1:])
            call(None, "GET", BASE + "/forecast-capabilities", expected=401)
            call(a, "POST", BASE + "/forecast-previews", selection, expected=403, origin_header="https://untrusted.invalid")
            for key, value in (("totals", {"carbs_g": 0}), ("history", []),
                               ("alignment", {}), ("model_path", "arbitrary")):
                call(a, "POST", BASE + "/forecast-previews", {**selection, key: value}, expected=422)
            for mode in ("actual_dinner_time", "future", "unknown"):
                call(a, "POST", BASE + "/forecast-previews", {**selection, "time_mode": mode}, expected=422)
            for option in ("lightgbm_cgm", "lightgbm_events"):
                call(a, "POST", BASE + "/forecast-previews", {**selection, "option": option}, expected=422)
            check("active scoped capabilities, anonymous/origin/tampered-field/time/model rejection")

            stage = "combined execute, idempotency and shared independent groups"
            rid, body, pre = create()
            assert pre["review"]["groups"][0]["totals"]["carbs_g"] == 45.4
            assert call(a, "POST", BASE + "/forecast-requests", body)["request_id"] == rid
            call(a, "POST", BASE + "/forecast-requests", {**body, "expected_digest": "0"*64}, expected=409)
            call(b, "GET", BASE + "/forecast-requests/" + rid, expected=404)
            call(b, "POST", BASE + "/forecast-requests/" + rid + "/execute", {}, expected=404)
            result = call(a, "POST", BASE + f"/forecast-requests/{rid}/execute", {})
            assert result["state"] == "SUCCEEDED" and not result["result"]["meal_inputs_used"]
            assert len(result["result"]["forecast"]) == 24
            assert call(a, "POST", BASE + f"/forecast-requests/{rid}/execute", {}) == result
            independent, _, _ = create(mode="independent", confirmed_combined=False)
            result2 = call(a, "POST", BASE + f"/forecast-requests/{independent}/execute", {})
            assert len(result2["groups"]) == 2
            assert len({g["prediction_id"] for g in result2["groups"]}) == 1
            assert report["stub_model_calls"] == 2
            assert [call(a, "GET", "/meals/" + ref["meal_id"]) for ref in refs] == original_meals
            current_nutrition = call(a, "GET", "/nutrition?workspace=personal")
            assert all(current_nutrition[k] == original_nutrition[k] for k in ("day","timezone","days","meals","workspace"))
            check("combined and two separate groups: one prediction per request; duplicate success never recomputes")
            check("source-time forecasts preserve exact original meals/dates and personal daily nutrition")

            stage = "model failure, retry and immutable history after meal revision"
            retry_id, _, _ = create()
            with patch.object(f.TrendSpec, "predict", side_effect=RuntimeError("authored unavailable loader")):
                call(a, "POST", BASE + f"/forecast-requests/{retry_id}/execute", {}, expected=503)
            assert call(a, "GET", BASE + f"/forecast-requests/{retry_id}")["state"] == "FAILED_RETRYABLE"
            assert call(a, "POST", BASE + f"/forecast-requests/{retry_id}/execute", {})["state"] == "SUCCEEDED"
            stale_id, _, _ = create()
            edited = {**meal_bodies[0], "revision": 1, "idempotency_key": str(uuid4()),
                      "items": [dict(food_id=foods[0], grams=200)]}
            call(a, "PATCH", "/meals/" + refs[0]["meal_id"], edited)
            before = report["stub_model_calls"]
            invalidated = call(a, "POST", BASE + f"/forecast-requests/{stale_id}/execute", {})
            assert invalidated["state"] == "INVALIDATED" and invalidated["result"] is None
            assert report["stub_model_calls"] == before
            assert call(a, "GET", BASE + "/forecast-requests/" + rid) == result
            refs[0]["expected_revision"] = 2
            revised = call(a, "POST", BASE + "/forecast-previews", selection)
            assert revised["digest"] != pre["digest"]
            assert revised["review"]["groups"][0]["totals"]["carbs_g"] == 60.8
            check("retryable adapter failure recovers; meal edit invalidates pending work and preserves completed facts")

            stage = "late completion across disable-enable epoch and status failure"
            late_id, _, _ = create()
            def toggled(spec, req):
                output = authored_prediction(spec, req)
                control(False)
                control(True)
                return output
            with patch.object(f.TrendSpec, "predict", toggled):
                invalidated = call(a, "POST", BASE + f"/forecast-requests/{late_id}/execute", {})
                assert invalidated["state"] == "INVALIDATED"
            assert call(a, "GET", BASE + f"/forecast-requests/{late_id}")["result"] is None
            check("off-on epoch rejects old result despite unchanged connection generation")

            stage = "real HTTP timeout and killed worker recovery"
            assert call(b, "GET", "/meals?workspace=personal") == untouched_b
            bmeal = call(b, "POST", "/meals", {**meal_bodies[1], "idempotency_key": str(uuid4())})
            bref = [dict(meal_id=bmeal["meal_id"], expected_revision=1)]
            worker = None
            try:
                for mode in (("delayed",) if skip_hung else ("delayed", "hung")) if process_recovery else ():
                    job, _, _ = create(owner=b, meals=bref)
                    with socket.socket() as sock:
                        sock.bind(("127.0.0.1", 0))
                        port = sock.getsockname()[1]
                    receipt = ROOT / ".cache" / (tag + "-" + mode + ".json")
                    with (ROOT / ".cache" / (tag + "-worker.log")).open("w", encoding="utf-8") as log:
                        worker = subprocess.Popen([
                            sys.executable, str(ROOT / ".cache/gl24-python.py"), __file__,
                            "--worker-model", mode, "--port", str(port), "--worker-receipt", str(receipt)],
                            cwd=ROOT, env=os.environ.copy(), stdout=log, stderr=log,
                            creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
                    address = f"http://127.0.0.1:{port}"
                    for _ in range(100):
                        assert worker.poll() is None, "Authored worker exited before readiness"
                        try:
                            if httpx.get(address + "/health", timeout=.5).status_code == 200:
                                break
                        except httpx.HTTPError:
                            pass
                        time.sleep(.1)
                    else:
                        raise AssertionError("Authored worker readiness timed out")
                    headers = {"Authorization": "Bearer " + b["token"], "Origin": "http://localhost:3001"}
                    try:
                        httpx.post(address + "/api/v1" + BASE + f"/forecast-requests/{job}/execute",
                                   headers=headers, json={}, timeout=.1)
                        raise AssertionError("Authored slow request did not time out")
                    except httpx.TimeoutException:
                        pass
                    for _ in range(80):
                        if receipt.exists():
                            break
                        time.sleep(.1)
                    assert receipt.exists(), "HTTP timeout happened before admitted computation"
                    running = call(b, "GET", BASE + f"/forecast-requests/{job}")
                    assert running["state"] == "RUNNING" and running["result"] is None
                    duplicate = httpx.post(address + "/api/v1" + BASE + f"/forecast-requests/{job}/execute",
                                           headers=headers, json={}, timeout=15)
                    assert duplicate.status_code == 429
                    before = report["stub_model_calls"]
                    simultaneous = call(b, "POST", BASE + f"/forecast-requests/{job}/execute", {})
                    assert simultaneous["state"] in ("RUNNING", "SUCCEEDED")
                    assert report["stub_model_calls"] == before
                    check("a second API process reconciles the same active claim without recomputing")
                    if mode == "delayed":
                        for _ in range(60):
                            recovered = call(b, "GET", BASE + f"/forecast-requests/{job}")
                            if recovered["state"] == "SUCCEEDED":
                                break
                            time.sleep(.1)
                        assert recovered["state"] == "SUCCEEDED"
                        check("real HTTP timeout keeps computation running; duplicate blocked; polling recovers one result")
                    else:
                        worker.kill()
                        worker.wait(timeout=10)
                        worker = None
                        assert call(b, "GET", BASE + f"/forecast-requests/{job}")["state"] == "RUNNING"
                        assert call(b, "POST", BASE + f"/forecast-requests/{job}/execute", {})["state"] == "RUNNING"
                        # Reconciliation uses the real 300-second lease; never edit durable timestamps.
                        report["waiting_for_real_lease_expiry"] = True
                        report_path.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
                        while datetime.now(timezone.utc) <= datetime.fromisoformat(running["lease_until"].replace("Z", "+00:00")):
                            time.sleep(1)
                        assert call(b, "POST", BASE + f"/forecast-requests/{job}/execute", {})["state"] == "SUCCEEDED"
                        report["waiting_for_real_lease_expiry"] = False
                        check("actual hung worker killed; restart cannot claim before lease; real lease expiry permits bounded retry")
                    if worker:
                        worker.kill()
                        worker.wait(timeout=10)
                        worker = None
                    if mode == "delayed" and not skip_hung and real_model:
                        # The full matrix otherwise creates six B jobs against the
                        # intentional five-request cap. Retire this verified fixture
                        # phase only; keep its observations and preserve the cap.
                        fixture_user = remote("GET", "/auth/v1/admin/users/" + b["id"])
                        assert fixture_user["app_metadata"]["glycolens_disposable_test"] == tag
                        assert call(b, "GET", BASE + f"/forecast-requests/{job}")["state"] == "SUCCEEDED"
                        deleted = remote("DELETE", f"/rest/v1/sandbox_forecast_requests?id=eq.{job}&user_id=eq.{b['id']}&state=eq.SUCCEEDED",
                                         expected=(200,))
                        assert len(deleted) == 1 and deleted[0]["id"] == job
                        check("full-matrix phase cleanup retires one verified completed B fixture within the five-request cap")
            finally:
                if worker and worker.poll() is None:
                    worker.kill()
                    worker.wait(timeout=10)

            if real_model:
                stage = "pinned real Chronos on authored managed context"
                real_job, _, _ = create(owner=b, meals=bref)
                with patch.object(f.TrendSpec, "predict", pinned_predict):
                    report["real_model_calls"] += 1
                    real_result = call(b, "POST", BASE + f"/forecast-requests/{real_job}/execute", {})
                assert real_result["state"] == "SUCCEEDED" and len(real_result["result"]["forecast"]) == 24
                check("pinned offline Chronos executes real managed authored context and commits valid v3; no accuracy claim")

            stage = "managed commit/status outages and lost committed response"
            from fastapi import HTTPException
            original_store = f.store
            for failure in ("finish", "lost_response", "finish_and_fail"):
                fault_id, _, _ = create(owner=b, meals=bref)
                def faulty_store(session, op, **value):
                    if op == "finish":
                        if failure == "lost_response":
                            original_store(session, op, **value)
                        raise HTTPException(503, "FORECAST_STORAGE_UNAVAILABLE")
                    if op == "fail" and failure == "finish_and_fail":
                        raise HTTPException(503, "FORECAST_STORAGE_UNAVAILABLE")
                    return original_store(session, op, **value)
                with patch.object(f, "store", faulty_store):
                    call(b, "POST", BASE + f"/forecast-requests/{fault_id}/execute", {}, expected=503)
                state = call(b, "GET", BASE + f"/forecast-requests/{fault_id}")
                expected = {"finish":"FAILED_RETRYABLE", "lost_response":"SUCCEEDED", "finish_and_fail":"RUNNING"}[failure]
                assert state["state"] == expected
                if failure == "finish":
                    assert state["result"] is None
                    assert call(b, "POST", BASE + f"/forecast-requests/{fault_id}/execute", {})["state"] == "SUCCEEDED"
                elif failure == "lost_response":
                    before = report["stub_model_calls"]
                    assert call(b, "POST", BASE + f"/forecast-requests/{fault_id}/execute", {}) == state
                    assert report["stub_model_calls"] == before
                else:
                    assert state["result"] is None
                check("managed failure schedule: " + failure + " retains " + expected + " without partial result or blind duplicate")

            stage = "later correction preserves frozen history and gives a new context"
            rows = remote("GET", f"/rest/v1/integration_records?user_id=eq.{a['id']}&connection_id=eq.{a['connection']}&order=recorded_at.desc&limit=1")
            corrected = {**rows[0], "id":str(uuid4()), "version":2, "content_hash":"authored-later-correction",
                         "imported_at":datetime.now(timezone.utc).isoformat(),
                         "normalized":dict(quality="exact",unit="mg/dL",glucose_mg_dl=111)}
            remote("POST", "/rest/v1/integration_records", corrected, expected=(201,))
            remote("PATCH", f"/rest/v1/integration_connections?id=eq.{a['connection']}&user_id=eq.{a['id']}", {"revision":2})
            assert call(a, "GET", BASE + "/forecast-requests/" + rid) == result
            corrected_preview = call(a, "POST", BASE + "/forecast-previews", selection)
            assert corrected_preview["review"]["input_digest"] != result["result"]["input_digest"]
            check("actual later authored import/revision leaves saved curve, meals and context frozen; new review differs")

            stage = "planned dinner, cancellation and complete eligible slot"
            before_plan = call(a, "GET", "/nutrition?workspace=personal")
            planned = call(a, "POST", "/meals", {**meal_bodies[0], "state":"planned",
                "consumed_at":None, "idempotency_key":str(uuid4())})
            after_plan = call(a, "GET", "/nutrition?workspace=personal")
            assert after_plan["days"] == before_plan["days"] and after_plan["meals"] == before_plan["meals"]
            planned_preview = call(a, "POST", BASE + "/forecast-previews", {
                **selection, "meals":[dict(meal_id=planned["meal_id"],expected_revision=1)]})
            assert planned_preview["review"]["meals"][0]["state"] == "planned"
            call(a, "DELETE", "/meals/" + refs[0]["meal_id"], {"revision":2,"idempotency_key":str(uuid4())})
            eligible = call(a, "POST", "/forecast-selections/resolve", {
                "workspace":"personal", "day":after_plan["day"], "slot":"dinner"})
            assert {m["id"] for m in eligible["meals"]} == {refs[1]["meal_id"], planned["meal_id"]}
            call(a, "POST", BASE + "/forecast-previews", selection, expected=409)
            assert call(a, "GET", BASE + "/forecast-requests/" + rid) == result
            check("planned dinner saves and reviews without eaten totals; slot resolves planned/logged and excludes cancelled; history stays frozen")

            stage = "export and retained reads after pilot removal/disconnect"
            exported = call(a, "GET", "/me/export")
            assert len(exported["records"]["sandbox_forecast_predictions"]) == 3
            assert exported["records"]["sandbox_forecast_contexts"]
            raw = json.dumps(exported)
            assert "access_token" not in raw and "refresh_token" not in raw
            with patch.dict(os.environ, GLYCOLENS_DEXCOM_TEST_USERS=b["id"]):
                assert call(a, "GET", BASE + "/forecast-requests/" + rid) == result
                assert call(a, "GET", "/me/export")["records"]["sandbox_forecast_predictions"]
                call(a, "POST", BASE + "/forecast-previews", selection, expected=403)
            call(a, "POST", BASE + "/disconnect", {"connection_id": a["connection"]})
            assert call(a, "GET", BASE + "/forecast-requests/" + rid) == result
            call(a, "POST", BASE + "/forecast-previews", selection, expected=409)
            check("owned history/export remain frozen after pilot removal/disconnect; second owner isolated")

            stage = "real account deletion and revoked session"
            call(a, "DELETE", "/me", {"password": a["password"], "confirmation": "DELETE"})
            for table in ("sandbox_forecast_contexts", "sandbox_forecast_requests",
                          "sandbox_forecast_groups", "sandbox_forecast_predictions", "integration_records", "meals"):
                assert remote("GET", f"/rest/v1/{table}?user_id=eq.{a['id']}&select=id") == []
            call(a, "GET", BASE + "/forecast-requests/" + rid, expected=401)
            remote("POST", "/auth/v1/logout?scope=global", token=b["token"], expected=(200, 204))
            call(b, "GET", BASE + "/forecast-requests", expected=401)
            check("password-verified real hard deletion cascades all owned trend data; deleted/revoked tokens denied")
            report["status"] = "PASS_AUTHORED_MANAGED_JOURNEY"
    except Exception as exc:
        report.update(status="FAIL", failed_stage=stage, error_type=type(exc).__name__, error=str(exc))
        raise
    finally:
        cleanup_errors = []
        try:
            control(False)
        except Exception:
            cleanup_errors.append("durable control reconciliation required")
        for owner in owners:
            try:
                user = remote("GET", "/auth/v1/admin/users/" + owner["id"], expected=(200, 404))
                if user and user.get("id"):
                    assert user.get("app_metadata", {}).get("glycolens_disposable_test") == tag
                    if owner.get("token"):
                        remote("POST", "/auth/v1/logout?scope=global", token=owner["token"], expected=(200, 204, 401, 403))
                    remote("DELETE", "/auth/v1/admin/users/" + owner["id"], {"should_soft_delete": False}, expected=(200, 204))
            except Exception:
                cleanup_errors.append("tagged owner " + owner["id"])
        for i, food in enumerate(foods):
            try:
                remote("DELETE", f"/rest/v1/foods?id=eq.{food}&source_food_id=eq.{tag}-{i}", expected=(200, 204))
            except Exception:
                cleanup_errors.append("tagged food " + food)
        report["cleanup_errors"] = cleanup_errors
        report["cleanup_completed"] = not cleanup_errors
        report_path.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
        print(json.dumps(report))
        client.close()
        assert not cleanup_errors, "Exact fixture cleanup needs reconciliation"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--report", type=Path)
    parser.add_argument("--run-authored-fixtures", action="store_true")
    parser.add_argument("--worker-model", choices=("delayed", "hung"))
    parser.add_argument("--port", type=int)
    parser.add_argument("--worker-receipt", type=Path)
    parser.add_argument("--skip-process-recovery", action="store_true",
                        help="Reuse the separately recorded process recovery run; do not rerun its five-minute lease")
    parser.add_argument("--skip-hung-model", action="store_true",
                        help="Run the new cross-process race but reuse the recorded hung-worker lease-expiry test")
    parser.add_argument("--skip-real-model", action="store_true",
                        help="Reuse the separate pinned-real-model receipt for additional plumbing variants")
    args = parser.parse_args()
    if args.worker_model:
        assert args.worker_receipt.resolve().is_relative_to(ROOT / ".cache")
        worker_model(args.worker_model, args.port, args.worker_receipt)
    else:
        assert args.run_authored_fixtures and args.report
        run(args.report, process_recovery=not args.skip_process_recovery, skip_hung=args.skip_hung_model,
            real_model=not args.skip_real_model)
