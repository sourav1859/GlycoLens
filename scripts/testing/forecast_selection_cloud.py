"""Opt-in saved-meal selection acceptance against the owned local API/cloud dev.

Creates at most two tagged users and one tagged food. No paid provider calls.
Tokens and meal contents remain in memory; evidence contains only test outcomes.
"""

import argparse
from contextlib import contextmanager
from datetime import datetime, timezone
import json
from pathlib import Path
import time
import subprocess
from unittest.mock import patch
from uuid import uuid4

import httpx

from scripts.dev.cloud_integration import CloudHarness
from scripts.dev.cloud_preflight import new_run_id, read_configuration, ROOT


class SelectionHarness(CloudHarness):
    def parity(self):
        a = self.create_user("selection_parity")
        self.api(a, "POST", "me/bootstrap", {})
        food = str(uuid4())
        self.manifest["foods"].append(food)
        self.save_manifest()
        assert (
            self.request(
                "POST",
                "/rest/v1/foods",
                admin=True,
                body=dict(
                    id=food,
                    name="Synthetic GL23 parity food",
                    source="synthetic_test",
                    source_food_id=self.run.run_id,
                    nutrient_basis_g=100,
                    calories=100,
                    carbs_g=4,
                    protein_g=5,
                    fat_g=7,
                    fiber_g=1,
                ),
            ).status_code
            == 201
        )
        source = self.api(
            a, "POST", "simulation/scenario", dict(replay=True, protocol="lightgbm_warmup_48h_v1")
        )
        self.manifest["sources"] = [source["source_session_id"]]
        self.save_manifest()
        meal = self.api(
            a,
            "POST",
            "meals",
            dict(
                workspace="simulation",
                name="Synthetic GL23 parity meal",
                source_session_id=source["source_session_id"],
                recorded_at=source["forecast_origin"],
                state="planned",
                confirmed=True,
                idempotency_key=str(uuid4()),
                items=[dict(food_id=food, grams=100)],
            ),
        )
        for model in ("chronos", "lightgbm"):
            legacy = self.api(
                a,
                "POST",
                "forecasts",
                dict(meal_id=meal["meal_id"], model_key=model, idempotency_key=str(uuid4())),
            )
            selection = dict(
                meals=[dict(meal_id=meal["meal_id"], expected_revision=1)],
                input_workspace="simulation",
                source_policy="original_simulation",
                execution_source_id=source["source_session_id"],
                mode="combined_meal",
                confirmed_combined=True,
                model_key=model,
            )
            preview = self.api(a, "POST", "forecast-selections/preview", selection)
            receipt = self.api(
                a,
                "POST",
                "forecast-requests",
                {
                    **selection,
                    "expected_digest": preview["digest"],
                    "idempotency_key": str(uuid4()),
                },
            )
            path = "forecast-requests/" + receipt["request_id"]
            group = self.api(a, "GET", path)["groups"][0]
            result = self.api(a, "POST", path + "/groups/" + group["id"] + "/execute", {})
            saved = self.api(a, "GET", "forecasts/" + result["forecast_id"])
            assert saved["forecast"] == legacy["forecast"]
            self.record(
                "GL23-PARITY-" + model.upper(),
                "Real legacy versus original-source one-selection response exactly equal: history, 24 points, interval and model provenance",
            )

    def set_local_gate(self, enabled):
        """Change only the authorized local development flag; never print config."""
        path = ROOT / ".env"
        lines = path.read_text(encoding="utf-8-sig").splitlines()
        name = "GLYCOLENS_MEAL_FORECAST_SELECTION_ENABLED="
        assert sum(line.startswith(name) for line in lines) == 1
        path.write_text(
            "\n".join(
                name + str(enabled).lower() if line.startswith(name) else line for line in lines
            )
            + "\n",
            encoding="utf-8",
        )
        subprocess.run(
            ["docker", "compose", "up", "-d", "--no-build", "--wait", "api"],
            cwd=ROOT,
            check=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.PIPE,
            timeout=180,
        )

    def recovery(self):
        a = self.create_user("selection_recovery")
        self.api(a, "POST", "me/bootstrap", {})
        food = str(uuid4())
        self.manifest["foods"].append(food)
        self.save_manifest()
        assert (
            self.request(
                "POST",
                "/rest/v1/foods",
                admin=True,
                body=dict(
                    id=food,
                    name="Synthetic GL23 recovery food",
                    source="synthetic_test",
                    source_food_id=self.run.run_id,
                    nutrient_basis_g=100,
                    calories=100,
                    carbs_g=4,
                    protein_g=5,
                    fat_g=7,
                    fiber_g=1,
                ),
            ).status_code
            == 201
        )
        source = self.api(
            a, "POST", "simulation/scenario", dict(replay=True, protocol="lightgbm_warmup_48h_v1")
        )
        self.manifest["sources"] = [source["source_session_id"]]
        self.save_manifest()
        meal = self.api(
            a,
            "POST",
            "meals",
            dict(
                workspace="personal",
                name="Synthetic GL23 recovery meal",
                recorded_at="2026-11-30T12:00:00Z",
                state="planned",
                confirmed=True,
                idempotency_key=str(uuid4()),
                items=[dict(food_id=food, grams=100)],
            ),
        )
        selection = dict(
            meals=[dict(meal_id=meal["meal_id"], expected_revision=1)],
            input_workspace="personal",
            source_policy="virtual_scenario",
            execution_source_id=source["source_session_id"],
            mode="independent",
            model_key="lightgbm",
            origin=source["forecast_origin"],
        )
        preview = self.api(a, "POST", "forecast-selections/preview", selection)

        def create():
            r = self.api(
                a,
                "POST",
                "forecast-requests",
                {
                    **selection,
                    "expected_digest": preview["digest"],
                    "idempotency_key": str(uuid4()),
                },
            )
            path = "forecast-requests/" + r["request_id"]
            g = self.api(a, "GET", path)["groups"][0]
            return path, path + "/groups/" + g["id"] + "/execute"

        _, completed = create()
        result = self.api(a, "POST", completed, {})
        frozen = self.api(a, "GET", "forecasts/" + result["forecast_id"])
        path, pending = create()
        try:
            self.set_local_gate(False)
            assert not self.api(a, "GET", "forecast-selections/capabilities")["enabled"]
            self.api(a, "POST", "forecast-selections/preview", selection, expected=404)
            self.api(a, "POST", pending, {}, expected=404)
            assert self.api(a, "POST", completed, {})["forecast_id"] == result["forecast_id"]
            assert self.api(a, "GET", "forecasts/" + result["forecast_id"]) == frozen
            assert self.api(a, "GET", path)["groups"][0]["state"] == "READY"
            assert self.api(a, "GET", "meals/" + meal["meal_id"])[0]["state"] == "planned"
            self.record(
                "GL23-RECOVERY-01",
                "Actual API recreation with gate off blocks new preview/execution; owned completed results/retries, pending inputs and saved planned meal survive",
            )
        finally:
            self.set_local_gate(True)
        recovered = self.api(a, "POST", pending, {})
        assert (
            len(self.api(a, "GET", "forecasts/" + recovered["forecast_id"])["forecast"]["forecast"])
            == 24
        )
        self.record(
            "GL23-RECOVERY-02",
            "Actual API recreation/re-enable finishes preserved pending request without logging another meal",
        )

    @contextmanager
    def bounded_network(self):
        original = httpx.HTTPTransport.handle_request
        self.api_calls = 0

        def bounded(transport, request):
            if request.url.scheme == "https" and request.url.host == self.run.url[8:]:
                self.calls += 1
                if self.calls > (self.limit if self.cleaning else self.limit - 20):
                    raise RuntimeError("Direct cloud budget reached")
            elif (request.url.scheme, request.url.host, request.url.port) == (
                "http",
                "127.0.0.1",
                8000,
            ) and request.url.path.startswith("/api/v1/"):
                self.api_calls += 1
                if self.api_calls > 60:
                    raise RuntimeError("Local API request cap reached")
            else:
                raise RuntimeError("Unapproved selection validation destination")
            return original(transport, request)

        with patch.object(httpx.HTTPTransport, "handle_request", bounded):
            yield

    def api(self, user, method, path, body=None, expected=200):
        started = time.perf_counter()
        r = httpx.request(
            method,
            "http://127.0.0.1:8000/api/v1/" + path,
            headers={"Authorization": "Bearer " + user["token"]},
            json=body,
            timeout=180,
        )
        self.last_api = {
            "path": path.split("?")[0],
            "status": r.status_code,
            "elapsed_seconds": round(time.perf_counter() - started, 3),
        }
        if r.status_code != expected:
            self.manifest["last_api"] = self.last_api
            self.manifest["last_detail"] = r.json().get("detail")
            self.save_manifest()
            raise AssertionError("Unexpected API status: " + str(self.last_api))
        return r.json()

    def exercise(self):
        a, b = self.create_user("selection_a"), self.create_user("selection_b")
        for user in (a, b):
            self.api(user, "POST", "me/bootstrap", {})
        assert self.api(a, "GET", "forecast-selections/capabilities")["enabled"]
        models = self.api(a, "GET", "forecasts/models")["models"]
        assert any(m["key"] == "lightgbm" and m["available"] for m in models)
        fid = str(uuid4())
        self.manifest["foods"].append(fid)
        self.save_manifest()
        food = dict(
            id=fid,
            name="Synthetic GL23 nutrition oracle",
            source="synthetic_test",
            source_food_id=self.run.run_id,
            nutrient_basis_g=100,
            calories=100,
            carbs_g=4,
            protein_g=5,
            fat_g=7,
            fiber_g=1,
        )
        assert self.request("POST", "/rest/v1/foods", admin=True, body=food).status_code == 201
        source = self.api(
            a, "POST", "simulation/scenario", dict(replay=True, protocol="lightgbm_warmup_48h_v1")
        )
        self.manifest["sources"] = [source["source_session_id"]]
        self.save_manifest()
        bodies = [
            dict(
                workspace="personal",
                name="Synthetic GL23 saved portion " + str(i),
                recorded_at="2026-11-30T12:00:00Z",
                consumed_at="2026-11-30T12:30:00Z",
                meal_type="lunch",
                state="logged",
                confirmed=True,
                idempotency_key=str(uuid4()),
                items=[dict(food_id=fid, grams=g)],
            )
            for i, g in enumerate([100, 50, 25])
        ]
        meals = [self.api(a, "POST", "meals", body) for body in bodies]
        ids = [m["meal_id"] for m in meals]
        resolved = self.api(
            a,
            "POST",
            "forecast-selections/resolve",
            dict(workspace="personal", day="2026-11-30", slot="lunch"),
        )
        assert {m["id"] for m in resolved["meals"]} == set(ids)
        selection = dict(
            selection_schema_version="1.0",
            meals=[dict(meal_id=mid, expected_revision=1) for mid in ids],
            input_workspace="personal",
            source_policy="virtual_scenario",
            execution_source_id=source["source_session_id"],
            mode="combined_meal",
            confirmed_combined=True,
            model_key="chronos",
            origin=source["forecast_origin"],
        )
        preview = self.api(a, "POST", "forecast-selections/preview", selection)
        assert preview["groups"][0]["totals"] == dict(
            calories=175, carbs_g=7, protein_g=8.75, fat_g=12.25, fiber_g=1.75
        )
        permutation = self.api(
            a,
            "POST",
            "forecast-selections/preview",
            {**selection, "meals": list(reversed(selection["meals"]))},
        )
        assert permutation["digest"] == preview["digest"]
        self.record(
            "GL23-LIVE-01",
            "Real saved portions resolved and summed once; permutation digest stable",
        )
        create = {
            **selection,
            "expected_digest": preview["digest"],
            "idempotency_key": str(uuid4()),
        }
        receipt = self.api(a, "POST", "forecast-requests", create)
        assert (
            self.api(a, "POST", "forecast-requests", create)["request_id"] == receipt["request_id"]
        )
        path = "forecast-requests/" + receipt["request_id"]
        group = self.api(a, "GET", path)["groups"][0]
        result = self.api(a, "POST", path + "/groups/" + group["id"] + "/execute", {})
        execution_time = self.last_api["elapsed_seconds"]
        assert (
            self.api(a, "POST", path + "/groups/" + group["id"] + "/execute", {})["forecast_id"]
            == result["forecast_id"]
        )
        saved = self.api(a, "GET", "forecasts/" + result["forecast_id"])
        assert len(saved["forecast"]["forecast"]) == 24 and saved["meal_id"] is None
        assert len(saved["meals"]) == 3 and saved["input_kind"] == "selection_group"
        self.record(
            "GL23-LIVE-02",
            f"Real Chronos combined input produced 24 frozen points; request and result retries reused IDs; observed execution {execution_time}s (one sample, not p95)",
        )
        assert self.api(a, "GET", "forecasts?workspace=simulation")["forecasts"] == []
        assert (
            len(
                self.api(a, "GET", "forecasts?workspace=simulation&include_selection_groups=true")[
                    "forecasts"
                ]
            )
            == 1
        )
        self.api(b, "GET", path, expected=404)
        self.api(b, "GET", "forecasts/" + result["forecast_id"], expected=404)
        self.api(b, "POST", "forecast-selections/preview", selection, expected=404)
        self.api(b, "POST", path + "/groups/" + group["id"] + "/execute", {}, expected=404)
        assert (
            self.request("GET", "/rest/v1/forecast_requests?select=id", token=b["token"]).json()
            == []
        )
        rpc = self.request(
            "POST",
            "/rest/v1/rpc/app_prepare_forecast_request",
            token=a["token"],
            body=dict(p_user=b["id"], p_key=str(uuid4()), p_value={}),
        )
        assert rpc.status_code in {401, 403, 404}
        self.record(
            "GL23-LIVE-03",
            "Other owner cannot resolve, read or execute A's inputs/results; direct privileged RPC denied; old list defaults exclude groups",
        )
        native = {
            **selection,
            "model_key": "lightgbm",
            "mode": "independent",
            "meals": selection["meals"][:2],
        }
        p = self.api(a, "POST", "forecast-selections/preview", native)
        assert len(p["groups"]) == 2
        native_body = {
            **native,
            "expected_digest": p["digest"],
            "idempotency_key": create["idempotency_key"],
        }
        self.api(a, "POST", "forecast-requests", native_body, expected=409)
        native_body["idempotency_key"] = str(uuid4())
        n = self.api(a, "POST", "forecast-requests", native_body)
        np = "forecast-requests/" + n["request_id"]
        for g in self.api(a, "GET", np)["groups"]:
            nr = self.api(a, "POST", np + "/groups/" + g["id"] + "/execute", {})
            output = self.api(a, "GET", "forecasts/" + nr["forecast_id"])
            assert output["forecast"]["provenance"]["model_key"] == "lightgbm"
            assert len(output["forecast"]["forecast"]) == 24
        self.record(
            "GL23-LIVE-04",
            "Real 288-sample LightGBM independent request saved two 24-point results; changed semantics with same key rejected",
        )
        stale = self.api(
            a, "POST", "forecast-requests", {**create, "idempotency_key": str(uuid4())}
        )
        edit = {
            **bodies[0],
            "revision": 1,
            "name": "Synthetic GL23 changed portion",
            "items": [dict(food_id=fid, grams=200)],
            "idempotency_key": str(uuid4()),
        }
        self.api(a, "PATCH", "meals/" + ids[0], edit)
        self.api(
            a,
            "POST",
            "forecast-requests",
            {**create, "idempotency_key": str(uuid4())},
            expected=409,
        )
        sp = "forecast-requests/" + stale["request_id"]
        sg = self.api(a, "GET", sp)["groups"][0]
        self.api(a, "POST", sp + "/groups/" + sg["id"] + "/execute", {}, expected=409)
        assert self.api(a, "GET", sp)["groups"][0]["state"] == "STALE_REVIEW_REQUIRED"
        assert self.api(a, "GET", "forecasts/" + result["forecast_id"]) == saved
        self.record(
            "GL23-LIVE-05",
            "Saved-meal edit rejects stale create/commit, persists review-required status and preserves old result exactly",
        )
        exported = self.api(a, "GET", "me/export")["records"]
        assert (
            len(exported["forecast_requests"]) == 3 and len(exported["forecast_request_meals"]) == 8
        )
        assert self.api(b, "GET", "me/export")["records"]["forecast_requests"] == []
        self.record(
            "GL23-LIVE-06",
            "Owned account export includes selection requests, memberships and groups; other export is empty",
        )


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--allow-cloud", action="store_true")
    p.add_argument("--recovery-only", action="store_true")
    p.add_argument("--parity-only", action="store_true")
    p.add_argument("--output", type=Path, required=True)
    args = p.parse_args()
    if not args.allow_cloud or not args.output.resolve().is_relative_to(ROOT / ".cache"):
        raise ValueError("Explicit cloud opt-in and private evidence path required")
    h = SelectionHarness(read_configuration(), allow_cloud=True, run_id=new_run_id())
    error = None
    with h.bounded_network():
        try:
            if args.recovery_only:
                h.recovery()
            elif args.parity_only:
                h.parity()
            else:
                h.exercise()
        except Exception as exc:
            error = type(exc).__name__
        finally:
            try:
                h.cleanup()
            except Exception as exc:
                error = error or "Cleanup:" + type(exc).__name__
    # DB deletion cascades all tagged rows. Remove only UUID artifact directories
    # recorded for this run, using the existing scoped artifact cleanup helper.
    from backend.app.services.account_deletion import remove_source_artifacts

    for sid in h.manifest.get("sources", []):
        remove_source_artifacts(sid)
    report = dict(
        executed_at_utc=datetime.now(timezone.utc).isoformat(),
        status="FAIL" if error else "PASS",
        error=error,
        results=h.results,
        api_calls=h.api_calls,
        direct_cloud_calls=h.calls,
        last_api=getattr(h, "last_api", None),
        cleanup_completed=h.manifest.get("cleanup_completed", False),
        paid_calls=0,
        email_messages=0,
        qualification="API upstream requests are not instrumented by this host transport; no load/p95 claim",
    )
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report))
    return 1 if error else 0


if __name__ == "__main__":
    raise SystemExit(main())
