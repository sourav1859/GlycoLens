"""Disposable plain PostgreSQL 17 schema/rollback and private raw restore rehearsal.

Not a local Supabase stack. Never connects to a hosted or Azure database.
"""

import argparse
from collections import Counter
import json
import os
from pathlib import Path
import secrets
import subprocess
import time
from uuid import uuid4

from backend.app.services.catalog.contracts import (
    CatalogError,
    NUTRIENTS,
    entries_digest,
    fingerprint,
)
from scripts.catalog.package import read_dataset, validate_relationships, verify_package
from scripts.catalog.specs import BY_NAME

ROOT = Path(__file__).resolve().parents[2]
MIGRATION = ROOT / "supabase/migrations/20261123215145_catalog_release_foundation.sql"


def docker(*args, env=None):
    return subprocess.run(
        ["docker", *args], check=True, capture_output=True, text=True, timeout=60, env=env
    ).stdout.strip()


def exercise(connection):
    """Independent PostgreSQL assertions; all records here are synthetic."""
    import psycopg

    checks = []

    def expect(name, operation, rejected=False):
        try:
            with connection.transaction():
                operation()
        except psycopg.Error:
            if not rejected:
                raise
        else:
            if rejected:
                raise CatalogError("Expected database rejection: " + name)
        checks.append({"case": name, "result": "PASS"})

    def call(name, **params):
        from psycopg.types.json import Jsonb

        args = [Jsonb(v) if isinstance(v, (list, dict)) else v for v in params.values()]
        return connection.execute(
            "SELECT public." + name + "(" + ",".join(["%s"] * len(args)) + ")", args
        ).fetchone()[0]

    def entry(n, basis="per_recipe"):
        e = {
            "kind": "recipe",
            "source_id": str(uuid4()),
            "name": "Synthetic recipe " + str(n),
            "basis": basis,
            "basis_grams": "100" if basis == "per_100g" else None,
            "yield_servings": "4" if basis == "per_recipe" else None,
            "nutrients": {k: "800" for k in NUTRIENTS},
            "gtin": None,
            "source_fingerprint": "a" * 64,
            "evidence": "Synthetic fixture only",
            "instructions": ["Synthetic instructions"],
            "can_edit": False,
        }
        return {**e, "fingerprint": fingerprint(e)}

    first, second = str(uuid4()), str(uuid4())
    a, b = entry(1), entry(2, "per_serving")

    def begin(release, entries):
        return call(
            "catalog_begin_release",
            p_release=release,
            p_package="b" * 64,
            p_digest=entries_digest(entries),
            p_count=len(entries),
            p_counts=dict(Counter(e["kind"] for e in entries)),
        )

    expect("empty_release_rejected", lambda: begin(str(uuid4()), []), True)
    expect("begin_release", lambda: begin(first, [a]))
    expect("begin_idempotent", lambda: begin(first, [a]))
    expect("release_identity_conflict", lambda: begin(first, [a, b]), True)
    expect(
        "draft_invisible",
        lambda: (
            (_ for _ in ()).throw(AssertionError())
            if call("catalog_search", q="Synthetic", kind="recipe", after=None)
            else None
        ),
    )
    expect("premature_seal_rejected", lambda: call("catalog_seal_release", r=first), True)
    expect("premature_activation_rejected", lambda: call("catalog_activate_release", r=first), True)
    expect(
        "missing_nutrients_rejected",
        lambda: call("catalog_import_batch", r=first, entries=[{**a, "nutrients": {}}]),
        True,
    )
    expect(
        "nonfinite_rejected",
        lambda: call(
            "catalog_import_batch",
            r=first,
            entries=[{**a, "nutrients": {**a["nutrients"], "calories": "Infinity"}}],
        ),
        True,
    )
    expect("batch_import", lambda: call("catalog_import_batch", r=first, entries=[a]))
    expect("batch_retry_idempotent", lambda: call("catalog_import_batch", r=first, entries=[a]))
    expect(
        "changed_retry_rejected",
        lambda: call("catalog_import_batch", r=first, entries=[{**a, "name": "Changed"}]),
        True,
    )
    expect("seal_reconciles_digest", lambda: call("catalog_seal_release", r=first))
    expect(
        "sealed_mutation_rejected", lambda: call("catalog_import_batch", r=first, entries=[a]), True
    )
    expect("activate", lambda: call("catalog_activate_release", r=first))

    def active_is(release):
        rows = call("catalog_search", q="Synthetic", kind="recipe", after=None)
        assert len(rows) == 1 and rows[0]["release_id"] == release
        assert "evidence" not in rows[0]["entry"] and "source_fingerprint" not in rows[0]["entry"]

    expect("only_active_release_and_redacted_evidence", lambda: active_is(first))
    begin(second, [b])
    call("catalog_import_batch", r=second, entries=[b])
    call("catalog_seal_release", r=second)
    call("catalog_activate_release", r=second)
    expect("atomic_refresh", lambda: active_is(second))
    call("catalog_activate_release", r=first)
    expect("rollback", lambda: active_is(first))
    for role in ("anon", "authenticated", "service_role"):

        def direct_read(role=role):
            connection.execute("SET LOCAL ROLE " + role)
            connection.execute("SELECT * FROM catalog.entries").fetchall()

        expect(role + "_direct_access_denied", direct_read, True)
    for role in ("anon", "authenticated"):

        def rpc_read(role=role):
            connection.execute("SET LOCAL ROLE " + role)
            call("catalog_search", q="Synthetic", kind="recipe", after=None)

        expect(role + "_rpc_access_denied", rpc_read, True)

    def server_read():
        connection.execute("SET LOCAL ROLE service_role")
        active_is(first)

    expect("server_read_permitted", server_read)
    return checks


def main():
    import psycopg
    from psycopg.types.json import Jsonb

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("package", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    output = args.output.resolve()
    if not output.is_relative_to((ROOT / ".cache").resolve()):
        raise CatalogError("Keep private rehearsal receipts under .cache")
    receipt = validate_relationships(args.package)
    manifest = verify_package(args.package)
    name = "glycolens-catalog-rehearsal-" + uuid4().hex[:12]
    password = secrets.token_urlsafe(32)
    env = {**os.environ, "POSTGRES_PASSWORD": password}
    started = False
    try:
        docker(
            "run",
            "-d",
            "--name",
            name,
            "--label",
            "glycolens.catalog.rehearsal=true",
            "-p",
            "127.0.0.1::5432",
            "-e",
            "POSTGRES_PASSWORD",
            "postgres:17-alpine",
            env=env,
        )
        started = True
        info = json.loads(docker("inspect", name))[0]
        port = info["NetworkSettings"]["Ports"]["5432/tcp"][0]["HostPort"]
        connection = None
        for _ in range(30):
            try:
                connection = psycopg.connect(
                    host="127.0.0.1",
                    port=port,
                    dbname="postgres",
                    user="postgres",
                    password=password,
                    connect_timeout=1,
                    autocommit=True,
                )
                break
            except psycopg.OperationalError:
                time.sleep(1)
        if connection is None:
            raise CatalogError("Isolated PostgreSQL did not become ready")
        with connection:
            connection.execute(
                "CREATE ROLE anon; CREATE ROLE authenticated; CREATE ROLE service_role"
            )
            connection.execute(MIGRATION.read_text(encoding="utf-8"))
            checks = exercise(connection)
            # Raw JSONB archive rehearsal measures a full evidence copy, not serving layout.
            connection.execute(
                "CREATE SCHEMA rehearsal; CREATE TABLE rehearsal.raw(dataset text NOT NULL,key text NOT NULL,payload jsonb NOT NULL,PRIMARY KEY(dataset,key))"
            )
            for name_of_dataset, spec in BY_NAME.items():
                with connection.cursor() as cursor:
                    with cursor.copy("COPY rehearsal.raw(dataset,key,payload) FROM STDIN") as copy:
                        for row in read_dataset(args.package, name_of_dataset):
                            key = ":".join(str(row[k]) for k in spec.key)
                            copy.write_row((name_of_dataset, key, Jsonb(row)))
                count = connection.execute(
                    "SELECT count(*) FROM rehearsal.raw WHERE dataset=%s", (name_of_dataset,)
                ).fetchone()[0]
                if count != manifest["datasets"][name_of_dataset]["rows"]:
                    raise CatalogError("Restore count mismatch")
                print(json.dumps({"restored_dataset": name_of_dataset, "rows": count}), flush=True)
            sizes = connection.execute(
                "SELECT pg_database_size(current_database()),pg_total_relation_size('rehearsal.raw'),pg_indexes_size('rehearsal.raw'),current_setting('server_version')"
            ).fetchone()
            result = {
                **receipt,
                "checks": checks,
                "raw_archive_restore": "PASS",
                "database_bytes": sizes[0],
                "raw_archive_relation_bytes": sizes[1],
                "raw_archive_index_bytes": sizes[2],
                "postgres_version": sizes[3],
                "layout": "raw JSONB evidence archive; not measured canonical serving catalog",
                "publication_approved": False,
            }
            output.write_text(json.dumps(result, indent=2), encoding="utf-8")
            print(json.dumps({k: v for k, v in result.items() if k != "checks"}))
    finally:
        if started:
            info = json.loads(docker("inspect", name))[0]
            if (
                info["Name"] == "/" + name
                and info["Config"]["Labels"].get("glycolens.catalog.rehearsal") == "true"
            ):
                docker("rm", "-f", name)


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print(json.dumps({"rehearsal": "FAIL", "error_type": type(exc).__name__}))
        raise SystemExit(2) from None
