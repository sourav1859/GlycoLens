"""Measure and verify the full archive in one disposable plain PostgreSQL process."""

import argparse
from copy import deepcopy
import hashlib
import json
import os
from pathlib import Path
import secrets
import time
from uuid import uuid4

from backend.app.services.catalog.contracts import CatalogError, fingerprint
from scripts.catalog.archive import verify_rows
from scripts.catalog.archive_schema import ORDER, column_type, render_schema
from scripts.catalog.package import (
    encoded_row,
    read_dataset,
    validate_relationships,
    verify_package,
)
from scripts.catalog.rehearse import docker
from scripts.catalog.rehearse_serving import rpc
from scripts.catalog.specs import BY_NAME

ROOT = Path(__file__).resolve().parents[2]


def exercise(connection):
    from psycopg import Error

    checks = []

    def expect(name, action, reject=False):
        try:
            with connection.transaction():
                action()
        except (Error, CatalogError):
            if not reject:
                raise
        else:
            if reject:
                raise CatalogError("Expected archive rejection: " + name)
        checks.append({"case": name, "result": "PASS"})

    source_row = dict.fromkeys(BY_NAME["ingredients"].columns.split(","))
    source_row.update(
        id=str(uuid4()),
        name="Synthetic café",
        common_names=["", "界"],
        calories="1.000000000000000001",
    )
    raw = encoded_row(source_row)
    verification = {
        name: {"rows": 0, "raw_bytes": 0, "raw_sha256": hashlib.sha256(b"").hexdigest()}
        for name in BY_NAME
    }
    verification["ingredients"] = {
        "rows": 1,
        "raw_bytes": len(raw),
        "raw_sha256": hashlib.sha256(raw).hexdigest(),
    }
    snapshot = str(uuid4())
    manifest = {
        "format": "glycolens-catalog-jsonl-v1",
        "release_id": snapshot,
        "source": {"database": "nutripartner", "read_only": "on", "tls": True},
        "datasets": {
            name: {
                **verification[name],
                "columns": spec.columns.split(","),
                "file": name + ".jsonl.gz",
            }
            for name, spec in BY_NAME.items()
        },
    }
    row = {**source_row, "_ordinal": 1}

    def batch(value):
        return rpc(connection, "catalog_archive_batch", snapshot, "ingredients", value)

    with connection.transaction(force_rollback=True):
        expect(
            "invalid_manifest_denied",
            lambda: rpc(connection, "catalog_archive_begin", {}, "a" * 64),
            True,
        )
        expect(
            "begin_snapshot",
            lambda: rpc(connection, "catalog_archive_begin", manifest, fingerprint(manifest)),
        )
        expect(
            "incomplete_seal_denied",
            lambda: rpc(connection, "catalog_archive_seal", snapshot, verification),
            True,
        )
        expect("ordinal_gap_denied", lambda: batch([{**row, "_ordinal": 2}]), True)
        expect("duplicate_ordinal_denied", lambda: batch([row, row]), True)
        expect(
            "extra_column_denied",
            lambda: batch([{**row, "unexpected_customer": "synthetic"}]),
            True,
        )
        expect(
            "missing_column_denied",
            lambda: batch([{k: v for k, v in row.items() if k != "name"}]),
            True,
        )
        expect("first_batch", lambda: batch([row]))
        expect("identical_retry", lambda: batch([row]))
        expect("conflicting_retry_denied", lambda: batch([{**row, "name": "Changed"}]), True)

        def exact_roundtrip():
            actual = rpc(connection, "catalog_archive_read", snapshot, "ingredients", 0, 1000)
            verify_rows(actual, verification["ingredients"])

        expect("exact_decimal_null_array_unicode_roundtrip", exact_roundtrip)
        expect(
            "unknown_dataset_denied",
            lambda: rpc(connection, "catalog_archive_read", snapshot, "auth.users", 0, 10),
            True,
        )
        expect(
            "unbounded_read_denied",
            lambda: rpc(connection, "catalog_archive_read", snapshot, "ingredients", 0, 1001),
            True,
        )
        bad = deepcopy(verification)
        bad["ingredients"]["raw_sha256"] = "0" * 64
        expect(
            "changed_checksum_denied",
            lambda: rpc(connection, "catalog_archive_seal", snapshot, bad),
            True,
        )
        for role in ("anon", "authenticated"):

            def direct(role=role):
                connection.execute("SET LOCAL ROLE " + role)
                connection.execute("SELECT * FROM catalog_source.ingredients")

            expect(role + "_table_denied", direct, True)

            def call(role=role):
                connection.execute("SET LOCAL ROLE " + role)
                rpc(connection, "catalog_archive_read", snapshot, "ingredients", 0, 1)

            expect(role + "_rpc_denied", call, True)

        def server():
            connection.execute("SET LOCAL ROLE service_role")
            exact_roundtrip()

        expect("server_rpc_allowed", server)
        expect(
            "seal_complete_snapshot",
            lambda: rpc(connection, "catalog_archive_seal", snapshot, verification),
        )
        expect("sealed_batch_denied", lambda: batch([row]), True)
        expect(
            "sealed_direct_update_denied",
            lambda: connection.execute("UPDATE catalog_source.ingredients SET name='Changed'"),
            True,
        )
        expect(
            "sealed_direct_delete_denied",
            lambda: connection.execute("DELETE FROM catalog_source.ingredients"),
            True,
        )
        expect(
            "sealed_direct_insert_denied",
            lambda: connection.execute(
                "INSERT INTO catalog_source.ingredients(_ordinal,id) VALUES(2,%s)", (uuid4(),)
            ),
            True,
        )
        expect(
            "identical_seal_retry",
            lambda: rpc(connection, "catalog_archive_seal", snapshot, verification),
        )
        other = {**manifest, "release_id": str(uuid4())}
        expect(
            "replacement_snapshot_denied",
            lambda: rpc(connection, "catalog_archive_begin", other, fingerprint(other)),
            True,
        )
    return checks


def main():
    import psycopg
    from psycopg.types.json import Jsonb

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("package", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if not args.output.resolve().is_relative_to((ROOT / ".cache").resolve()):
        raise CatalogError("Private rehearsal output required")
    validate_relationships(args.package)
    manifest = verify_package(args.package)
    name = "glycolens-full-archive-" + uuid4().hex[:12]
    password = secrets.token_urlsafe(32)
    started = False
    try:
        docker(
            "run",
            "-d",
            "--name",
            name,
            "--label",
            "glycolens.archive.rehearsal=true",
            "-p",
            "127.0.0.1::5432",
            "-e",
            "POSTGRES_PASSWORD",
            "postgres:17-alpine",
            env={**os.environ, "POSTGRES_PASSWORD": password},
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
            raise CatalogError("Isolated archive PostgreSQL unavailable")
        with connection:
            connection.execute(
                "CREATE ROLE anon; CREATE ROLE authenticated; CREATE ROLE service_role BYPASSRLS"
            )
            before = connection.execute("SELECT pg_database_size(current_database())").fetchone()[0]
            connection.execute(render_schema())
            print(json.dumps({"schema_applied": True}), flush=True)
            checks = exercise(connection)
            print(json.dumps({"database_checks_passed": len(checks)}), flush=True)
            rpc(connection, "catalog_archive_begin", manifest, fingerprint(manifest))
            verification = {}
            for dataset in ORDER:
                spec = BY_NAME[dataset]
                fields = spec.columns.split(",")
                with connection.transaction():
                    with connection.cursor().copy(
                        "COPY catalog_source."
                        + dataset
                        + " (_ordinal,"
                        + spec.columns
                        + ") FROM STDIN"
                    ) as copy:
                        for ordinal, row in enumerate(read_dataset(args.package, dataset), 1):
                            values = [
                                Jsonb(row[f])
                                if row[f] is not None and column_type(dataset, f) == "jsonb"
                                else row[f]
                                for f in fields
                            ]
                            copy.write_row([ordinal, *values])
                    connection.execute(
                        "UPDATE catalog_source.datasets SET loaded_rows=expected_rows WHERE name=%s",
                        (dataset,),
                    )

                def rows(dataset=dataset):
                    after = 0
                    while True:
                        chunk = rpc(
                            connection,
                            "catalog_archive_read",
                            manifest["release_id"],
                            dataset,
                            after,
                            1000,
                        )
                        if not chunk:
                            break
                        yield from chunk
                        after += len(chunk)

                verification[dataset] = verify_rows(rows(), manifest["datasets"][dataset])
                print(
                    json.dumps(
                        {"restored_and_verified": dataset, "rows": verification[dataset]["rows"]}
                    ),
                    flush=True,
                )
            sealed = rpc(connection, "catalog_archive_seal", manifest["release_id"], verification)
            size = connection.execute(
                "SELECT pg_database_size(current_database()),(SELECT sum(pg_total_relation_size(c.oid)) FROM pg_class c JOIN pg_namespace n ON n.oid=c.relnamespace WHERE n.nspname='catalog_source' AND c.relkind='r'),current_setting('server_version')"
            ).fetchone()
            result = {
                **sealed,
                "checks": checks,
                "datasets": verification,
                "relation_bytes": int(size[1]),
                "database_increment_bytes": size[0] - before,
                "postgres_version": size[2],
                "schema_sha256": hashlib.sha256(render_schema().encode()).hexdigest(),
            }
            args.output.write_text(json.dumps(result, indent=2), encoding="utf-8")
            print(
                json.dumps({k: v for k, v in result.items() if k not in {"checks", "datasets"}}),
                flush=True,
            )
    finally:
        if started:
            info = json.loads(docker("inspect", name))[0]
            if (
                info["Name"] == "/" + name
                and info["Config"]["Labels"].get("glycolens.archive.rehearsal") == "true"
            ):
                docker("rm", "-f", name)


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print(
            json.dumps(
                {
                    "rehearsal": "FAIL",
                    "error_type": type(exc).__name__,
                    "message": str(exc)
                    if isinstance(exc, CatalogError)
                    else "SQL or local connection rejected",
                }
            )
        )
        raise SystemExit(2) from None
