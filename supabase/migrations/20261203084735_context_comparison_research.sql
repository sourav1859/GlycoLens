begin;

-- Additive research comparison; existing v1/v2/v3 results and constraints stay intact.
create table private.context_comparison_control (
 singleton boolean primary key default true check(singleton),
 enabled boolean not null default false, epoch uuid not null default gen_random_uuid(),
 allowed_users uuid[] not null default '{}', check(cardinality(allowed_users)<=2)
);
insert into private.context_comparison_control(singleton) values(true);
alter table private.context_comparison_control enable row level security;
revoke all on private.context_comparison_control from public,anon,authenticated;
grant select,update on private.context_comparison_control to service_role;

create table public.context_comparison_requests (
 id uuid primary key default gen_random_uuid(), user_id uuid not null references public.users(id) on delete cascade,
 source_session_id uuid not null, idempotency_key uuid not null, digest text not null check(digest ~ '^[a-f0-9]{64}$'),
 epoch uuid not null, review jsonb not null check(jsonb_typeof(review)='object'),
 created_at timestamptz not null default now(),
 state text not null default 'READY' check(state in ('READY','RUNNING','SUCCEEDED','PARTIAL','FAILED','INVALIDATED')),
 unique(user_id,id),unique(user_id,idempotency_key),
 foreign key(user_id,source_session_id) references public.source_sessions(user_id,id),
 check(octet_length(review::text)<=262144)
);
create table public.context_comparison_groups (
 id uuid primary key default gen_random_uuid(),user_id uuid not null,request_id uuid not null,
 ordinal integer not null check(ordinal between 0 and 9),input jsonb not null,
 unique(user_id,request_id,id),unique(request_id,ordinal),
 foreign key(user_id,request_id) references public.context_comparison_requests(user_id,id) on delete cascade,
 check(octet_length(input::text)<=262144)
);
create table public.context_comparison_inputs (
 id uuid primary key default gen_random_uuid(),user_id uuid not null,request_id uuid not null,
 digest text not null check(digest ~ '^[a-f0-9]{64}$'),payload jsonb not null,
 unique(user_id,request_id,id),unique(request_id,digest),
 foreign key(user_id,request_id) references public.context_comparison_requests(user_id,id) on delete cascade,
 check(jsonb_typeof(payload)='object' and octet_length(payload::text)<=262144)
);
create table public.context_comparison_variants (
 id uuid primary key default gen_random_uuid(),user_id uuid not null,request_id uuid not null,input_id uuid,
 variant_key text not null check(variant_key ~ '^[a-f0-9]{64}$'),definition jsonb not null,
 state text not null check(state in ('BLOCKED','READY','RUNNING','SUCCEEDED','FAILED_RETRYABLE','FAILED_FINAL','INVALIDATED')),
 attempt uuid,attempt_count integer not null default 0 check(attempt_count between 0 and 5),
 lease_until timestamptz,error_code text,response jsonb,
 unique(user_id,request_id,id),unique(request_id,variant_key),
 foreign key(user_id,request_id) references public.context_comparison_requests(user_id,id) on delete cascade,
 foreign key(user_id,request_id,input_id) references public.context_comparison_inputs(user_id,request_id,id),
 check(jsonb_typeof(definition)='object' and octet_length(definition::text)<=16384),
 check(response is null or (jsonb_typeof(response)='object' and octet_length(response::text)<=65536)),
 check((state='SUCCEEDED')=(response is not null)),
 check((state='BLOCKED')=(input_id is null))
);
create table public.context_comparison_group_variants (
 id uuid primary key default gen_random_uuid(),user_id uuid not null,request_id uuid not null,group_id uuid not null,variant_id uuid not null,
 unique(group_id,variant_id),
 foreign key(user_id,request_id,group_id) references public.context_comparison_groups(user_id,request_id,id) on delete cascade,
 foreign key(user_id,request_id,variant_id) references public.context_comparison_variants(user_id,request_id,id) on delete cascade
);
create index context_comparison_history on public.context_comparison_requests(user_id,created_at desc,id);
create index context_comparison_work on public.context_comparison_variants(request_id,state);

do $$ declare t text; begin
 foreach t in array array['context_comparison_requests','context_comparison_groups','context_comparison_inputs','context_comparison_variants','context_comparison_group_variants'] loop
  execute format('alter table public.%I enable row level security',t);
  execute format('revoke all on public.%I from public,anon,authenticated',t);
  execute format('grant select on public.%I to authenticated',t);
  execute format('grant select,insert,update,delete on public.%I to service_role',t);
  execute format('create policy owned_active on public.%I for select to authenticated using(user_id=(select auth.uid()) and (select private.session_is_active()))',t);
 end loop;
end $$;

create function private.context_comparison_immutable() returns trigger
language plpgsql security invoker set search_path='' as $$
begin
 if tg_table_name in ('context_comparison_groups','context_comparison_inputs','context_comparison_group_variants')
 or (tg_table_name='context_comparison_requests' and (to_jsonb(new)-'state') is distinct from (to_jsonb(old)-'state'))
 or (tg_table_name='context_comparison_variants' and (
  (to_jsonb(new)-array['state','attempt','attempt_count','lease_until','error_code','response']) is distinct from
  (to_jsonb(old)-array['state','attempt','attempt_count','lease_until','error_code','response']) or old.response is not null))
 then raise exception 'immutable comparison' using errcode='22023'; end if;
 return new;
end $$;
revoke all on function private.context_comparison_immutable() from public,anon,authenticated;
do $$ declare t text; begin
 foreach t in array array['context_comparison_requests','context_comparison_groups','context_comparison_inputs','context_comparison_variants','context_comparison_group_variants'] loop
  execute format('create trigger immutable_comparison before update on public.%I for each row execute function private.context_comparison_immutable()',t);
 end loop;
end $$;

create function public.app_set_context_comparison_control(p_enabled boolean,p_users uuid[]) returns jsonb
language plpgsql security invoker set search_path='' as $$
begin
 if p_users is null or array_position(p_users,null) is not null or cardinality(p_users)>2 or (p_enabled and cardinality(p_users)=0) then
  raise exception 'invalid pilot scope' using errcode='22023'; end if;
 update private.context_comparison_control set enabled=p_enabled,allowed_users=p_users,epoch=gen_random_uuid() where singleton;
 return jsonb_build_object('enabled',p_enabled,'owner_count',cardinality(p_users));
end $$;
revoke all on function public.app_set_context_comparison_control(boolean,uuid[]) from public,anon,authenticated;
grant execute on function public.app_set_context_comparison_control(boolean,uuid[]) to service_role;

-- Count pending comparison reservations in the same budget used by legacy writes.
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
 pending:=pending+(select count(*)*4194304 from public.context_comparison_requests where state in ('READY','RUNNING'));
 if p_additional is null or p_additional<0 or retained+pending+p_additional+100000000>400000000 then
  raise exception 'development storage reserve exceeded' using errcode='PT429'; end if;
end $$;

create function private.refresh_context_comparison(p_request uuid) returns void
language sql security invoker set search_path='' as $$
 update public.context_comparison_requests r set state=(select case
  when bool_or(v.state='RUNNING') then 'RUNNING'
  when bool_or(v.state in ('READY','FAILED_RETRYABLE')) then 'READY'
  when bool_and(v.state='SUCCEEDED') then 'SUCCEEDED'
  when bool_or(v.state='SUCCEEDED') then 'PARTIAL' else 'FAILED' end
 from public.context_comparison_variants v where v.request_id=r.id)
 where r.id=p_request and r.state<>'INVALIDATED';
$$;
revoke all on function private.refresh_context_comparison(uuid) from public,anon,authenticated;
grant execute on function private.refresh_context_comparison(uuid) to service_role;

create function private.comparison_source_current(p_review jsonb,p_user uuid) returns boolean
language plpgsql security invoker set search_path='' as $$
declare g jsonb; meal jsonb; s public.source_sessions; m public.meals;
begin
 select * into s from public.source_sessions where id=(p_review->'source'->>'id')::uuid and user_id=p_user;
 if not found or jsonb_build_object('id',s.id,'mode',s.mode,'clock_at',s.clock_at,'metadata',s.metadata)->'metadata'
  is distinct from p_review->'source'->'metadata' or s.clock_at is distinct from (p_review->'source'->>'clock_at')::timestamptz then return false; end if;
 for g in select value from jsonb_array_elements(p_review->'groups') loop
  for meal in select value from jsonb_array_elements(g->'meals') loop
   select * into m from public.meals where id=(meal->>'id')::uuid and user_id=p_user;
   if not found or m.state='cancelled' or m.revision is distinct from (meal->>'revision')::integer
    or m.workspace is distinct from meal->>'workspace' then return false; end if;
  end loop;
 end loop;
 return true;
end $$;
revoke all on function private.comparison_source_current(jsonb,uuid) from public,anon,authenticated;
grant execute on function private.comparison_source_current(jsonb,uuid) to service_role;

create function public.app_context_comparison(p_user uuid,p_op text,p_value jsonb default '{}') returns jsonb
language plpgsql security invoker set search_path='' as $$
declare ctl private.context_comparison_control; shared private.sandbox_forecast_control;
 r public.context_comparison_requests; v public.context_comparison_variants;
 review jsonb:=p_value->'value'->'review'; item jsonb; g jsonb; point jsonb;
 iid uuid; gid uuid; vid uuid; rid uuid:=(p_value->>'request_id')::uuid;
 key text; n integer; amount integer; work jsonb; check_review jsonb;
begin
 if not private.dexcom_session(p_user,(p_value->>'session_id')::uuid) then
  raise exception 'active session required' using errcode='PT401'; end if;
 perform pg_advisory_xact_lock(hashtextextended('comparison-owner-'||p_user::text,0));
 select * into strict shared from private.sandbox_forecast_control where singleton for update;
 select * into strict ctl from private.context_comparison_control where singleton for update;
 if p_op='fail' then
  select * into v from public.context_comparison_variants where user_id=p_user and request_id=rid and id=(p_value->>'variant_id')::uuid;
  if not found then raise exception 'not found' using errcode='P0002'; end if;
  update public.context_comparison_variants set state=case when coalesce((p_value->>'final')::boolean,false) or attempt_count>=5 then 'FAILED_FINAL' else 'FAILED_RETRYABLE' end,
   error_code='MODEL_EXECUTION_FAILED',lease_until=null where user_id=p_user and request_id=rid and id=(p_value->>'variant_id')::uuid
   and state='RUNNING' and attempt=(p_value->>'attempt')::uuid;
  update private.sandbox_forecast_control set active_request=null,active_attempt=null,lease_until=null where singleton
   and active_request=(p_value->>'variant_id')::uuid and active_attempt=(p_value->>'attempt')::uuid;
  perform private.refresh_context_comparison(rid);
  return jsonb_build_object('saved',true);
 end if;
 if p_op='invalidate' then
  update public.context_comparison_requests set state='INVALIDATED' where user_id=p_user and id=rid;
  if not found then raise exception 'not found' using errcode='P0002'; end if;
  update public.context_comparison_variants set state='INVALIDATED',lease_until=null where user_id=p_user and request_id=rid
   and state in ('READY','RUNNING','FAILED_RETRYABLE');
  return jsonb_build_object('invalidated',true);
 end if;
 if not ctl.enabled or not (p_user=any(ctl.allowed_users)) then
  raise exception 'comparison execution unavailable' using errcode='PT403'; end if;
 if p_op='create' then
  select * into r from public.context_comparison_requests where user_id=p_user and idempotency_key=(p_value->>'key')::uuid;
  if found then
   if r.digest is distinct from p_value->'value'->>'digest' then raise exception 'idempotency conflict' using errcode='PT409'; end if;
   return jsonb_build_object('request_id',r.id,'reused',true);
  end if;
  if review->>'schema_version' is distinct from 'context-comparison-1' or jsonb_typeof(review->'groups') is distinct from 'array'
   or jsonb_typeof(review->'variants') is distinct from 'array'
   or jsonb_array_length(review->'groups') not between 1 and 10 or jsonb_array_length(review->'variants') not between 1 and 80
   or octet_length(review::text)>4194304 or coalesce(p_value->'value'->>'digest','') !~ '^[a-f0-9]{64}$'
   or not private.comparison_source_current(review,p_user) then raise exception 'invalid/stale review' using errcode='PT409'; end if;
  select count(*) into amount from jsonb_array_elements(review->'variants') x where x->>'reason' is null;
  if amount not between 1 and 8 or (select count(*) from public.context_comparison_requests where user_id=p_user)>=10 then
   raise exception 'comparison count limit' using errcode='PT429'; end if;
  perform private.check_meal_forecast_capacity(4194304);
  insert into public.context_comparison_requests(user_id,source_session_id,idempotency_key,digest,epoch,review)
   values(p_user,(review->'source'->>'id')::uuid,(p_value->>'key')::uuid,p_value->'value'->>'digest',ctl.epoch,review-array['groups','variants']) returning * into r;
  for item in select value from jsonb_array_elements(review->'variants') loop
   iid:=null;
   if item->>'reason' is null then
    if item->'input'->>'schema_version' is distinct from 'forecast-input-1' then raise exception 'invalid input schema' using errcode='22023'; end if;
    insert into public.context_comparison_inputs(user_id,request_id,digest,payload) values(p_user,r.id,item->>'key',item->'input') returning id into iid;
   end if;
   insert into public.context_comparison_variants(user_id,request_id,input_id,variant_key,definition,state,error_code)
    values(p_user,r.id,iid,item->>'key',item-'input',case when iid is null then 'BLOCKED' else 'READY' end,item->>'reason');
  end loop;
  for g in select value from jsonb_array_elements(review->'groups') loop
   insert into public.context_comparison_groups(user_id,request_id,ordinal,input) values(p_user,r.id,(g->>'ordinal')::integer,g-'variant_keys') returning id into gid;
   for key in select jsonb_array_elements_text(g->'variant_keys') loop
    select id into strict vid from public.context_comparison_variants where request_id=r.id and variant_key=key;
    insert into public.context_comparison_group_variants(user_id,request_id,group_id,variant_id) values(p_user,r.id,gid,vid);
   end loop;
  end loop;
  return jsonb_build_object('request_id',r.id,'reused',false);
 end if;
 select * into r from public.context_comparison_requests where id=rid and user_id=p_user for update;
 if not found then raise exception 'not found' using errcode='P0002'; end if;
 if r.epoch<>ctl.epoch or r.state='INVALIDATED' then raise exception 'review invalidated' using errcode='PT409'; end if;
 check_review:=r.review||jsonb_build_object('groups',(select jsonb_agg(input) from public.context_comparison_groups where request_id=r.id));
 if not private.comparison_source_current(check_review,p_user) then raise exception 'source/meal changed' using errcode='PT409'; end if;
 if p_op='claim' then
  if shared.active_request is not null and shared.lease_until>now() then return jsonb_build_object('claimed',false); end if;
  if exists(select 1 from public.forecast_request_groups where state='RUNNING' and lease_until>now()) then return jsonb_build_object('claimed',false); end if;
  update public.context_comparison_variants set state='FAILED_FINAL',error_code='ATTEMPT_LIMIT',lease_until=null
   where request_id=r.id and state='RUNNING' and lease_until<=now() and attempt_count>=5;
  select * into v from public.context_comparison_variants where request_id=r.id and attempt_count<5
   and (state in ('READY','FAILED_RETRYABLE') or (state='RUNNING' and lease_until<=now())) order by id limit 1 for update;
  if not found then perform private.refresh_context_comparison(r.id); return jsonb_build_object('claimed',false); end if;
  perform private.check_meal_forecast_capacity(0);
  update public.context_comparison_variants set state='RUNNING',attempt=(p_value->>'attempt')::uuid,attempt_count=attempt_count+1,
   lease_until=now()+interval '300 seconds',error_code=null where id=v.id;
  update private.sandbox_forecast_control set active_request=v.id,active_attempt=(p_value->>'attempt')::uuid,lease_until=now()+interval '300 seconds' where singleton;
  update public.context_comparison_requests set state='RUNNING' where id=r.id;
  select payload into work from public.context_comparison_inputs where id=v.input_id and user_id=p_user;
  return jsonb_build_object('claimed',true,'variant_id',v.id,'variant',v.definition||jsonb_build_object('input',work));
 elsif p_op='finish' then
  select * into v from public.context_comparison_variants where request_id=r.id and id=(p_value->>'variant_id')::uuid and user_id=p_user for update;
  if not found or v.state<>'RUNNING' or v.attempt is distinct from (p_value->>'attempt')::uuid or v.lease_until<=now()
   or shared.active_request is distinct from v.id or shared.active_attempt is distinct from v.attempt then raise exception 'stale attempt' using errcode='PT409'; end if;
  work:=p_value->'response';
  if work->>'schema_version' is distinct from 'context-comparison-1' or work->'model_identity' is distinct from v.definition->'identity'
   or work->>'context' is distinct from v.definition->>'context' or work->>'origin' is distinct from v.definition->>'origin'
   or work->>'accuracy_status' is distinct from 'NO_MATCHED_OUTCOME' or work->>'unit' is distinct from 'mg/dL'
   or work->'meal_inputs_used' is distinct from v.definition->'meal_inputs_used'
   or work->>'context_configuration' is distinct from v.definition->>'context_configuration'
   or work->>'interval_kind' is distinct from v.definition->'identity'->>'interval_kind'
   or work->'history' is distinct from (select payload->'history' from public.context_comparison_inputs where id=v.input_id)
   or jsonb_typeof(work->'forecast') is distinct from 'array' or coalesce(jsonb_array_length(work->'forecast'),0)<>24 then
   raise exception 'invalid response identity' using errcode='22023'; end if;
  n:=0;
  for point in select value from jsonb_array_elements(work->'forecast') loop
   n:=n+1;
   if (point->>'minute')::integer is distinct from n*5 or jsonb_typeof(point->'q50_mg_dl') is distinct from 'number'
    or jsonb_typeof(point->'q10_mg_dl') is distinct from 'number' or jsonb_typeof(point->'q90_mg_dl') is distinct from 'number'
    or not (point->>'q50_mg_dl')::numeric between 0.000001 and 1000
    or (point->>'q10_mg_dl')::numeric>(point->>'q50_mg_dl')::numeric
    or (point->>'q50_mg_dl')::numeric>(point->>'q90_mg_dl')::numeric then raise exception 'invalid output point' using errcode='22023'; end if;
  end loop;
  update public.context_comparison_variants set state='SUCCEEDED',response=work,lease_until=null where id=v.id;
  update private.sandbox_forecast_control set active_request=null,active_attempt=null,lease_until=null where singleton;
  perform private.refresh_context_comparison(r.id);
  return jsonb_build_object('saved',true);
 end if;
 raise exception 'unknown comparison operation' using errcode='22023';
end $$;
revoke all on function public.app_context_comparison(uuid,text,jsonb) from public,anon,authenticated;
grant execute on function public.app_context_comparison(uuid,text,jsonb) to service_role;

commit;
