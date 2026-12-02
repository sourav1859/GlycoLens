-- Run after the migration inside a transaction; caller MUST ROLLBACK.
-- Independently authored fixtures, no captured Dexcom data or real credentials.
insert into auth.users(id,is_anonymous,email) values
 ('00000000-0000-4000-8000-000000002401',false,'dx24-fixture-a@example.invalid'),
 ('00000000-0000-4000-8000-000000002402',false,'dx24-fixture-b@example.invalid');
insert into public.users(id,display_name) values('00000000-0000-4000-8000-000000002401','Synthetic Dexcom A'),('00000000-0000-4000-8000-000000002402','Synthetic Dexcom B') on conflict do nothing;
insert into auth.sessions(id,user_id,not_after) values
 ('00000000-0000-4000-8000-000000002411','00000000-0000-4000-8000-000000002401',now()+interval '1 hour'),
 ('00000000-0000-4000-8000-000000002412','00000000-0000-4000-8000-000000002402',now()+interval '1 hour');
do $$
declare a uuid:='00000000-0000-4000-8000-000000002401'; b uuid:='00000000-0000-4000-8000-000000002402';
 sid uuid:='00000000-0000-4000-8000-000000002411'; bsid uuid:='00000000-0000-4000-8000-000000002412';
 meal uuid:='00000000-0000-4000-8000-000000002441'; frozen jsonb; saved uuid; before_cursor timestamptz;
 cid uuid:='00000000-0000-4000-8000-000000002421'; run uuid; attempt uuid:=gen_random_uuid(); v jsonb; opts jsonb; batch jsonb;
begin
 assert not has_function_privilege('authenticated','public.app_dexcom(uuid,text,jsonb)','EXECUTE');
 assert not has_function_privilege('anon','public.app_dexcom(uuid,text,jsonb)','EXECUTE');
 assert not has_table_privilege('authenticated','private.dexcom_credentials','SELECT');
 assert not has_table_privilege('authenticated','public.integration_records','INSERT');
 assert not has_table_privilege('authenticated','public.glucose_context_snapshots','UPDATE');
 opts:=jsonb_build_object('session_id',sid,'connection_id',cid,'state_hash','authored-state-a','cookie_hash','authored-cookie-a','client_identity','authored-client');
 perform public.app_dexcom(a,'begin',opts);
 begin
  perform public.app_dexcom(null,'callback_claim','{"state_hash":"wrong","cookie_hash":"authored-cookie-a"}');
  raise exception 'bad state accepted';
 exception when invalid_parameter_value then null; end;
 v:=public.app_dexcom(null,'callback_claim','{"state_hash":"authored-state-a","cookie_hash":"authored-cookie-a"}');
 assert (v->>'user_id')::uuid=a;
 begin
  perform public.app_dexcom(null,'callback_claim','{"state_hash":"authored-state-a","cookie_hash":"authored-cookie-a"}');
  raise exception 'state replay accepted';
 exception when invalid_parameter_value then null; end;
 perform public.app_dexcom(null,'callback_store',jsonb_build_object('state_hash','authored-state-a','cookie_hash','authored-cookie-a',
  'box',jsonb_build_object('key_id','authored','ciphertext','independent-fixture','nonce','independent-fixture'),'expires_at',now()+interval '1 hour'));
 begin
  perform public.app_dexcom(b,'pending',jsonb_build_object('session_id',bsid,'cookie_hash','authored-cookie-a'));
  raise exception 'foreign pending token accepted';
 exception when invalid_parameter_value then null; end;
 perform public.app_dexcom(a,'complete',opts||'{"provider_subject":"authored-subject-a"}'::jsonb);
 v:=public.app_dexcom(a,'refresh_claim',opts||jsonb_build_object('attempt',attempt));
 assert v ? 'box';
 assert public.app_dexcom(a,'refresh_claim',opts||jsonb_build_object('attempt',gen_random_uuid()))->>'busy'='true';
 perform public.app_dexcom(a,'refresh_finish',opts||jsonb_build_object('attempt',attempt,'generation',v->>'generation','box','{"key_id":"authored","ciphertext":"new-fixture","nonce":"new-fixture"}'::jsonb,'expires_at',now()+interval '1 hour'));
 assert (select version=2 from private.dexcom_credentials where connection_id=cid);
 batch:='[{"kind":"egv","provider_id":"00000000-0000-4000-8000-000000002431","recorded_at":"2026-01-02T12:10:55Z","content_hash":"authored-a","deleted":false,"raw":{"value":110},"normalized":{"glucose_mg_dl":110,"quality":"exact","display_value":"110","unit":"mg/dL"}}]'::jsonb;
 for i in 1..4 loop
  update public.integration_connections set sync_started_at=now()-interval '2 minutes' where id=cid;
  run:=gen_random_uuid();
  v:=public.app_dexcom(a,'sync_claim',opts||jsonb_build_object('run_id',run));
  assert v->'run'->>'state'='running';
  if i=3 then batch:=jsonb_set(batch,'{0,content_hash}','"authored-b"'); end if;
  if i=4 then batch:=jsonb_set(batch,'{0,content_hash}','"authored-a"'); end if;
  perform public.app_dexcom(a,'sync_finish',opts||jsonb_build_object('run_id',run,'provider_subject','authored-subject-a','records',batch));
  assert public.app_dexcom(a,'sync_claim',opts||jsonb_build_object('run_id',run))->>'reused'='true';
 end loop;
 assert (select count(*)=3 from public.integration_records where connection_id=cid);
 assert (select content_hash='authored-a' from public.integration_records where connection_id=cid order by version desc limit 1);
 insert into public.meals(id,user_id,name,recorded_at,workspace,carbs_g)
  values(meal,a,'Independently authored food',now(),'personal',15.4);
 select jsonb_build_object('source',jsonb_build_object('generation',generation,'revision',revision),
  'data_kind','synthetic','executable',false,'meals',jsonb_build_array(jsonb_build_object('id',meal,'revision',1,'carbs_g',15.4)))
  into frozen from public.integration_connections where id=cid;
 v:=public.app_dexcom(a,'snapshot',opts||jsonb_build_object('digest','authored-frozen','review',frozen));
 saved:=(v->>'snapshot_id')::uuid;
 assert public.app_dexcom(a,'snapshot',opts||jsonb_build_object('digest','authored-frozen','review',frozen))->>'reused'='true';
 update public.meals set revision=2,carbs_g=30 where id=meal;
 begin
  perform public.app_dexcom(a,'snapshot',opts||jsonb_build_object('digest','authored-stale','review',frozen));
  raise exception 'stale saved meal accepted';
 exception when unique_violation then null; end;
 assert (select review=frozen from public.glucose_context_snapshots where id=saved);
 begin
  perform private.check_meal_forecast_capacity(400000000);
  raise exception 'capacity reserve bypassed';
 exception when sqlstate 'PT429' then null; end;
 begin
  perform public.app_dexcom(a,'sync_claim',opts||jsonb_build_object('run_id',gen_random_uuid()));
  raise exception 'cooldown bypassed';
 exception when unique_violation then null; end;
 update public.integration_connections set sync_started_at=now()-interval '2 minutes' where id=cid;
 run:=gen_random_uuid(); perform public.app_dexcom(a,'sync_claim',opts||jsonb_build_object('run_id',run));
 select last_sync_at into before_cursor from public.integration_connections where id=cid;
 begin
  perform public.app_dexcom(a,'sync_finish',opts||jsonb_build_object('run_id',run,'provider_subject','foreign-subject','records',batch));
  raise exception 'subject change accepted';
 exception when invalid_parameter_value then null; end;
 assert (select last_sync_at=before_cursor from public.integration_connections where id=cid);
 assert (select review=frozen from public.glucose_context_snapshots where id=saved);
 perform public.app_dexcom(a,'disconnect',opts);
 begin
  perform public.app_dexcom(a,'sync_finish',opts||jsonb_build_object('run_id',run,'provider_subject','authored-subject-a','records',batch));
  raise exception 'disconnected generation resurrected';
 exception when unique_violation then null; end;
 assert not exists(select 1 from private.dexcom_credentials where connection_id=cid);
 assert (select count(*)=3 from public.integration_records where connection_id=cid);
 assert (select count(*)=1 from public.glucose_context_snapshots where connection_id=cid);
end $$;
set local role authenticated;
select set_config('request.jwt.claims','{"sub":"00000000-0000-4000-8000-000000002401","role":"authenticated","session_id":"00000000-0000-4000-8000-000000002411"}',true);
do $$ begin
 assert (select count(*)=1 from public.integration_connections);
 assert (select count(*)=3 from public.integration_records);
end $$;
select set_config('request.jwt.claims','{"sub":"00000000-0000-4000-8000-000000002402","role":"authenticated","session_id":"00000000-0000-4000-8000-000000002412"}',true);
do $$ begin
 assert (select count(*)=0 from public.integration_connections);
 assert (select count(*)=0 from public.integration_records);
 begin
  perform public.app_dexcom('00000000-0000-4000-8000-000000002401','credentials','{}');
  raise exception 'browser trusted RPC accepted';
 exception when insufficient_privilege then null; end;
end $$;
reset role;
delete from auth.users where id='00000000-0000-4000-8000-000000002401';
do $$ begin
 assert not exists(select 1 from public.integration_connections where user_id='00000000-0000-4000-8000-000000002401');
 assert not exists(select 1 from public.integration_records where user_id='00000000-0000-4000-8000-000000002401');
 assert not exists(select 1 from private.dexcom_oauth where user_id='00000000-0000-4000-8000-000000002401');
 assert not exists(select 1 from public.glucose_context_snapshots where user_id='00000000-0000-4000-8000-000000002401');
 assert exists(select 1 from auth.users where id='00000000-0000-4000-8000-000000002402');
end $$;
select 'dexcom_sql_oracles_passed' as result;
