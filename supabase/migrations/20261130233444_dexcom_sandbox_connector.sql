-- Development-only Dexcom sandbox; no changes to legacy simulator contracts.
begin;
create table public.integration_connections (
 id uuid primary key default gen_random_uuid(), user_id uuid not null references public.users(id) on delete cascade,
 provider text not null default 'dexcom' check(provider='dexcom'),
 environment text not null default 'sandbox' check(environment='sandbox'),
 data_kind text not null default 'synthetic' check(data_kind='synthetic'),
 state text not null check(state in ('authorizing','pending','active','refreshing','reauth_required','disconnected')),
 generation uuid not null default gen_random_uuid(), client_identity text not null,
 provider_subject text, revision integer not null default 0,
 created_at timestamptz not null default now(), last_sync_at timestamptz, sync_started_at timestamptz,
 refresh_attempt uuid, refresh_lease_until timestamptz,
 unique(user_id,id)
);
create unique index dexcom_one_active on public.integration_connections(user_id)
 where state in ('active','refreshing','reauth_required');
create table private.dexcom_credentials (
 connection_id uuid primary key, user_id uuid not null, box jsonb not null,
 expires_at timestamptz not null, version integer not null default 1,
 foreign key(user_id,connection_id) references public.integration_connections(user_id,id) on delete cascade,
 check(octet_length(box::text)<32768)
);
create table private.dexcom_oauth (
 id uuid primary key default gen_random_uuid(),user_id uuid not null,connection_id uuid not null,
 app_session uuid not null, state_hash text not null unique, cookie_hash text not null,
 phase text not null default 'issued' check(phase in ('issued','exchanging','pending')),
 expires_at timestamptz not null default now()+interval '10 minutes',
 foreign key(user_id,connection_id) references public.integration_connections(user_id,id) on delete cascade
);
create table public.integration_sync_runs (
 id uuid primary key, user_id uuid not null,connection_id uuid not null,generation uuid not null,
 state text not null check(state in ('running','succeeded','failed')),
 started_at timestamptz not null default now(),lease_until timestamptz not null default now()+interval '120 seconds',
 finished_at timestamptz,error_code text,record_count integer not null default 0,
 foreign key(user_id,connection_id) references public.integration_connections(user_id,id) on delete cascade
);
create index dexcom_runs_owner on public.integration_sync_runs(user_id,connection_id,started_at desc);
create table public.integration_records (
 id uuid primary key default gen_random_uuid(),user_id uuid not null,connection_id uuid not null,
 kind text not null check(kind in ('egv','event')),provider_id uuid not null,
 recorded_at timestamptz not null,imported_at timestamptz not null default now(),
 first_seen_at timestamptz not null default now(),content_hash text not null,version integer not null,
 deleted boolean not null default false,raw jsonb not null,normalized jsonb not null,
 foreign key(user_id,connection_id) references public.integration_connections(user_id,id) on delete cascade,
 unique(connection_id,kind,provider_id,version),
 check(octet_length(raw::text)<8192 and octet_length(normalized::text)<4096)
);
create index dexcom_records_owner on public.integration_records(user_id,connection_id,recorded_at,imported_at);
create table public.glucose_context_snapshots (
 id uuid primary key default gen_random_uuid(),user_id uuid not null,connection_id uuid not null,
 digest text not null,created_at timestamptz not null default now(),review jsonb not null,
 foreign key(user_id,connection_id) references public.integration_connections(user_id,id) on delete cascade,
 unique(user_id,digest),check(octet_length(review::text)<500000)
);
do $$ declare t text; begin
 foreach t in array array['integration_connections','integration_sync_runs','integration_records','glucose_context_snapshots'] loop
  execute format('alter table public.%I enable row level security',t);
  execute format('revoke all on public.%I from public,anon,authenticated',t);
  execute format('grant select on public.%I to authenticated',t);
  execute format('grant all on public.%I to service_role',t);
  execute format('create policy owned_active on public.%I for select to authenticated using (user_id=(select auth.uid()) and (select private.session_is_active()))',t);
 end loop;
end $$;
alter table private.dexcom_credentials enable row level security;
alter table private.dexcom_oauth enable row level security;
revoke all on private.dexcom_credentials,private.dexcom_oauth from public,anon,authenticated;
grant all on private.dexcom_credentials,private.dexcom_oauth to service_role;

-- The server has already validated Auth; independently recheck the exact live
-- session for every sensitive transition, including callbacks without a user JWT.
-- Narrow private definer is necessary: service_role cannot read auth.sessions.
-- It returns only a boolean, has no dynamic SQL, and is executable by service_role only.
create function private.dexcom_session(p_user uuid,p_session uuid) returns boolean
language sql stable security definer set search_path='' as $$
 select exists(select 1 from auth.sessions s join auth.users u on u.id=s.user_id
 where s.user_id=p_user and s.id=p_session and (s.not_after is null or s.not_after>now())
 and not coalesce(u.is_anonymous,false) and (u.banned_until is null or u.banned_until<now()));
$$;
revoke all on function private.dexcom_session(uuid,uuid) from public,anon,authenticated;
grant execute on function private.dexcom_session(uuid,uuid) to service_role;

create function public.app_dexcom(p_user uuid,p_op text,p_value jsonb default '{}')
returns jsonb language plpgsql security invoker set search_path='' as $$
declare c public.integration_connections; o private.dexcom_oauth; k private.dexcom_credentials;
 r public.integration_sync_runs; item jsonb; previous public.integration_records; m public.meals;
 sid uuid:=(p_value->>'session_id')::uuid; cid uuid:=(p_value->>'connection_id')::uuid;
 rid uuid:=(p_value->>'run_id')::uuid; n integer:=0; snapshot uuid;
begin
 if p_op in ('cleanup','disable') then
  if p_op='disable' then
   update public.integration_connections set state='disconnected',generation=gen_random_uuid() where state<>'disconnected';
   delete from private.dexcom_oauth;
   update public.integration_sync_runs set state='failed',error_code='DISABLED',finished_at=now() where state='running';
  end if;
  update public.integration_connections set state='disconnected',generation=gen_random_uuid()
   where id in (select connection_id from private.dexcom_oauth where expires_at<=now()
    or not private.dexcom_session(user_id,app_session));
  delete from private.dexcom_credentials where connection_id in
   (select id from public.integration_connections where state='disconnected');
  delete from private.dexcom_oauth where expires_at<=now() or not private.dexcom_session(user_id,app_session);
  return '{}'::jsonb;
 end if;
 if p_op in ('callback_claim','callback_store') then
  select * into o from private.dexcom_oauth where state_hash=p_value->>'state_hash'
   and cookie_hash=p_value->>'cookie_hash' and expires_at>now() for update;
  if not found or not private.dexcom_session(o.user_id,o.app_session) then
   raise exception 'OAUTH_STATE_INVALID' using errcode='22023'; end if;
  select * into strict c from public.integration_connections where id=o.connection_id for update;
  if c.state not in ('authorizing','pending') then raise exception 'OAUTH_STATE_INVALID' using errcode='22023'; end if;
  if p_op='callback_claim' then
   if o.phase<>'issued' then raise exception 'OAUTH_STATE_INVALID' using errcode='22023'; end if;
   update private.dexcom_oauth set phase='exchanging',expires_at=now()+interval '60 seconds' where id=o.id;
   return jsonb_build_object('user_id',o.user_id,'connection_id',c.id);
  end if;
  if o.phase<>'exchanging' or c.state<>'authorizing' then raise exception 'OAUTH_STATE_INVALID' using errcode='22023'; end if;
  perform private.check_meal_forecast_capacity(65536);
  insert into private.dexcom_credentials(connection_id,user_id,box,expires_at)
   values(c.id,c.user_id,p_value->'box',(p_value->>'expires_at')::timestamptz);
  update private.dexcom_oauth set phase='pending',expires_at=now()+interval '120 seconds' where id=o.id;
  update public.integration_connections set state='pending' where id=c.id;
  return '{}'::jsonb;
 end if;
 if not private.dexcom_session(p_user,sid) then raise exception 'ACTIVE_SESSION_REQUIRED' using errcode='PT401'; end if;
 perform pg_advisory_xact_lock(hashtextextended('dexcom-owner-'||p_user::text,0));
 if p_op='begin' then
  if (select count(*) from private.dexcom_oauth where user_id=p_user)>=3 then
   raise exception 'CONNECT_LIMIT' using errcode='PT429'; end if;
  if (select count(distinct user_id) from public.integration_connections where state<>'disconnected' and user_id<>p_user)>=2 then
   raise exception 'PILOT_LIMIT' using errcode='PT429'; end if;
  perform private.check_meal_forecast_capacity(131072);
  insert into public.integration_connections(id,user_id,state,client_identity)
   values(cid,p_user,'authorizing',p_value->>'client_identity');
  insert into private.dexcom_oauth(user_id,connection_id,app_session,state_hash,cookie_hash)
   values(p_user,cid,sid,p_value->>'state_hash',p_value->>'cookie_hash');
  return jsonb_build_object('connection_id',cid);
 end if;
 if p_op in ('pending','complete') then
  select * into o from private.dexcom_oauth where user_id=p_user and app_session=sid
   and cookie_hash=p_value->>'cookie_hash' and phase='pending' and expires_at>now() for update;
  if not found then raise exception 'OAUTH_STATE_INVALID' using errcode='22023'; end if;
  cid:=o.connection_id;
 end if;
 select * into c from public.integration_connections where user_id=p_user and id=cid for update;
 if not found then raise exception 'SOURCE_NOT_FOUND' using errcode='P0002'; end if;
 select * into k from private.dexcom_credentials where connection_id=c.id;
 if p_op='pending' then
  if c.state<>'pending' then raise exception 'OAUTH_STATE_INVALID' using errcode='22023'; end if;
  return jsonb_build_object('connection',to_jsonb(c),'box',k.box,'expires_at',k.expires_at);
 elsif p_op='complete' then
  if c.state<>'pending' or k.expires_at<=now() or length(p_value->>'provider_subject') not between 1 and 256 then
   raise exception 'OAUTH_STATE_INVALID' using errcode='22023'; end if;
  update public.integration_connections set state='disconnected',generation=gen_random_uuid()
   where user_id=p_user and id<>c.id and state in ('active','refreshing','reauth_required');
  delete from private.dexcom_credentials where user_id=p_user and connection_id<>c.id;
  update public.integration_connections set state='active',provider_subject=p_value->>'provider_subject' where id=c.id;
  delete from private.dexcom_oauth where id=o.id;
  return jsonb_build_object('connection_id',c.id);
 elsif p_op='credentials' then
  if c.state not in ('active','refreshing') or k.box is null then raise exception 'REAUTH_REQUIRED' using errcode='22023'; end if;
  return jsonb_build_object('connection',to_jsonb(c),'box',k.box,'expires_at',k.expires_at);
 elsif p_op='refresh_claim' then
  if c.state='refreshing' then
   if c.refresh_lease_until<=now() then
    update public.integration_connections set state='reauth_required' where id=c.id;
    delete from private.dexcom_credentials where connection_id=c.id;
    return '{"reauth":true}'::jsonb;
   end if;
   return '{"busy":true}'::jsonb;
  end if;
  if c.state<>'active' or k.box is null then return '{"reauth":true}'::jsonb; end if;
  update public.integration_connections set state='refreshing',refresh_attempt=(p_value->>'attempt')::uuid,
   refresh_lease_until=now()+interval '30 seconds' where id=c.id;
  return jsonb_build_object('box',k.box,'generation',c.generation);
 elsif p_op='refresh_finish' then
  if c.state<>'refreshing' or c.refresh_attempt is distinct from (p_value->>'attempt')::uuid
   or c.generation is distinct from (p_value->>'generation')::uuid or c.refresh_lease_until<now() then
   raise exception 'STALE_CONNECTION' using errcode='23505'; end if;
  if p_value->>'error' is not null then
   update public.integration_connections set state='reauth_required' where id=c.id;
   delete from private.dexcom_credentials where connection_id=c.id;
  else
   update private.dexcom_credentials set box=p_value->'box',expires_at=(p_value->>'expires_at')::timestamptz,version=version+1 where connection_id=c.id;
   update public.integration_connections set state='active',refresh_attempt=null,refresh_lease_until=null where id=c.id;
  end if;
  return '{}'::jsonb;
 elsif p_op='disconnect' then
  update public.integration_connections set state='disconnected',generation=gen_random_uuid() where id=c.id;
  delete from private.dexcom_credentials where connection_id=c.id;
  delete from private.dexcom_oauth where connection_id=c.id;
  update public.integration_sync_runs set state='failed',error_code='DISCONNECTED',finished_at=now() where connection_id=c.id and state='running';
  return '{"disconnected":true,"imported_copies_retained":true}'::jsonb;
 elsif p_op='sync_claim' then
  select * into r from public.integration_sync_runs where id=rid and user_id=p_user;
  if found then return jsonb_build_object('reused',true,'run',to_jsonb(r)); end if;
  if c.state<>'active' then raise exception 'REAUTH_REQUIRED' using errcode='22023'; end if;
  if exists(select 1 from public.integration_sync_runs where connection_id=c.id and state='running' and lease_until>now())
   or c.sync_started_at>now()-interval '60 seconds' then raise exception 'SYNC_BUSY' using errcode='23505'; end if;
  if (select count(*) from public.integration_sync_runs where connection_id=c.id)>=100 then raise exception 'RUN_RETENTION_LIMIT' using errcode='PT429'; end if;
  perform private.check_meal_forecast_capacity(65536);
  update public.integration_sync_runs set state='failed',error_code='LEASE_EXPIRED',finished_at=now() where connection_id=c.id and state='running';
  insert into public.integration_sync_runs(id,user_id,connection_id,generation,state) values(rid,p_user,c.id,c.generation,'running') returning * into r;
  update public.integration_connections set sync_started_at=r.started_at where id=c.id;
  return jsonb_build_object('run',to_jsonb(r),'connection',to_jsonb(c));
 elsif p_op in ('sync_finish','sync_fail') then
  select * into strict r from public.integration_sync_runs where id=rid and user_id=p_user and connection_id=c.id for update;
  if r.state='succeeded' then return to_jsonb(r); end if;
  if r.state<>'running' or r.generation<>c.generation or c.state<>'active' or r.lease_until<now() then
   raise exception 'STALE_CONNECTION' using errcode='23505'; end if;
  if p_op='sync_fail' then
   update public.integration_sync_runs set state='failed',error_code='SYNC_FAILED',finished_at=now() where id=r.id returning * into r;
   return to_jsonb(r);
  end if;
  if p_value->>'provider_subject' is distinct from c.provider_subject or jsonb_typeof(p_value->'records') is distinct from 'array'
   or jsonb_array_length(p_value->'records')>1600 or octet_length(p_value::text)>2097152 then
   raise exception 'INVALID_PROVIDER_BATCH' using errcode='22023'; end if;
  perform private.check_meal_forecast_capacity(4*octet_length(p_value::text)::bigint+262144);
  for item in select value from jsonb_array_elements(p_value->'records') loop
   if (item->>'recorded_at')::timestamptz>r.started_at then raise exception 'FUTURE_SOURCE_TIME' using errcode='22023'; end if;
   select * into previous from public.integration_records where connection_id=c.id and kind=item->>'kind'
    and provider_id=(item->>'provider_id')::uuid order by version desc limit 1;
   if found and previous.recorded_at is distinct from (item->>'recorded_at')::timestamptz then
    raise exception 'IDENTITY_TIME_CONFLICT' using errcode='22023'; end if;
   if previous.content_hash is not distinct from item->>'content_hash' then continue; end if;
   if (select count(*) from public.integration_records where connection_id=c.id)>=3000 then
    raise exception 'RECORD_RETENTION_LIMIT' using errcode='PT429'; end if;
   insert into public.integration_records(user_id,connection_id,kind,provider_id,recorded_at,first_seen_at,content_hash,version,deleted,raw,normalized)
    values(p_user,c.id,item->>'kind',(item->>'provider_id')::uuid,(item->>'recorded_at')::timestamptz,
     coalesce(previous.first_seen_at,now()),item->>'content_hash',coalesce(previous.version,0)+1,(item->>'deleted')::boolean,item->'raw',item->'normalized');
   n:=n+1;
  end loop;
  update public.integration_connections set revision=revision+1,last_sync_at=r.started_at where id=c.id;
  update public.integration_sync_runs set state='succeeded',record_count=n,finished_at=now() where id=r.id returning * into r;
  return to_jsonb(r);
 elsif p_op='snapshot' then
  if c.state<>'active' or c.revision is distinct from (p_value->'review'->'source'->>'revision')::integer
   or c.generation::text is distinct from p_value->'review'->'source'->>'generation'
   or p_value->'review'->>'data_kind' is distinct from 'synthetic'
   or p_value->'review'->>'executable' is distinct from 'false'
   then raise exception 'STALE_REVIEW' using errcode='23505'; end if;
  if jsonb_typeof(p_value->'review'->'meals') is distinct from 'array' or coalesce(jsonb_array_length(p_value->'review'->'meals'),0) not between 1 and 50 then raise exception 'INVALID_MEALS' using errcode='22023'; end if;
  for item in select value from jsonb_array_elements(p_value->'review'->'meals') loop
   select * into strict m from public.meals where id=(item->>'id')::uuid and user_id=p_user for share;
   if m.revision<>(item->>'revision')::integer or m.state='cancelled' or not(to_jsonb(m) @> item) then
    raise exception 'STALE_REVIEW' using errcode='23505'; end if;
  end loop;
  select id into snapshot from public.glucose_context_snapshots where user_id=p_user and digest=p_value->>'digest';
  if snapshot is not null then return jsonb_build_object('snapshot_id',snapshot,'reused',true); end if;
  if (select count(*) from public.glucose_context_snapshots where user_id=p_user)>=20 then raise exception 'SNAPSHOT_LIMIT' using errcode='PT429'; end if;
  perform private.check_meal_forecast_capacity(4*octet_length(p_value::text)::bigint+65536);
  insert into public.glucose_context_snapshots(user_id,connection_id,digest,review)
   values(p_user,c.id,p_value->>'digest',p_value->'review') returning id into snapshot;
  return jsonb_build_object('snapshot_id',snapshot);
 end if;
 raise exception 'INVALID_OPERATION' using errcode='22023';
end $$;
revoke all on function public.app_dexcom(uuid,text,jsonb) from public,anon,authenticated;
grant execute on function public.app_dexcom(uuid,text,jsonb) to service_role;
commit;
