-- Scoped managed-dev transaction: only generated fixture owners; no retained rows.
begin;
set local statement_timeout='30s';
do $$
declare a uuid:=gen_random_uuid(); b uuid:=gen_random_uuid(); sid uuid:=gen_random_uuid(); bsid uuid:=gen_random_uuid();
 src uuid:=gen_random_uuid(); mid uuid:=gen_random_uuid(); req uuid; variant uuid; old_attempt uuid:=gen_random_uuid();
 attempt uuid:=gen_random_uuid(); control_epoch uuid; review jsonb; input jsonb; definition jsonb; output jsonb; val jsonb; m jsonb; source jsonb;
 created jsonb; claimed jsonb; x integer;
begin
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
 perform public.app_context_comparison(a,'finish',jsonb_build_object('session_id',sid,'request_id',req,'variant_id',variant,'attempt',attempt,'response',output));
 if (select state from public.context_comparison_requests where id=req)<>'SUCCEEDED' then raise exception 'success state failed'; end if;
 begin
  update public.context_comparison_variants set response='{}' where id=variant;
  raise exception 'saved result rewritten';
 exception when invalid_parameter_value then null; end;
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
select jsonb_build_object('fixture','generated-owners-rollback-only','checks',array['idempotency','conflict','RLS-own','RLS-other','composite-FK','immutability','claim','duplicate-claim','lease-recovery','attempt-fencing','output-shape','success','account-cascade','default-off','capability-admission','foreign-session','untagged-denial','legacy-shared-lease','epoch-fencing','invalidation','atomic-creation','revoked-session'],'result','PASS') as validation;
