"""Rehearse storage-failure rollback with an isolated idle authored worker.

The storage failure is injected into the operator helper, never caused on the
shared managed database. Only the isolated worker is stopped. Live execution
stays off; real durable disable/epoch rotation is verified before and afterward.
"""
from contextlib import redirect_stdout
from io import StringIO
import json
import os
from pathlib import Path
import socket
import subprocess
import sys
import time
from unittest.mock import patch

import httpx

from backend.app.core.settings import load_local_configuration
from backend.app.db.trusted import server_headers
from scripts.dev import set_dexcom_forecast_control as operator


def main():
    load_local_configuration()
    root = Path(__file__).resolve().parents[2]
    base = os.environ["SUPABASE_URL"].rstrip("/")
    assert base == "https://ecynkzptuslkuhjikzfc.supabase.co"
    assert os.environ.get("GLYCOLENS_DEXCOM_FORECAST_ENABLED","false").lower() != "true"
    def disable():
        r = httpx.post(base+"/rest/v1/rpc/app_set_sandbox_forecast_control",
                       headers=server_headers(),json={"p_enabled":False},timeout=20)
        assert r.status_code == 200 and r.json()["enabled"] is False
        return r.json()["execution_epoch"]
    before = disable()
    with socket.socket() as sock:
        sock.bind(("127.0.0.1",0))
        port=sock.getsockname()[1]
    env = {**os.environ,"GLYCOLENS_DELETION_CLEANUP_WORKER":"0"}
    worker = subprocess.Popen([sys.executable,str(root/".cache/gl24-python.py"),
        "scripts/validation/validate_dexcom_forecast_journey.py","--worker-model","hung",
        "--port",str(port),"--worker-receipt",str(root/".cache/gl25-idle-worker.json")],
        cwd=root,env=env,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,
        creationflags=getattr(subprocess,"CREATE_NO_WINDOW",0))
    result = dict(status="RUNNING",storage_failure_injected=True,shared_database_outage=False,
                  live_api_stopped=False,model_calls=0,provider_calls=0)
    try:
        for _ in range(100):
            assert worker.poll() is None
            try:
                if httpx.get(f"http://127.0.0.1:{port}/health",timeout=.5).status_code == 200:
                    break
            except httpx.HTTPError:
                pass
            time.sleep(.1)
        else:
            raise AssertionError("Authored isolated worker unavailable")
        output = StringIO()
        with patch.object(operator.transport,"request",return_value=httpx.Response(503)), \
             patch.object(sys,"argv",["set_dexcom_forecast_control","--state","disabled"]),redirect_stdout(output):
            try:
                operator.main()
                raise AssertionError("Storage failure reported as successful rollback")
            except RuntimeError as exc:
                assert "stop workers" in str(exc) and "reconcile storage" in str(exc)
        assert not output.getvalue(), "Failed rollback must not claim disabled state"
        worker.kill()
        worker.wait(timeout=10)
        assert worker.poll() is not None
        after = disable()
        assert before != after
        result.update(status="PASS_STOP_AND_RECONCILE_ROLLBACK",false_success_prevented=True,
                      isolated_worker_stopped=True,durable_epoch_rotated=True,execution_enabled=False)
    except Exception as exc:
        result.update(status="FAIL",error_type=type(exc).__name__)
        raise
    finally:
        if worker.poll() is None:
            worker.kill()
            worker.wait(timeout=10)
        (root/".cache/gl25-rollback-rehearsal.json").write_text(json.dumps(result,indent=2)+"\n",encoding="utf-8")
        print(json.dumps(result))


if __name__ == "__main__":
    main()
