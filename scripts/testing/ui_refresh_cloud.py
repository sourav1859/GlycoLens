"""Guarded real Auth/API UI22 checks. Creates/deletes only tagged disposable users."""

import argparse
from datetime import date, timedelta
import json
from pathlib import Path
import secrets
import statistics
import time
from urllib.parse import urlsplit, quote
from uuid import uuid4
import httpx
from scripts.dev.cloud_preflight import read_configuration, validate_identity, APPROVED_PROJECT_REF


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--api", required=True)
    p.add_argument("--allow-cloud", action="store_true")
    p.add_argument("--output", type=Path, required=True)
    p.add_argument("--samples", type=int, choices=[0, 100], default=100)
    p.add_argument("--recipe-query", default="", help="Optional bounded recipe regression fixture query")
    a = p.parse_args()
    if len(a.recipe_query) > 100:
        raise ValueError("Recipe query must be bounded to 100 characters")
    root = Path(__file__).resolve().parents[2]
    if (
        not a.allow_cloud
        or urlsplit(a.api).hostname not in {"127.0.0.1", "localhost"}
        or not a.output.resolve().is_relative_to(root / ".cache")
    ):
        raise ValueError(
            "Explicit cloud opt-in, owned loopback API, and private evidence path required"
        )
    v = read_configuration()
    validate_identity(v)
    base = v["SUPABASE_URL"].rstrip("/")
    modern = v.get("SUPABASE_SECRET_KEY", "").strip()
    key = modern or v["SUPABASE_SERVICE_ROLE_KEY"]
    admin = {"apikey": key}
    if not modern:
        admin["Authorization"] = "Bearer " + key
    accounts = []
    checks = []
    cleanup = []
    success = False
    timings = []

    def check(name, value):
        if not value:
            raise AssertionError(name)
        checks.append({"name": name, "status": "PASS"})

    def request(client, method, path, body=None, status=200):
        r = client.request(method, path, json=body)
        if r.status_code != status:
            raise AssertionError(
                path.split("?")[0] + ": expected " + str(status) + " observed " + str(r.status_code)
            )
        return r.json()

    def account():
        email = "glycolens-ui22-" + uuid4().hex + "@example.invalid"
        password = secrets.token_urlsafe(32)
        r = httpx.post(
            base + "/auth/v1/admin/users",
            headers=admin,
            json={
                "email": email,
                "password": password,
                "email_confirm": True,
                "user_metadata": {"test_run": "ui22-nov30"},
            },
            timeout=30,
        )
        r.raise_for_status()
        uid = r.json()["id"]
        accounts.append(uid)
        r = httpx.post(
            base + "/auth/v1/token?grant_type=password",
            headers={"apikey": v["SUPABASE_ANON_KEY"]},
            json={"email": email, "password": password},
            timeout=30,
        )
        r.raise_for_status()
        token = r.json()["access_token"]
        c = httpx.Client(
            base_url=a.api.rstrip("/") + "/api/v1/",
            headers={"Authorization": "Bearer " + token},
            timeout=30,
        )
        return uid, c, token

    try:
        owner, client, token = account()
        other, second, _ = account()
        with client, second:
            request(client, "POST", "me/bootstrap", {})
            request(second, "POST", "me/bootstrap", {})
            status = request(client, "GET", "catalog/status")
            check(
                "exact approved bundle and effective counts",
                status["ui_refresh_enabled"]
                and status["release_id"] == "1639d148-c0c5-50bb-ac9c-5a205bcdb917"
                and status["eligible_counts"]
                == {"recipe": 16376, "product": 3738, "ingredient": 2098},
            )
            first = request(client, "GET", "catalog/browse?kind=recipe&sort=name_asc")
            next_page = request(
                client,
                "GET",
                "catalog/browse?kind=recipe&sort=name_asc&after=" + first["next_cursor"],
            )
            check(
                "real API first 50 unique",
                len({r["source_id"] for r in first["entries"] + next_page["entries"]}) == 50,
            )
            for q in [
                "max_minutes=15",
                "max_minutes=30",
                "meal_type=breakfast&meal_type=dinner&difficulty=easy",
                "nutrition=high_protein",
                "nutrition=low_carb",
                "nutrition=low_calorie",
                "nutrition=low_fat",
                "nutrition=high_fiber",
                "can_log=true",
            ]:
                r = request(client, "GET", "catalog/browse?kind=recipe&" + q)
                check("real filter " + q, "match_count" in r and len(r["entries"]) <= 25)
            request(client, "GET", "catalog/browse?kind=product&nutrition=high_protein", status=422)
            request(client, "GET", "catalog/browse?kind=recipe&q=a", status=422)
            request(
                client,
                "GET",
                "catalog/browse?kind=recipe&sort=name_desc&after=" + first["next_cursor"],
                status=422,
            )
            check("invalid combinations and mismatched cursor rejected", True)
            today = date.today()
            values = [
                {"nutrient": "calories", "target": 2000, "unit": "kcal"},
                {"nutrient": "protein_g", "target": 100, "unit": "g"},
            ]
            body = {
                "effective_date": today.isoformat(),
                "idempotency_key": str(uuid4()),
                "values": values,
                "expected": [],
            }
            saved = request(client, "POST", "nutrition/targets", body)
            check(
                "same-key retry converges",
                saved == request(client, "POST", "nutrition/targets", body),
            )
            request(
                client,
                "POST",
                "nutrition/targets",
                {**body, "values": [{**values[0], "target": 2100}]},
                status=409,
            )
            request(
                client,
                "POST",
                "nutrition/targets",
                {**body, "idempotency_key": str(uuid4())},
                status=409,
            )
            request(client, "POST", "nutrition/targets", {**body, "user_id": other}, status=422)
            check("goal conflict and owner-forgery contracts", True)
            check(
                "other owner reads no goals",
                request(second, "GET", "nutrition/targets?day=" + today.isoformat())["values"]
                == [],
            )
            for bad in [0, -1, 10001]:
                request(
                    client,
                    "POST",
                    "nutrition/targets",
                    {**body, "values": [{**values[0], "target": bad}]},
                    status=422,
                )
            check(
                "goal bounds atomic",
                len(request(client, "GET", "nutrition/targets?day=" + today.isoformat())["values"])
                == 2,
            )
            check(
                "goals effective-date summary",
                len(request(client, "GET", "nutrition?day=" + today.isoformat())["goals"]) == 2,
            )
            check(
                "future goals excluded from history",
                request(client, "GET", "nutrition?day=" + (today - timedelta(days=1)).isoformat())[
                    "goals"
                ]
                == [],
            )
            cal = request(client, "GET", "meal-calendar?start_day=2026-03-01&end_day=2026-04-12")
            check("real calendar complete 42 rows", len(cal["days"]) == len(cal["nutrition"]) == 42)
            request(
                client, "GET", "meal-calendar?start_day=2026-03-01&end_day=2026-04-13", status=422
            )
            request(
                client,
                "GET",
                "meals?workspace=personal&day=2026-03-01&start_day=2026-03-01&end_day=2026-03-02",
                status=422,
            )
            check("range contract rejected before broad query", True)
            anon = {"apikey": v["SUPABASE_ANON_KEY"]}
            for headers, label in [
                (anon, "anonymous"),
                ({**anon, "Authorization": "Bearer " + token}, "browser JWT"),
            ]:
                r = httpx.post(
                    base + "/rest/v1/rpc/catalog_discovery_search_v2",
                    headers=headers,
                    json={"p_kind": "recipe", "p_query": ""},
                    timeout=20,
                )
                check(label + " privileged read denied", r.status_code in {401, 403, 404})
                r = httpx.post(
                    base + "/rest/v1/rpc/app_set_nutrition_goals",
                    headers=headers,
                    json={
                        "p_user": other,
                        "p_key": str(uuid4()),
                        "p_day": today.isoformat(),
                        "p_values": values,
                        "p_expected": [],
                    },
                    timeout=20,
                )
                check(label + " forged goal RPC denied", r.status_code in {401, 403, 404})
            eligible = request(client, "GET", "catalog/browse?kind=recipe&can_log=true" + ("&q=" + quote(a.recipe_query) if a.recipe_query else ""))["entries"][
                0
            ]
            detail = request(
                client,
                "GET",
                f"catalog/discovery/{status['release_id']}/recipe/{eligible['source_id']}",
            )
            canonical = detail["canonical"]
            food = canonical["entry"]
            from decimal import Decimal, ROUND_HALF_UP

            divisor = (
                Decimal(food["yield_servings"]) if food["basis"] == "per_recipe" else Decimal(1)
            )
            oracle = {
                n: float(
                    (Decimal(value) * Decimal("1.5") / divisor).quantize(
                        Decimal(".001"), rounding=ROUND_HALF_UP
                    )
                )
                for n, value in food["nutrients"].items()
            }
            item = {
                "kind": "catalog",
                "release_id": canonical["release_id"],
                "entity_type": "recipe",
                "source_id": eligible["source_id"],
                "entry_fingerprint": food["fingerprint"],
                "amount": "1.5",
                "unit": "servings",
            }
            preview = request(client, "POST", "meals/preview", {"items": [item]})
            check(
                "real recipe portion matches independent decimal oracle",
                preview["totals"] == oracle,
            )
            if a.recipe_query:
                for amount in ["1", "2"]:
                    expected = {
                        n: float((Decimal(value) * Decimal(amount) / divisor).quantize(
                            Decimal(".001"), rounding=ROUND_HALF_UP
                        )) for n, value in food["nutrients"].items()
                    }
                    actual = request(client, "POST", "meals/preview", {"items": [{**item, "amount": amount}]})
                    check("additional recipe portion oracle " + amount, actual["totals"] == expected)
            at = today.isoformat() + "T12:00:00Z"
            meal = {
                "workspace": "personal",
                "source_session_id": None,
                "name": "Synthetic UI22 reviewed meal",
                "recorded_at": at,
                "consumed_at": at,
                "state": "logged",
                "meal_type": "lunch",
                "idempotency_key": str(uuid4()),
                "items": [item],
                "expected_totals": oracle,
                "confirmed": True,
                "input_snapshot": {"confirmed": True, "entry_method": "catalog"},
            }
            saved_meal = request(client, "POST", "meals", meal)
            check("meal retry one identity", request(client, "POST", "meals", meal) == saved_meal)
            check(
                "other owner cannot read meal",
                request(second, "GET", "meals/" + saved_meal["meal_id"]) == [],
            )
            for endpoint in ["home", "nutrition"]:
                summary = request(client, "GET", endpoint + "?day=" + today.isoformat())
                selected = next(d for d in summary["days"] if d["day"] == today.isoformat())
                check(
                    "consumed oracle " + endpoint,
                    all(
                        selected["nutrients"][n]["total"] == amount for n, amount in oracle.items()
                    ),
                )
            period = request(
                client,
                "GET",
                f"meal-calendar?start_day={today.isoformat()}&end_day={(today + timedelta(days=1)).isoformat()}",
            )
            check(
                "calendar agrees with consumed oracle",
                period["nutrition"][0]["nutrients"]["calories"]["total"] == oracle["calories"],
            )
            request(
                client,
                "POST",
                "meals",
                {
                    **meal,
                    "idempotency_key": str(uuid4()),
                    "state": "planned",
                    "consumed_at": None,
                    "name": "Synthetic UI22 planned copy",
                },
            )
            period = request(
                client,
                "GET",
                f"meal-calendar?start_day={today.isoformat()}&end_day={(today + timedelta(days=1)).isoformat()}",
            )
            check(
                "planned copy excluded from eaten counts",
                period["days"][0]["eaten"] == 1 and period["days"][0]["planned"] == 1,
            )
            request(
                client,
                "DELETE",
                "meals/" + saved_meal["meal_id"],
                {"revision": 1, "idempotency_key": str(uuid4())},
            )
            period = request(
                client,
                "GET",
                f"meal-calendar?start_day={today.isoformat()}&end_day={(today + timedelta(days=1)).isoformat()}",
            )
            check(
                "cancelled intake excluded but planned preserved",
                period["days"][0]["eaten"] == 0
                and period["days"][0]["cancelled"] == 1
                and period["days"][0]["planned"] == 1
                and period["nutrition"][0]["nutrients"]["calories"]["total"] == 0,
            )
            for i in range(a.samples):
                path = [
                    "catalog/browse?kind=recipe&nutrition=high_protein",
                    "catalog/browse?kind=product&q=paneer",
                    "catalog/browse?kind=ingredient",
                    "catalog/browse?kind=recipe&max_minutes=30",
                    "catalog/browse?kind=recipe&sort=name_asc&after=" + first["next_cursor"],
                ][i % 5]
                started = time.perf_counter()
                request(client, "GET", path)
                timings.append((time.perf_counter() - started) * 1000)
            if timings:
                check("API p95 <=1500ms", statistics.quantiles(timings, n=100)[94] <= 1500)
            success = True
    finally:
        for uid in reversed(accounts):
            r = httpx.delete(base + "/auth/v1/admin/users/" + uid, headers=admin, timeout=30)
            cleanup.append(
                {"scoped_disposable_owner": uid, "deleted": r.status_code in {200, 204, 404}}
            )
        result = {
            "project": APPROVED_PROJECT_REF,
            "success": success and all(r["deleted"] for r in cleanup),
            "checks": checks,
            "accounts_created": len(accounts),
            "cleanup": cleanup,
            "api_samples": len(timings),
            "api_p95_ms": statistics.quantiles(timings, n=100)[94] if len(timings) > 1 else None,
        }
        a.output.write_text(json.dumps(result, indent=2), encoding="utf-8")
        print(
            json.dumps(
                {
                    "success": result["success"],
                    "checks": len(checks),
                    "cleanup_ok": all(r["deleted"] for r in cleanup),
                    "api_samples": len(timings),
                    "api_p95_ms": result["api_p95_ms"],
                }
            )
        )


if __name__ == "__main__":
    main()
