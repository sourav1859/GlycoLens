"""Isolated PostgreSQL migration/RLS/retry rehearsal; no cloud or user records."""

import argparse
from copy import deepcopy
import json
from pathlib import Path
import subprocess
import time
from unittest.mock import patch
from uuid import UUID, uuid4

from backend.app.db.client import UserSession
from backend.app.services.inference import selections
from backend.app.services.inference.demo import build_demo_forecast
from backend.tests.test_forecast_selections import sample
from scripts.catalog.rehearse_serving import BOOTSTRAP, IMAGE

ROOT = Path(__file__).resolve().parents[2]


def literal(value):
    if isinstance(value, (dict, list)):
        return "'" + json.dumps(value, allow_nan=False).replace("'", "''") + "'::jsonb"
    if value is None:
        return "null"
    return "'" + str(value).replace("'", "''") + "'"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if not args.output.resolve().is_relative_to(ROOT / ".cache"):
        raise ValueError("Private output must stay in workspace .cache")
    name = "glycolens-gl23-" + uuid4().hex[:12]
    checks = []

    def docker(*args, data=None, check=True):
        r = subprocess.run(
            ["docker", *args],
            input=data,
            capture_output=True,
            encoding="utf-8",
            errors="replace",
            timeout=60,
        )
        if check and r.returncode:
            raise RuntimeError(r.stderr[-1500:])
        return r

    def sql(statement, reject=False):
        r = docker(
            "exec",
            "-i",
            name,
            "psql",
            "-U",
            "postgres",
            "-d",
            "postgres",
            "-Atq",
            "-v",
            "ON_ERROR_STOP=1",
            data=statement,
            check=False,
        )
        if reject:
            assert r.returncode != 0, "Expected SQL denial"
        elif r.returncode:
            raise RuntimeError(r.stderr[-1500:])
        return r.stdout.strip()

    def check(title, condition):
        assert condition, title
        checks.append(title)

    started = False
    try:
        docker(
            "run",
            "-d",
            "--name",
            name,
            "--label",
            "glycolens.gl23.rehearsal=true",
            "--network",
            "none",
            "--user",
            "postgres",
            "--entrypoint",
            "sh",
            IMAGE,
            "-c",
            "initdb -D /tmp/gl23-pg -A trust >/dev/null && exec postgres -D /tmp/gl23-pg -c listen_addresses=''",
        )
        started = True
        for _ in range(40):
            ready = docker("exec", name, "pg_isready", "-U", "postgres", check=False)
            if ready.returncode == 0:
                break
            time.sleep(0.25)
        sql(BOOTSTRAP)
        migrations = sorted((ROOT / "supabase/migrations").glob("*.sql"))
        for migration in migrations:
            sql(migration.read_text(encoding="utf-8"))
        check("all existing plus new migrations replay", True)
        owner, other, sid = str(uuid4()), str(uuid4()), str(uuid4())
        for uid in (owner, other):
            sql(
                f"insert into auth.users(id) values({literal(uid)}); select public.app_initialize_user({literal(uid)});"
            )
        sql(
            f"update public.user_preferences set timezone='America/New_York' where user_id={literal(owner)};"
        )
        spec, meals, db = sample()
        spec = spec.model_copy(update={"execution_source_id": UUID(sid)})
        src = db(None, "source_sessions?")[0]
        sql(
            f"insert into public.source_sessions(id,user_id,mode,clock_at,metadata) values({literal(sid)},{literal(owner)},'simulation',{literal(src['clock_at'])},{literal(src['metadata'])});"
        )
        for m in meals:
            values = [
                m["id"],
                owner,
                m["name"],
                m["recorded_at"],
                m["consumed_at"],
                "logged",
                "personal",
                m["nutrition_provenance"],
            ]
            values += [m[n] for n in selections.NUTRIENTS]
            sql(
                "insert into public.meals(id,user_id,name,recorded_at,consumed_at,state,workspace,nutrition_provenance,calories,carbs_g,protein_g,fat_g,fiber_g) values("
                + ",".join(map(literal, values))
                + ");"
            )
            sql(
                f"insert into public.meal_revisions(meal_id,revision,user_id,snapshot) select id,revision,user_id,to_jsonb(m)-'embedding' from public.meals m where id={literal(m['id'])};"
            )
        for p in db(None, "cgm_readings?"):
            sql(
                f"insert into public.cgm_readings(user_id,source_session_id,source,recorded_at,glucose_mg_dl) values({literal(owner)},{literal(sid)},'simulation',{literal(p['recorded_at'])},{p['glucose_mg_dl']});"
            )
        for p in db(None, "insulin_events?"):
            sql(
                f"insert into public.insulin_events(user_id,source_session_id,source,recorded_at,event_type,units,source_unit) values({literal(owner)},{literal(sid)},'simulation',{literal(p['recorded_at'])},'bolus',{p['units']},'U');"
            )

        def rows(session, path, **kwargs):
            result = db(session, path, **kwargs)
            if path.startswith("source_sessions?"):
                result[0]["id"] = sid
            return result

        with patch.object(selections, "database_call", side_effect=rows):
            value = selections.prepare(UserSession("synthetic", owner), spec)
        key = str(uuid4())

        def prepare(v=value, k=key, uid=owner, reject=False):
            return sql(
                f"select public.app_prepare_forecast_request({literal(uid)},{literal(k)},{literal(v)});",
                reject=reject,
            )

        receipt = json.loads(prepare())
        sql("select private.check_meal_forecast_capacity(400000000);", reject=True)
        sql("select private.check_meal_forecast_capacity(-1);", reject=True)
        sql("select private.check_meal_forecast_capacity(0);")
        check("capacity guard reserves pending groups and rejects oversized admission", True)
        check(
            "prepare frozen group without fake meal",
            sql("select count(*) from public.meals;") == "3",
        )
        check(
            "three revision memberships",
            sql("select count(*) from public.forecast_request_meals;") == "3",
        )
        check(
            "identical retry reuses request",
            json.loads(prepare())["request_id"] == receipt["request_id"],
        )
        bad = deepcopy(value)
        bad["selection"]["mode"] = "independent"
        prepare(bad, reject=True)
        check(
            "changed key payload rejected",
            sql("select count(*) from public.forecast_requests;") == "1",
        )
        for field in ("carbs_g", "fiber_g"):
            bad = deepcopy(value)
            bad["groups"][0]["input"]["meal"][field] = 999
            prepare(bad, str(uuid4()), reject=True)
        bad = deepcopy(value)
        bad["groups"][0]["input"]["history"][0]["glucose_mg_dl"] = 599
        prepare(bad, str(uuid4()), reject=True)
        prepare(value, str(uuid4()), other, reject=True)
        check(
            "forged totals, glucose, owner fail atomically",
            sql("select count(*) from public.forecast_requests;") == "1",
        )
        sid_session = str(uuid4())
        sql(
            f"insert into auth.sessions(id,user_id) values({literal(sid_session)},{literal(other)});"
        )
        claims = literal(json.dumps({"sub": other, "session_id": sid_session}))
        rls = f"begin;set local role authenticated;select set_config('request.jwt.claims',{claims},true);"
        check(
            "RLS denies other-owner reads",
            sql(rls + "select count(*) from public.forecast_requests;rollback;").splitlines()[-1]
            == "0",
        )
        sql(
            rls
            + f"select public.app_prepare_forecast_request({literal(owner)},{literal(uuid4())},{literal(value)});rollback;",
            reject=True,
        )
        sql(
            rls
            + "insert into public.forecast_requests(user_id,idempotency_key,payload_hash,selection,timezone) values(auth.uid(),gen_random_uuid(),'x','{}','UTC');rollback;",
            reject=True,
        )
        check("public function and table writes denied", True)
        gid = sql("select id from public.forecast_request_groups;")
        attempt = str(uuid4())
        claim = f"select public.app_claim_forecast_group({literal(owner)},{literal(receipt['request_id'])},{literal(gid)},{literal(attempt)});"
        sql(claim)
        sql(claim.replace(attempt, str(uuid4())), reject=True)
        check("concurrent claim denied", True)
        frozen = value["groups"][0]["input"]
        response = build_demo_forecast().model_dump(mode="json")
        response.update(
            schema_version="2.0",
            data_mode="simulated",
            provenance=frozen["model_identity"],
            model_id=frozen["model_identity"]["model_id"],
            model_version=frozen["model_identity"]["model_version"],
            context_configuration="cgm_insulin_nutrition",
            interval_kind="model_quantiles",
        )

        def finish(g=gid, a=attempt, r=response):
            return f"select public.app_finish_forecast_group({literal(owner)},{literal(g)},{literal(a)},{literal(r)},null);"

        sql(
            f"update public.forecast_request_groups set lease_until=now()-interval '1 second' where id={literal(gid)};"
        )
        sql(finish(), reject=True)
        replacement = str(uuid4())
        sql(claim.replace(attempt, replacement))
        sql(finish(), reject=True)
        attempt = replacement
        check("expired and replaced attempts cannot commit", True)
        malformed = deepcopy(response)
        malformed["forecast"][0]["minute"] = 10
        sql(finish(a=attempt, r=malformed), reject=True)
        check(
            "invalid output rolls back result and points",
            sql("select count(*) from public.forecasts;") == "0",
        )
        saved = json.loads(sql(finish(a=attempt)))
        check(
            "validated group commits 24 points",
            sql("select count(*) from public.forecast_points;") == "24",
        )
        check(
            "finish retry reuses result",
            json.loads(sql(finish(a=attempt)))["forecast_id"] == saved["forecast_id"],
        )
        check(
            "group result has no fake single-meal anchor",
            sql(
                "select count(*) from public.forecasts where meal_id is null and meal_revision is null and request_group_id is not null;"
            )
            == "1",
        )
        second = json.loads(prepare(value, str(uuid4())))
        gid2 = sql(
            f"select id from public.forecast_request_groups where request_id={literal(second['request_id'])};"
        )
        attempt2 = str(uuid4())
        sql(
            f"select public.app_claim_forecast_group({literal(owner)},{literal(second['request_id'])},{literal(gid2)},{literal(attempt2)});"
        )
        sql(f"update public.meals set revision=revision+1 where id={literal(meals[0]['id'])};")
        check(
            "edit during inference causes stale state",
            json.loads(sql(finish(gid2, attempt2)))["state"] == "STALE_REVIEW_REQUIRED",
        )
        check(
            "prior result remains immutable", sql("select count(*) from public.forecasts;") == "1"
        )
        sql(
            f"update public.forecast_request_groups set state='FAILED_RETRYABLE',attempt_count=4 where id={literal(gid2)};"
        )
        last_attempt = str(uuid4())
        sql(
            f"select public.app_claim_forecast_group({literal(owner)},{literal(second['request_id'])},{literal(gid2)},{literal(last_attempt)});"
        )
        sql(
            f"select public.app_finish_forecast_group({literal(owner)},{literal(gid2)},{literal(last_attempt)},null,'FAILED_RETRYABLE');"
        )
        check(
            "fifth unsuccessful attempt is final",
            sql(f"select state from public.forecast_request_groups where id={literal(gid2)};")
            == "FAILED_FINAL",
        )
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(
            json.dumps(
                {
                    "status": "PASS",
                    "migrations": len(migrations),
                    "checks": checks,
                    "cloud_access": False,
                },
                indent=2,
            ),
            encoding="utf-8",
        )
        print(
            json.dumps(
                {"database_rehearsal": "PASS", "migrations": len(migrations), "checks": len(checks)}
            )
        )
    finally:
        if started:
            label = docker(
                "inspect", name, "--format", '{{index .Config.Labels "glycolens.gl23.rehearsal"}}'
            ).stdout.strip()
            if label == "true":
                docker("rm", "-f", name)


if __name__ == "__main__":
    main()
