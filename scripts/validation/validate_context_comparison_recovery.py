"""Opt-in real HTTP/process recovery with one generated managed-dev owner.

Only authored data and a deterministic adapter are used. Credentials stay in
memory. The operator admits just the printed generated owner alongside the
existing pilot without rotating its epoch, then creates the nonsecret go-file.
The running application, existing rows and its runtime allowlist are untouched.
"""

import argparse
from datetime import datetime, timedelta, timezone
import json
import os
from pathlib import Path
import re
import secrets
import socket
import subprocess
import sys
import time
from types import SimpleNamespace
from unittest.mock import patch
from uuid import uuid4

import httpx

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
TARGET = "https://ecynkzptuslkuhjikzfc.supabase.co"
BASE = "/api/v1/research/context-comparisons"


def worker(mode, port, receipt):
    from backend.app.core.settings import load_local_configuration

    load_local_configuration()
    os.environ["GLYCOLENS_DELETION_CLEANUP_WORKER"] = "0"
    from backend.app.main import app
    from backend.app.services.inference.context_comparisons import service
    from research.models.adapters.base import ForecastResult, QuantileForecast
    import uvicorn

    def predict(request):
        receipt.write_text('{"entered_authored_model":true}\n', encoding="utf-8")
        time.sleep(600 if mode == "hung" else 4)
        return ForecastResult(
            "amazon/chronos-2",
            "29ec3766d36d6f73f0696f85560a422f50e8498c",
            request.context_start,
            request.context_end,
            request.forecast_timestamps,
            (110.0,) * 24,
            tuple(
                QuantileForecast(q, (v,) * 24) for q, v in ((0.1, 90.0), (0.5, 110.0), (0.9, 130.0))
            ),
            4000,
        )

    with patch.object(
        service, "sandbox_chronos_adapter", return_value=SimpleNamespace(predict=predict)
    ):
        uvicorn.run(
            app, host="127.0.0.1", port=port, workers=1, access_log=False, log_level="error"
        )


def main():
    from backend.app.core.settings import load_local_configuration
    from backend.app.db.trusted import server_headers

    load_local_configuration()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--worker", choices=("slow", "hung"))
    parser.add_argument("--port", type=int)
    parser.add_argument("--receipt", type=Path)
    parser.add_argument("--authored-managed-recovery", action="store_true")
    parser.add_argument("--go-file", type=Path, default=ROOT / ".cache/comparison-recovery-go")
    parser.add_argument("--report", type=Path, default=ROOT / ".cache/comparison-recovery.json")
    parser.add_argument(
        "--reader-image",
        help="Optional immutable pre-fix image ID; runs reader rollback instead of crash recovery",
    )
    args = parser.parse_args()
    if args.worker:
        worker(args.worker, args.port, args.receipt)
        return
    if not args.authored_managed_recovery or os.environ["SUPABASE_URL"].rstrip("/") != TARGET:
        raise RuntimeError("Explicit authored managed-dev validation required")
    for path in (args.go_file, args.report):
        if not path.resolve().is_relative_to(ROOT / ".cache"):
            raise RuntimeError("Use ignored validation files only")
    if args.go_file.exists():
        raise RuntimeError("Use a fresh go-file for this validation")
    if args.reader_image:
        if not re.fullmatch(r"(?:sha256:)?[a-f0-9]{64}", args.reader_image):
            raise RuntimeError("Reader rollback requires an immutable image ID")
        checked = subprocess.run(
            ["docker", "image", "inspect", args.reader_image, "--format", "{{.Id}}"],
            capture_output=True,
        )
        if checked.returncode:
            raise RuntimeError(
                "Reviewed reader image is unavailable; restore it before creating a fixture owner"
            )
    client = httpx.Client(timeout=25)
    uid = None
    proc = None
    reader_container = None
    log = None
    tag = "context-comparison-recovery-" + uuid4().hex[:12]
    password = secrets.token_urlsafe(30)
    checks = []

    def remote(method, path, body=None, token=None, expected=(200,)):
        headers = (
            server_headers()
            if token is None
            else {"apikey": os.environ["SUPABASE_ANON_KEY"], "Authorization": "Bearer " + token}
        )
        response = client.request(
            method, TARGET + path, headers={**headers, "Prefer": "return=representation"}, json=body
        )
        if response.status_code not in expected:
            raise RuntimeError(
                f"Fixture transport {method} failed ({response.status_code}); body omitted"
            )
        return response.json() if response.content else None

    try:
        owner = remote(
            "POST",
            "/auth/v1/admin/users",
            dict(
                email=tag + "@example.invalid",
                password=password,
                email_confirm=True,
                app_metadata={"synthetic": True, "glycolens_disposable_test": tag},
            ),
        )
        uid = owner["id"]
        token = remote(
            "POST",
            "/auth/v1/token?grant_type=password",
            dict(email=tag + "@example.invalid", password=password),
        )["access_token"]
        os.environ.update(
            GLYCOLENS_CONTEXT_COMPARISON_ENABLED="true",
            GLYCOLENS_CONTEXT_COMPARISON_USERS=uid,
            GLYCOLENS_CONTEXT_LIGHTGBM_DIAGNOSTIC="false",
            GLYCOLENS_DELETION_CLEANUP_WORKER="0",
            GLYCOLENS_CORS_ORIGINS="http://localhost:3001",
        )
        from backend.app.main import app
        from fastapi.testclient import TestClient

        api = TestClient(app)
        headers = {"Authorization": "Bearer " + token, "Origin": "http://localhost:3001"}

        def call(method, path, body=None, expected=200):
            response = api.request(method, path, headers=headers, json=body)
            if response.status_code != expected:
                raise RuntimeError(
                    f"Fixture API {method} failed ({response.status_code}); body omitted"
                )
            return response.json()

        call("POST", "/api/v1/me/bootstrap", {})
        origin = datetime(2026, 1, 2, 12, tzinfo=timezone.utc)
        source = str(uuid4())
        meal = str(uuid4())
        remote(
            "POST",
            "/rest/v1/source_sessions",
            dict(
                id=source,
                user_id=uid,
                mode="simulation",
                clock_at=origin.isoformat(),
                metadata={"inference_context_end": origin.isoformat()},
            ),
            expected=(201,),
        )
        remote(
            "POST",
            "/rest/v1/meals",
            dict(
                id=meal,
                user_id=uid,
                name="Authored recovery meal",
                workspace="simulation",
                source_session_id=source,
                recorded_at=origin.isoformat(),
                state="planned",
                meal_type="snack",
                carbs_g=40,
                protein_g=12,
                fat_g=8,
                fiber_g=3,
                calories=300,
            ),
            expected=(201,),
        )
        remote(
            "POST",
            "/rest/v1/cgm_readings",
            [
                dict(
                    user_id=uid,
                    source_session_id=source,
                    source="simulation",
                    recorded_at=(origin - timedelta(minutes=5 * i)).isoformat(),
                    glucose_mg_dl=120 + i,
                )
                for i in range(24)
            ],
            expected=(201,),
        )
        print(
            json.dumps(
                dict(
                    stage="AWAITING_SCOPED_FIXTURE_ADMISSION",
                    generated_owner=uid,
                    tag=tag,
                    credentials_written=False,
                )
            ),
            flush=True,
        )
        deadline = time.monotonic() + 300
        while not args.go_file.exists():
            if time.monotonic() > deadline:
                raise RuntimeError("Fixture admission deadline expired")
            time.sleep(0.25)
        if not call("GET", BASE + "/capabilities")["enabled"]:
            raise RuntimeError("Generated fixture capability admission was not enabled")
        selection = dict(
            schema_version="context-comparison-1",
            meals=[dict(meal_id=meal, expected_revision=1)],
            input_workspace="simulation",
            source_policy="original_simulation",
            execution_source_id=source,
            mode="combined_meal",
            confirmed_combined=True,
            contexts=["C0"],
            models=["chronos"],
        )

        def create():
            preview = call("POST", BASE + "/previews", selection)
            return call(
                "POST",
                BASE,
                dict(
                    selection,
                    expected_digest=preview["digest"],
                    idempotency_key=str(uuid4()),
                    confirmed_research=True,
                ),
            )["request_id"]

        with socket.socket() as sock:
            sock.bind(("127.0.0.1", 0))
            port = sock.getsockname()[1]
        receipt = ROOT / ".cache" / (tag + "-receipt.json")
        log = (ROOT / ".cache" / (tag + "-worker.log")).open("w", encoding="utf-8")

        def start(mode):
            nonlocal proc
            if receipt.exists():
                receipt.unlink()
            proc = subprocess.Popen(
                [
                    sys.executable,
                    __file__,
                    "--worker",
                    mode,
                    "--port",
                    str(port),
                    "--receipt",
                    str(receipt),
                ],
                cwd=ROOT,
                env={**os.environ, "PYTHONPATH": os.pathsep.join(sys.path)},
                stdout=log,
                stderr=log,
                creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
            )
            deadline = time.monotonic() + 25
            while time.monotonic() < deadline:
                if proc.poll() is not None:
                    raise RuntimeError("Authored HTTP worker exited")
                try:
                    if httpx.get(f"http://127.0.0.1:{port}/health", timeout=0.3).is_success:
                        return
                except httpx.HTTPError:
                    pass
                time.sleep(0.1)
            raise RuntimeError("Authored HTTP worker did not start")

        def stop():
            nonlocal proc
            if proc is not None:
                if proc.poll() is None:
                    proc.terminate()
                proc.wait(timeout=10)
                proc = None

        def interrupted(rid):
            try:
                httpx.post(
                    f"http://127.0.0.1:{port}" + BASE + "/" + rid + "/execute-next",
                    headers=headers,
                    json={},
                    timeout=0.3,
                )
                raise RuntimeError("Expected client timeout")
            except httpx.ReadTimeout:
                pass
            deadline = time.monotonic() + 25
            while not receipt.exists():
                if time.monotonic() > deadline:
                    raise RuntimeError("Model-entry receipt missing")
                time.sleep(0.1)

        def completed(rid):
            deadline = time.monotonic() + 35
            while time.monotonic() < deadline:
                value = call("GET", BASE + "/" + rid)
                if value["state"] == "SUCCEEDED":
                    return value
                time.sleep(0.3)
            raise RuntimeError("Saved result did not complete")

        rid = create()
        start("slow")
        interrupted(rid)
        saved = completed(rid)
        assert saved["variants"][0]["attempt_count"] == 1
        call("POST", BASE + "/" + rid + "/execute-next", {})
        assert call("GET", BASE + "/" + rid)["variants"][0]["attempt_count"] == 1
        checks.append("real HTTP client timeout preserves exactly one saved result")
        stop()
        if args.reader_image:
            reader_container = tag + "-reader"

            def docker(*parts):
                value = subprocess.run(["docker", *parts], capture_output=True, check=False)
                if value.returncode:
                    raise RuntimeError("Isolated reader Docker operation failed; output omitted")
                return value.stdout.decode().strip()

            docker(
                "run",
                "--rm",
                "-d",
                "--name",
                reader_container,
                "--env-file",
                str(ROOT / ".env"),
                "-e",
                "GLYCOLENS_CONTEXT_COMPARISON_ENABLED=false",
                "-e",
                "GLYCOLENS_DELETION_CLEANUP_WORKER=0",
                "-e",
                "GLYCOLENS_LIGHTGBM_ENABLED=false",
                "-e",
                "HF_HUB_OFFLINE=1",
                "-p",
                "127.0.0.1::8000",
                args.reader_image,
            )
            address = "http://" + docker("port", reader_container, "8000/tcp")
            deadline = time.monotonic() + 50
            while True:
                try:
                    if httpx.get(address + "/health", timeout=0.4).is_success:
                        break
                except httpx.HTTPError:
                    pass
                if time.monotonic() > deadline:
                    raise RuntimeError("Isolated rollback reader did not become ready")
                time.sleep(0.25)
            old = httpx.get(address + BASE + "/" + rid, headers=headers, timeout=25)
            assert old.status_code == 200 and old.json() == saved
            denied = httpx.post(
                address + BASE + "/" + rid + "/execute-next", headers=headers, json={}, timeout=25
            )
            assert denied.status_code == 403
            assert call("GET", BASE + "/" + rid) == saved
            docker("stop", "--time", "5", reader_container)
            reader_container = None
            checks.append(
                "immutable pre-fix reader image reads identical saved result with new execution disabled"
            )
        else:
            hung = create()
            start("hung")
            interrupted(hung)
            running = call("GET", BASE + "/" + hung)
            lease = datetime.fromisoformat(
                running["variants"][0]["lease_until"].replace("Z", "+00:00")
            )
            stop()
            start("slow")
            response = httpx.post(
                f"http://127.0.0.1:{port}" + BASE + "/" + hung + "/execute-next",
                headers=headers,
                json={},
                timeout=25,
            )
            assert (
                response.status_code == 200 and response.json()["variants"][0]["attempt_count"] == 1
            )
            assert not receipt.exists()
            print(
                json.dumps(
                    dict(
                        stage="WAITING_FOR_ACTUAL_LEASE_EXPIRY",
                        lease_seconds=300,
                        fixture_only=True,
                    )
                ),
                flush=True,
            )
            while datetime.now(timezone.utc) <= lease:
                time.sleep(
                    min(3, max(0.1, (lease - datetime.now(timezone.utc)).total_seconds() + 0.1))
                )
            response = httpx.post(
                f"http://127.0.0.1:{port}" + BASE + "/" + hung + "/execute-next",
                headers=headers,
                json={},
                timeout=35,
            )
            assert response.status_code == 200
            recovered = completed(hung)
            assert recovered["variants"][0]["attempt_count"] == 2
            checks.append(
                "actual worker termination and restart preserve real 300-second lease fencing"
            )
            stop()
        export = call("GET", "/api/v1/me/export")
        assert len(export["records"]["context_comparison_requests"]) == (
            1 if args.reader_image else 2
        )
        checks.append("owned exported comparisons remain readable after worker restart")
        call("DELETE", "/api/v1/me", dict(password=password, confirmation="DELETE"))
        assert (
            remote("GET", f"/rest/v1/context_comparison_requests?user_id=eq.{uid}&select=id") == []
        )
        checks.append("fresh-password deletion cascades only generated fixture comparisons")
        args.report.write_text(
            json.dumps(
                dict(
                    result="PASS_AUTHORED_MANAGED_RECOVERY",
                    checks=checks,
                    real_model_calls=0,
                    provider_calls=0,
                    credentials_written=False,
                    preserved_existing_epoch=True,
                    fixture_owner_deleted=True,
                    limitation="Deterministic adapter tests transport/process/storage, not accuracy.",
                ),
                indent=2,
            )
            + "\n",
            encoding="utf-8",
        )
        print(
            json.dumps(
                dict(
                    result="PASS_AUTHORED_MANAGED_RECOVERY",
                    checks=checks,
                    fixture_owner_to_remove_from_control=uid,
                )
            ),
            flush=True,
        )
    finally:
        if reader_container is not None:
            subprocess.run(["docker", "stop", "--time", "5", reader_container], capture_output=True)
        if proc is not None:
            if proc.poll() is None:
                proc.terminate()
            proc.wait(timeout=10)
        if log is not None:
            log.close()
        if uid is not None:
            remote(
                "DELETE",
                "/auth/v1/admin/users/" + uid,
                {"should_soft_delete": False},
                expected=(200, 204, 404),
            )
        client.close()


if __name__ == "__main__":
    main()
