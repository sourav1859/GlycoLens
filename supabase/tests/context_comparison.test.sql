-- Scoped managed-dev transaction: only generated fixture owners; no retained rows.
begin;
set local statement_timeout='30s';
do $$
declare a uuid:=gen_random_uuid(); b uuid:=gen_random_uuid(); sid uuid:=gen_random_uuid(); bsid uuid:=gen_random_uuid();
 src uuid:=gen_random_uuid(); mid uuid:=gen_random_uuid(); req uuid; variant uuid; old_attempt uuid:=gen_random_uuid();
 attempt uuid:=gen_random_uuid(); control_epoch uuid; review jsonb; input jsonb; definition jsonb; output jsonb; val jsonb; m jsonb; source jsonb;
 created jsonb; claimed jsonb; x integer; t text; privilege text; malformed jsonb; points integer; test_req uuid; fresh_attempt uuid; tries integer; retained bigint; pending bigint; allowance bigint; oversized jsonb; group_payload jsonb;
begin
 if exists(select 1 from private.sandbox_forecast_control where active_request is not null and lease_until>now()) then raise exception 'Model busy; retry the transaction later'; end if;
 insert into auth.users(id,raw_app_meta_data) values(a,'{"synthetic":true,"glycolens_disposable_test":"context-comparison-transaction"}'),(b,'{}');
 perform public.app_initialize_user(a); perform public.app_initialize_user(b);
 insert into auth.sessions(id,user_id) values(sid,a),(bsid,b);
 insert into public.source_sessions(id,user_id,mode,clock_at,metadata) values(src,a,'simulation','2026-01-02T12:00:00Z','{"inference_context_end":"2026-01-02T12:00:00+00:00"}');
 insert into public.meals(id,user_id,name,recorded_at,workspace,source_session_id,carbs_g,protein_g,fat_g,fiber_g)
  values(mid,a,'Authored transaction fixture','2026-01-02T12:00:00Z','simulation',src,40,12,8,3);
 select to_jsonb(s)-array['user_id','created_at'] into source from public.source_sessions s where id=src;
 select to_jsonb(z)-'embedding' into m from public.meals z where id=mid;
 input:=jsonb_build_object('schema_version','forecast-input-1','history',(select jsonb_agg(jsonb_build_object('at',('2026-01-02T12:00:00Z'::timestamptz-i*interval '5 minutes'),'value',120) order by i desc) from generate_series(0,23) i),
  'past','[]'::jsonb,'known','[]'::jsonb,'frequency_minutes',5,'prediction_length',24,'quantiles','[0.1,0.5,0.9]'::jsonb);
 definition:=jsonb_build_object('key',repeat('a',64),'option','chronos','context','C0','origin','2026-01-02T12:00:00+00:00',
  'context_configuration','cgm_only','meal_inputs_used',false,'reason',null,'identity',jsonb_build_object('option','chronos','model_id','authored-model','model_version','test-1','interval_kind','model_quantiles'));
 review:=jsonb_build_object('schema_version','context-comparison-1','source',source,'selection',jsonb_build_object('models','["chronos"]'::jsonb),
  'groups',jsonb_build_array(jsonb_build_object('ordinal',0,'origin','2026-01-02T12:00:00+00:00','meals',jsonb_build_array(m),'variant_keys',jsonb_build_array(repeat('a',64)))),
  'variants',jsonb_build_array(definition||jsonb_build_object('input',input)));
 -- Preview migration remains default-off outside this rolled-back fixture.
 if (public.app_context_comparison(a,'capabilities',jsonb_build_object('session_id',sid))->>'enabled')::boolean then raise exception 'default-off failed'; end if;
 update private.context_comparison_control set enabled=true,allowed_users=array[a] where singleton;
 set local role service_role;
 if not (public.app_context_comparison(a,'capabilities',jsonb_build_object('session_id',sid))->>'enabled')::boolean then raise exception 'capability admission failed'; end if;
 reset role;
 begin
  perform public.app_context_comparison(a,'capabilities',jsonb_build_object('session_id',bsid));
  raise exception 'foreign session accepted';
 exception when sqlstate 'PT401' then null; end;
 update private.context_comparison_control set allowed_users=array[a,b] where singleton;
 if (public.app_context_comparison(b,'capabilities',jsonb_build_object('session_id',bsid))->>'enabled')::boolean then raise exception 'untagged account admitted'; end if;
 begin
  perform public.app_context_comparison(b,'create',jsonb_build_object('session_id',bsid));
  raise exception 'untagged execution accepted';
 exception when sqlstate 'PT403' then null; end;
 update private.context_comparison_control set allowed_users=array[a] where singleton;
 val:=jsonb_build_object('session_id',sid,'key',gen_random_uuid(),'value',jsonb_build_object('review',review,'digest',repeat('b',64)));
 created:=public.app_context_comparison(a,'create',val); req:=(created->>'request_id')::uuid;
 if not (public.app_context_comparison(a,'create',val)->>'reused')::boolean then raise exception 'idempotency failed'; end if;
 begin
  perform public.app_context_comparison(a,'create',jsonb_set(val,'{value,digest}',to_jsonb(repeat('c',64))));
  raise exception 'conflicting key accepted';
 exception when sqlstate 'PT409' then null; end;
 if has_function_privilege('authenticated','public.app_context_comparison(uuid,text,jsonb)','execute') then raise exception 'client RPC privilege'; end if;
 -- Own JWT sees exactly its new fixture; second owner cannot read it.
 perform set_config('request.jwt.claims',jsonb_build_object('sub',a,'role','authenticated','session_id',sid)::text,true);
 set local role authenticated;
 select count(*) into x from public.context_comparison_requests where id=req;
 if x<>1 then raise exception 'own RLS read failed'; end if;
 reset role;
 perform set_config('request.jwt.claims',jsonb_build_object('sub',b,'role','authenticated','session_id',bsid)::text,true);
 set local role authenticated;
 select count(*) into x from public.context_comparison_requests where id=req;
 if x<>0 then raise exception 'other-owner RLS leak'; end if;
 reset role;
 begin
  insert into public.context_comparison_groups(user_id,request_id,ordinal,input) values(b,req,1,'{}');
  raise exception 'cross-owner foreign key accepted';
 exception when foreign_key_violation then null; end;
 begin
  update public.context_comparison_requests set digest=repeat('f',64) where id=req;
  raise exception 'immutable request changed';
 exception when invalid_parameter_value then null; end;

 -- Every public child denies direct client writes; owner/session RLS covers all.
 foreach t in array array['context_comparison_requests','context_comparison_groups','context_comparison_inputs','context_comparison_variants','context_comparison_group_variants'] loop
  foreach privilege in array array['insert','update','delete'] loop
   if has_table_privilege('authenticated','public.'||t,privilege) or has_table_privilege('anon','public.'||t,privilege) then raise exception 'client write grant on %',t; end if;
  end loop;
  if has_table_privilege('anon','public.'||t,'select') then raise exception 'anonymous read grant on %',t; end if;
  perform set_config('request.jwt.claims',jsonb_build_object('sub',b,'role','authenticated','session_id',bsid)::text,true);
  set local role authenticated;
  execute format('select count(*) from public.%I where %I=$1',t,case when t='context_comparison_requests' then 'id' else 'request_id' end) into x using req;
  reset role;
  if x<>0 then raise exception 'child RLS leak on %',t; end if;
 end loop;

 -- Changed source mode, clock and generation invalidate a frozen review.
 update public.source_sessions set mode='replay' where id=src;
 if private.comparison_source_current(review,a) then raise exception 'changed source mode accepted'; end if;
 update public.source_sessions set mode='simulation',clock_at=clock_at+interval '5 minutes' where id=src;
 if private.comparison_source_current(review,a) then raise exception 'changed source clock accepted'; end if;
 update public.source_sessions set clock_at=clock_at-interval '5 minutes',metadata=metadata||'{"generation":"changed"}'::jsonb where id=src;
 if private.comparison_source_current(review,a) then raise exception 'changed source generation accepted'; end if;
 update public.source_sessions set metadata=source->'metadata' where id=src;
 if not private.comparison_source_current(review,a) then raise exception 'restored source refused'; end if;
 -- Exact UTF-8 JSON byte caps are valid, not only oversized denials.
 oversized:=jsonb_build_object('padding',repeat('x',262144-octet_length('{"padding": ""}'::text)));
 if octet_length(oversized::text)<>262144 then raise exception 'input boundary oracle'; end if;
 insert into public.context_comparison_inputs(user_id,request_id,digest,payload) values(a,req,repeat('9',64),oversized);
 delete from public.context_comparison_inputs where request_id=req and digest=repeat('9',64);
 insert into public.context_comparison_groups(user_id,request_id,ordinal,input) values(a,req,1,oversized);
 delete from public.context_comparison_groups where request_id=req and ordinal=1;
 oversized:=jsonb_build_object('padding',repeat('x',16384-octet_length('{"padding": ""}'::text)));
 insert into public.context_comparison_variants(user_id,request_id,variant_key,definition,state) values(a,req,repeat('9',64),oversized,'BLOCKED');
 delete from public.context_comparison_variants where request_id=req and variant_key=repeat('9',64);
 -- Per-object byte constraints reject oversized data, rollback-only.
 begin
  insert into public.context_comparison_inputs(user_id,request_id,digest,payload) values(a,req,repeat('9',64),jsonb_build_object('padding',repeat('x',262144)));
  raise exception 'oversized input accepted';
 exception when check_violation then null; end;
 begin
  update public.context_comparison_variants set definition=jsonb_build_object('padding',repeat('x',16385)) where request_id=req;
  raise exception 'oversized definition accepted';
 exception when check_violation or invalid_parameter_value then null; end;
 -- Shared compute lock is occupied only by this transaction's authored variant.
 claimed:=public.app_context_comparison(a,'claim',jsonb_build_object('session_id',sid,'request_id',req,'attempt',old_attempt));
 if not (claimed->>'claimed')::boolean then raise exception 'claim failed'; end if;
 variant:=(claimed->>'variant_id')::uuid;
 if (public.app_context_comparison(a,'claim',jsonb_build_object('session_id',sid,'request_id',req,'attempt',attempt))->>'claimed')::boolean then raise exception 'duplicate claim'; end if;
 begin
  perform public.app_claim_forecast_group(a,gen_random_uuid(),gen_random_uuid(),gen_random_uuid());
  raise exception 'legacy selection ignored shared lease';
 exception when sqlstate 'PT429' then null; end;
 -- Simulate lease expiry without sleeping, then re-claim and fence the old attempt.
 update public.context_comparison_variants set lease_until=now()-interval '1 second' where id=variant;
 update private.sandbox_forecast_control set lease_until=now()-interval '1 second' where singleton;
 claimed:=public.app_context_comparison(a,'claim',jsonb_build_object('session_id',sid,'request_id',req,'attempt',attempt));
 if not (claimed->>'claimed')::boolean then raise exception 'recovery claim failed'; end if;
 output:=jsonb_build_object('schema_version','context-comparison-1','context','C0','origin','2026-01-02T12:00:00+00:00',
  'context_configuration','cgm_only','meal_inputs_used',false,'unit','mg/dL','interval_kind','model_quantiles',
  'model_identity',definition->'identity','accuracy_status','NO_MATCHED_OUTCOME','history',input->'history',
  'forecast',(select jsonb_agg(jsonb_build_object('minute',i*5,'q10_mg_dl',90,'q50_mg_dl',100,'q90_mg_dl',110) order by i) from generate_series(1,24)i));
 begin
  perform public.app_context_comparison(a,'finish',jsonb_build_object('session_id',sid,'request_id',req,'variant_id',variant,'attempt',old_attempt,'response',output));
  raise exception 'stale attempt committed';
 exception when sqlstate 'PT409' then null; end;
 begin
  perform public.app_context_comparison(a,'finish',jsonb_build_object('session_id',sid,'request_id',req,'variant_id',variant,'attempt',attempt,'response',output-'forecast'));
  raise exception 'missing forecast committed';
 exception when invalid_parameter_value then null; end;

 -- 23/25 points, crossed bounds and oversized responses never commit.
 foreach points in array array[23,25] loop
  malformed:=jsonb_set(output,'{forecast}',(select jsonb_agg(jsonb_build_object('minute',i*5,'q10_mg_dl',90,'q50_mg_dl',100,'q90_mg_dl',110) order by i) from generate_series(1,points)i));
  begin
   perform public.app_context_comparison(a,'finish',jsonb_build_object('session_id',sid,'request_id',req,'variant_id',variant,'attempt',attempt,'response',malformed));
   raise exception 'wrong length committed';
  exception when invalid_parameter_value then null; end;
 end loop;
 malformed:=jsonb_set(output,'{forecast,0,q10_mg_dl}','101');
 begin
  perform public.app_context_comparison(a,'finish',jsonb_build_object('session_id',sid,'request_id',req,'variant_id',variant,'attempt',attempt,'response',malformed));
  raise exception 'crossed band committed';
 exception when invalid_parameter_value then null; end;
 malformed:=output||jsonb_build_object('padding',repeat('x',65536));
 begin
  perform public.app_context_comparison(a,'finish',jsonb_build_object('session_id',sid,'request_id',req,'variant_id',variant,'attempt',attempt,'response',malformed));
  raise exception 'oversized response committed';
 exception when check_violation then null; end;
 -- Source change while computing fences the finish, not only the next claim.
 begin
  delete from auth.sessions where id=sid;
  perform public.app_context_comparison(a,'finish',jsonb_build_object('session_id',sid,'request_id',req,'variant_id',variant,'attempt',attempt,'response',output));
  raise exception 'revoked in-flight session committed';
 exception when sqlstate 'PT401' then null; end;
 begin
  update public.source_sessions set metadata=metadata||'{"generation":"after-claim"}'::jsonb where id=src;
  perform public.app_context_comparison(a,'finish',jsonb_build_object('session_id',sid,'request_id',req,'variant_id',variant,'attempt',attempt,'response',output));
  raise exception 'in-flight source generation committed';
 exception when sqlstate 'PT409' then null; end;
 update public.source_sessions set mode='replay' where id=src;
 begin
  perform public.app_context_comparison(a,'finish',jsonb_build_object('session_id',sid,'request_id',req,'variant_id',variant,'attempt',attempt,'response',output));
  raise exception 'changed source finished';
 exception when sqlstate 'PT409' then null; end;
 update public.source_sessions set mode='simulation' where id=src;
 output:=output||jsonb_build_object('padding',repeat('x',65536-octet_length((output||'{"padding":""}'::jsonb)::text)));
 if octet_length(output::text)<>65536 then raise exception 'response boundary oracle'; end if;
 perform public.app_context_comparison(a,'finish',jsonb_build_object('session_id',sid,'request_id',req,'variant_id',variant,'attempt',attempt,'response',output));
 if (select state from public.context_comparison_requests where id=req)<>'SUCCEEDED' then raise exception 'success state failed'; end if;
 begin
  update public.context_comparison_variants set response='{}' where id=variant;
  raise exception 'saved result rewritten';
 exception when invalid_parameter_value then null; end;

 -- Retry the same variant five times. Final failure must never be scheduled again.
 created:=public.app_context_comparison(a,'create',jsonb_set(val,'{key}',to_jsonb(gen_random_uuid())));
 test_req:=(created->>'request_id')::uuid;
 for tries in 1..5 loop
  fresh_attempt:=gen_random_uuid();
  claimed:=public.app_context_comparison(a,'claim',jsonb_build_object('session_id',sid,'request_id',test_req,'attempt',fresh_attempt));
  if not (claimed->>'claimed')::boolean then raise exception 'retry % not claimed',tries; end if;
  perform public.app_context_comparison(a,'fail',jsonb_build_object('session_id',sid,'request_id',test_req,'variant_id',claimed->>'variant_id','attempt',fresh_attempt,'final',false));
 end loop;
 if (select state from public.context_comparison_variants where request_id=test_req)<>'FAILED_FINAL'
  or (select attempt_count from public.context_comparison_variants where request_id=test_req)<>5 then raise exception 'fifth-attempt boundary failed'; end if;
 if (public.app_context_comparison(a,'claim',jsonb_build_object('session_id',sid,'request_id',test_req,'attempt',gen_random_uuid()))->>'claimed')::boolean then raise exception 'sixth attempt scheduled'; end if;
 -- All immutable children reject mutations, even for the privileged writer.
 foreach t in array array['context_comparison_groups','context_comparison_inputs','context_comparison_group_variants'] loop
  begin
   execute format('update public.%I set user_id=user_id where request_id=$1',t) using req;
   raise exception 'immutable child changed: %',t;
  exception when invalid_parameter_value then null; end;
 end loop;
 -- Global storage admission accepts the exact byte boundary and rejects +1.
 select coalesce(sum(pg_total_relation_size(c.oid)),0) into retained from pg_class c join pg_namespace n on n.oid=c.relnamespace
  where n.nspname not in ('pg_catalog','information_schema') and c.relkind in ('r','m');
 select coalesce(sum(octet_length(f.input::text)::bigint+65536),0) into pending from public.forecast_request_groups f
  where f.state='RUNNING' or (f.state in ('READY','FAILED_RETRYABLE') and f.attempt_count<5);
 pending:=pending+(select count(*)*131072 from public.sandbox_forecast_requests where state in ('READY','RUNNING','FAILED_RETRYABLE'));
 pending:=pending+(select count(*)*4194304 from public.context_comparison_requests where state in ('READY','RUNNING'));
 allowance:=400000000-100000000-retained-pending;
 if allowance<0 then raise exception 'insufficient headroom for boundary test'; end if;
 perform private.check_meal_forecast_capacity(allowance);
 begin
  perform private.check_meal_forecast_capacity(allowance+1);
  raise exception 'reserve boundary exceeded';
 exception when sqlstate 'PT429' then null; end;
 -- Aggregate budget includes response reservations and decomposed child JSON.
 oversized:=review;
 group_payload:=(review->'groups'->0)||jsonb_build_object('padding',repeat('g',235000));
 oversized:=jsonb_set(oversized,'{groups}',(select jsonb_agg(group_payload||jsonb_build_object('ordinal',i,'variant_keys',(select jsonb_agg(repeat(j::text,64)) from generate_series(1,8) j))) from generate_series(0,9)i));
 oversized:=jsonb_set(oversized,'{variants}',(select jsonb_agg(definition||jsonb_build_object('key',repeat(i::text,64),'input',input||jsonb_build_object('padding',repeat('v',200000)))) from generate_series(1,8)i));
 select count(*) into x from public.context_comparison_requests where user_id=a;
 begin
  perform public.app_context_comparison(a,'create',jsonb_build_object('session_id',sid,'key',gen_random_uuid(),'value',jsonb_build_object('review',oversized,'digest',repeat('e',64))));
  raise exception 'aggregate result reservations ignored';
 exception when sqlstate 'PT429' then null; end;
 if (select count(*) from public.context_comparison_requests where user_id=a)<>x then raise exception 'budget rejection retained a parent'; end if;
 -- Two groups share C0, but distinct C2 inputs retain separate variants/links.
 oversized:=jsonb_set(review,'{variants}',jsonb_build_array(
  definition||jsonb_build_object('input',input),
  definition||jsonb_build_object('key',repeat('2',64),'context','C2','input',input||'{"authored_carbs":40}'::jsonb),
  definition||jsonb_build_object('key',repeat('3',64),'context','C2','input',input||'{"authored_carbs":80}'::jsonb)));
 oversized:=jsonb_set(oversized,'{groups}',jsonb_build_array(
  (review->'groups'->0)||jsonb_build_object('variant_keys',jsonb_build_array(repeat('a',64),repeat('2',64))),
  (review->'groups'->0)||jsonb_build_object('ordinal',1,'variant_keys',jsonb_build_array(repeat('a',64),repeat('3',64)))));
 created:=public.app_context_comparison(a,'create',jsonb_build_object('session_id',sid,'key',gen_random_uuid(),'value',jsonb_build_object('review',oversized,'digest',repeat('e',64))));
 test_req:=(created->>'request_id')::uuid;
 if (select count(*) from public.context_comparison_variants where request_id=test_req)<>3
  or (select count(*) from public.context_comparison_inputs where request_id=test_req)<>3
  or (select count(*) from public.context_comparison_group_variants where request_id=test_req)<>4
  then raise exception 'multi-group dedup/link count failed'; end if;
 begin
  insert into public.context_comparison_group_variants(user_id,request_id,group_id,variant_id)
   select a,test_req,id,variant from public.context_comparison_groups where request_id=test_req limit 1;
  raise exception 'same-owner cross-request variant linked';
 exception when foreign_key_violation then null; end;
 perform public.app_context_comparison(a,'invalidate',jsonb_build_object('session_id',sid,'request_id',test_req));
 -- Eight logical model/context identities, including a permanently blocked C3.
 oversized:=jsonb_set(review,'{variants}',(select jsonb_agg(definition||jsonb_build_object(
  'key',repeat(i::text,64),'context','C'||((i-1)%4)::text,'option',case when i<=4 then 'chronos' else 'lightgbm_frozen_diagnostic' end,
  'input',case when i=8 then null else input end,'reason',case when i=8 then 'C3_UNSUPPORTED_BY_FROZEN_EVENT_WEIGHTS' else null end)) from generate_series(1,8)i));
 oversized:=jsonb_set(oversized,'{groups,0,variant_keys}',(select jsonb_agg(repeat(i::text,64)) from generate_series(1,8)i));
 created:=public.app_context_comparison(a,'create',jsonb_build_object('session_id',sid,'key',gen_random_uuid(),'value',jsonb_build_object('review',oversized,'digest',repeat('e',64))));
 test_req:=(created->>'request_id')::uuid;
 if (select count(*) from public.context_comparison_variants where request_id=test_req)<>8
  or (select count(*) from public.context_comparison_inputs where request_id=test_req)<>7
  or (select count(*) from public.context_comparison_variants where request_id=test_req and state='BLOCKED')<>1
  then raise exception 'eight logical identities failed'; end if;
 -- Aggregate state reflects pending work first; terminal mixed outcomes are PARTIAL.
 update public.context_comparison_variants set state='SUCCEEDED',response=output where request_id=test_req and variant_key=repeat('1',64);
 update public.context_comparison_variants set state='FAILED_RETRYABLE' where request_id=test_req and variant_key=repeat('2',64);
 update public.context_comparison_variants set state='FAILED_FINAL' where request_id=test_req and variant_key in (repeat('3',64),repeat('4',64),repeat('5',64),repeat('6',64),repeat('7',64));
 perform private.refresh_context_comparison(test_req);
 if (select state from public.context_comparison_requests where id=test_req)<>'READY' then raise exception 'pending mixed batch not resumable'; end if;
 update public.context_comparison_variants set state='FAILED_FINAL' where request_id=test_req and state='FAILED_RETRYABLE';
 perform private.refresh_context_comparison(test_req);
 if (select state from public.context_comparison_requests where id=test_req)<>'PARTIAL' then raise exception 'terminal mixed batch not partial'; end if;
 -- Owner cap accepts exactly ten retained batches, then rejects the eleventh.
 loop
  select count(*) into x from public.context_comparison_requests where user_id=a;
  exit when x>=10;
  created:=public.app_context_comparison(a,'create',jsonb_set(val,'{key}',to_jsonb(gen_random_uuid())));
  perform public.app_context_comparison(a,'invalidate',jsonb_build_object('session_id',sid,'request_id',created->>'request_id'));
 end loop;
 begin
  perform public.app_context_comparison(a,'create',jsonb_set(val,'{key}',to_jsonb(gen_random_uuid())));
  raise exception 'eleventh owner batch admitted';
 exception when sqlstate 'PT429' then null; end;
 -- Remove only this transaction's extra fixture batches to leave room below.
 delete from public.context_comparison_requests where user_id=a and id<>req;
 -- A second run-scoped batch checks operator epoch fencing and atomic creation.
 val:=jsonb_set(val,'{key}',to_jsonb(gen_random_uuid()));
 created:=public.app_context_comparison(a,'create',val);
 claimed:=public.app_context_comparison(a,'claim',jsonb_build_object('session_id',sid,'request_id',created->>'request_id','attempt',attempt));
 perform public.app_set_context_comparison_control(false,'{}');
 perform public.app_set_context_comparison_control(true,array[a]);
 begin
  perform public.app_context_comparison(a,'finish',jsonb_build_object('session_id',sid,'request_id',created->>'request_id','variant_id',claimed->>'variant_id','attempt',attempt,'response',output));
  raise exception 'changed epoch committed';
 exception when sqlstate 'PT409' then null; end;
 perform public.app_context_comparison(a,'invalidate',jsonb_build_object('session_id',sid,'request_id',created->>'request_id'));
 if (select state from public.context_comparison_requests where id=(created->>'request_id')::uuid)<>'INVALIDATED' then raise exception 'invalidation failed'; end if;
 select count(*) into x from public.context_comparison_requests where user_id=a;
 begin
  perform public.app_context_comparison(a,'create',jsonb_set(jsonb_set(val,'{key}',to_jsonb(gen_random_uuid())),'{value,review,groups,0,variant_keys}','["not-a-variant"]'::jsonb));
  raise exception 'partial creation accepted';
 exception when no_data_found then null; end;
 if (select count(*) from public.context_comparison_requests where user_id=a)<>x then raise exception 'partial creation retained a parent'; end if;
 -- Session revocation blocks the RLS reader; saved data is retained.
 delete from auth.sessions where id=sid;
 perform set_config('request.jwt.claims',jsonb_build_object('sub',a,'role','authenticated','session_id',sid)::text,true);
 set local role authenticated;
 select count(*) into x from public.context_comparison_requests where id=req;
 if x<>0 then raise exception 'revoked session read leaked'; end if;
 reset role;
 -- Account deletion cascades comparison children, not the second owner.
 delete from auth.users where id=a;
 if exists(select 1 from public.context_comparison_variants where request_id=req) then raise exception 'cascade failed'; end if;
 if not exists(select 1 from auth.users where id=b) then raise exception 'other owner deleted'; end if;
end $$;
rollback;
select jsonb_build_object('fixture','generated-owners-rollback-only','checks',array['idempotency','conflict','RLS-own','RLS-other','composite-FK','immutability','claim','duplicate-claim','lease-recovery','attempt-fencing','output-shape','success','account-cascade','default-off','capability-admission','foreign-session','untagged-denial','legacy-shared-lease','epoch-fencing','invalidation','atomic-creation','revoked-session','all-child-role-grants-and-other-owner-RLS','source-mode-clock-generation','oversized-input-definition-result','23-and-25-point-results','crossed-interval','changed-source-finish','fifth-attempt-final-and-no-sixth','all-immutable-children','exact-capacity-and-plus-one','aggregate-budget-atomicity','multi-group-dedup','same-owner-cross-request-link','eight-logical-identities','pending-and-terminal-mixed-states','exact-owner-ten-plus-one','exact-input-bytes','exact-group-bytes','exact-definition-bytes','exact-response-bytes','revoked-session-during-compute','generation-change-during-compute'],'result','PASS') as validation;
