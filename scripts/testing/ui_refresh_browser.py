"""Real production-browser smoke with a single disposable, finally-cleaned Auth owner."""

import argparse
import json
import os
from pathlib import Path
import secrets
import subprocess
from uuid import uuid4
import httpx
from scripts.dev.cloud_preflight import read_configuration, validate_identity


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--allow-cloud", action="store_true")
    p.add_argument("--follow-up", action="store_true", help="Run the modal/calorie regression against the local build")
    a = p.parse_args()
    if not a.allow_cloud:
        raise ValueError("Explicit disposable cloud opt-in required")
    root = Path(__file__).resolve().parents[2]
    v = read_configuration()
    validate_identity(v)
    base = v["SUPABASE_URL"].rstrip("/")
    modern = v.get("SUPABASE_SECRET_KEY", "").strip()
    key = modern or v["SUPABASE_SERVICE_ROLE_KEY"]
    admin = {"apikey": key}
    if not modern:
        admin["Authorization"] = "Bearer " + key
    uid = None
    directory = root / (".cache/ui-refresh/followup" if a.follow_up else ".cache/ui-refresh/nov30")
    directory.mkdir(parents=True, exist_ok=True)
    fixture = directory / "live-browser-fixture.json"
    success = False
    clean = False
    try:
        email = "glycolens-ui22-browser-" + uuid4().hex + "@example.invalid"
        password = secrets.token_urlsafe(32)
        r = httpx.post(
            base + "/auth/v1/admin/users",
            headers=admin,
            json={"email": email, "password": password, "email_confirm": True},
            timeout=30,
        )
        r.raise_for_status()
        uid = r.json()["id"]
        r = httpx.post(
            base + "/auth/v1/token?grant_type=password",
            headers={"apikey": v["SUPABASE_ANON_KEY"]},
            json={"email": email, "password": password},
            timeout=30,
        )
        r.raise_for_status()
        with httpx.Client(
            base_url="http://127.0.0.1:8000/api/v1/",
            headers={"Authorization": "Bearer " + r.json()["access_token"]},
            timeout=30,
        ) as c:
            me = c.post("me/bootstrap", json={})
            me.raise_for_status()
            value = me.json()
            for step, values in [
                (
                    "preferences",
                    {
                        "timezone": "America/New_York",
                        "glucose_unit": "mg/dL",
                        "display_name": "Synthetic UI22 browser",
                    },
                ),
                ("source", {"source_mode": "personal"}),
            ]:
                r = c.patch(
                    "me/onboarding",
                    json={
                        "revision": value["onboarding"]["revision"],
                        "step": step,
                        "values": values,
                    },
                )
                r.raise_for_status()
                value = r.json()
            r = c.post(
                "me/onboarding/complete",
                json={
                    "revision": value["onboarding"]["revision"],
                    "notice_version": "research-v1",
                    "acknowledged": True,
                },
            )
            r.raise_for_status()
        fixture.write_text(
            json.dumps(
                {
                    "project_ref": "ecynkzptuslkuhjikzfc",
                    "email": email,
                    "password": password,
                    "run_owner": uid,
                }
            ),
            encoding="utf-8",
        )
        env = {
            **os.environ,
            "GLYCOLENS_LIVE_WORKSPACE_TEST": "1",
            "GLYCOLENS_LIVE_BASE_URL": "http://127.0.0.1:3001",
            "GLYCOLENS_UI22_BROWSER_FIXTURE": str(fixture),
        }
        result = subprocess.run(
            [
                "node",
                "node_modules/@playwright/test/cli.js",
                "test",
                "e2e-live/ui-refresh-followup.spec.ts" if a.follow_up else "e2e-live/ui-refresh.spec.ts",
                "--config",
                "playwright.live.config.ts",
                "--reporter=json",
            ],
            cwd=root / "frontend",
            env=env,
            capture_output=True,
            text=True,
            timeout=240,
        )
        (directory / "live-browser-private-output.txt").write_text(
            result.stdout + result.stderr, encoding="utf-8"
        )
        success = result.returncode == 0
    finally:
        if uid:
            r = httpx.delete(base + "/auth/v1/admin/users/" + uid, headers=admin, timeout=30)
            clean = r.status_code in {200, 204, 404}
        if fixture.exists():
            fixture.unlink()
        result = {
            "success": success,
            "cleanup_ok": clean,
            "disposable_accounts": 1,
            "credentials_file_removed": not fixture.exists(),
        }
        (directory / "live-browser.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
        print(json.dumps(result))
    if not success or not clean:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
