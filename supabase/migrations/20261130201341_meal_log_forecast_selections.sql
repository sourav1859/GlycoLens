-- Additive owned research requests. Legacy meal contracts and catalog stay intact.
begin;
create table public.forecast_requests (
  id uuid primary key default gen_random_uuid(),
  user_id uuid not null references public.users(id) on delete cascade,
  idempotency_key uuid not null, payload_hash text not null,
  selection jsonb not null, timezone text not null,
  created_at timestamptz not null default now(),
  unique(user_id,id), unique(user_id,idempotency_key),
  check(jsonb_typeof(selection)='object')
);
create table public.forecast_request_groups (
  id uuid primary key default gen_random_uuid(),
  user_id uuid not null references public.users(id) on delete cascade,
  request_id uuid not null,
  ordinal integer not null check(ordinal between 0 and 9),
  origin timestamptz not null, source_session_id uuid not null,
  input jsonb not null,
  state text not null default 'READY' check(state in ('READY','RUNNING','SUCCEEDED','FAILED_RETRYABLE','FAILED_FINAL','STALE_REVIEW_REQUIRED')),
  attempt uuid, lease_until timestamptz, attempt_count integer not null default 0,
  error_code text, forecast_id uuid references public.forecasts(id) on delete set null,
  unique(user_id,id), unique(request_id,ordinal),
  foreign key(user_id,request_id) references public.forecast_requests(user_id,id) on delete cascade,
  foreign key(user_id,source_session_id) references public.source_sessions(user_id,id)
);
create table public.forecast_request_meals (
  id uuid primary key default gen_random_uuid(),
  user_id uuid not null references public.users(id) on delete cascade,
  request_id uuid not null, group_id uuid not null,
  meal_id uuid not null, revision integer not null,
  snapshot jsonb not null,
  unique(request_id,meal_id),
  foreign key(user_id,request_id) references public.forecast_requests(user_id,id) on delete cascade,
  foreign key(user_id,group_id) references public.forecast_request_groups(user_id,id) on delete cascade,
  foreign key(meal_id,revision) references public.meal_revisions(meal_id,revision)
);
alter table public.forecasts add column request_group_id uuid unique,
  add constraint forecast_group_owner foreign key(user_id,request_group_id) references public.forecast_request_groups(user_id,id) on delete cascade,
  add constraint forecast_group_anchor check(request_group_id is null or (meal_id is null and meal_revision is null and source_session_id is not null));
create index forecast_request_owner_time on public.forecast_requests(user_id,created_at desc,id);
create index forecast_request_group_owner on public.forecast_request_groups(user_id,request_id);
create index forecast_request_meal_owner on public.forecast_request_meals(user_id,meal_id);
do $$ declare t text; begin
  foreach t in array array['forecast_requests','forecast_request_groups','forecast_request_meals'] loop
    execute format('alter table public.%I enable row level security',t);
    execute format('revoke all on public.%I from public,anon,authenticated',t);
    execute format('grant select on public.%I to authenticated',t);
    execute format('grant all on public.%I to service_role',t);
    execute format('create policy owner_read on public.%I for select to authenticated using ((select auth.uid())=user_id)',t);
    execute format('create policy active_session_gate on public.%I as restrictive for all to authenticated using ((select private.session_is_active()))',t);
  end loop;
end $$;

create function public.app_prepare_forecast_request(p_user uuid,p_key uuid,p_value jsonb)
returns jsonb language plpgsql security invoker set search_path='' as $$
declare r public.forecast_requests; g jsonb; ms jsonb; m public.meals; src public.source_sessions;
  gid uuid; o timestamptz; n text; amount numeric; claimed jsonb; point jsonb; count_history integer;
  h text:=encode(sha256(convert_to(p_value::text,'UTF8')),'hex');
  selected uuid[]; attached uuid[];
begin
  if p_key is null or p_value->>'selection_schema_version' is distinct from '1.0'
    or p_value->>'execution_workspace' is distinct from 'simulation'
    or coalesce(p_value->'selection'->>'mode','') not in ('combined_meal','independent')
    or coalesce(p_value->'selection'->>'model_key','') not in ('chronos','lightgbm')
    or coalesce(p_value->'selection'->>'source_policy','') not in ('original_simulation','virtual_scenario')
    or octet_length(p_value::text)>1100000
    or jsonb_array_length(p_value->'selection'->'meals') not between 1 and 50
    or jsonb_array_length(p_value->'groups') not between 1 and 10 then
    raise exception 'invalid selection' using errcode='22023';
  end if;
  perform pg_advisory_xact_lock(hashtextextended('gl23-storage-budget',0));
  perform pg_advisory_xact_lock(hashtextextended(p_user::text||p_key::text,0));
  select * into r from public.forecast_requests where user_id=p_user and idempotency_key=p_key;
  if found then
    if r.payload_hash is distinct from h then raise exception 'request changed' using errcode='23505'; end if;
    return jsonb_build_object('request_id',r.id,'reused',true);
  end if;
  if (select coalesce(sum(pg_total_relation_size(c.oid)),0) from pg_class c join pg_namespace n on n.oid=c.relnamespace where n.nspname not in ('pg_catalog','information_schema') and c.relkind in ('r','m'))+2*octet_length(p_value::text)+100000000>400000000 then
    raise exception 'retained storage budget reached' using errcode='PT429'; end if;
  select * into strict src from public.source_sessions where user_id=p_user and id=(p_value->'selection'->>'execution_source_id')::uuid for share;
  if (select timezone from public.user_preferences where user_id=p_user) is distinct from p_value->>'timezone' then
    raise exception 'timezone changed' using errcode='23505'; end if;
  select array_agg((value->>'meal_id')::uuid order by value->>'meal_id') into selected from jsonb_array_elements(p_value->'selection'->'meals');
  if cardinality(selected)<>(select count(distinct x) from unnest(selected) x) then raise exception 'duplicate meals' using errcode='22023'; end if;
  -- Lock in one stable order to serialize edits without multi-group lock inversion.
  perform id from public.meals where user_id=p_user and id=any(selected) order by id for update;
  insert into public.forecast_requests(user_id,idempotency_key,payload_hash,selection,timezone)
    values(p_user,p_key,h,p_value->'selection',p_value->>'timezone') returning * into r;
  for g in select value from jsonb_array_elements(p_value->'groups') loop
    o:=(g->>'origin')::timestamptz;
    if o>src.clock_at or o>(src.metadata->>'inference_context_end')::timestamptz
      or extract(epoch from o)%300<>0
      or g->'input'->'source_metadata' is distinct from src.metadata
      or g->'input'->>'source_session_id' is distinct from src.id::text
      or (g->'input'->'meal'->>'recorded_at')::timestamptz is distinct from o then
      raise exception 'source or origin differs' using errcode='22023'; end if;
    if p_value->'selection'->>'mode'='independent' and jsonb_array_length(g->'input'->'meals')<>1 then raise exception 'invalid independent group' using errcode='22023'; end if;
    if p_value->'selection'->>'mode'='combined_meal' and (jsonb_array_length(p_value->'groups')<>1 or p_value->'selection'->>'confirmed_combined' is distinct from 'true') then raise exception 'review required' using errcode='22023'; end if;
    gid:=gen_random_uuid();
    insert into public.forecast_request_groups(id,user_id,request_id,ordinal,origin,source_session_id,input)
      values(gid,p_user,r.id,(g->>'ordinal')::integer,o,src.id,g->'input');
    for ms in select value from jsonb_array_elements(g->'input'->'meals') loop
      select * into strict m from public.meals where user_id=p_user and id=(ms->>'id')::uuid;
      if m.state='cancelled' or m.revision<>(ms->>'revision')::integer or not (to_jsonb(m) @> ms)
        or m.workspace is distinct from p_value->'selection'->>'input_workspace'
        or not exists(select 1 from jsonb_array_elements(p_value->'selection'->'meals') v where v->>'meal_id'=m.id::text and (v->>'expected_revision')::integer=m.revision)
        or (p_value->'selection'->>'source_policy'='virtual_scenario' and m.workspace<>'personal')
        or (p_value->'selection'->>'source_policy'='original_simulation' and (m.workspace<>'simulation' or m.source_session_id<>src.id or (case when m.state='logged' then m.consumed_at else m.recorded_at end) is distinct from o))
        then raise exception 'meal changed or scope differs' using errcode='23505'; end if;
      insert into public.forecast_request_meals(user_id,request_id,group_id,meal_id,revision,snapshot) values(p_user,r.id,gid,m.id,m.revision,ms);
    end loop;
    foreach n in array array['calories','carbs_g','protein_g','fat_g','fiber_g'] loop
      select case when count(*) filter(where snapshot->>n is null)>0 then null else sum((snapshot->>n)::numeric) end into amount from public.forecast_request_meals where group_id=gid;
      if (g->'input'->'meal'->>n)::numeric is distinct from amount then raise exception 'aggregate differs' using errcode='22023'; end if;
    end loop;
    count_history:=case when p_value->'selection'->>'model_key'='lightgbm' then 288 else 24 end;
    if jsonb_array_length(g->'input'->'history')<>count_history or (select count(distinct (value->>'recorded_at')::timestamptz) from jsonb_array_elements(g->'input'->'history'))<>count_history
      or (g->'input'->'model_identity'->>'history_samples')::integer<>count_history
      or g->'input'->'model_identity'->>'model_key' is distinct from p_value->'selection'->>'model_key' then raise exception 'invalid history or model' using errcode='22023'; end if;
    if count_history=288 and (src.metadata->>'scenario' is distinct from 'lightgbm_warmup_48h_v1' or g->'input'->'model_identity'->>'feature_version' is distinct from 'metabonet_tabular_v1') then raise exception 'invalid native source' using errcode='22023'; end if;
    for point in select value from jsonb_array_elements(g->'input'->'history') loop
      if (point->>'recorded_at')::timestamptz not between o-(count_history-1)*interval '5 minutes' and o
        or extract(epoch from (o-(point->>'recorded_at')::timestamptz))%300<>0
        or point->>'source' is distinct from 'simulation'
        or (point->>'glucose_mg_dl')::numeric not between 20 and 600
        or not exists(select 1 from public.cgm_readings c where c.user_id=p_user and c.source_session_id=src.id and c.source='simulation' and c.recorded_at=(point->>'recorded_at')::timestamptz and c.glucose_mg_dl=(point->>'glucose_mg_dl')::numeric)
        then raise exception 'unverified glucose' using errcode='22023'; end if;
    end loop;
    for point in select value from jsonb_array_elements(g->'input'->'insulin') loop
      if (point->>'recorded_at')::timestamptz>o or not exists(select 1 from public.insulin_events e where e.user_id=p_user and e.source_session_id=src.id and e.recorded_at=(point->>'recorded_at')::timestamptz and e.units=(point->>'units')::numeric and e.event_type=point->>'event_type' and e.source='simulation' and e.source_unit is not distinct from point->>'source_unit' and e.insulin_kind is not distinct from point->>'insulin_kind') then raise exception 'unverified insulin' using errcode='22023'; end if;
    end loop;
  end loop;
  select array_agg(meal_id order by meal_id::text) into attached from public.forecast_request_meals where request_id=r.id;
  if selected is distinct from attached then raise exception 'membership differs' using errcode='22023'; end if;
  return jsonb_build_object('request_id',r.id,'reused',false);
end $$;

create function public.app_claim_forecast_group(p_user uuid,p_request uuid,p_group uuid,p_attempt uuid)
returns jsonb language plpgsql security invoker set search_path='' as $$
declare g public.forecast_request_groups;
begin
  select * into strict g from public.forecast_request_groups where id=p_group and request_id=p_request and user_id=p_user for update;
  if g.state='SUCCEEDED' then return jsonb_build_object('forecast_id',g.forecast_id); end if;
  if p_attempt is null or g.state in ('FAILED_FINAL','STALE_REVIEW_REQUIRED') or g.attempt_count>=5 then raise exception 'review required' using errcode='23505'; end if;
  if g.state='RUNNING' and g.lease_until>now() then raise exception 'group busy' using errcode='PT429'; end if;
  update public.forecast_request_groups set state='RUNNING',attempt=p_attempt,attempt_count=attempt_count+1,lease_until=now()+interval '5 minutes',error_code=null where id=g.id returning * into g;
  return to_jsonb(g);
end $$;

create function public.app_finish_forecast_group(p_user uuid,p_group uuid,p_attempt uuid,p_response jsonb,p_error text)
returns jsonb language plpgsql security invoker set search_path='' as $$
declare g public.forecast_request_groups; fid uuid; point jsonb; step integer:=0; ident jsonb; context text;
begin
  select * into strict g from public.forecast_request_groups where id=p_group and user_id=p_user for update;
  if g.state='SUCCEEDED' then return jsonb_build_object('forecast_id',g.forecast_id,'reused',true); end if;
  if g.state='STALE_REVIEW_REQUIRED' then return jsonb_build_object('state',g.state); end if;
  if g.state<>'RUNNING' or g.attempt is distinct from p_attempt or g.lease_until<now() then raise exception 'attempt changed' using errcode='23505'; end if;
  if p_error is not null then
    if p_error not in ('FAILED_RETRYABLE','FAILED_FINAL') then raise exception 'invalid error' using errcode='22023'; end if;
    update public.forecast_request_groups set state=p_error,error_code=p_error,lease_until=null where id=g.id;
    return jsonb_build_object('state',p_error);
  end if;
  perform m.id from public.meals m join public.forecast_request_meals rm on rm.meal_id=m.id where rm.group_id=g.id order by m.id for update of m;
  if exists(select 1 from public.forecast_request_meals rm join public.meals m on m.id=rm.meal_id where rm.group_id=g.id and (m.user_id<>p_user or m.revision<>rm.revision or m.state='cancelled')) then
    update public.forecast_request_groups set state='STALE_REVIEW_REQUIRED',error_code='STALE_REVISION',lease_until=null where id=g.id;
    return jsonb_build_object('state','STALE_REVIEW_REQUIRED');
  end if;
  ident:=g.input->'model_identity';
  context:=case when ident->>'model_key'='lightgbm' then 'cgm_insulin_carbohydrates' else 'cgm_insulin_nutrition' end;
  if p_response is null or p_response->'provenance' is distinct from ident
    or p_response->>'model_id' is distinct from ident->>'model_id'
    or p_response->>'model_version' is distinct from ident->>'model_version'
    or p_response->>'data_mode' is distinct from 'simulated'
    or p_response->>'context_configuration' is distinct from context
    or jsonb_array_length(p_response->'forecast') is distinct from 24 then raise exception 'invalid model response' using errcode='22023'; end if;
  insert into public.forecasts(user_id,request_group_id,model_id,model_version,context_config,horizon_minutes,quantiles_json,forecast_origin,source_session_id,idempotency_key,context_provenance,input_snapshot)
    values(p_user,g.id,ident->>'model_id',ident->>'model_version',context,120,'[0.1,0.5,0.9]',g.origin,g.source_session_id,g.id,ident,g.input||jsonb_build_object('response',p_response,'input_kind','selection_group')) returning id into fid;
  for point in select value from jsonb_array_elements(p_response->'forecast') loop
    step:=step+1;
    if (point->>'minute')::integer is distinct from step*5 then raise exception 'invalid result grid' using errcode='22023'; end if;
    insert into public.forecast_points(forecast_id,forecast_at,q10,q50,q90) values(fid,g.origin+step*interval '5 minutes',(point->>'q10_mg_dl')::numeric,(point->>'q50_mg_dl')::numeric,(point->>'q90_mg_dl')::numeric);
  end loop;
  update public.forecast_request_groups set state='SUCCEEDED',forecast_id=fid,lease_until=null,error_code=null where id=g.id;
  return jsonb_build_object('forecast_id',fid,'reused',false);
end $$;
revoke all on function public.app_prepare_forecast_request(uuid,uuid,jsonb) from public,anon,authenticated;
revoke all on function public.app_claim_forecast_group(uuid,uuid,uuid,uuid) from public,anon,authenticated;
revoke all on function public.app_finish_forecast_group(uuid,uuid,uuid,jsonb,text) from public,anon,authenticated;
grant execute on function public.app_prepare_forecast_request(uuid,uuid,jsonb) to service_role;
grant execute on function public.app_claim_forecast_group(uuid,uuid,uuid,uuid) to service_role;
grant execute on function public.app_finish_forecast_group(uuid,uuid,uuid,jsonb,text) to service_role;
commit;
