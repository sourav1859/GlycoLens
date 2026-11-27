"""Run-scoped real Auth/API acceptance; no external nutrition or paid model calls."""

import argparse
from decimal import Decimal, ROUND_HALF_UP
import json
from pathlib import Path
import secrets
import statistics
import time
from urllib.parse import urlsplit
from uuid import uuid4

import httpx

from backend.app.services.catalog.contracts import CatalogError, NUTRIENTS
from scripts.catalog.import_discovery import DiscoveryClient, load_artifacts
from uuid import UUID, uuid5
from scripts.dev.cloud_preflight import read_configuration, validate_identity


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("compiled", type=Path)
    p.add_argument("--api", default="http://127.0.0.1:8000")
    p.add_argument("--allow-cloud", action="store_true")
    p.add_argument("--browse-only", action="store_true")
    p.add_argument("--forecast-smoke", action="store_true")
    p.add_argument("--performance", action="store_true")
    p.add_argument("--output", type=Path, required=True)
    a = p.parse_args()
    root = Path(__file__).resolve().parents[2]
    if (
        not a.allow_cloud
        or urlsplit(a.api).hostname not in {"127.0.0.1", "localhost"}
        or not a.output.resolve().is_relative_to(root / ".cache")
    ):
        raise CatalogError("Guarded development API and private output required")
    v = read_configuration()
    validate_identity(v)
    d, entries, discovery = load_artifacts(a.compiled)
    modern = v.get("SUPABASE_SECRET_KEY", "").strip()
    key = modern or v["SUPABASE_SERVICE_ROLE_KEY"]
    admin = {"apikey": key}
    if not modern:
        admin["Authorization"] = "Bearer " + key
    base = v["SUPABASE_URL"].rstrip("/")
    accounts = []
    checks = []
    cleanup_errors = 0
    success = False
    performance = {}

    def check(name, value):
        if not value:
            raise CatalogError("Acceptance failed: " + name)
        checks.append({"case": name, "result": "PASS"})

    def request(client, method, path, body=None, status=200):
        r = client.request(method, path, json=body)
        if r.status_code != status:
            raise CatalogError(
                "API " + path.split("?")[0] + " rejected: HTTP " + str(r.status_code)
            )
        return r.json() if r.content else None

    def account():
        password = secrets.token_urlsafe(32)
        r = httpx.post(
            base + "/auth/v1/admin/users",
            headers=admin,
            json={
                "email": "glycolens-full-" + uuid4().hex + "@example.invalid",
                "password": password,
                "email_confirm": True,
            },
            timeout=30,
        )
        if r.status_code not in {200, 201}:
            raise CatalogError("Disposable Auth creation failed")
        uid = r.json()["id"]
        accounts.append(uid)
        r = httpx.post(
            base + "/auth/v1/token?grant_type=password",
            headers={"apikey": v["SUPABASE_ANON_KEY"]},
            json={"email": r.json()["email"], "password": password},
            timeout=30,
        )
        if r.status_code != 200:
            raise CatalogError("Disposable Auth sign-in failed")
        token = r.json()["access_token"]
        client = httpx.Client(
            base_url=a.api + "/api/v1/", headers={"Authorization": "Bearer " + token}, timeout=180
        )
        return uid, password, token, client

    def rounded(value):
        return value.quantize(Decimal(".001"), rounding=ROUND_HALF_UP)

    try:
        check(
            "correct_local_api",
            httpx.get(a.api + "/openapi.json", timeout=15).json()["info"]["title"]
            == "GlycoLens API",
        )
        owner, password, token, client = account()
        other, _, _, second = account()
        with client, second:
            request(client, "POST", "me/bootstrap", {})
            request(second, "POST", "me/bootstrap", {})
            status = request(client, "GET", "catalog/status")
            check("all_discovery_counts", status["enabled"] and status["counts"] == d["counts"])
            check(
                "serving_counts",
                sum(status["eligible_counts"].values()) == (5546 if a.browse_only else 22256),
            )
            bundle = status["release_id"]
            for kind in ("recipe", "product", "ingredient"):
                page = request(client, "GET", "catalog/browse?kind=" + kind)
                check(
                    "bounded_search_" + kind,
                    len(page["entries"]) == 25 and bool(page["next_cursor"]),
                )
                follow = request(
                    client, "GET", "catalog/browse?kind=" + kind + "&after=" + page["next_cursor"]
                )
                check(
                    "distinct_pages_" + kind,
                    not {r["source_id"] for r in page["entries"]}
                    & {r["source_id"] for r in follow["entries"]},
                )
                sample = page["entries"][0]
                detail = request(
                    client, "GET", f"catalog/discovery/{bundle}/{kind}/{sample['source_id']}"
                )
                check(
                    "detail_identity_" + kind,
                    detail["source_id"] == sample["source_id"]
                    and "flags" not in detail
                    and (detail["canonical"] is not None) == detail["can_log"],
                )
            check(
                "anonymous_api_denied",
                httpx.get(a.api + "/api/v1/catalog/browse?kind=recipe", timeout=20).status_code
                == 401,
            )
            for name, payload in {
                "catalog_discovery_status": {},
                "catalog_discovery_search": {"p_kind": "recipe", "p_query": "rice"},
                "catalog_activate_bundle": {"p_release": bundle},
                "catalog_discovery_batch": {"p_index": d["index_id"], "p_rows": []},
            }.items():
                for role, headers in (
                    ("anon", {"apikey": v["SUPABASE_ANON_KEY"]}),
                    (
                        "authenticated",
                        {"apikey": v["SUPABASE_ANON_KEY"], "Authorization": "Bearer " + token},
                    ),
                ):
                    r = httpx.post(
                        base + "/rest/v1/rpc/" + name, headers=headers, json=payload, timeout=25
                    )
                    check(
                        "direct_rpc_denied_" + name + "_" + role, r.status_code in {401, 403, 404}
                    )
            for schema in ("catalog_source", "catalog_discovery"):
                r = httpx.get(
                    base + "/rest/v1/entries?select=*&limit=1",
                    headers={
                        "apikey": v["SUPABASE_ANON_KEY"],
                        "Authorization": "Bearer " + token,
                        "Accept-Profile": schema,
                    },
                    timeout=25,
                )
                check("private_schema_denied_" + schema, r.status_code in {401, 403, 404, 406})
            ref = {
                "release_id": bundle,
                "kind": "recipe",
                "source_id": discovery[0]["source_id"],
                "enabled": True,
                "target": "discovery",
            }
            request(client, "POST", "catalog/favorites/v2", ref)
            request(client, "POST", "catalog/favorites/v2", ref)
            check(
                "favorite_owned_idempotent",
                len(request(client, "GET", "catalog/favorites/v2")["favorites"]) == 1,
            )
            check(
                "favorite_cross_owner_denied",
                request(second, "GET", "catalog/favorites/v2")["favorites"] == [],
            )
            r = httpx.get(
                base + "/rest/v1/catalog_favorites?user_id=eq." + owner,
                headers={
                    "apikey": v["SUPABASE_ANON_KEY"],
                    "Authorization": "Bearer " + second.headers["Authorization"].split()[1],
                },
                timeout=25,
            )
            check("favorite_direct_rls_owner_isolation", r.status_code == 200 and r.json() == [])
            if not a.browse_only:
                recipe = next(
                    e
                    for e in entries
                    if e["kind"] == "recipe"
                    and not e.get("components")
                    and Decimal(e["nutrients"]["calories"]) > 100
                )
                release = d["serving"]["p_release"]
                item = {
                    "kind": "catalog",
                    "entity_type": "recipe",
                    "release_id": release,
                    "source_id": recipe["source_id"],
                    "entry_fingerprint": recipe["fingerprint"],
                    "amount": "1.5",
                    "unit": "servings",
                }
                preview = request(client, "POST", "meals/preview", {"items": [item]})
                check(
                    "profile_only_fractional_oracle",
                    all(
                        Decimal(str(preview["totals"][n]))
                        == rounded(
                            Decimal(recipe["nutrients"][n])
                            * Decimal("1.5")
                            / Decimal(recipe["yield_servings"])
                        )
                        for n in NUTRIENTS
                    ),
                )
                request(client, "POST", "meals/preview", {"items": [{**item, "unit": "g"}]}, 422)
                request(
                    client,
                    "POST",
                    "meals/preview",
                    {"items": [{**item, "entry_fingerprint": "b" * 64}]},
                    409,
                )
                check("wrong_units_and_fingerprint_rejected", True)
                product = next(e for e in entries if e["kind"] == "product" and e["gtin"] is None)
                product_item = {
                    "kind": "catalog",
                    "entity_type": "product",
                    "release_id": release,
                    "source_id": product["source_id"],
                    "entry_fingerprint": product["fingerprint"],
                    "amount": "30",
                    "unit": "g",
                }
                portion = request(client, "POST", "meals/preview", {"items": [product_item]})
                check(
                    "name_only_product_gram_oracle",
                    all(
                        Decimal(str(portion["totals"][n]))
                        == rounded(Decimal(product["nutrients"][n]) * Decimal(".3"))
                        for n in NUTRIENTS
                    ),
                )
                valid = next(e for e in entries if e["kind"] == "product" and e["gtin"])
                check(
                    "catalog_first_barcode_identity",
                    request(client, "GET", "catalog/lookup/" + valid["gtin"])["source_id"]
                    == valid["source_id"],
                )
                parent = next(e for e in entries if e["kind"] == "recipe" and e.get("components"))
                by_id = {e["source_id"]: e for e in entries if e["kind"] == "ingredient"}
                custom = {
                    "kind": "customized_recipe",
                    "release_id": release,
                    "source_id": parent["source_id"],
                    "entry_fingerprint": parent["fingerprint"],
                    "batch_yield": "4",
                    "consumed_servings": "1.5",
                    "components": [
                        {
                            "line": i,
                            "source_id": line["source_id"],
                            "grams": "40" if i == 0 else line["grams"],
                            "included": True,
                        }
                        for i, line in enumerate(parent["components"])
                    ],
                }
                oracle = {
                    n: rounded(
                        sum(
                            Decimal(by_id[c["source_id"]]["nutrients"][n])
                            * Decimal(c["grams"])
                            * Decimal("1.5")
                            / Decimal(4)
                            / Decimal(100)
                            for c in custom["components"]
                        )
                    )
                    for n in NUTRIENTS
                }
                totals = request(client, "POST", "meals/preview", {"items": [custom]})
                check(
                    "customized_batch_independent_oracle",
                    all(Decimal(str(totals["totals"][n])) == oracle[n] for n in NUTRIENTS),
                )
                body = {
                    "workspace": "personal",
                    "source_session_id": None,
                    "name": "Synthetic full catalog acceptance",
                    "recorded_at": "2026-11-24T12:00:00Z",
                    "state": "planned",
                    "confirmed": True,
                    "idempotency_key": str(uuid4()),
                    "items": [custom],
                    "expected_totals": totals["totals"],
                }
                saved = request(client, "POST", "meals", body)
                mid = saved["meal_id"]
                check("idempotent_custom_save", request(client, "POST", "meals", body) == saved)
                day_path = "nutrition?day=" + body["recorded_at"][:10]
                planned = request(client, "GET", day_path)
                check(
                    "planned_custom_meal_excluded_from_nutrition",
                    not planned["meals"] and sum(r["meal_count"] for r in planned["days"]) == 0,
                )
                meal = request(client, "GET", "meals/" + mid)[0]
                check(
                    "custom_saved_totals_and_provenance",
                    all(Decimal(str(meal[n])) == oracle[n] for n in NUTRIENTS)
                    and Decimal(str(meal["nutrition_provenance"]["catalog_snapshots"][0]["amount"]))
                    == Decimal(15)
                    and meal["nutrition_provenance"]["customization_snapshots"][0]["parent_entry"][
                        "fingerprint"
                    ]
                    == parent["fingerprint"],
                )
                check("meal_other_owner_denied", request(second, "GET", "meals/" + mid) == [])
                request(
                    client,
                    "POST",
                    "meals/preview",
                    {"items": [custom], "meal_id": mid, "revision": 0},
                    409,
                )
                check("stale_meal_revision_rejected", True)
                revised = request(
                    client,
                    "PATCH",
                    "meals/" + mid,
                    {
                        **body,
                        "state": "logged",
                        "consumed_at": body["recorded_at"],
                        "revision": 1,
                        "idempotency_key": str(uuid4()),
                    },
                )
                check("customized_revision", revised["revision"] == 2)
                consumed = request(client, "GET", day_path)
                day = next(r for r in consumed["days"] if r["day"] == body["recorded_at"][:10])
                check(
                    "logged_custom_meal_counted_exactly_once",
                    len(consumed["meals"]) == 1
                    and day["meal_count"] == 1
                    and all(
                        Decimal(str(day["nutrients"][n]["total"])) == oracle[n] for n in NUTRIENTS
                    ),
                )
                exported = request(client, "GET", "me/export")
                check(
                    "customized_export_snapshot",
                    any(
                        m["id"] == mid and m["nutrition_provenance"]["customization_snapshots"]
                        for m in exported["records"]["meals"]
                    ),
                )
                request(
                    client,
                    "DELETE",
                    "meals/" + mid,
                    {"revision": 2, "idempotency_key": str(uuid4())},
                )
                check(
                    "customized_cancel_keeps_provenance",
                    request(client, "GET", "meals/" + mid)[0]["state"] == "cancelled",
                )
                cancelled = request(client, "GET", day_path)
                check(
                    "cancelled_custom_meal_excluded_from_nutrition",
                    not cancelled["meals"] and sum(r["meal_count"] for r in cancelled["days"]) == 0,
                )
                if a.forecast_smoke:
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
                        "customized_meal_to_real_chronos_transport",
                        len(points) == 24 and points[-1]["minute"] == 120,
                    )
                    check(
                        "personal_simulation_partition",
                        all(
                            m["workspace"] == "personal"
                            for m in request(client, "GET", "meals?workspace=personal")["meals"]
                        ),
                    )
                if a.performance:
                    times = []
                    for i in range(100):
                        path = (
                            "catalog/browse?kind="
                            + ("recipe", "product", "ingredient")[i % 3]
                            + "&q="
                            + ("rice", "chicken", "zzzznotfood", "")[i % 4]
                        )
                        start = time.perf_counter()
                        page = request(client, "GET", path)
                        if i % 10 == 0 and page.get("next_cursor"):
                            request(client, "GET", path + "&after=" + page["next_cursor"])
                        times.append((time.perf_counter() - start) * 1000)
                        if i % 20 == 0:
                            print(json.dumps({"performance_probes": i + 1}), flush=True)
                    performance = {
                        "samples": 100,
                        "api_p95_ms": statistics.quantiles(times, n=100)[94],
                    }
                    check("api_performance_budget", performance["api_p95_ms"] <= 1500)
            request(client, "DELETE", "me", {"password": password, "confirmation": "DELETE"})
            check("deleted_account_token_denied", client.get("catalog/status").status_code == 401)
            r = httpx.get(
                base + "/rest/v1/catalog_favorites?user_id=eq." + owner, headers=admin, timeout=25
            )
            check("account_delete_cascades_favorites", r.status_code == 200 and r.json() == [])
            success = True
    finally:
        for uid in reversed(accounts):
            try:
                r = httpx.delete(base + "/auth/v1/admin/users/" + uid, headers=admin, timeout=30)
                if r.status_code not in {200, 204, 404}:
                    cleanup_errors += 1
            except httpx.HTTPError:
                cleanup_errors += 1
        if not success and not a.browse_only:
            operator = DiscoveryClient(v)
            try:
                baseline = json.loads((a.compiled / "baseline.json").read_text(encoding="utf-8"))
                prior = str(uuid5(UUID(d["index_id"]), baseline["active_release"]))
                operator.call("catalog_activate_bundle", {"p_release": prior})
            finally:
                operator.close()
        a.output.write_text(
            json.dumps(
                {
                    "success": success and not cleanup_errors,
                    "checks": checks,
                    "accounts_created": len(accounts),
                    "cleanup_errors": cleanup_errors,
                    "browse_only": a.browse_only,
                    "performance": performance,
                    "forecast_smoke_requested": a.forecast_smoke,
                },
                indent=2,
            ),
            encoding="utf-8",
        )
        print(
            json.dumps(
                {
                    "success": success and not cleanup_errors,
                    "checks": len(checks),
                    "cleanup_errors": cleanup_errors,
                    "performance": performance,
                }
            ),
            flush=True,
        )


if __name__ == "__main__":
    main()
