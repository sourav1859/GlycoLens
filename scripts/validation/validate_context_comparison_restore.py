"""Opt-in, offline authored PostgreSQL schema/data restore rehearsal.

This is an isolated PostgreSQL fixture, not a local Supabase installation or an
application database target. Dependency stubs test the comparison migrations,
constraints and restore only; managed Auth/RLS has separate integration evidence.
No application configuration, cloud credentials or real records are read.
"""

import argparse
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
from pathlib import Path
import subprocess
import time
from types import SimpleNamespace
from unittest.mock import patch
from uuid import uuid4

from scripts.validation.restore_integrity import verify_backup, write_manifest

ROOT = Path(__file__).resolve().parents[2]
BOOTSTRAP = """
create role anon;
create role authenticated;
create role service_role bypassrls;
create schema auth;
create schema private;
grant usage on schema public,private,auth to service_role,authenticated;
create table auth.users(id uuid primary key, raw_app_meta_data jsonb);
create table auth.sessions(id uuid primary key,user_id uuid references auth.users on delete cascade);
create table public.users(id uuid primary key references auth.users on delete cascade);
create table public.source_sessions(id uuid primary key,user_id uuid references public.users on delete cascade,
 mode text,clock_at timestamptz,metadata jsonb,created_at timestamptz default now(),unique(user_id,id));
create table public.meals(id uuid primary key,user_id uuid references public.users on delete cascade,name text,
 recorded_at timestamptz,workspace text,source_session_id uuid references public.source_sessions,
 state text default 'planned',revision integer default 1,carbs_g numeric,protein_g numeric,fat_g numeric,fiber_g numeric);
create table public.forecast_request_groups(input jsonb,state text,attempt_count integer,lease_until timestamptz);
create table public.sandbox_forecast_requests(state text);
create table private.sandbox_forecast_control(singleton boolean primary key,active_request uuid,active_attempt uuid,lease_until timestamptz);
insert into private.sandbox_forecast_control values(true,null,null,null);
grant select,update on private.sandbox_forecast_control to service_role;
create function auth.uid() returns uuid language sql stable as $$
 select (current_setting('request.jwt.claims',true)::jsonb->>'sub')::uuid $$;
create function private.dexcom_session(u uuid,s uuid) returns boolean language sql stable security definer set search_path='' as $$
 select exists(select 1 from auth.sessions where id=s and user_id=u) $$;
create function private.session_is_active() returns boolean language sql stable security definer set search_path='' as $$
 select private.dexcom_session(auth.uid(),(current_setting('request.jwt.claims',true)::jsonb->>'session_id')::uuid) $$;
create function public.app_initialize_user(u uuid) returns void language sql as $$ insert into public.users values(u) $$;
create function public.app_claim_forecast_group(uuid,uuid,uuid,uuid) returns jsonb language sql as $$ select '{}'::jsonb $$;
grant execute on all functions in schema private to service_role,authenticated;
"""
TABLES = (
    "context_comparison_requests",
    "context_comparison_groups",
    "context_comparison_inputs",
    "context_comparison_variants",
    "context_comparison_group_variants",
)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--authored-offline-restore", action="store_true")
    parser.add_argument("--image", default="postgres:17-bookworm")
    parser.add_argument("--report", type=Path, default=ROOT / ".cache/comparison-restore.json")
    args = parser.parse_args()
    if not args.authored_offline_restore or not args.report.resolve().is_relative_to(
        ROOT / ".cache"
    ):
        raise RuntimeError("Explicit authored fixture and ignored report required")
    name = "glycolens-comparison-restore-" + uuid4().hex[:12]
    target = name + "-target"
    created_names = []

    def command(*parts, data=None):
        if parts[:3] == ("exec", "-i", name) and "restored" in parts:
            parts = (*parts[:2], target, *parts[3:])
        result = subprocess.run(["docker", *parts], input=data, capture_output=True, check=False)
        if result.returncode:
            raise RuntimeError(result.stderr.decode("utf-8", errors="replace")[-1800:])
        return result.stdout

    def sql(database, query):
        return command(
            "exec",
            "-i",
            name,
            "psql",
            "-U",
            "postgres",
            "-d",
            database,
            "-qAt",
            "-v",
            "ON_ERROR_STOP=1",
            data=query.encode(),
        )

    def fingerprint(database):
        rows = []
        for table in TABLES:
            value = sql(
                database,
                f"select coalesce(jsonb_agg(to_jsonb(t) order by id),'[]') from public.{table} t;",
            )
            rows.append((table, hashlib.sha256(value).hexdigest()))
        return rows

    def concurrency_checks():
        # Authored dependency fixture only. Exercise the real RPC's locks from
        # separate PostgreSQL sessions; never fabricate pressure in managed dev.
        sql(
            "restored",
            """
        create function private.authored_fixture_create(k uuid) returns jsonb language plpgsql as $$
        declare r public.context_comparison_requests; reviewed jsonb; sid uuid;
        begin
         select * into strict r from public.context_comparison_requests where state='SUCCEEDED';
         select id into strict sid from auth.sessions where user_id=r.user_id;
         reviewed:=r.review||jsonb_build_object(
          'groups',(select jsonb_agg(g.input||jsonb_build_object('variant_keys',(select jsonb_agg(v.variant_key) from public.context_comparison_variants v where v.request_id=r.id))) from public.context_comparison_groups g where g.request_id=r.id),
          'variants',(select jsonb_agg(v.definition||jsonb_build_object('input',i.payload)) from public.context_comparison_variants v join public.context_comparison_inputs i on i.id=v.input_id where v.request_id=r.id));
         return public.app_context_comparison(r.user_id,'create',jsonb_build_object('session_id',sid,'key',k,'value',jsonb_build_object('review',reviewed,'digest',repeat('b',64))));
        end $$;
        """,
        )

        def create(key):
            try:
                return json.loads(
                    sql("restored", f"select private.authored_fixture_create('{key}');")
                )
            except RuntimeError as exc:
                if "development storage reserve exceeded" in str(exc):
                    return {"capacity_denied": True}
                raise

        key = str(uuid4())
        with ThreadPoolExecutor(max_workers=2) as pool:
            same = list(pool.map(create, (key, key)))
        if same[0]["request_id"] != same[1]["request_id"] or sorted(
            row["reused"] for row in same
        ) != [False, True]:
            raise RuntimeError("Concurrent idempotency did not preserve exactly one batch")
        sql(
            "restored",
            """
        update public.context_comparison_requests set state='INVALIDATED' where state='READY';
        -- Leave ~5MiB for two simultaneous 4MiB reservations. The finer-grained
        -- sandbox reservations avoid allocating large payloads or disk filler.
        insert into public.sandbox_forecast_requests(state)
        select 'READY' from generate_series(1,(select floor((300000000-sum(pg_total_relation_size(c.oid))-5242880)/131072)::integer
         from pg_class c join pg_namespace n on n.oid=c.relnamespace
         where n.nspname not in ('pg_catalog','information_schema') and c.relkind in ('r','m')));
        """,
        )
        with ThreadPoolExecutor(max_workers=2) as pool:
            reservations = list(pool.map(create, (str(uuid4()), str(uuid4()))))
        if (
            sum("request_id" in row for row in reservations) != 1
            or sum(row.get("capacity_denied", False) for row in reservations) != 1
        ):
            raise RuntimeError("Concurrent reservation admitted excess combined work")

    def start_container(container):
        command(
            "run",
            "--rm",
            "-d",
            "--name",
            container,
            "--network",
            "none",
            "--memory",
            "512m",
            "--tmpfs",
            "/var/lib/postgresql/data:rw,size=268435456",
            "-e",
            "POSTGRES_HOST_AUTH_METHOD=trust",
            args.image,
        )
        created_names.append(container)
        deadline = time.monotonic() + 35
        while True:
            ready = subprocess.run(
                ["docker", "exec", container, "pg_isready", "-h", "127.0.0.1", "-U", "postgres"],
                capture_output=True,
            )
            if ready.returncode == 0:
                return
            if time.monotonic() >= deadline:
                raise RuntimeError("Isolated PostgreSQL did not become ready")
            time.sleep(0.25)

    try:
        image = command("image", "inspect", args.image, "--format", "{{.Id}}").decode().strip()
        start_container(name)
        sql("postgres", "create database authored;")
        sql("authored", BOOTSTRAP)
        migrations = sorted((ROOT / "supabase/migrations").glob("*context_comparison*.sql"))
        if len(migrations) != 6:
            raise RuntimeError("Review the expected comparison migration set")
        for migration in migrations:
            sql("authored", migration.read_text(encoding="utf-8"))
        checks = (ROOT / "supabase/tests/context_comparison.test.sql").read_text(encoding="utf-8")
        validation = json.loads(sql("authored", checks))
        assert validation["result"] == "PASS"
        check_count = len(validation["checks"])
        # Retain only authored successful fixture state, never cloud records.
        seed = checks.split(" -- Retry the same variant five times.")[0] + "\nend $$;\ncommit;\n"
        sql("authored", seed)
        before = fingerprint("authored")
        dump = command(
            "exec", name, "pg_dump", "-U", "postgres", "-d", "authored", "--format=custom"
        )
        dump_path = args.report.with_suffix(".authored.dump")
        dump_path.write_bytes(dump)
        manifest_sha = write_manifest(
            args.report,
            dump,
            dict(
                image_id=image,
                migrations={p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in migrations},
                source_fingerprints=before,
            ),
        )
        checked_dump, _ = verify_backup(
            dump_path, args.report.with_suffix(".manifest.json"), manifest_sha
        )
        start_container(target)
        command(
            "exec",
            "-i",
            target,
            "psql",
            "-U",
            "postgres",
            "-v",
            "ON_ERROR_STOP=1",
            data=b"create role anon; create role authenticated; create role service_role bypassrls; create database restored;",
        )
        command(
            "exec",
            "-i",
            name,
            "pg_restore",
            "-U",
            "postgres",
            "-d",
            "restored",
            "--exit-on-error",
            data=checked_dump,
        )
        if fingerprint("restored") != before:
            raise RuntimeError("Comparison row fingerprints changed on restore")
        assert json.loads(sql("restored", checks)) == validation
        if fingerprint("restored") != before:
            raise RuntimeError("Rolled-back restored constraint test changed fixture rows")
        # Real application reader over a local SQL transport shim. Managed
        # PostgREST/Auth is not emulated or claimed by this local fixture.
        from backend.app.services.inference.context_comparisons import service
        from fastapi import HTTPException

        ids = json.loads(
            sql(
                "restored",
                """
        select jsonb_build_object('owner',r.user_id,'sid',s.id,'request',r.id)
        from public.context_comparison_requests r join auth.sessions s on s.user_id=r.user_id
        where r.state='SUCCEEDED';
        """,
            )
        )

        def restored_read(session, query):
            table, params = query.split("?", 1)
            if table not in TABLES:
                raise ValueError("unexpected application table")
            clauses = dict(part.split("=", 1) for part in params.split("&"))
            column = "id" if table == "context_comparison_requests" else "request_id"
            if clauses[column] != "eq." + ids["request"]:
                raise ValueError("unexpected application identity")
            claims = json.dumps(dict(sub=session.user_id, session_id=ids["sid"]))
            return json.loads(
                sql(
                    "restored",
                    f"""
            begin; set local request.jwt.claims = '{claims}'; set local role authenticated;
            select coalesce(jsonb_agg(to_jsonb(t) order by id),'[]') from public.{table} t
            where {column}='{ids["request"]}'; rollback;
            """,
                )
            )

        with patch.object(service, "database_call", side_effect=restored_read):
            restored = service.get_request(SimpleNamespace(user_id=ids["owner"]), ids["request"])
            try:
                service.get_request(SimpleNamespace(user_id=str(uuid4())), ids["request"])
            except HTTPException as error:
                if error.status_code != 404:
                    raise
            else:
                raise RuntimeError("Restored application reader leaked a foreign request")
        if restored["state"] != "SUCCEEDED" or not restored["variants"]:
            raise RuntimeError("Application reader could not recover saved results")
        concurrency_checks()
        version = sql("restored", "select current_setting('server_version');").decode().strip()
        args.report.write_text(
            json.dumps(
                dict(
                    result="PASS_AUTHORED_LOCAL_RESTORE",
                    postgres_version=version,
                    image_id=image,
                    migration_count=len(migrations),
                    comparison_table_fingerprints_match=True,
                    sql_checks_before_and_after_restore=check_count,
                    authored_dump_sha256=hashlib.sha256(dump).hexdigest(),
                    trusted_manifest_sha256=manifest_sha,
                    backup_verified_before_restore=True,
                    fresh_independent_postgres_container=True,
                    application_reader_owner_readable=True,
                    application_reader_foreign_owner_denied=True,
                    application_transport="local authenticated SQL shim; not PostgREST/Auth",
                    concurrent_same_key_exactly_once=True,
                    concurrent_capacity_only_one_admitted=True,
                    network="none",
                    host_ports=0,
                    real_records=0,
                    cloud_calls=0,
                    scope="New comparison schema with dependency stubs; not full managed-project or off-device recovery.",
                ),
                indent=2,
            )
            + "\n",
            encoding="utf-8",
        )
        print(
            json.dumps(
                dict(
                    result="PASS_AUTHORED_LOCAL_RESTORE",
                    checks=check_count,
                    table_fingerprints_match=True,
                )
            )
        )
    finally:
        for container in reversed(created_names):
            command("stop", "--time", "5", container)


if __name__ == "__main__":
    main()
