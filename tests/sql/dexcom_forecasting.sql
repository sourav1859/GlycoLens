-- Independently authored fixtures. Execute in BEGIN / ROLLBACK, never COMMIT.
insert into auth.users(id,is_anonymous,email) values
 ('00000000-0000-4000-8000-000000002501',false,'dx25-a@example.invalid'),
 ('00000000-0000-4000-8000-000000002502',false,'dx25-b@example.invalid');
insert into public.users(id,display_name) values
 ('00000000-0000-4000-8000-000000002501','Authored sandbox trend A'),
 ('00000000-0000-4000-8000-000000002502','Authored sandbox trend B') on conflict do nothing;
insert into auth.sessions(id,user_id,not_after) values
 ('00000000-0000-4000-8000-000000002511','00000000-0000-4000-8000-000000002501',now()+interval '1 hour'),
 ('00000000-0000-4000-8000-000000002512','00000000-0000-4000-8000-000000002502',now()+interval '1 hour'),
 ('00000000-0000-4000-8000-000000002513','00000000-0000-4000-8000-000000002501',now()-interval '1 second');
set local role service_role;
do $$
declare a uuid:='00000000-0000-4000-8000-000000002501'; b uuid:='00000000-0000-4000-8000-000000002502';
 sid uuid:='00000000-0000-4000-8000-000000002511'; bsid uuid:='00000000-0000-4000-8000-000000002512';
 cid uuid:=gen_random_uuid(); mid uuid:=gen_random_uuid(); generation uuid:=gen_random_uuid();
 origin timestamptz:=now()-interval '10 minutes'; at timestamptz; rec uuid; ctl jsonb; history jsonb:='[]';
 ctx jsonb; payload jsonb; ident jsonb:='{"option":"chronos_dexcom_trend_v1","model_id":"authored","model_version":"fixture-only"}';
 meal jsonb; review jsonb; r jsonb; rid uuid; key uuid:=gen_random_uuid(); attempt uuid:=gen_random_uuid(); response jsonb;
 probe jsonb; probe_response jsonb; probe_id uuid; probe_ready uuid; probe_attempt uuid; probe_groups jsonb; tbl text;
begin
 assert not has_function_privilege('authenticated','public.app_sandbox_forecast(uuid,text,jsonb)','EXECUTE');
 assert not has_function_privilege('anon','public.app_set_sandbox_forecast_control(boolean)','EXECUTE');
 assert not has_table_privilege('authenticated','private.sandbox_forecast_control','SELECT');
 assert not has_table_privilege('authenticated','public.sandbox_forecast_requests','INSERT');
 foreach tbl in array array['sandbox_forecast_contexts','sandbox_forecast_requests','sandbox_forecast_groups','sandbox_forecast_predictions'] loop
  assert has_table_privilege('authenticated','public.'||tbl,'SELECT');
  assert not has_table_privilege('anon','public.'||tbl,'SELECT');
  assert not has_table_privilege('authenticated','public.'||tbl,'INSERT');
  assert not has_table_privilege('authenticated','public.'||tbl,'UPDATE');
  assert not has_table_privilege('authenticated','public.'||tbl,'DELETE');
 end loop;
 begin
  perform public.app_sandbox_forecast(a,'control',jsonb_build_object('session_id','00000000-0000-4000-8000-000000002513'));
  raise exception 'expired exact session accepted';
 exception when sqlstate 'PT401' then null; end;
 begin
  perform public.app_sandbox_forecast(a,'control',jsonb_build_object('session_id',bsid));
  raise exception 'foreign session accepted';
 exception when sqlstate 'PT401' then null; end;
 assert not (public.app_sandbox_forecast(a,'control',jsonb_build_object('session_id',sid))->>'enabled')::boolean;
 ctl:=public.app_set_sandbox_forecast_control(true);
 insert into public.integration_connections(id,user_id,state,client_identity,generation,revision)
  values(cid,a,'active','independently-authored',generation,1);
 insert into public.meals(id,user_id,name,recorded_at,workspace,carbs_g)
  values(mid,a,'Authored dinner',now(),'personal',15.4);
 select jsonb_build_object('id',id,'revision',revision,'workspace',workspace,'state',state,'carbs_g',carbs_g) into meal from public.meals where id=mid;
 for i in 0..23 loop
  rec:=gen_random_uuid(); at:=origin-(23-i)*interval '5 minutes';
  insert into public.integration_records(id,user_id,connection_id,kind,provider_id,recorded_at,imported_at,first_seen_at,content_hash,version,raw,normalized)
  values(rec,a,cid,'egv',rec,at,now(),now(),'authored-'||i,1,'{}',jsonb_build_object('quality','exact','glucose_mg_dl',100+i,'unit','mg/dL'));
  history:=history||jsonb_build_array(jsonb_build_object('record_id',rec,'provider_id',rec,'version',1,'content_hash','authored-'||i,
    'model_time',at,'raw_time',at,'offset_seconds',0,'glucose_mg_dl',100+i,'quality','exact','imported_at',now(),'first_seen_at',now()));
 end loop;
 payload:=jsonb_build_object('origin',origin,'captured_at',now(),'history',history,'input_digest',repeat('b',64),
  'policy','{"id":"dexcom_cgm_alignment_v1","samples":24,"frequency_seconds":300,"tolerance_seconds":30,"max_source_age_seconds":172800}'::jsonb,
  'source',jsonb_build_object('id',cid,'generation',generation,'revision',1),'model_identity',ident,
  'execution_epoch',ctl->>'execution_epoch','lag_seconds',600);
 ctx:=public.app_sandbox_forecast(a,'context',jsonb_build_object('session_id',sid,'payload',payload,'context_digest',repeat('c',64)));
 assert public.app_sandbox_forecast(a,'context',jsonb_build_object('session_id',sid,'payload',payload,'context_digest',repeat('c',64)))->>'id'=ctx->>'id';
 begin
  update public.sandbox_forecast_contexts set payload='{}' where id=(ctx->>'id')::uuid;
  raise exception 'immutable context overwritten';
 exception when invalid_parameter_value then null; end;
 review:=jsonb_build_object('context_id',ctx->>'id','option','chronos_dexcom_trend_v1','time_mode','latest_available_source',
  'model_identity',ident,'meal_inputs_used',false,'meals',jsonb_build_array(meal),
  'groups',jsonb_build_array(jsonb_build_object('ordinal',0,'meals',jsonb_build_array(meal),'totals',jsonb_build_object('carbs_g',15.4))));
 r:=public.app_sandbox_forecast(a,'create',jsonb_build_object('session_id',sid,'context_id',ctx->>'id','idempotency_key',key,'digest',repeat('d',64),'review',review));
 rid:=(r->>'request_id')::uuid;
 assert public.app_sandbox_forecast(a,'create',jsonb_build_object('session_id',sid,'context_id',ctx->>'id','idempotency_key',key,'digest',repeat('d',64),'review',review))->>'reused'='true';
 begin
  perform public.app_sandbox_forecast(a,'create',jsonb_build_object('session_id',sid,'context_id',ctx->>'id','idempotency_key',key,'digest',repeat('e',64),'review',review));
  raise exception 'idempotency collision accepted';
 exception when sqlstate 'PT409' then null; end;
 begin
  perform public.app_sandbox_forecast(b,'claim',jsonb_build_object('session_id',bsid,'request_id',rid,'attempt',attempt));
  raise exception 'cross-owner claim accepted';
 exception when no_data_found then null; end;
 assert public.app_sandbox_forecast(a,'claim',jsonb_build_object('session_id',sid,'request_id',rid,'attempt',attempt))->>'claimed'='true';
 assert public.app_sandbox_forecast(a,'claim',jsonb_build_object('session_id',sid,'request_id',rid,'attempt',gen_random_uuid()))->>'claimed'='false';
 response:=jsonb_build_object('schema_version','3.0','provider','dexcom','environment','sandbox','data_kind','synthetic',
  'purpose','glucose_trend','context_configuration','cgm_only','meal_inputs_used',false,'unit','mg/dL',
  'model_identity',ident,'history',history,'input_digest',repeat('b',64),'origin',payload->>'origin',
  'forecast',(select jsonb_agg(jsonb_build_object('minute',i*5,'q10_mg_dl',90,'q50_mg_dl',110,'q90_mg_dl',130) order by i) from generate_series(1,24)i));
 -- API/Pydantic emits UTC Z; context JSON preserves provider +00:00. Same instant.
 response:=jsonb_set(response,'{origin}',to_jsonb(replace(payload->>'origin','+00:00','Z')));
 begin
  perform public.app_sandbox_forecast(a,'finish',jsonb_build_object('session_id',sid,'request_id',rid,'attempt',gen_random_uuid(),'response',response));
  raise exception 'foreign attempt accepted';
 exception when sqlstate 'PT409' then null; end;
 assert public.app_sandbox_forecast(a,'finish',jsonb_build_object('session_id',sid,'request_id',rid,'attempt',attempt,'response',response))->>'state'='SUCCEEDED';
 assert public.app_sandbox_forecast(a,'claim',jsonb_build_object('session_id',sid,'request_id',rid,'attempt',attempt))->>'claimed'='false';
 assert (select count(*)=1 from public.sandbox_forecast_predictions where user_id=a);
 begin
  update public.sandbox_forecast_requests set review='{}' where id=rid;
  raise exception 'frozen request overwritten';
 exception when invalid_parameter_value then null; end;
 begin
  update public.sandbox_forecast_predictions set response='{}' where request_id=rid;
  raise exception 'frozen prediction overwritten';
 exception when invalid_parameter_value then null; end;
 begin
  update public.sandbox_forecast_groups set input='{}' where request_id=rid;
  raise exception 'frozen group overwritten';
 exception when invalid_parameter_value then null; end;
 begin
  insert into public.sandbox_forecast_contexts(user_id,connection_id,generation,revision,execution_epoch,digest,payload)
   values(b,cid,generation,1,(ctl->>'execution_epoch')::uuid,repeat('a',64),payload);
  raise exception 'foreign owner/connection combination accepted';
 exception when foreign_key_violation then null; end;
 begin
  insert into public.sandbox_forecast_requests(user_id,connection_id,context_id,idempotency_key,digest,review)
   values(b,cid,(ctx->>'id')::uuid,gen_random_uuid(),repeat('a',64),review);
  raise exception 'foreign owner/context combination accepted';
 exception when foreign_key_violation then null; end;
 begin
  insert into public.sandbox_forecast_predictions(user_id,request_id,response) values(b,rid,response);
  raise exception 'foreign prediction owner accepted';
 exception when foreign_key_violation then null; end;
 begin
  insert into public.sandbox_forecast_groups(user_id,request_id,ordinal,input) values(b,rid,9,'{}');
  raise exception 'foreign group owner accepted';
 exception when foreign_key_violation then null; end;
 -- Cancel/disconnect/reconnect-generation variants use a rolled-back savepoint.
 begin
  for i in 1..3 loop
   r:=public.app_sandbox_forecast(a,'create',jsonb_build_object('session_id',sid,'context_id',ctx->>'id','idempotency_key',gen_random_uuid(),'digest',repeat('e',64),'review',review));
   probe_id:=(r->>'request_id')::uuid;probe_attempt:=gen_random_uuid();
   r:=public.app_sandbox_forecast(a,'create',jsonb_build_object('session_id',sid,'context_id',ctx->>'id','idempotency_key',gen_random_uuid(),'digest',repeat('f',64),'review',review));
   probe_ready:=(r->>'request_id')::uuid;
   perform public.app_sandbox_forecast(a,'claim',jsonb_build_object('session_id',sid,'request_id',probe_id,'attempt',probe_attempt));
   if i=1 then update public.meals set state='cancelled' where id=mid;
   elsif i=2 then update public.integration_connections set generation=gen_random_uuid() where id=cid;
   else update public.integration_connections set state='disconnected' where id=cid; end if;
   assert public.app_sandbox_forecast(a,'claim',jsonb_build_object('session_id',sid,'request_id',probe_ready,'attempt',gen_random_uuid()))->>'state'='INVALIDATED';
   assert public.app_sandbox_forecast(a,'finish',jsonb_build_object('session_id',sid,'request_id',probe_id,'attempt',probe_attempt,'response',response))->>'state'='INVALIDATED';
   update public.meals set state=meal->>'state' where id=mid;
   update public.integration_connections set generation=(payload->'source'->>'generation')::uuid,state='active' where id=cid;
   delete from public.sandbox_forecast_requests where id in (probe_id,probe_ready) and user_id=a;
  end loop;
  raise exception 'rollback authored lifecycle probes' using errcode='P9001';
 exception when sqlstate 'P9001' then null; end;
 -- Recheck selected meals and source revision at commit, not only at preview.
 for i in 1..2 loop
  r:=public.app_sandbox_forecast(a,'create',jsonb_build_object('session_id',sid,'context_id',ctx->>'id','idempotency_key',gen_random_uuid(),'digest',repeat('e',64),'review',review));
  rid:=(r->>'request_id')::uuid;
  assert public.app_sandbox_forecast(a,'claim',jsonb_build_object('session_id',sid,'request_id',rid,'attempt',attempt))->>'claimed'='true';
  if i=1 then update public.meals set revision=2 where id=mid;
  else update public.integration_connections set revision=2 where id=cid; end if;
  assert public.app_sandbox_forecast(a,'finish',jsonb_build_object('session_id',sid,'request_id',rid,'attempt',attempt,'response',response))->>'state'='INVALIDATED';
  update public.meals set revision=1 where id=mid;
  update public.integration_connections set revision=1 where id=cid;
 end loop;
 -- A crashed attempt can be reconciled after lease expiry; old attempt cannot win.
 r:=public.app_sandbox_forecast(a,'create',jsonb_build_object('session_id',sid,'context_id',ctx->>'id','idempotency_key',gen_random_uuid(),'digest',repeat('e',64),'review',review));
 rid:=(r->>'request_id')::uuid;
 assert public.app_sandbox_forecast(a,'claim',jsonb_build_object('session_id',sid,'request_id',rid,'attempt',attempt))->>'claimed'='true';
 update public.sandbox_forecast_requests set lease_until=now()-interval '1 second' where id=rid;
 update private.sandbox_forecast_control set lease_until=now()-interval '1 second' where singleton;
 key:=gen_random_uuid();
 assert public.app_sandbox_forecast(a,'claim',jsonb_build_object('session_id',sid,'request_id',rid,'attempt',key))->>'claimed'='true';
 begin
  perform public.app_sandbox_forecast(a,'finish',jsonb_build_object('session_id',sid,'request_id',rid,'attempt',attempt,'response',response));
  raise exception 'expired attempt committed after reconciliation';
 exception when sqlstate 'PT409' then null; end;
 perform public.app_sandbox_forecast(a,'fail',jsonb_build_object('session_id',sid,'request_id',rid,'attempt',key));
 assert (select state='FAILED_RETRYABLE' from public.sandbox_forecast_requests where id=rid);
 for i in 1..4 loop
  key:=gen_random_uuid();
  perform public.app_sandbox_forecast(a,'claim',jsonb_build_object('session_id',sid,'request_id',rid,'attempt',key));
  perform public.app_sandbox_forecast(a,'fail',jsonb_build_object('session_id',sid,'request_id',rid,'attempt',key));
 end loop;
 assert (select state='FAILED_FINAL' and attempt_count=5 from public.sandbox_forecast_requests where id=rid);
 -- Subtransaction probes leave the surrounding lifecycle fixtures unchanged.
 begin
  delete from public.sandbox_forecast_requests where user_id=a;
  probe:=payload||jsonb_build_object('fixture_padding','');
  probe:=jsonb_set(probe,'{fixture_padding}',to_jsonb(repeat('x',131072-octet_length(probe::text))));
  assert octet_length(probe::text)=131072;
  perform public.app_sandbox_forecast(a,'context',jsonb_build_object('session_id',sid,'payload',probe,'context_digest',repeat('7',64)));
  probe:=jsonb_set(probe,'{fixture_padding}',to_jsonb((probe->>'fixture_padding')||'x'));
  begin
   perform public.app_sandbox_forecast(a,'context',jsonb_build_object('session_id',sid,'payload',probe,'context_digest',repeat('8',64)));
   raise exception 'context byte overflow accepted';
  exception when check_violation then null; end;
  probe:=review||jsonb_build_object('fixture_padding','');
  probe:=jsonb_set(probe,'{fixture_padding}',to_jsonb(repeat('x',262144-octet_length(probe::text))));
  assert octet_length(probe::text)=262144;
  r:=public.app_sandbox_forecast(a,'create',jsonb_build_object('session_id',sid,'context_id',ctx->>'id','idempotency_key',gen_random_uuid(),'digest',repeat('7',64),'review',probe));
  probe_id:=(r->>'request_id')::uuid;
  probe:=jsonb_set(probe,'{fixture_padding}',to_jsonb((probe->>'fixture_padding')||'x'));
  begin
   perform public.app_sandbox_forecast(a,'create',jsonb_build_object('session_id',sid,'context_id',ctx->>'id','idempotency_key',gen_random_uuid(),'digest',repeat('8',64),'review',probe));
   raise exception 'request byte overflow accepted';
  exception when check_violation then null; end;
  assert (select count(*)=1 from public.sandbox_forecast_requests where user_id=a);
  probe_attempt:=gen_random_uuid();
  perform public.app_sandbox_forecast(a,'claim',jsonb_build_object('session_id',sid,'request_id',probe_id,'attempt',probe_attempt));
  probe_response:=response||jsonb_build_object('fixture_padding','');
  probe_response:=jsonb_set(probe_response,'{fixture_padding}',to_jsonb(repeat('x',65536-octet_length(probe_response::text))));
  assert octet_length(probe_response::text)=65536;
  probe:=jsonb_set(probe_response,'{fixture_padding}',to_jsonb((probe_response->>'fixture_padding')||'x'));
  begin
   perform public.app_sandbox_forecast(a,'finish',jsonb_build_object('session_id',sid,'request_id',probe_id,'attempt',probe_attempt,'response',probe));
   raise exception 'prediction byte overflow accepted';
  exception when check_violation then null; end;
  assert not exists(select 1 from public.sandbox_forecast_predictions where request_id=probe_id);
  assert public.app_sandbox_forecast(a,'finish',jsonb_build_object('session_id',sid,'request_id',probe_id,'attempt',probe_attempt,'response',probe_response))->>'state'='SUCCEEDED';
  delete from public.sandbox_forecast_requests where user_id=a;
  for i in 1..2 loop
   select jsonb_agg(jsonb_build_object('ordinal',j,'meals',jsonb_build_array(meal),'totals',jsonb_build_object('carbs_g',15.4))) into probe_groups from generate_series(0,9)j;
   probe:=jsonb_set(review,'{groups}',probe_groups);
   perform public.app_sandbox_forecast(a,'create',jsonb_build_object('session_id',sid,'context_id',ctx->>'id','idempotency_key',gen_random_uuid(),'digest',repeat('9',64),'review',probe));
  end loop;
  assert (select count(*)=20 from public.sandbox_forecast_groups where user_id=a);
  begin
   perform public.app_sandbox_forecast(a,'create',jsonb_build_object('session_id',sid,'context_id',ctx->>'id','idempotency_key',gen_random_uuid(),'digest',repeat('8',64),'review',review));
   raise exception '21st total group accepted';
  exception when sqlstate 'PT429' then null; end;
  raise exception 'rollback authored byte/group probes' using errcode='P9001';
 exception when sqlstate 'P9001' then null; end;
 -- Context count caps are independent of request caps.
 for i in 1..4 loop
  perform public.app_sandbox_forecast(a,'context',jsonb_build_object('session_id',sid,'payload',payload,'context_digest',repeat(i::text,64)));
 end loop;
 assert (select count(*)=5 from public.sandbox_forecast_contexts where user_id=a);
 begin
  perform public.app_sandbox_forecast(a,'context',jsonb_build_object('session_id',sid,'payload',payload,'context_digest',repeat('6',64)));
  raise exception 'sixth context accepted';
 exception when sqlstate 'PT429' then null; end;
 -- A distinct request shares the immutable context but cannot survive off/on.
 r:=public.app_sandbox_forecast(a,'create',jsonb_build_object('session_id',sid,'context_id',ctx->>'id','idempotency_key',gen_random_uuid(),'digest',repeat('f',64),'review',review));
 rid:=(r->>'request_id')::uuid;
 begin
  perform public.app_sandbox_forecast(a,'create',jsonb_build_object('session_id',sid,'context_id',ctx->>'id','idempotency_key',gen_random_uuid(),'digest',repeat('f',64),'review',review));
  raise exception 'sixth request accepted';
 exception when sqlstate 'PT429' then null; end;
 assert public.app_sandbox_forecast(a,'claim',jsonb_build_object('session_id',sid,'request_id',rid,'attempt',attempt))->>'claimed'='true';
 perform public.app_set_sandbox_forecast_control(false);
 perform public.app_set_sandbox_forecast_control(true);
 assert public.app_sandbox_forecast(a,'finish',jsonb_build_object('session_id',sid,'request_id',rid,'attempt',attempt,'response',response))->>'state'='INVALIDATED';
 assert (select count(*)=1 from public.sandbox_forecast_predictions where user_id=a);
 begin
  perform private.check_meal_forecast_capacity(400000000);
  raise exception 'shared reserve bypassed';
 exception when sqlstate 'PT429' then null; end;
end $$;
reset role;
select set_config('request.jwt.claims','{"sub":"00000000-0000-4000-8000-000000002501","role":"authenticated","session_id":"00000000-0000-4000-8000-000000002511"}',true);
set local role authenticated;
do $$ begin
 assert (select count(*)=5 from public.sandbox_forecast_contexts);
 assert (select count(*)=5 from public.sandbox_forecast_requests);
 assert (select count(*)=5 from public.sandbox_forecast_groups);
 assert (select count(*)=1 from public.sandbox_forecast_predictions);
end $$;
reset role;
select set_config('request.jwt.claims','{"sub":"00000000-0000-4000-8000-000000002502","role":"authenticated","session_id":"00000000-0000-4000-8000-000000002512"}',true);
set local role authenticated;
do $$ begin
 assert (select count(*)=0 from public.sandbox_forecast_contexts);
 assert (select count(*)=0 from public.sandbox_forecast_requests);
 assert (select count(*)=0 from public.sandbox_forecast_groups);
 assert (select count(*)=0 from public.sandbox_forecast_predictions);
end $$;
reset role;
delete from auth.users where id='00000000-0000-4000-8000-000000002501';
do $$ begin
 assert (select count(*)=0 from public.sandbox_forecast_contexts where user_id='00000000-0000-4000-8000-000000002501');
 assert (select count(*)=0 from public.sandbox_forecast_requests where user_id='00000000-0000-4000-8000-000000002501');
 assert (select count(*)=0 from public.sandbox_forecast_predictions where user_id='00000000-0000-4000-8000-000000002501');
 assert exists(select 1 from auth.users where id='00000000-0000-4000-8000-000000002502');
end $$;
