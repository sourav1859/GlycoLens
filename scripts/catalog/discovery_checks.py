"""Adversarial PostgreSQL checks over the exact full discovery rehearsal."""

from copy import deepcopy
from collections import Counter
from decimal import Decimal
import json
import re
from uuid import uuid4

from scripts.catalog.rehearse_serving import rpc


def exercise(c, compiled, first, second, rows, connect_options=None):
    from psycopg import Error
    from psycopg.types.json import Jsonb

    results = []

    def expect(name, action, reject=False):
        try:
            with c.transaction():
                value = action()
                if value is False:
                    raise AssertionError(name)
        except Error:
            if not reject:
                raise
        else:
            if reject:
                raise AssertionError("Expected rejection: " + name)
        results.append({"case": name, "result": "PASS"})

    effective_counts = dict(compiled["serving"]["p_counts"])
    # A later read/save policy may block sealed rows without rewriting the release.
    if c.execute(
        "SELECT to_regprocedure('catalog.product_serving_conflict(uuid)') IS NOT NULL"
    ).fetchone()[0]:
        effective_counts["product"] -= c.execute(
            "SELECT count(*) FROM catalog.entries WHERE release_id=%s AND kind='product' AND catalog.product_serving_conflict(source_id)",
            (compiled["serving"]["p_release"],),
        ).fetchone()[0]
    expect(
        "full_identity_counts",
        lambda: rpc(c, "catalog_discovery_status")["counts"] == compiled["counts"],
    )
    expect(
        "expanded_serving_counts",
        lambda: rpc(c, "catalog_discovery_status")["eligible_counts"] == effective_counts,
    )
    expect(
        "name_only_products",
        lambda: (
            c.execute(
                "SELECT count(*) FROM catalog.entries WHERE release_id=%s AND kind='product' AND gtin IS NULL",
                (compiled["serving"]["p_release"],),
            ).fetchone()[0]
            == 412
        ),
    )
    expect(
        "shared_index_two_bundles",
        lambda: (
            c.execute(
                "SELECT count(DISTINCT index_id),count(*) FROM catalog_discovery.releases"
            ).fetchone()
            == (1, 2)
        ),
    )
    expect(
        "sealed_batch_idempotent",
        lambda: rpc(c, "catalog_discovery_batch", compiled["index_id"], rows[:2]) == 50020,
    )
    changed = deepcopy(rows[0])
    changed["name"] = "Different retry"
    expect(
        "changed_retry_rejected",
        lambda: rpc(c, "catalog_discovery_batch", compiled["index_id"], [changed]),
        True,
    )
    expect(
        "unknown_column_rejected",
        lambda: rpc(
            c, "catalog_discovery_batch", compiled["index_id"], [{**rows[0], "unexpected": True}]
        ),
        True,
    )
    expect(
        "oversized_batch_rejected",
        lambda: rpc(c, "catalog_discovery_batch", compiled["index_id"], [rows[0]] * 501),
        True,
    )
    expect(
        "sealed_mutation_rejected",
        lambda: c.execute(
            "DELETE FROM catalog_discovery.entries WHERE index_id=%s AND source_id=%s",
            (compiled["index_id"], rows[0]["source_id"]),
        ),
        True,
    )
    expect(
        "legacy_activation_guard",
        lambda: rpc(
            c,
            "catalog_activate_release",
            c.execute(
                "SELECT serving_id FROM catalog_discovery.releases WHERE id=%s", (first,)
            ).fetchone()[0],
        ),
        True,
    )
    expect(
        "legacy_disable_guard",
        lambda: rpc(c, "catalog_deactivate_release", compiled["serving"]["p_release"]),
        True,
    )
    expect(
        "stale_search_rejected",
        lambda: rpc(c, "catalog_discovery_search", "recipe", "rice", None, None, first, None),
        True,
    )
    expect("invalid_search_kind", lambda: rpc(c, "catalog_discovery_search", "other", "rice"), True)
    expect(
        "one_letter_search_rejected",
        lambda: rpc(c, "catalog_discovery_search", "recipe", "r"),
        True,
    )
    expect(
        "oversized_query_rejected",
        lambda: rpc(c, "catalog_discovery_search", "recipe", "r" * 101),
        True,
    )
    expect(
        "negative_component_offset",
        lambda: rpc(c, "catalog_discovery_components", second, "recipe", rows[0]["source_id"], -1),
        True,
    )
    seen = set()
    after = None
    for _ in range(4):
        page = rpc(c, "catalog_discovery_search", "recipe", "", None, None, second, after)
        ids = {r["source_id"] for r in page["entries"]}
        assert len(ids) == len(page["entries"]) <= 25 and not ids & seen
        seen.update(ids)
        after = page["next_after"]
    expect("stable_search_pages", lambda: len(seen) == 100)
    expect(
        "literal_query_not_sql",
        lambda: (
            len(
                rpc(c, "catalog_discovery_search", "recipe", "'; DROP TABLE catalog.entries; --")[
                    "entries"
                ]
            )
            == 0
        ),
    )
    expect(
        "all_rpc_browser_denial",
        lambda: c.execute(
            "SELECT bool_and(NOT has_function_privilege('anon',p.oid,'EXECUTE') AND NOT has_function_privilege('authenticated',p.oid,'EXECUTE') AND has_function_privilege('service_role',p.oid,'EXECUTE')) FROM pg_proc p JOIN pg_namespace n ON n.oid=p.pronamespace WHERE n.nspname='public' AND(p.proname LIKE 'catalog_discovery_%' OR p.proname IN('catalog_activate_bundle','catalog_favorite_v2','catalog_favorites_v2'))"
        ).fetchone()[0],
    )
    expect(
        "private_schemas_denied",
        lambda: c.execute(
            "SELECT NOT has_schema_privilege('authenticated','catalog_discovery','USAGE') AND NOT has_schema_privilege('anon','catalog_source','USAGE')"
        ).fetchone()[0],
    )
    parent = c.execute(
        "SELECT source_id,payload FROM catalog.entries WHERE release_id=%s AND kind='recipe' AND jsonb_array_length(payload->'components')>1 ORDER BY source_id LIMIT 1",
        (compiled["serving"]["p_release"],),
    ).fetchone()
    source_id, e = parent
    components = []
    oracle = {n: Decimal(0) for n in e["nutrients"]}
    for idx, line in enumerate(e["components"]):
        grams = Decimal("40") if idx == 0 else Decimal(line["grams"])
        components.append(
            {"line": idx, "source_id": line["source_id"], "grams": str(grams), "included": True}
        )
        ingredient = c.execute(
            "SELECT payload FROM catalog.entries WHERE release_id=%s AND kind='ingredient' AND source_id=%s",
            (compiled["serving"]["p_release"], line["source_id"]),
        ).fetchone()[0]
        for n in oracle:
            oracle[n] += (
                Decimal(ingredient["nutrients"][n])
                * grams
                * Decimal("1.5")
                / Decimal(4)
                / Decimal(100)
            )
    request = {
        "kind": "customized_recipe",
        "release_id": compiled["serving"]["p_release"],
        "source_id": str(source_id),
        "entry_fingerprint": e["fingerprint"],
        "batch_yield": "4",
        "consumed_servings": "1.5",
        "components": components,
    }
    fact = c.execute("SELECT private.meal_facts(%s,'{}')", (Jsonb([request]),)).fetchone()[0]
    expect(
        "customization_independent_totals",
        lambda: all(
            abs(Decimal(str(fact["totals"][n])) - oracle[n]) <= Decimal("0.0005") for n in oracle
        ),
    )
    expect(
        "component_scale_once",
        lambda: Decimal(str(fact["catalog_snapshots"][0]["amount"])) == Decimal(15),
    )
    expect(
        "customization_parent_and_components_frozen",
        lambda: (
            fact["customization_snapshots"][0]["parent_entry"]["fingerprint"] == e["fingerprint"]
            and all(s["customization_group"] == 0 for s in fact["catalog_snapshots"])
        ),
    )
    excluded = deepcopy(request)
    excluded["components"][0]["included"] = False
    first_ingredient = c.execute(
        "SELECT payload FROM catalog.entries WHERE release_id=%s AND kind='ingredient' AND source_id=%s",
        (compiled["serving"]["p_release"], components[0]["source_id"]),
    ).fetchone()[0]
    exclusion_fact = c.execute(
        "SELECT private.meal_facts(%s,'{}')", (Jsonb([excluded]),)
    ).fetchone()[0]
    expect(
        "excluded_component_uses_only_remaining_facts",
        lambda: all(
            abs(
                Decimal(str(exclusion_fact["totals"][n]))
                - (oracle[n] - Decimal(first_ingredient["nutrients"][n]) * Decimal(".15"))
            )
            <= Decimal(".0005")
            for n in oracle
        ),
    )
    # Combine provider, direct canonical and customized inputs in one independent oracle.
    food_id = str(uuid4())
    c.execute(
        "INSERT INTO public.foods(id,name,source,source_food_id,calories,carbs_g,protein_g,fat_g,fiber_g) VALUES(%s,'Synthetic mixed discovery food','synthetic',%s,100,20,6,3,NULL)",
        (food_id, food_id),
    )
    try:
        direct = {
            "kind": "catalog",
            "release_id": compiled["serving"]["p_release"],
            "entity_type": "recipe",
            "source_id": str(source_id),
            "entry_fingerprint": e["fingerprint"],
            "amount": "1.5",
            "unit": "servings",
        }
        mixed = c.execute(
            "SELECT private.meal_facts(%s,'{}')",
            (Jsonb([request, direct, {"food_id": food_id, "grams": "12.5"}]),),
        ).fetchone()[0]
        provider = {"calories": "100", "carbs_g": "20", "protein_g": "6", "fat_g": "3"}
        expect(
            "mixed_provider_direct_custom_decimal_oracle",
            lambda: (
                mixed["totals"]["fiber_g"] is None
                and all(
                    abs(
                        Decimal(str(mixed["totals"][n]))
                        - (
                            oracle[n]
                            + Decimal(e["nutrients"][n])
                            * Decimal("1.5")
                            / Decimal(e["yield_servings"])
                            + Decimal(provider[n]) * Decimal(".125")
                        )
                    )
                    <= Decimal(".0005")
                    for n in provider
                )
            ),
        )
        expect(
            "mixed_snapshot_types_preserved",
            lambda: (
                len(mixed["food_snapshots"]) == 1
                and len(mixed["customization_snapshots"]) == 1
                and len(mixed["catalog_snapshots"]) == len(components) + 1
            ),
        )
    finally:
        c.execute("DELETE FROM public.foods WHERE id=%s", (food_id,))
    invalid = deepcopy(request)
    invalid["components"][0]["source_id"] = str(uuid4())
    expect(
        "custom_component_identity_rejected",
        lambda: c.execute("SELECT private.meal_facts(%s,'{}')", (Jsonb([invalid]),)),
        True,
    )
    invalid = deepcopy(request)
    invalid["batch_yield"] = "0"
    expect(
        "zero_custom_yield_rejected",
        lambda: c.execute("SELECT private.meal_facts(%s,'{}')", (Jsonb([invalid]),)),
        True,
    )
    invalid = deepcopy(request)
    invalid["components"] = []
    expect(
        "missing_component_decisions_rejected",
        lambda: c.execute("SELECT private.meal_facts(%s,'{}')", (Jsonb([invalid]),)),
        True,
    )
    invalid = deepcopy(request)
    for line in invalid["components"]:
        line["included"] = False
    expect(
        "empty_custom_recipe_rejected",
        lambda: c.execute("SELECT private.meal_facts(%s,'{}')", (Jsonb([invalid]),)),
        True,
    )
    browse_only = c.execute(
        "SELECT source_id FROM catalog_discovery.entries d WHERE index_id=%s AND kind='recipe' AND NOT EXISTS(SELECT 1 FROM catalog.entries e WHERE e.release_id=%s AND e.kind=d.kind AND e.source_id=d.source_id) LIMIT 1",
        (compiled["index_id"], compiled["serving"]["p_release"]),
    ).fetchone()[0]
    detail = rpc(c, "catalog_discovery_detail", second, "recipe", str(browse_only))
    expect(
        "browse_only_detail_has_no_canonical",
        lambda: not detail["can_log"] and detail["canonical"] is None,
    )
    invalid = {
        "kind": "catalog",
        "entity_type": "recipe",
        "release_id": compiled["serving"]["p_release"],
        "source_id": str(browse_only),
        "entry_fingerprint": "a" * 64,
        "amount": "1",
        "unit": "servings",
    }
    expect("browse_only_meal_rejected", lambda: rpc(c, "catalog_portion_facts", [invalid]), True)
    expect("atomic_rollback", lambda: str(rpc(c, "catalog_activate_bundle", first)) == first)
    expect(
        "rollback_old_counts",
        lambda: (
            sum(rpc(c, "catalog_discovery_status")["eligible_counts"].values())
            == c.execute(
                "SELECT count(*) FROM catalog.entries e JOIN catalog_discovery.releases r ON r.serving_id=e.release_id WHERE r.id=%s AND (e.kind<>'product' OR NOT catalog.product_serving_conflict(e.source_id))",
                (first,),
            ).fetchone()[0]
        ),
    )
    expect(
        "reactivate_expanded_pair", lambda: str(rpc(c, "catalog_activate_bundle", second)) == second
    )
    with c.transaction(force_rollback=True):
        draft_bundle, draft_index = str(uuid4()), str(uuid4())
        expect(
            "partial_index_begin",
            lambda: bool(
                rpc(
                    c,
                    "catalog_discovery_begin",
                    draft_bundle,
                    draft_index,
                    compiled["source_snapshot"],
                    compiled["serving"]["p_release"],
                    compiled["policy"],
                    "f" * 64,
                    compiled["counts"],
                    compiled["package_fingerprint"],
                )
            ),
        )
        expect(
            "partial_index_single_batch",
            lambda: rpc(c, "catalog_discovery_batch", draft_index, rows[:1]) == 1,
        )
        expect(
            "partial_index_cannot_seal",
            lambda: rpc(c, "catalog_discovery_seal", draft_bundle),
            True,
        )
        expect(
            "partial_bundle_cannot_activate",
            lambda: rpc(c, "catalog_activate_bundle", draft_bundle),
            True,
        )
        expect(
            "partial_index_invisible",
            lambda: rpc(c, "catalog_discovery_status")["release_id"] == second,
        )
    with c.transaction(force_rollback=True):
        owner, other, session_id = str(uuid4()), str(uuid4()), str(uuid4())
        c.execute("INSERT INTO auth.users(id) VALUES(%s),(%s)", (owner, other))
        c.execute("INSERT INTO auth.sessions(id,user_id) VALUES(%s,%s)", (session_id, owner))
        rpc(c, "app_initialize_user", owner)
        rpc(c, "app_initialize_user", other)
        expect(
            "discovery_favorite_set",
            lambda: rpc(
                c, "catalog_favorite_v2", owner, second, "recipe", str(source_id), True, "discovery"
            ),
        )
        expect(
            "discovery_favorite_idempotent",
            lambda: rpc(
                c, "catalog_favorite_v2", owner, second, "recipe", str(source_id), True, "discovery"
            ),
        )
        expect(
            "discovery_favorite_owner_isolation",
            lambda: (
                len(rpc(c, "catalog_favorites_v2", owner)["favorites"]) == 1
                and rpc(c, "catalog_favorites_v2", other)["favorites"] == []
            ),
        )
        expect(
            "legacy_favorites_hide_discovery", lambda: rpc(c, "catalog_list_favorites", owner) == []
        )
        c.execute(
            "SELECT set_config('request.jwt.claims',%s,true)",
            (json.dumps({"sub": owner, "session_id": session_id}),),
        )
        c.execute("SET LOCAL ROLE authenticated")
        expect(
            "favorite_rls_owner_only",
            lambda: c.execute("SELECT count(*) FROM public.catalog_favorites").fetchone()[0] == 1,
        )
        c.execute(
            "SELECT set_config('request.jwt.claims',%s,true)",
            (json.dumps({"sub": other, "session_id": str(uuid4())}),),
        )
        expect(
            "favorite_rls_other_denied",
            lambda: c.execute("SELECT count(*) FROM public.catalog_favorites").fetchone()[0] == 0,
        )
        c.execute("RESET ROLE")
        shared = str(uuid4())
        c.execute(
            "INSERT INTO public.catalog_favorites(user_id,kind,source_id,release_id) VALUES(%s,'ingredient',%s,%s),(%s,'product',%s,%s)",
            (
                owner,
                shared,
                compiled["serving"]["p_release"],
                owner,
                shared,
                compiled["serving"]["p_release"],
            ),
        )
        expect(
            "favorite_composite_cursor",
            lambda: any(
                r["kind"] == "product" and r["source_id"] == shared
                for r in rpc(
                    c, "catalog_favorites_v2", owner, {"id": shared, "kind": "ingredient"}
                )["favorites"]
            ),
        )
        c.execute(
            "INSERT INTO public.catalog_favorites(user_id,kind,source_id,release_id) SELECT %s,'ingredient',gen_random_uuid(),%s FROM generate_series(1,997)",
            (owner, compiled["serving"]["p_release"]),
        )
        candidate = next(r for r in rows if r["kind"] == "product")
        expect(
            "favorite_limit_1000",
            lambda: rpc(
                c,
                "catalog_favorite_v2",
                owner,
                second,
                "product",
                candidate["source_id"],
                True,
                "discovery",
            ),
            True,
        )
        c.execute(
            "DELETE FROM public.catalog_favorites WHERE user_id=%s AND source_id<>%s",
            (owner, str(source_id)),
        )
        old_serving = str(
            c.execute(
                "SELECT serving_id FROM catalog_discovery.releases WHERE id=%s", (first,)
            ).fetchone()[0]
        )
        legacy_source = str(
            c.execute(
                "SELECT source_id FROM catalog.entries WHERE release_id=%s AND kind='recipe' AND source_id<>%s ORDER BY source_id LIMIT 1",
                (old_serving, str(source_id)),
            ).fetchone()[0]
        )
        rpc(c, "catalog_activate_bundle", first)
        rpc(
            c, "catalog_favorite_v2", owner, old_serving, "recipe", legacy_source, True, "canonical"
        )
        legacy = rpc(c, "catalog_list_favorites", owner)
        modern = rpc(c, "catalog_favorites_v2", owner)["favorites"]
        expect(
            "favorite_targets_survive_bundle_rollback",
            lambda: (
                len(legacy) == 1
                and len(modern) == 2
                and {r["target"] for r in modern} == {"canonical", "discovery"}
                and any(r["target"] == "canonical" and r["available"] for r in modern)
                and any(
                    r["target"] == "discovery" and not r["available"] and r["release_id"] == second
                    for r in modern
                )
            ),
        )
        rpc(c, "catalog_activate_bundle", second)
        expect(
            "favorite_references_recover_without_rewrite",
            lambda: len(rpc(c, "catalog_favorites_v2", owner)["favorites"]) == 2,
        )
        c.execute("DELETE FROM auth.users WHERE id=%s", (owner,))
        expect(
            "favorite_owner_delete_cascade",
            lambda: (
                c.execute(
                    "SELECT count(*) FROM public.catalog_favorites WHERE user_id=%s", (owner,)
                ).fetchone()[0]
                == 0
            ),
        )
    # Compare complete first/second pages with an independent source-index ordering.
    for kind in ("recipe", "product", "ingredient"):
        ordered = sorted(
            (r for r in rows if r["kind"] == kind),
            key=lambda r: (r["name"].lower(), r["source_id"]),
        )
        page = rpc(c, "catalog_discovery_search", kind, "")
        follow = rpc(
            c, "catalog_discovery_search", kind, "", None, None, second, page["next_after"]
        )
        expect(
            "stable_order_no_skip_" + kind,
            lambda: (
                [r["source_id"] for r in page["entries"] + follow["entries"]]
                == [r["source_id"] for r in ordered[:50]]
            ),
        )
    for kind, field in [("recipe", "cuisine_id"), ("product", "category_ids")]:
        candidate = next(r for r in rows if r["kind"] == kind and r[field])
        key = candidate[field] if kind == "recipe" else candidate[field][0]
        expected = {
            r["source_id"]
            for r in rows
            if r["kind"] == kind and (r[field] == key if kind == "recipe" else key in r[field])
        }
        page = rpc(
            c,
            "catalog_discovery_search",
            kind,
            "",
            key if kind == "recipe" else None,
            key if kind == "product" else None,
        )
        expect(
            "filter_membership_" + kind,
            lambda: (
                bool(page["entries"]) and all(r["source_id"] in expected for r in page["entries"])
            ),
        )
    # This frozen snapshot has no ingredient common-name values; synthetic compiler
    # tests cover aliases. Product brands provide real full-size keyword evidence.
    for kind in ("product",):
        candidates = [r for r in rows if r["kind"] == kind]
        frequency = Counter(
            word
            for r in candidates
            for word in set(re.findall(r"[a-z]{5,}", r["keywords"].lower()))
        )
        candidate, word = next(
            (r, word)
            for r in candidates
            for word in re.findall(r"[a-z]{5,}", r["keywords"].lower())
            if frequency[word] == 1 and word not in r["name"].lower()
        )
        page = rpc(c, "catalog_discovery_search", kind, word)
        expect(
            "keyword_brand_alias_" + kind,
            lambda: candidate["source_id"] in {r["source_id"] for r in page["entries"]},
        )
    source = str(
        c.execute(
            "SELECT recipe_id FROM catalog_source.recipe_ingredients GROUP BY recipe_id ORDER BY count(*) DESC LIMIT 1"
        ).fetchone()[0]
    )
    expected = [
        str(r[0])
        for r in c.execute(
            "SELECT id FROM catalog_source.recipe_ingredients WHERE recipe_id=%s ORDER BY ingredient_order NULLS LAST,id",
            (source,),
        ).fetchall()
    ]
    collected, offset = [], 0
    while offset is not None:
        page = rpc(c, "catalog_discovery_components", second, "recipe", source, offset)
        assert len(page["entries"]) <= 25
        collected.extend(r["id"] for r in page["entries"])
        offset = page["next_offset"]
    expect("full_component_paging_no_truncation", lambda: collected == expected)
    if connect_options:
        import psycopg
        from concurrent.futures import ThreadPoolExecutor

        def switch():
            with psycopg.connect(**connect_options, autocommit=True) as other:
                for target in [first, second] * 8:
                    rpc(other, "catalog_activate_bundle", target)

        def observe():
            with psycopg.connect(**connect_options, autocommit=True) as other:
                for _ in range(32):
                    assert other.execute(
                        "SELECT c.release_id=b.serving_id FROM catalog.active_release c CROSS JOIN catalog_discovery.active_release a JOIN catalog_discovery.releases b ON b.id=a.release_id"
                    ).fetchone()[0]

        with ThreadPoolExecutor(max_workers=2) as pool:
            a = pool.submit(switch)
            b = pool.submit(observe)
            a.result()
            b.result()
        results.append({"case": "concurrent_bundle_consistency", "result": "PASS"})
        with c.transaction():
            c.execute("SELECT * FROM catalog.active_release FOR SHARE")
            with psycopg.connect(**connect_options, autocommit=True) as other:
                other.execute("SET lock_timeout='100ms'")
                try:
                    rpc(other, "catalog_activate_bundle", first)
                except psycopg.errors.LockNotAvailable:
                    pass
                else:
                    raise AssertionError("Cutover did not respect the meal pointer lock")
        results.append({"case": "cutover_respects_meal_pointer_lock", "result": "PASS"})
    return results
