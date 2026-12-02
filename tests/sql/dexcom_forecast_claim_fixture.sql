-- Opt-in fixture. Requires explicit authorization for temporary durable-control enablement.
-- Executed during December 1 user-authorized validation; never a startup seed.
-- Dedicated managed development project ecynkzptuslkuhjikzfc only.
-- Operator wrapper must independently verify GLYCOLENS_DEXCOM_FORECAST_ENABLED=false,
-- then ALWAYS run dexcom_forecast_claim_cleanup.sql, including on test failure.
-- One authored disposable owner, no password/login credentials, model or provider calls.
begin;
do $$ begin
 assert not (select enabled from private.sandbox_forecast_control where singleton);
 assert not exists(select 1 from public.sandbox_forecast_requests);
end $$;
insert into auth.users(id,is_anonymous,email,raw_app_meta_data) values
 ('00000000-0000-4000-8000-000000002591',false,'dx25-contention@example.invalid',
 '{"glycolens_disposable_test":"dexcom-sandbox-df25-contention"}');
insert into public.users(id,display_name) values
 ('00000000-0000-4000-8000-000000002591','Authored claim fixture') on conflict do nothing;
insert into auth.sessions(id,user_id,not_after) values
 ('00000000-0000-4000-8000-000000002592','00000000-0000-4000-8000-000000002591',now()+interval '10 minutes');
select public.app_set_sandbox_forecast_control(true);
do $$
declare a uuid:='00000000-0000-4000-8000-000000002591'; sid uuid:='00000000-0000-4000-8000-000000002592';
 cid uuid:='00000000-0000-4000-8000-000000002593'; gen uuid:=gen_random_uuid(); mid uuid:=gen_random_uuid();
 rec uuid; origin timestamptz:=now()-interval '10 minutes'; at timestamptz; history jsonb:='[]';
 payload jsonb; ctx jsonb; meal jsonb; review jsonb;
 ident jsonb:='{"option":"chronos_dexcom_trend_v1","model_id":"authored-claim-fixture","model_version":"not-a-model-run"}';
begin
 insert into public.integration_connections(id,user_id,state,client_identity,generation,revision)
 values(cid,a,'active','df25-authored-claim-fixture',gen,1);
 insert into public.meals(id,user_id,name,recorded_at,workspace,carbs_g)
 values(mid,a,'Authored contention dinner',now(),'personal',15.4);
 meal:=jsonb_build_object('id',mid,'revision',1,'workspace','personal','carbs_g',15.4);
 for i in 0..23 loop
  rec:=gen_random_uuid();at:=origin-(23-i)*interval '5 minutes';
  insert into public.integration_records(id,user_id,connection_id,kind,provider_id,recorded_at,imported_at,first_seen_at,content_hash,version,raw,normalized)
  values(rec,a,cid,'egv',rec,at,now(),now(),'authored-claim-'||i,1,'{}',jsonb_build_object('quality','exact','unit','mg/dL','glucose_mg_dl',110));
  history:=history||jsonb_build_array(jsonb_build_object('record_id',rec,'provider_id',rec,'version',1,'content_hash','authored-claim-'||i,
    'model_time',at,'raw_time',at,'offset_seconds',0,'glucose_mg_dl',110,'quality','exact','imported_at',now(),'first_seen_at',now()));
 end loop;
 payload:=jsonb_build_object('origin',origin,'captured_at',now(),'history',history,'input_digest',repeat('a',64),
  'policy','{"id":"dexcom_cgm_alignment_v1","samples":24,"frequency_seconds":300,"tolerance_seconds":30,"max_source_age_seconds":172800}'::jsonb,
  'source',jsonb_build_object('id',cid,'generation',gen,'revision',1),'model_identity',ident,
  'execution_epoch',(select execution_epoch from private.sandbox_forecast_control),'lag_seconds',600);
 ctx:=public.app_sandbox_forecast(a,'context',jsonb_build_object('session_id',sid,'payload',payload,'context_digest',repeat('a',64)));
 review:=jsonb_build_object('context_id',ctx->>'id','option','chronos_dexcom_trend_v1','time_mode','latest_available_source',
  'model_identity',ident,'meal_inputs_used',false,'meals',jsonb_build_array(meal),
  'groups',jsonb_build_array(jsonb_build_object('ordinal',0,'meals',jsonb_build_array(meal),'totals',jsonb_build_object('carbs_g',15.4))));
 perform public.app_sandbox_forecast(a,'create',jsonb_build_object('session_id',sid,'context_id',ctx->>'id',
  'idempotency_key',gen_random_uuid(),'digest',repeat('b',64),'review',review));
end $$;
commit;
select id from public.sandbox_forecast_requests where user_id='00000000-0000-4000-8000-000000002591';
