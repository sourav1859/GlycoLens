"""Full-size application/source/discovery rehearsal in a disposable PostgreSQL."""

import argparse
import gzip
import hashlib
import json
import os
from pathlib import Path
import secrets
import statistics
import time
from uuid import UUID, uuid4, uuid5

from scripts.catalog.archive_schema import ORDER, column_type
from scripts.catalog.package import read_dataset, verify_package
from scripts.catalog.rehearse import docker
from scripts.catalog.rehearse_serving import BOOTSTRAP, IMAGE, rpc

ROOT = Path(__file__).resolve().parents[2]


def json_rows(path):
    with gzip.open(path, "rt", encoding="utf-8") as f:
        yield from (json.loads(line) for line in f)


def serving_load(c, receipt, rows):
    rpc(c, "catalog_begin_release", *receipt.values())
    rows = list(rows)
    for offset in range(0, len(rows), 250):
        rpc(c, "catalog_import_batch", receipt["p_release"], rows[offset : offset + 250])
    return rpc(c, "catalog_seal_release", receipt["p_release"])


def discovery_begin(c, compiled, serving):
    rid = str(uuid5(UUID(compiled["index_id"]), serving))
    state = rpc(
        c,
        "catalog_discovery_begin",
        rid,
        compiled["index_id"],
        compiled["source_snapshot"],
        serving,
        compiled["policy"],
        compiled["digest"],
        compiled["counts"],
        compiled["package_fingerprint"],
    )
    return rid, state


def main():
    import psycopg
    from psycopg.types.json import Jsonb
    from scripts.catalog.specs import BY_NAME

    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("package", type=Path)
    p.add_argument("compiled", type=Path)
    p.add_argument("--output", type=Path, required=True)
    p.add_argument(
        "--ui-refresh",
        action="store_true",
        help="Exercise the additive UI contracts on this disposable full-size database",
    )
    a = p.parse_args()
    if not a.output.resolve().is_relative_to((ROOT / ".cache").resolve()):
        raise ValueError("Private rehearsal output required")
    manifest = verify_package(a.package)
    compiled = json.loads((a.compiled / "compiled.json").read_text(encoding="utf-8"))
    old = json.loads((a.package / "canonical-manifest.json").read_text(encoding="utf-8"))["receipt"]
    name = "glycolens-discovery-rehearsal-" + uuid4().hex[:10]
    password = secrets.token_urlsafe(32)
    started = False
    try:
        docker(
            "run",
            "-d",
            "--name",
            name,
            "--label",
            "glycolens.discovery.rehearsal=true",
            "--user",
            "postgres",
            "-p",
            "127.0.0.1::5432",
            "-e",
            "CATALOG_REHEARSAL_PASSWORD",
            "--entrypoint",
            "sh",
            IMAGE,
            "-c",
            'printf "%s" "$CATALOG_REHEARSAL_PASSWORD" > /tmp/catalog-password && initdb -D /tmp/catalog-pg -A scram-sha-256 --pwfile=/tmp/catalog-password >/dev/null && printf "host all all 0.0.0.0/0 scram-sha-256\\n" >> /tmp/catalog-pg/pg_hba.conf && exec postgres -D /tmp/catalog-pg -c listen_addresses=*',
            env={**os.environ, "CATALOG_REHEARSAL_PASSWORD": password},
        )
        started = True
        port = json.loads(docker("inspect", name))[0]["NetworkSettings"]["Ports"]["5432/tcp"][0][
            "HostPort"
        ]
        c = None
        for _ in range(30):
            try:
                c = psycopg.connect(
                    host="127.0.0.1",
                    port=port,
                    dbname="postgres",
                    user="postgres",
                    password=password,
                    autocommit=True,
                    connect_timeout=1,
                )
                break
            except psycopg.OperationalError:
                time.sleep(1)
        if c is None:
            raise RuntimeError("Disposable PostgreSQL unavailable")
        with c:
            c.execute(BOOTSTRAP)
            for migration in sorted((ROOT / "supabase/migrations").glob("*.sql")):
                try:
                    c.execute(migration.read_text(encoding="utf-8"))
                except psycopg.Error as exc:
                    print(
                        json.dumps(
                            {
                                "migration": migration.name,
                                "diagnostic": exc.diag.message_primary,
                                "sqlstate": exc.sqlstate,
                            }
                        ),
                        flush=True,
                    )
                    raise
            print(json.dumps({"schema_replay": "PASS"}), flush=True)
            c.execute(
                (ROOT / "tests/sql/catalog_typed_meal_acceptance.sql").read_text(encoding="utf-8")
            )
            rpc(c, "catalog_archive_begin", manifest, compiled["package_fingerprint"])
            for dataset in ORDER:
                spec = BY_NAME[dataset]
                fields = spec.columns.split(",")
                with c.transaction():
                    with c.cursor().copy(
                        "COPY catalog_source."
                        + dataset
                        + " (_ordinal,"
                        + spec.columns
                        + ") FROM STDIN"
                    ) as cp:
                        for ordinal, row in enumerate(read_dataset(a.package, dataset), 1):
                            cp.write_row(
                                [
                                    ordinal,
                                    *[
                                        Jsonb(row[f])
                                        if row[f] is not None and column_type(dataset, f) == "jsonb"
                                        else row[f]
                                        for f in fields
                                    ],
                                ]
                            )
                    c.execute(
                        "UPDATE catalog_source.datasets SET loaded_rows=expected_rows WHERE name=%s",
                        (dataset,),
                    )
                print(json.dumps({"source_restored": dataset}), flush=True)
            verification = {
                n: {k: v[k] for k in ("rows", "raw_bytes", "raw_sha256")}
                for n, v in manifest["datasets"].items()
            }
            rpc(c, "catalog_archive_seal", manifest["release_id"], verification)
            serving_load(c, old, json_rows(a.package / "canonical-entries.jsonl.gz"))
            rpc(c, "catalog_activate_release", old["p_release"])
            before = c.execute("SELECT pg_database_size(current_database())").fetchone()[0]
            print(json.dumps({"before_database_bytes": before}), flush=True)
            serving_load(c, compiled["serving"], json_rows(a.compiled / "canonical.jsonl.gz"))
            print(
                json.dumps(
                    {
                        "after_expanded_serving_bytes": c.execute(
                            "SELECT pg_database_size(current_database())"
                        ).fetchone()[0]
                    }
                ),
                flush=True,
            )
            first, _ = discovery_begin(c, compiled, old["p_release"])
            rows = list(json_rows(a.compiled / "discovery.jsonl.gz"))
            for offset in range(0, len(rows), 250):
                try:
                    rpc(
                        c,
                        "catalog_discovery_batch",
                        compiled["index_id"],
                        rows[offset : offset + 250],
                    )
                except psycopg.Error:
                    print(
                        json.dumps(
                            {
                                "index_rows_before_failure": offset,
                                "database_bytes": c.execute(
                                    "SELECT pg_database_size(current_database())"
                                ).fetchone()[0],
                            }
                        ),
                        flush=True,
                    )
                    raise
            rpc(c, "catalog_discovery_seal", first)
            rpc(c, "catalog_activate_bundle", first)
            second, _ = discovery_begin(c, compiled, compiled["serving"]["p_release"])
            seal = rpc(c, "catalog_discovery_seal", second)
            rpc(c, "catalog_activate_bundle", second)
            print(
                json.dumps(
                    {"loaded": compiled["counts"], "admitted": compiled["serving"]["p_counts"]}
                ),
                flush=True,
            )
            from scripts.catalog.discovery_checks import exercise

            checks = exercise(
                c,
                compiled,
                first,
                second,
                rows,
                {
                    "host": "127.0.0.1",
                    "port": port,
                    "dbname": "postgres",
                    "user": "postgres",
                    "password": password,
                },
            )
            times = []
            cuisine = next(
                r["cuisine_id"] for r in rows if r["kind"] == "recipe" and r["cuisine_id"]
            )
            category = next(
                r["category_ids"][0] for r in rows if r["kind"] == "product" and r["category_ids"]
            )
            sample = {
                kind: next(r for r in rows if r["kind"] == kind)
                for kind in ("recipe", "product", "ingredient")
            }
            probe_counts = {"search": 0, "filtered": 0, "detail": 0, "subsequent": 0}
            for i in range(120):
                kind = ("recipe", "product", "ingredient")[i % 3]
                mode = (i // 3) % 6
                query = ("rice", sample[kind]["name"][:100], "zzzznotfood", "", "", "")[mode]
                cuisine_filter = cuisine if mode == 4 and kind == "recipe" else None
                category_filter = category if mode == 4 and kind == "product" else None
                start = time.perf_counter()
                if mode == 5:
                    rpc(c, "catalog_discovery_detail", second, kind, sample[kind]["source_id"])
                    probe_counts["detail"] += 1
                    times.append((time.perf_counter() - start) * 1000)
                    continue
                result = rpc(
                    c, "catalog_discovery_search", kind, query, cuisine_filter, category_filter
                )
                probe_counts["filtered" if cuisine_filter or category_filter else "search"] += 1
                if mode in (0, 3, 4) and result["next_after"]:
                    follow = rpc(
                        c,
                        "catalog_discovery_search",
                        kind,
                        query,
                        cuisine_filter,
                        category_filter,
                        second,
                        result["next_after"],
                    )
                    assert not {r["source_id"] for r in result["entries"]} & {
                        r["source_id"] for r in follow["entries"]
                    }
                    probe_counts["subsequent"] += 1
                times.append((time.perf_counter() - start) * 1000)
            assert probe_counts["subsequent"] >= 12
            plans = []
            for kind, query, cuisine_filter, category_filter in [
                ("recipe", "rice", None, None),
                ("product", "zzzznotfood", None, None),
                ("recipe", "", cuisine, None),
                ("product", "", None, category),
            ]:
                plans.append(
                    c.execute(
                        "EXPLAIN (ANALYZE,BUFFERS,FORMAT JSON) SELECT e.source_id, c.source_id IS NOT NULL FROM catalog_discovery.entries e LEFT JOIN catalog.entries c ON c.release_id=%s AND c.kind=e.kind AND c.source_id=e.source_id WHERE e.index_id=%s AND e.kind=%s AND (%s='' OR e.fts@@websearch_to_tsquery('simple'::regconfig,%s) OR starts_with(lower(e.name),lower(%s))) AND (%s::uuid IS NULL OR e.cuisine_id=%s::uuid) AND (%s::uuid IS NULL OR %s::uuid=ANY(e.category_ids)) ORDER BY CASE WHEN lower(e.name)=lower(%s) THEN 0 WHEN starts_with(lower(e.name),lower(%s)) THEN 1 ELSE 2 END,lower(e.name) COLLATE \"C\",e.source_id LIMIT 26",
                        (
                            compiled["serving"]["p_release"],
                            compiled["index_id"],
                            kind,
                            query,
                            query,
                            query,
                            cuisine_filter,
                            cuisine_filter,
                            category_filter,
                            category_filter,
                            query,
                            query,
                        ),
                    ).fetchone()[0]
                )
            if a.ui_refresh:
                from scripts.testing.ui_refresh_database import run as ui_run

                ui_result = ui_run(
                    c,
                    {
                        "host": "127.0.0.1",
                        "port": port,
                        "dbname": "postgres",
                        "user": "postgres",
                        "password": password,
                    },
                )
                (a.output.parent / "ui-refresh-database.json").write_text(
                    json.dumps(ui_result, indent=2), encoding="utf-8"
                )
            after = c.execute("SELECT pg_database_size(current_database())").fetchone()[0]
            indexed = c.execute(
                "SELECT n.nspname,sum(pg_total_relation_size(t.oid))::bigint FROM pg_class t JOIN pg_namespace n ON n.oid=t.relnamespace WHERE n.nspname IN('catalog','catalog_discovery') AND t.relkind='r' GROUP BY n.nspname"
            ).fetchall()
            baseline = json.loads((a.compiled / "baseline.json").read_text(encoding="utf-8"))
            projected = baseline["database_bytes"] + (after - before) + 100000000
            result = {
                "schema_replay": "PASS",
                "checks": checks,
                "counts": compiled["counts"],
                "admitted": compiled["serving"]["p_counts"],
                "bundle": second,
                "baseline_bundle": first,
                "seal": seal,
                "before_database_bytes": before,
                "after_database_bytes": after,
                "increment_bytes": after - before,
                "indexed_relation_bytes": dict(indexed),
                "projected_cloud_with_reserve_bytes": projected,
                "sql_p95_ms": statistics.quantiles(times, n=100)[94],
                "sql_samples": len(times),
                "probe_counts": probe_counts,
                "query_plans": plans,
                "migration_sha256": hashlib.sha256(
                    (
                        next((ROOT / "supabase/migrations").glob("*_full_catalog_discovery.sql"))
                    ).read_bytes()
                ).hexdigest(),
            }
            a.output.write_text(json.dumps(result, indent=2), encoding="utf-8")
            if projected > 400000000 or result["sql_p95_ms"] > 250:
                raise RuntimeError(
                    "Rehearsal capacity/performance gate failed; inspect private receipt"
                )
            print(
                json.dumps(
                    {k: v for k, v in result.items() if k not in {"checks", "seal", "query_plans"}}
                ),
                flush=True,
            )
    finally:
        if started:
            info = json.loads(docker("inspect", name))[0]
            if (
                info["Name"] == "/" + name
                and info["Config"]["Labels"].get("glycolens.discovery.rehearsal") == "true"
            ):
                docker("rm", "-f", name)


if __name__ == "__main__":
    main()
