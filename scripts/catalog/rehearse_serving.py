"""Replay application SQL, test typed meals and measure the exact canonical release.

One disposable PostgreSQL process with cached extensions; no local Supabase stack.
Auth claims/session tables are fixtures; hosted Auth acceptance is a separate check.
"""

import argparse
from collections import Counter
import json
import os
import secrets
from pathlib import Path
import time
from uuid import uuid4

from backend.app.services.catalog.contracts import CatalogError, entries_digest
from scripts.catalog.import_release import prepared_release
from scripts.catalog.rehearse import docker

ROOT = Path(__file__).resolve().parents[2]
IMAGE = "public.ecr.aws/supabase/postgres:17.6.1.171"
BOOTSTRAP = """
CREATE ROLE anon; CREATE ROLE authenticated; CREATE ROLE service_role BYPASSRLS;
CREATE ROLE supabase_auth_admin;
CREATE SCHEMA auth; CREATE SCHEMA extensions;
CREATE TABLE auth.users(id uuid PRIMARY KEY);
CREATE TABLE auth.sessions(id uuid PRIMARY KEY,user_id uuid REFERENCES auth.users(id) ON DELETE CASCADE,not_after timestamptz);
CREATE FUNCTION auth.jwt() RETURNS jsonb LANGUAGE sql STABLE AS $$ SELECT coalesce(nullif(current_setting('request.jwt.claims',true),''),'{}')::jsonb $$;
CREATE FUNCTION auth.uid() RETURNS uuid LANGUAGE sql STABLE AS $$ SELECT (auth.jwt()->>'sub')::uuid $$;
GRANT USAGE ON SCHEMA auth TO anon,authenticated,service_role;
"""


def rpc(connection, name, *args):
    from psycopg.types.json import Jsonb

    return connection.execute(
        "SELECT public." + name + "(" + ",".join(["%s"] * len(args)) + ")",
        [Jsonb(a) if isinstance(a, (dict, list)) else a for a in args],
    ).fetchone()[0]


def main():
    import psycopg

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("package", type=Path)
    parser.add_argument("review", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if not args.output.resolve().is_relative_to((ROOT / ".cache").resolve()):
        raise CatalogError("Private output required")
    entries, receipt = prepared_release(
        args.package, json.loads(args.review.read_text(encoding="utf-8"))
    )
    name = "glycolens-canonical-rehearsal-" + uuid4().hex[:12]
    started = False
    password = secrets.token_urlsafe(32)
    try:
        docker(
            "run",
            "-d",
            "--name",
            name,
            "--label",
            "glycolens.canonical.rehearsal=true",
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
            print(docker("logs", "--tail", "12", name))
            raise CatalogError("Isolated PostgreSQL unavailable")
        with connection:
            connection.execute(BOOTSTRAP)
            for migration in sorted((ROOT / "supabase/migrations").glob("*.sql")):
                try:
                    connection.execute(migration.read_text(encoding="utf-8"))
                except psycopg.Error as exc:
                    print(
                        json.dumps(
                            {
                                "migration_failed": migration.name,
                                "sqlstate": exc.sqlstate,
                                "diagnostic": exc.diag.message_primary,
                            }
                        )
                    )
                    raise
            before = connection.execute("SELECT pg_database_size(current_database())").fetchone()[0]
            rpc(connection, "catalog_begin_release", *receipt.values())
            for offset in range(0, len(entries), 250):
                rpc(
                    connection,
                    "catalog_import_batch",
                    receipt["p_release"],
                    entries[offset : offset + 250],
                )
            sealed = rpc(connection, "catalog_seal_release", receipt["p_release"])
            # Exercise real v3 app functions, RLS and immutable snapshots; all synthetic writes roll back.
            try:
                connection.execute(
                    (ROOT / "tests/sql/catalog_typed_meal_acceptance.sql").read_text(
                        encoding="utf-8"
                    )
                )
            except psycopg.Error as exc:
                print(
                    json.dumps(
                        {
                            "synthetic_sql_failure": exc.diag.message_primary,
                            "sqlstate": exc.sqlstate,
                        }
                    )
                )
                raise
            count, digest = connection.execute(
                "SELECT count(*),encode(sha256(convert_to(string_agg(fingerprint,'' ORDER BY kind COLLATE \"C\",source_id),'UTF8')),'hex') FROM catalog.entries WHERE release_id=%s",
                (receipt["p_release"],),
            ).fetchone()
            if count != len(entries) or digest != entries_digest(entries):
                raise CatalogError("Serving digest mismatch")
            sizes = connection.execute(
                "SELECT pg_database_size(current_database()),sum(pg_total_relation_size(c.oid)),current_setting('server_version') FROM pg_class c JOIN pg_namespace n ON n.oid=c.relnamespace WHERE n.nspname='catalog' AND c.relkind='r'"
            ).fetchone()
            result = {
                "release_id": receipt["p_release"],
                "counts": dict(Counter(e["kind"] for e in entries)),
                "entries": count,
                "entries_digest": digest,
                "seal": sealed,
                "schema_replay": "PASS",
                "typed_meal_sql_acceptance": "PASS",
                "before_database_bytes": before,
                "after_database_bytes": sizes[0],
                "catalog_relation_bytes": int(sizes[1]),
                "database_increment_bytes": sizes[0] - before,
                "postgres_version": sizes[2],
                "auth_scope": "fixture claims/sessions; not hosted Auth acceptance",
                "candidate_data_published": False,
            }
            args.output.write_text(json.dumps(result, indent=2), encoding="utf-8")
            print(json.dumps(result))
    finally:
        if started:
            info = json.loads(docker("inspect", name))[0]
            if (
                info["Name"] == "/" + name
                and info["Config"]["Labels"].get("glycolens.canonical.rehearsal") == "true"
            ):
                docker("rm", "-f", name)


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print(
            json.dumps(
                {
                    "serving_rehearsal": "FAIL",
                    "error_type": type(exc).__name__,
                    "message": str(exc)
                    if isinstance(exc, CatalogError)
                    else "Redacted native error",
                }
            )
        )
        raise SystemExit(2) from None
