"""Read-only Plan 25 evidence validation and optional scoped pilot availability check.

Uses only aggregate readiness from the existing disposable account. No provider
requests, meal reads, model calls or application writes. Temporary verifier Auth
session is signed out; credentials/tokens are never persisted or printed.
"""

import argparse
from collections import Counter
import json
import os
from pathlib import Path
from uuid import uuid4

import httpx

ROOT = Path(__file__).resolve().parents[2]


def validate_ledger():
    ledger = json.loads(
        (ROOT / "docs/testing/dexcom-meal-forecast-results.json").read_text(encoding="utf-8")
    )
    cases = ledger["cases"]
    assert len(cases) == 72 and len({c["id"] for c in cases}) == 72
    statuses = Counter(c["status"] for c in cases)
    for status, count in statuses.items():
        assert ledger["summary"][status] == count
    for case in cases:
        if case["status"] == "PASS":
            assert case["required_variants_complete"] and case["evidence"]
        if case["status"] == "PARTIAL":
            assert not case["required_variants_complete"] and case["evidence"]
    return dict(cases=72, counts=dict(statuses), passed_variants_claimed_explicitly=True)


def pilot_check(receipt, *, execution_enabled=False):
    from backend.app.core.settings import load_local_configuration

    load_local_configuration()
    assert receipt.resolve().is_relative_to(ROOT / ".cache")
    url = os.environ["SUPABASE_URL"].rstrip("/")
    assert url == "https://ecynkzptuslkuhjikzfc.supabase.co"
    assert (os.environ.get("GLYCOLENS_DEXCOM_FORECAST_ENABLED", "false").lower() == "true") == execution_enabled
    owners = json.loads(receipt.read_text(encoding="utf-8"))
    active = [o for o in owners if not o.get("deleted")]
    assert len(active) == 1, "Expected the existing single disposable pilot"
    owner = active[0]
    allowed = {v.strip() for v in os.environ.get("GLYCOLENS_DEXCOM_TEST_USERS", "").split(",") if v.strip()}
    assert allowed == {owner["id"]}, "Pilot scope must remain exactly one existing owner"
    with httpx.Client(timeout=20) as remote:
        headers = {"apikey": os.environ["SUPABASE_ANON_KEY"]}
        login = remote.post(
            url + "/auth/v1/token?grant_type=password",
            headers=headers,
            json={"email": owner["email"], "password": owner["password"]},
        )
        assert login.status_code == 200, "Disposable verifier sign-in failed"
        value = login.json()
        assert value["user"]["id"] == owner["id"]
        assert (
            value["user"]
            .get("app_metadata", {})
            .get("glycolens_disposable_test", "")
            .startswith("dexcom-sandbox-")
        )
        auth = {"Authorization": "Bearer " + value["access_token"]}
        try:
            base = "http://localhost:8000/api/v1/integrations/dexcom/sandbox"
            status = remote.get(base + "/status", headers=auth)
            caps = remote.get(base + "/forecast-capabilities", headers=auth)
            assert status.status_code == caps.status_code == 200
            eligibility = caps.json()
            options = {o["key"]: o for o in eligibility["options"]}
            if execution_enabled:
                assert options["chronos_dexcom_trend_v1"]["available"]
                assert not options["chronos_dexcom_trend_v1"]["reasons"]
            else:
                assert all(not o["available"] for o in eligibility["options"])
            assert not options["lightgbm_cgm"]["available"]
            assert not options["lightgbm_events"]["available"]
            denied = remote.post(
                base + f"/forecast-requests/{uuid4()}/execute",
                headers={**auth, "Origin": "http://localhost:3001"},
                json={},
            )
            assert denied.status_code == (404 if execution_enabled else 403)
            selection = dict(meals=[dict(meal_id=str(uuid4()),expected_revision=1)],confirmed_combined=True)
            foreign = remote.post(base+"/forecast-previews",headers={**auth,"Origin":"https://untrusted.invalid"},json=selection)
            assert foreign.status_code == 403 and foreign.json()["detail"] == "USE_CONFIGURED_SANDBOX_APP_ORIGIN"
            probes = [foreign, denied]
            if not execution_enabled:
                disabled = remote.post(base+"/forecast-previews",headers={**auth,"Origin":"http://localhost:3001"},json=selection)
                assert disabled.status_code == 403 and disabled.json()["detail"] == "FORECAST_EXECUTION_DISABLED"
                probes.append(disabled)
            tampered = remote.post(base+"/forecast-previews",headers={**auth,"Origin":"http://localhost:3001"},json={**selection,"model_path":"authored-unsupported"})
            assert tampered.status_code == 422
            probes.append(tampered)
            assert all(r.headers.get("cache-control") == "private, no-store" for r in probes)
            return dict(
                status="OBSERVED_SCOPED_CHRONOS_PILOT_ENABLED" if execution_enabled else "OBSERVED_READINESS_WITH_EXECUTION_DISABLED",
                execution_enabled=execution_enabled,
                allowlist_accounts=1,
                signed_disposable_account_verified=True,
                available_options=[o["key"] for o in eligibility["options"] if o["available"]],
                connected=status.json()["connected"],
                imported_record_count=status.json()["record_count"],
                history_ready=eligibility["history_ready"],
                usable_samples=eligibility["usable_samples"],
                required_samples=eligibility["required_samples"],
                option_reasons={o["key"]: o["reasons"] for o in eligibility["options"]},
                private_cache_headers=caps.headers.get("cache-control") == "private, no-store",
                provider_calls=0,
                model_calls=0,
                meal_reads=0,
                application_writes=0,
                deployed_origin_schema_flag_and_cache_probes="PASS",
            )
        finally:
            logout = remote.post(url + "/auth/v1/logout?scope=local", headers={**headers, **auth})
            assert logout.status_code in (200, 204), "Verifier sign-out requires reconciliation"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--private-owner-receipt", type=Path)
    parser.add_argument("--expect-execution-enabled", action="store_true",
                        help="Read-only observation after separately authorized one-account activation")
    parser.add_argument("--report", type=Path)
    args = parser.parse_args()
    result = dict(status="PASS_EVIDENCE_STRUCTURE", ledger=validate_ledger())
    if args.private_owner_receipt:
        result["pilot_observation"] = pilot_check(args.private_owner_receipt, execution_enabled=args.expect_execution_enabled)
    if args.report:
        assert args.report.resolve().is_relative_to(ROOT / ".cache")
        args.report.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result))


if __name__ == "__main__":
    main()
