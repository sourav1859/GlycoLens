"""Independent UI22 database oracles. Only called with a disposable replay connection."""

from datetime import date, timedelta
import statistics
import time
from uuid import uuid4
from psycopg.types.json import Jsonb
from scripts.catalog.rehearse_serving import rpc


def run(c, connect_options):
    checks = []

    def check(name, assertion):
        assert assertion, name
        checks.append({"name": name, "status": "PASS"})

    def rejected(name, sql, args=()):
        import psycopg

        try:
            with c.transaction():
                c.execute(sql, args).fetchall()
        except psycopg.Error:
            checks.append({"name": name, "status": "PASS"})
        else:
            raise AssertionError("Expected rejection: " + name)

    first = rpc(
        c, "catalog_discovery_search_v2", "recipe", "", None, None, None, None, {}, "name_asc"
    )
    second = rpc(
        c,
        "catalog_discovery_search_v2",
        "recipe",
        "",
        None,
        None,
        first["release_id"],
        first["next_after"],
        {},
        "name_asc",
    )
    check(
        "50 unique bounded recipes",
        len({r["source_id"] for r in first["entries"] + second["entries"]}) == 50,
    )
    check("full match count", first["match_count"] == 33194)
    check(
        "compact per-serving projection",
        all(
            "canonical" not in r and "instructions" not in r and r["display_basis"] == "per_serving"
            for r in first["entries"]
        ),
    )
    for metric, field, operator, threshold in [
        ("high_protein", "protein_g", ">=", 25),
        ("low_carb", "carbs_g", "<", 30),
        ("low_calorie", "calories", "<", 400),
        ("low_fat", "fat_g", "<", 15),
        ("high_fiber", "fiber_g", ">=", 8),
    ]:
        result = rpc(
            c,
            "catalog_discovery_search_v2",
            "recipe",
            "",
            None,
            None,
            None,
            None,
            {"nutrition": [metric]},
            "relevance",
        )
        expected = c.execute(
            f"SELECT count(*) FROM catalog.entries e JOIN catalog.active_release a ON a.release_id=e.release_id WHERE e.kind='recipe' AND (payload->'nutrients'->>%s)::numeric / CASE WHEN payload->>'basis'='per_recipe' THEN (payload->>'yield_servings')::numeric ELSE 1 END {operator} %s",
            (field, threshold),
        ).fetchone()[0]
        check("whole-catalog nutrition filter " + metric, result["match_count"] == expected)
        check(
            "matching page " + metric,
            all(
                (
                    r["display_nutrition"][field] >= threshold
                    if operator == ">="
                    else r["display_nutrition"][field] < threshold
                )
                for r in result["entries"]
            ),
        )
    metadata = {"meal_types": ["breakfast", "dinner"], "difficulties": ["easy"], "max_minutes": 30}
    result = rpc(
        c, "catalog_discovery_search_v2", "recipe", "", None, None, None, None, metadata, "time_asc"
    )
    expected = c.execute(
        "SELECT count(*) FROM catalog_source.recipes WHERE meal_type in('breakfast','dinner') AND difficulty='easy' AND total_time_minutes<=30"
    ).fetchone()[0]
    check("OR within facet AND across facets before limit", expected == result["match_count"])
    check(
        "time ascending",
        [r["total_minutes"] for r in result["entries"]]
        == sorted(r["total_minutes"] for r in result["entries"]),
    )
    for sort in ["relevance", "name_asc", "name_desc", "time_asc"]:
        ids = []
        page = None
        bundle = None
        for _ in range(4):
            result = rpc(
                c, "catalog_discovery_search_v2", "recipe", "", None, None, bundle, page, {}, sort
            )
            ids += [r["source_id"] for r in result["entries"]]
            bundle = result["release_id"]
            page = result["next_after"]
        check("100 unique stable rows " + sort, len(ids) == len(set(ids)) == 100)
    check(
        "no match exact zero",
        rpc(
            c,
            "catalog_discovery_search_v2",
            "recipe",
            "ui22-no-such-catalog-name-zzzz",
            None,
            None,
            None,
            None,
            {},
            "relevance",
        )["match_count"]
        == 0,
    )
    rejected(
        "stale bundle rejected",
        "select public.catalog_discovery_search_v2('recipe','',null,null,%s)",
        (uuid4(),),
    )
    for role in ["anon", "authenticated"]:
        rejected(
            role + " cannot read privileged catalog RPC",
            f"SET ROLE {role}; SELECT public.catalog_discovery_search_v2('recipe','');",
        )
        rejected(
            role + " cannot set targets by forged owner",
            f"SET ROLE {role}; SELECT public.app_set_nutrition_goals(%s,%s,current_date,'[]','[]')",
            (uuid4(), uuid4()),
        )
    with c.transaction():
        # Roll back all disposable ownership/target/meal fixtures.
        owner, other = uuid4(), uuid4()
        other_session = uuid4()
        c.execute("INSERT INTO auth.users(id) VALUES(%s),(%s)", (owner, other))
        c.execute("INSERT INTO auth.sessions(id,user_id) VALUES(%s,%s)", (other_session, other))
        for who in [owner, other]:
            rpc(c, "app_initialize_user", who)
            c.execute(
                "UPDATE public.user_preferences SET timezone='America/New_York' WHERE user_id=%s",
                (who,),
            )
        today = c.execute("select (now() at time zone 'America/New_York')::date").fetchone()[0]
        values = [{"nutrient": "calories", "target": 2000, "unit": "kcal"}]
        key = uuid4()
        saved = rpc(c, "app_set_nutrition_goals", owner, key, today, values, [])
        check(
            "target save and same-key retry converge",
            saved == rpc(c, "app_set_nutrition_goals", owner, key, today, values, []),
        )
        rejected(
            "same-key changed body conflict",
            "select public.app_set_nutrition_goals(%s,%s,%s,%s,'[]')",
            (owner, key, today, Jsonb([{**values[0], "target": 2100}])),
        )
        rejected(
            "stale edit conflict",
            "select public.app_set_nutrition_goals(%s,%s,%s,%s,'[]')",
            (owner, uuid4(), today, Jsonb(values)),
        )
        for bad in [0, -1, 10001]:
            rejected(
                "target bound " + str(bad),
                "select public.app_set_nutrition_goals(%s,%s,%s,%s,%s)",
                (owner, uuid4(), today, Jsonb([{**values[0], "target": bad}]), Jsonb(saved)),
            )
        rejected(
            "historical target rejected",
            "select public.app_set_nutrition_goals(%s,%s,%s,%s,'[]')",
            (owner, uuid4(), today - timedelta(days=1), Jsonb(values)),
        )
        c.execute("SET LOCAL ROLE authenticated")
        # Jsonb adapter serialization is explicit rather than writing credentials.
        import json

        c.execute(
            "select set_config('request.jwt.claims',%s,true)",
            (
                json.dumps(
                    {"sub": str(other), "session_id": str(other_session), "role": "authenticated"}
                ),
            ),
        )
        check(
            "active owned preference visible",
            c.execute("select timezone from public.user_preferences").fetchall()
            == [("America/New_York",)],
        )
        check(
            "other owner cannot read targets",
            c.execute("select count(*) from public.nutrition_goals").fetchone()[0] == 0,
        )
        window = rpc(c, "meal_calendar", date(2026, 3, 1), date(2026, 4, 12), "America/New_York")
        check(
            "42 complete local day rows across DST",
            len(window["days"]) == len(window["nutrition"]) == 42,
        )
        check(
            "complete no-meal zero",
            all(d["nutrients"]["calories"]["total"] == 0 for d in window["nutrition"]),
        )
        rejected(
            "43 days denied",
            "select public.meal_calendar('2026-03-01','2026-04-13','America/New_York')",
        )
        rejected(
            "timezone override denied",
            "select public.meal_calendar('2026-03-01','2026-03-02','UTC')",
        )
        c.execute("RESET ROLE")
        c.execute(
            """INSERT INTO public.meals(user_id,name,workspace,state,recorded_at,consumed_at,calories,carbs_g,protein_g,fat_g,fiber_g)
            SELECT %s,'Synthetic UI22 range '||n,'personal','logged','2026-03-07T17:00Z','2026-03-08T16:00Z',2.5,1,1,1,1 FROM generate_series(1,101) n""",
            (other,),
        )
        c.execute(
            """INSERT INTO public.meals(user_id,name,workspace,state,recorded_at,consumed_at,calories,carbs_g,protein_g,fat_g,fiber_g)
            VALUES(%s,'Synthetic unknown','personal','logged','2026-03-07T17:00Z','2026-03-08T05:00Z',NULL,0,0,0,0),
            (%s,'Synthetic planned','personal','planned','2026-03-08T16:00Z',NULL,900,0,0,0,0),
            (%s,'Synthetic cancelled','personal','cancelled','2026-03-08T16:00Z',NULL,900,0,0,0,0),
            (%s,'Synthetic end boundary','personal','logged','2026-03-08T16:00Z','2026-03-09T04:00Z',900,0,0,0,0),
            (%s,'Synthetic other owner','personal','logged','2026-03-08T16:00Z','2026-03-08T16:00Z',900,0,0,0,0)""",
            (other, other, other, other, owner),
        )
        c.execute("SET LOCAL ROLE authenticated")
        large = rpc(c, "meal_calendar", date(2026, 3, 8), date(2026, 3, 9), "America/New_York")
        check(
            "calendar >100 rows includes every consumed meal",
            large["days"][0] == {"day": "2026-03-08", "eaten": 102, "planned": 1, "cancelled": 1},
        )
        actual = large["nutrition"][0]["nutrients"]["calories"]
        check(
            "unknown total distinct from known subtotal",
            actual["total"] is None
            and actual["known_total"] == 252.5
            and actual["missing_meals"] == 1,
        )
        check(
            "recorded date never moves eaten intake",
            large["nutrition"][0]["nutrients"]["protein_g"]["total"] == 101,
        )
        c.execute("RESET ROLE")
        # Force rollback without treating it as failure.
        import psycopg

        raise psycopg.Rollback()
    # Independent sessions race against a committed, uniquely tagged local fixture.
    import psycopg
    from concurrent.futures import ThreadPoolExecutor

    racing_owner = uuid4()
    try:
        c.execute("INSERT INTO auth.users(id) VALUES(%s)", (racing_owner,))
        rpc(c, "app_initialize_user", racing_owner)

        def race(_):
            with psycopg.connect(**connect_options, autocommit=True) as connection:
                try:
                    rpc(
                        connection,
                        "app_set_nutrition_goals",
                        racing_owner,
                        uuid4(),
                        date.today() + timedelta(days=1),
                        [{"nutrient": "calories", "target": 2000, "unit": "kcal"}],
                        [],
                    )
                    return "saved"
                except psycopg.Error as e:
                    return e.sqlstate

        with ThreadPoolExecutor(max_workers=2) as pool:
            outcomes = list(pool.map(race, range(2)))
        check("concurrent stale target edits serialize", sorted(outcomes) == ["23505", "saved"])
        check(
            "one target receipt after concurrent edit",
            c.execute(
                "select count(*) from public.nutrition_goal_requests where user_id=%s",
                (racing_owner,),
            ).fetchone()[0]
            == 1,
        )
    finally:
        c.execute("DELETE FROM public.users WHERE id=%s", (racing_owner,))
        c.execute("DELETE FROM auth.users WHERE id=%s", (racing_owner,))
    probes = []
    for i in range(100):
        kind = ["recipe", "product", "ingredient"][i % 3]
        query = ["", "paneer", "chicken", "ui22-no-match-zzz"][i % 4]
        started = time.perf_counter()
        v = rpc(
            c, "catalog_discovery_search_v2", kind, query, None, None, None, None, {}, "name_asc"
        )
        probes.append((time.perf_counter() - started) * 1000)
        if i < 12 and v["next_after"]:
            started = time.perf_counter()
            rpc(
                c,
                "catalog_discovery_search_v2",
                kind,
                query,
                None,
                None,
                v["release_id"],
                v["next_after"],
                {},
                "name_asc",
            )
            probes.append((time.perf_counter() - started) * 1000)
    p95 = statistics.quantiles(probes, n=100)[94]
    return {
        "checks": checks,
        "sql_samples": len(probes),
        "sql_p50_ms": statistics.median(probes),
        "sql_p95_ms": p95,
        "performance_gate": "PASS" if p95 <= 250 else "FAIL",
    }
