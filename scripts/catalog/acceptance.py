"""Guarded real Auth/API acceptance using disposable accounts and the sealed release.

No source writes or paid provider calls. On failure, disable only this newly
activated release. Cleanup deletes only Auth IDs created by this exact run.
"""

import argparse
from decimal import Decimal, ROUND_HALF_UP
import json
from pathlib import Path
import secrets
from urllib.parse import urlsplit
from uuid import uuid4

import httpx

from backend.app.services.catalog.contracts import CatalogError, NUTRIENTS
from scripts.catalog.import_release import cloud_rpc, prepared_release
from scripts.dev.cloud_preflight import read_configuration, validate_identity


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("package", type=Path)
    parser.add_argument("review", type=Path)
    parser.add_argument("--api", default="http://127.0.0.1:8000")
    parser.add_argument("--allow-cloud", action="store_true")
    parser.add_argument("--activate", action="store_true")
    parser.add_argument("--forecast-smoke", action="store_true")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if not args.allow_cloud or urlsplit(args.api).hostname not in ("127.0.0.1", "localhost"):
        raise CatalogError("Explicit cloud intent and a loopback application API are required")
    if not args.output.resolve().is_relative_to(
        (Path(__file__).resolve().parents[2] / ".cache").resolve()
    ):
        raise CatalogError("Private output required")
    values = read_configuration()
    validate_identity(values)
    entries, receipt = prepared_release(
        args.package, json.loads(args.review.read_text(encoding="utf-8"))
    )
    release = receipt["p_release"]
    accounts = []
    checks = []
    activated = False
    successful = False
    cleanup_errors = 0
    modern = values.get("SUPABASE_SECRET_KEY", "").strip()
    secret = modern or values["SUPABASE_SERVICE_ROLE_KEY"]
    admin_headers = {"apikey": secret}
    if not modern:
        admin_headers["Authorization"] = "Bearer " + secret
    base = values["SUPABASE_URL"].rstrip("/")

    def check(name, condition):
        if not condition:
            raise CatalogError("Acceptance failed: " + name)
        checks.append({"case": name, "result": "PASS"})

    def create_account():
        email = "glycolens-catalog-" + uuid4().hex + "@example.invalid"
        password = secrets.token_urlsafe(36)
        response = httpx.post(
            base + "/auth/v1/admin/users",
            headers=admin_headers,
            json={"email": email, "password": password, "email_confirm": True},
            timeout=30,
        )
        if response.status_code not in (200, 201):
            raise CatalogError("Disposable Auth account creation rejected")
        owner = response.json()["id"]
        accounts.append(owner)
        response = httpx.post(
            base + "/auth/v1/token?grant_type=password",
            headers={"apikey": values["SUPABASE_ANON_KEY"]},
            json={"email": email, "password": password},
            timeout=30,
        )
        if response.status_code != 200:
            raise CatalogError("Disposable Auth sign-in rejected")
        return owner, httpx.Client(
            base_url=args.api + "/api/v1/",
            headers={"Authorization": "Bearer " + response.json()["access_token"]},
            timeout=180,
        )

    def request(client, method, path, body=None, status=200):
        response = client.request(method, path, json=body)
        if response.status_code != status:
            raise CatalogError(
                "Application operation rejected: "
                + path.split("?")[0]
                + " HTTP "
                + str(response.status_code)
            )
        return response.json() if response.content else None

    def oracle(entry, amount):
        scale = Decimal(amount) / Decimal(entry["yield_servings"])
        return {n: Decimal(entry["nutrients"][n]) * scale for n in NUTRIENTS}

    try:
        check(
            "correct_local_application",
            httpx.get(args.api + "/openapi.json", timeout=15).json()["info"]["title"]
            == "GlycoLens API",
        )
        if args.activate:
            cloud_rpc(values, "catalog_activate_release", {"p_release": release})
            activated = True
        # Compare canonical samples to the frozen compiler output; never changing live Azure rows.
        for kind in ("recipe", "ingredient", "product"):
            for e in [e for e in entries if e["kind"] == kind][:5]:
                actual = cloud_rpc(
                    values,
                    "catalog_get_entry",
                    {"p_release": release, "p_kind": kind, "p_source": e["source_id"]},
                )
                check(
                    "cloud_payload_" + kind,
                    {k: v for k, v in e.items() if k not in ("evidence", "source_fingerprint")}
                    == actual,
                )
        owner, client = create_account()
        other, second = create_account()
        with client, second:
            request(client, "POST", "me/bootstrap", {})
            request(second, "POST", "me/bootstrap", {})
            check(
                "anonymous_application_denied",
                httpx.get(
                    args.api + "/api/v1/catalog/search", params={"kind": "recipe", "q": "test"}
                ).status_code
                == 401,
            )
            recipe = next(
                e
                for e in entries
                if e["kind"] == "recipe"
                and e["basis"] == "per_recipe"
                and Decimal(e["nutrients"]["calories"]) > 100
            )
            item = {
                "kind": "catalog",
                "release_id": release,
                "entity_type": "recipe",
                "source_id": recipe["source_id"],
                "entry_fingerprint": recipe["fingerprint"],
                "amount": "1.5",
                "unit": "servings",
            }
            preview = request(client, "POST", "meals/preview", {"items": [item]})
            check(
                "independent_fractional_oracle",
                all(
                    Decimal(str(preview["totals"][n]))
                    == oracle(recipe, "1.5")[n].quantize(Decimal(".001"), rounding=ROUND_HALF_UP)
                    for n in NUTRIENTS
                ),
            )
            request(
                client,
                "POST",
                "meals/preview",
                {"items": [{**item, "entry_fingerprint": "b" * 64}]},
                409,
            )
            checks.append({"case": "stale_fingerprint_rejected", "result": "PASS"})
            request(
                client,
                "POST",
                "catalog/favorites",
                {
                    "release_id": release,
                    "kind": "recipe",
                    "source_id": recipe["source_id"],
                    "enabled": True,
                },
            )
            check(
                "favorite_owned", len(request(client, "GET", "catalog/favorites")["favorites"]) == 1
            )
            check(
                "favorite_cross_owner_denied",
                request(second, "GET", "catalog/favorites")["favorites"] == [],
            )
            body = {
                "workspace": "personal",
                "source_session_id": None,
                "name": "Synthetic catalog acceptance meal",
                "recorded_at": "2026-11-23T12:00:00Z",
                "state": "planned",
                "confirmed": True,
                "idempotency_key": str(uuid4()),
                "items": [item],
                "expected_totals": preview["totals"],
            }
            saved = request(client, "POST", "meals", body)
            mid = saved["meal_id"]
            check("live_idempotent_retry", request(client, "POST", "meals", body) == saved)
            meal = request(client, "GET", "meals/" + mid)[0]
            check(
                "display_equals_saved",
                all(Decimal(str(meal[n])) == Decimal(str(preview["totals"][n])) for n in NUTRIENTS),
            )
            check(
                "typed_snapshot_without_invented_grams",
                meal["nutrition_provenance"]["food_snapshots"] == []
                and meal["nutrition_provenance"]["catalog_snapshots"][0]["unit"] == "servings",
            )
            check("meal_cross_owner_denied", request(second, "GET", "meals/" + mid) == [])
            changed = {**item, "amount": "2"}
            preview2 = request(
                client, "POST", "meals/preview", {"items": [changed], "meal_id": mid, "revision": 1}
            )
            revised = request(
                client,
                "PATCH",
                "meals/" + mid,
                {
                    **body,
                    "idempotency_key": str(uuid4()),
                    "revision": 1,
                    "items": [changed],
                    "expected_totals": preview2["totals"],
                },
            )
            check("catalog_meal_revision", revised["revision"] == 2)
            request(
                client, "DELETE", "meals/" + mid, {"revision": 2, "idempotency_key": str(uuid4())}
            )
            check("typed_cancel", request(client, "GET", "meals/" + mid)[0]["state"] == "cancelled")
            # Barcode output must preserve the actual admitted source identity.
            product = next(e for e in entries if e["kind"] == "product")
            matched = request(client, "GET", "catalog/barcode/" + product["gtin"])
            check("live_canonical_barcode", matched["source_id"] == product["source_id"])
            if args.forecast_smoke:
                context = request(
                    client,
                    "POST",
                    "simulation/scenario",
                    {"replay": False, "protocol": "m1_fixed_meal_day"},
                )
                virtual = request(
                    client,
                    "POST",
                    "meals",
                    {
                        **body,
                        "workspace": "simulation",
                        "source_session_id": context["source_session_id"],
                        "recorded_at": context["forecast_origin"],
                        "idempotency_key": str(uuid4()),
                    },
                )
                forecast = request(
                    client,
                    "POST",
                    "forecasts",
                    {
                        "meal_id": virtual["meal_id"],
                        "idempotency_key": str(uuid4()),
                        "model_key": "chronos",
                    },
                )
                points = forecast["forecast"]["forecast"]
                check(
                    "live_catalog_to_chronos_transport",
                    len(points) == 24 and points[-1]["minute"] == 120,
                )
                check(
                    "personal_simulation_partitions",
                    all(
                        m["workspace"] == "personal"
                        for m in request(client, "GET", "meals?workspace=personal")["meals"]
                    ),
                )
        successful = True
    finally:
        for owner in reversed(accounts):
            try:
                response = httpx.delete(
                    base + "/auth/v1/admin/users/" + owner, headers=admin_headers, timeout=30
                )
                if response.status_code not in (200, 204):
                    cleanup_errors += 1
            except httpx.HTTPError:
                cleanup_errors += 1
        if not successful and activated:
            cloud_rpc(values, "catalog_deactivate_release", {"p_expected": release})
        result = {
            "release_id": release,
            "checks": checks,
            "success": successful and cleanup_errors == 0,
            "accounts_created": len(accounts),
            "cleanup_errors": cleanup_errors,
            "active_after_success": activated and successful,
            "forecast_smoke_requested": args.forecast_smoke,
            "external_nutrition_or_clinical_validation": False,
        }
        args.output.write_text(json.dumps(result, indent=2), encoding="utf-8")
        print(json.dumps(result))
    if cleanup_errors:
        raise CatalogError("Disposable account cleanup needs a scoped retry")


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print(
            json.dumps(
                {
                    "acceptance": "FAIL",
                    "error_type": type(exc).__name__,
                    "message": str(exc)
                    if isinstance(exc, CatalogError)
                    else "Redacted native error",
                }
            )
        )
        raise SystemExit(2) from None
