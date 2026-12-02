-- Additive, default-off CGM-only sandbox research. No legacy data rewrites.
begin;
create table private.sandbox_forecast_control (
 singleton boolean primary key default true check(singleton),
 enabled boolean not null default false, execution_epoch uuid not null default gen_random_uuid(),
 active_request uuid, active_attempt uuid, lease_until timestamptz
);
insert into private.sandbox_forecast_control(singleton) values(true);
alter table private.sandbox_forecast_control enable row level security;
revoke all on private.sandbox_forecast_control from public,anon,authenticated;
grant select,update on private.sandbox_forecast_control to service_role;

create table public.sandbox_forecast_contexts (
 id uuid primary key default gen_random_uuid(), user_id uuid not null,
 connection_id uuid not null, generation uuid not null, revision integer not null,
 execution_epoch uuid not null, digest text not null check(digest ~ '^[a-f0-9]{64}$'),
 created_at timestamptz not null default now(), payload jsonb not null,
 unique(user_id,digest), unique(user_id,id,connection_id),
 foreign key(user_id,connection_id) references public.integration_connections(user_id,id) on delete cascade,
 check(octet_length(payload::text)<=131072)
);
create table public.sandbox_forecast_requests (
 id uuid primary key default gen_random_uuid(), user_id uuid not null,connection_id uuid not null,
 context_id uuid not null,idempotency_key uuid not null,digest text not null check(digest ~ '^[a-f0-9]{64}$'),
 review jsonb not null,created_at timestamptz not null default now(),
 state text not null default 'READY' check(state in ('READY','RUNNING','SUCCEEDED','FAILED_RETRYABLE','FAILED_FINAL','INVALIDATED')),
 attempt uuid,attempt_count integer not null default 0 check(attempt_count between 0 and 5),
 lease_until timestamptz,error_code text,
 unique(user_id,id),unique(user_id,idempotency_key),
 foreign key(user_id,context_id,connection_id) references public.sandbox_forecast_contexts(user_id,id,connection_id) on delete cascade,
 check(octet_length(review::text)<=262144)
);
create index sandbox_forecast_requests_context on public.sandbox_forecast_requests(user_id,context_id,connection_id);
create table public.sandbox_forecast_predictions (
 id uuid primary key default gen_random_uuid(),user_id uuid not null,request_id uuid not null,
 created_at timestamptz not null default now(),response jsonb not null,
 unique(user_id,request_id),unique(user_id,request_id,id),
 foreign key(user_id,request_id) references public.sandbox_forecast_requests(user_id,id) on delete cascade,
 check(octet_length(response::text)<=65536)
);
create table public.sandbox_forecast_groups (
 id uuid primary key default gen_random_uuid(),user_id uuid not null,request_id uuid not null,
 ordinal integer not null check(ordinal between 0 and 9), input jsonb not null,prediction_id uuid,
 unique(request_id,ordinal),
 foreign key(user_id,request_id) references public.sandbox_forecast_requests(user_id,id) on delete cascade,
 foreign key(user_id,request_id,prediction_id) references public.sandbox_forecast_predictions(user_id,request_id,id),
 check(octet_length(input::text)<=262144)
);
create index sandbox_forecast_groups_owner_prediction on public.sandbox_forecast_groups(user_id,request_id,prediction_id);
do $$ declare t text; begin
 foreach t in array array['sandbox_forecast_contexts','sandbox_forecast_requests','sandbox_forecast_groups','sandbox_forecast_predictions'] loop
  execute format('alter table public.%I enable row level security',t);
  execute format('revoke all on public.%I from public,anon,authenticated',t);
  execute format('grant select on public.%I to authenticated',t);
  execute format('grant select,insert,update,delete on public.%I to service_role',t);
  execute format('create policy owned_active on public.%I for select to authenticated using(user_id=(select auth.uid()) and (select private.session_is_active()))',t);
 end loop;
end $$;

-- Frozen inputs/results cannot be rewritten even by a normal service UPDATE.
create function private.sandbox_forecast_immutable() returns trigger
language plpgsql security invoker set search_path='' as $$
begin
 if tg_table_name in ('sandbox_forecast_contexts','sandbox_forecast_predictions')
  or (tg_table_name='sandbox_forecast_requests' and
      (to_jsonb(new)-array['state','attempt','attempt_count','lease_until','error_code']) is distinct from
      (to_jsonb(old)-array['state','attempt','attempt_count','lease_until','error_code']))
  or (tg_table_name='sandbox_forecast_groups' and
      (to_jsonb(new)-'prediction_id') is distinct from (to_jsonb(old)-'prediction_id'))
 then raise exception 'immutable sandbox snapshot' using errcode='22023'; end if;
 if tg_table_name='sandbox_forecast_groups' then
  if old.prediction_id is not null then raise exception 'immutable sandbox prediction link' using errcode='22023'; end if;
 end if;
 return new;
end $$;
revoke all on function private.sandbox_forecast_immutable() from public,anon,authenticated;
do $$ declare t text; begin
 foreach t in array array['sandbox_forecast_contexts','sandbox_forecast_requests','sandbox_forecast_groups','sandbox_forecast_predictions'] loop
  execute format('create trigger frozen_input before update on public.%I for each row execute function private.sandbox_forecast_immutable()',t);
 end loop;
end $$;

-- Every reviewed operator call rotates the epoch, including repeated disable.
create function public.app_set_sandbox_forecast_control(p_enabled boolean) returns jsonb
language plpgsql security invoker set search_path='' as $$
declare ctl private.sandbox_forecast_control;
begin
 update private.sandbox_forecast_control set enabled=p_enabled,execution_epoch=gen_random_uuid(),
  active_request=null,active_attempt=null,lease_until=null where singleton returning * into ctl;
 return jsonb_build_object('enabled',ctl.enabled,'execution_epoch',ctl.execution_epoch);
end $$;
revoke all on function public.app_set_sandbox_forecast_control(boolean) from public,anon,authenticated;
grant execute on function public.app_set_sandbox_forecast_control(boolean) to service_role;

-- Include pending sandbox result reservations in the existing shared budget.
create or replace function private.check_meal_forecast_capacity(p_additional bigint)
returns void language plpgsql security invoker set search_path='' as $$
declare retained bigint; pending bigint;
begin
 perform pg_advisory_xact_lock(hashtextextended('gl23-storage-budget',0));
 select coalesce(sum(pg_total_relation_size(c.oid)),0) into retained from pg_class c
  join pg_namespace n on n.oid=c.relnamespace where n.nspname not in ('pg_catalog','information_schema') and c.relkind in ('r','m');
 select coalesce(sum(octet_length(input::text)::bigint+65536),0) into pending
  from public.forecast_request_groups where state='RUNNING' or (state in ('READY','FAILED_RETRYABLE') and attempt_count<5);
 pending:=pending+(select count(*)*131072 from public.sandbox_forecast_requests where state in ('READY','RUNNING','FAILED_RETRYABLE'));
 if p_additional is null or p_additional<0 or retained+pending+p_additional+100000000>400000000 then
  raise exception 'development storage reserve exceeded' using errcode='PT429'; end if;
end $$;

create function public.app_sandbox_forecast(p_user uuid,p_op text,p_value jsonb default '{}') returns jsonb
language plpgsql security invoker set search_path='' as $$
declare ctl private.sandbox_forecast_control; ctx public.sandbox_forecast_contexts;
 r public.sandbox_forecast_requests; c public.integration_connections; m public.meals;
 v jsonb; point jsonb; g jsonb; payload jsonb:=p_value->'payload';
 rid uuid:=(p_value->>'request_id')::uuid; fid uuid; n integer:=0; o timestamptz; capture timestamptz;
 stale boolean:=false;
begin
 if not private.dexcom_session(p_user,(p_value->>'session_id')::uuid) then
  raise exception 'active session required' using errcode='PT401'; end if;
 if p_op='control' then
  select * into strict ctl from private.sandbox_forecast_control where singleton;
  return jsonb_build_object('enabled',ctl.enabled,'execution_epoch',ctl.execution_epoch);
 end if;
 perform pg_advisory_xact_lock(hashtextextended('dexcom-owner-'||p_user::text,0));
 select * into strict ctl from private.sandbox_forecast_control where singleton for update;
 -- Reconciliation failures may clear an attempt while execution is disabled.
 if p_op='fail' then
  update public.sandbox_forecast_requests set state=case when coalesce((p_value->>'final')::boolean,false) or attempt_count>=5 then 'FAILED_FINAL' else 'FAILED_RETRYABLE' end,
   error_code='MODEL_EXECUTION_FAILED',lease_until=null
   where user_id=p_user and id=rid and state='RUNNING' and attempt=(p_value->>'attempt')::uuid;
  update private.sandbox_forecast_control set active_request=null,active_attempt=null,lease_until=null
   where singleton and active_request=rid and active_attempt=(p_value->>'attempt')::uuid;
  return '{}'::jsonb;
 end if;
 if not ctl.enabled then raise exception 'execution disabled' using errcode='PT403'; end if;
 if p_op='context' then
  select * into strict c from public.integration_connections
   where user_id=p_user and id=(payload->'source'->>'id')::uuid for share;
  if c.state<>'active' or c.generation is distinct from (payload->'source'->>'generation')::uuid
   or c.revision is distinct from (payload->'source'->>'revision')::integer
   or ctl.execution_epoch is distinct from (payload->>'execution_epoch')::uuid then
   raise exception 'source changed' using errcode='PT409'; end if;
  o:=(payload->>'origin')::timestamptz; capture:=(payload->>'captured_at')::timestamptz;
  if o is null or capture is null or o>capture or capture>now()+interval '5 seconds' or now()-o>interval '48 hours'
   or payload->'policy' is distinct from '{"id":"dexcom_cgm_alignment_v1","samples":24,"frequency_seconds":300,"tolerance_seconds":30,"max_source_age_seconds":172800}'::jsonb
   or payload->'model_identity'->>'option' is distinct from 'chronos_dexcom_trend_v1'
   or jsonb_array_length(payload->'history') is distinct from 24 then
   raise exception 'invalid context contract' using errcode='22023'; end if;
  for point in select value from jsonb_array_elements(payload->'history') loop
   if (point->>'model_time')::timestamptz is distinct from o-(23-n)*interval '5 minutes'
    or abs(extract(epoch from (point->>'raw_time')::timestamptz-(point->>'model_time')::timestamptz))>30
    or (point->>'raw_time')::timestamptz>o
    or not exists(select 1 from public.integration_records x where x.user_id=p_user and x.connection_id=c.id
      and x.id=(point->>'record_id')::uuid and x.kind='egv' and not x.deleted
      and x.provider_id=(point->>'provider_id')::uuid and x.version=(point->>'version')::integer
      and x.content_hash=point->>'content_hash' and x.recorded_at=(point->>'raw_time')::timestamptz
      and x.imported_at<=capture and x.first_seen_at<=capture and x.normalized->>'quality'='exact'
      and x.normalized->'glucose_mg_dl'=point->'glucose_mg_dl') then
    raise exception 'unverified glucose' using errcode='22023'; end if;
   n:=n+1;
  end loop;
  if (select count(distinct value->>'record_id') from jsonb_array_elements(payload->'history'))<>24 then
   raise exception 'duplicate history' using errcode='22023'; end if;
  select * into ctx from public.sandbox_forecast_contexts where user_id=p_user and digest=p_value->>'context_digest';
  if found then return to_jsonb(ctx); end if;
  if (select count(*) from public.sandbox_forecast_contexts where user_id=p_user)>=5 then
   raise exception 'context limit' using errcode='PT429'; end if;
  perform private.check_meal_forecast_capacity(2*octet_length(payload::text)+65536);
  insert into public.sandbox_forecast_contexts(user_id,connection_id,generation,revision,execution_epoch,digest,payload)
   values(p_user,c.id,c.generation,c.revision,ctl.execution_epoch,p_value->>'context_digest',payload) returning * into ctx;
  return to_jsonb(ctx);
 elsif p_op='create' then
  select * into r from public.sandbox_forecast_requests where user_id=p_user and idempotency_key=(p_value->>'idempotency_key')::uuid;
  if found then
   if r.digest is distinct from p_value->>'digest' then raise exception 'idempotency changed' using errcode='PT409'; end if;
   return jsonb_build_object('request_id',r.id,'reused',true);
  end if;
  select * into strict ctx from public.sandbox_forecast_contexts where user_id=p_user and id=(p_value->>'context_id')::uuid;
 else
  select * into strict r from public.sandbox_forecast_requests where user_id=p_user and id=rid for update;
  if r.state='SUCCEEDED' then return jsonb_build_object('claimed',false,'state',r.state); end if;
  select * into strict ctx from public.sandbox_forecast_contexts where user_id=p_user and id=r.context_id;
 end if;
 select * into strict c from public.integration_connections where user_id=p_user and id=ctx.connection_id for share;
 stale:=c.state<>'active' or c.generation<>ctx.generation or c.revision<>ctx.revision or ctx.execution_epoch<>ctl.execution_epoch
   or now()-(ctx.payload->>'origin')::timestamptz>interval '48 hours';
 v:=case when p_op='create' then p_value->'review' else r.review end;
 if v->>'context_id' is distinct from ctx.id::text or v->>'option' is distinct from 'chronos_dexcom_trend_v1'
  or v->>'time_mode' is distinct from 'latest_available_source' or v->'meal_inputs_used' is distinct from 'false'::jsonb
  or v->'model_identity' is distinct from ctx.payload->'model_identity'
  or jsonb_array_length(v->'meals') not between 1 and 50
  or jsonb_array_length(v->'groups') not between 1 and 10 then
  raise exception 'invalid request contract' using errcode='22023'; end if;
 -- Lock exact selected meals in stable order before rechecking revisions/facts.
 for point in select value from jsonb_array_elements(v->'meals') order by value->>'id' loop
  select * into m from public.meals where user_id=p_user and id=(point->>'id')::uuid for share;
  if not found or m.state='cancelled' or m.workspace<>'personal' or not(to_jsonb(m) @> point) then stale:=true; end if;
 end loop;
 if stale then
  if p_op='create' then raise exception 'stale review' using errcode='PT409'; end if;
  update public.sandbox_forecast_requests set state='INVALIDATED',error_code='STALE_SOURCE_MEAL_OR_EPOCH',lease_until=null where id=r.id;
  update private.sandbox_forecast_control set active_request=null,active_attempt=null,lease_until=null where singleton and active_request=r.id;
  return jsonb_build_object('claimed',false,'state','INVALIDATED');
 end if;
 if p_op='create' then
  if (select count(*) from public.sandbox_forecast_requests where user_id=p_user)>=5
   or (select count(*) from public.sandbox_forecast_groups where user_id=p_user)+jsonb_array_length(v->'groups')>20 then
   raise exception 'request/group limit' using errcode='PT429'; end if;
  perform private.check_meal_forecast_capacity(4*octet_length(v::text)+196608);
  insert into public.sandbox_forecast_requests(user_id,connection_id,context_id,idempotency_key,digest,review)
   values(p_user,ctx.connection_id,ctx.id,(p_value->>'idempotency_key')::uuid,p_value->>'digest',v) returning * into r;
  for g in select value from jsonb_array_elements(v->'groups') loop
   insert into public.sandbox_forecast_groups(user_id,request_id,ordinal,input) values(p_user,r.id,(g->>'ordinal')::integer,g);
  end loop;
  return jsonb_build_object('request_id',r.id,'reused',false);
 elsif p_op='claim' then
  if r.state in ('FAILED_FINAL','INVALIDATED') then return jsonb_build_object('claimed',false,'state',r.state); end if;
  if (ctl.active_request is not null and ctl.lease_until>now()) or (r.state='RUNNING' and r.lease_until>now()) then
   return jsonb_build_object('claimed',false,'state',r.state); end if;
  if r.attempt_count>=5 then
   update public.sandbox_forecast_requests set state='FAILED_FINAL',error_code='ATTEMPT_LIMIT',lease_until=null where id=r.id;
   return jsonb_build_object('claimed',false,'state','FAILED_FINAL'); end if;
  perform private.check_meal_forecast_capacity(0);
  update public.sandbox_forecast_requests set state='RUNNING',attempt=(p_value->>'attempt')::uuid,
   attempt_count=attempt_count+1,lease_until=now()+interval '300 seconds',error_code=null where id=r.id;
  update private.sandbox_forecast_control set active_request=r.id,active_attempt=(p_value->>'attempt')::uuid,
   lease_until=now()+interval '300 seconds' where singleton;
  return jsonb_build_object('claimed',true,'context',ctx.payload,'review',r.review);
 elsif p_op='finish' then
  if r.state<>'RUNNING' or r.attempt is distinct from (p_value->>'attempt')::uuid or r.lease_until<=now()
   or ctl.active_request is distinct from r.id or ctl.active_attempt is distinct from r.attempt or ctl.lease_until<=now() then
   raise exception 'attempt changed' using errcode='PT409'; end if;
  payload:=p_value->'response';
  if payload->>'schema_version' is distinct from '3.0' or payload->>'provider' is distinct from 'dexcom'
   or payload->>'environment' is distinct from 'sandbox' or payload->>'data_kind' is distinct from 'synthetic'
   or payload->>'purpose' is distinct from 'glucose_trend' or payload->>'context_configuration' is distinct from 'cgm_only'
   or payload->'meal_inputs_used' is distinct from 'false'::jsonb or payload->>'unit' is distinct from 'mg/dL'
   or payload->'model_identity' is distinct from ctx.payload->'model_identity'
   or payload->'history' is distinct from ctx.payload->'history'
   or payload->>'input_digest' is distinct from ctx.payload->>'input_digest'
   or payload->>'origin' is distinct from ctx.payload->>'origin'
   or jsonb_array_length(payload->'forecast') is distinct from 24 then
   raise exception 'invalid model result' using errcode='22023'; end if;
  n:=0;
  for point in select value from jsonb_array_elements(payload->'forecast') loop
   n:=n+1;
   if (point->>'minute')::integer is distinct from n*5 or
    not((point->>'q10_mg_dl')::numeric<=(point->>'q50_mg_dl')::numeric and (point->>'q50_mg_dl')::numeric<=(point->>'q90_mg_dl')::numeric)
    then raise exception 'invalid quantiles/grid' using errcode='22023'; end if;
  end loop;
  perform private.check_meal_forecast_capacity(0);
  insert into public.sandbox_forecast_predictions(user_id,request_id,response) values(p_user,r.id,payload) returning id into fid;
  update public.sandbox_forecast_groups set prediction_id=fid where request_id=r.id;
  update public.sandbox_forecast_requests set state='SUCCEEDED',lease_until=null,error_code=null where id=r.id;
  update private.sandbox_forecast_control set active_request=null,active_attempt=null,lease_until=null where singleton;
  return jsonb_build_object('state','SUCCEEDED','prediction_id',fid);
 end if;
 raise exception 'unknown operation' using errcode='22023';
end $$;
revoke all on function public.app_sandbox_forecast(uuid,text,jsonb) from public,anon,authenticated;
grant execute on function public.app_sandbox_forecast(uuid,text,jsonb) to service_role;
commit;
