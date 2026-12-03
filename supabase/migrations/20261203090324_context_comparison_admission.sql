begin;
-- Preserve the reviewed implementation while adding a non-disclosing availability
-- operation and signed disposable-account admission. No existing data is rewritten.
alter function public.app_context_comparison(uuid,text,jsonb) set schema private;
create function public.app_context_comparison(p_user uuid,p_op text,p_value jsonb default '{}') returns jsonb
language plpgsql security invoker set search_path='' as $$
declare permitted boolean; tagged boolean;
begin
 if not private.dexcom_session(p_user,(p_value->>'session_id')::uuid) then
  raise exception 'active session required' using errcode='PT401'; end if;
 select coalesce((raw_app_meta_data->>'synthetic')::boolean,false)
  and coalesce(raw_app_meta_data->>'glycolens_disposable_test','') ~ '^(dexcom-sandbox-|context-comparison-)'
  into tagged from auth.users where id=p_user;
 if p_op='capabilities' then
  select coalesce(enabled and p_user=any(allowed_users) and tagged,false) into permitted
   from private.context_comparison_control where singleton;
  return jsonb_build_object('enabled',coalesce(permitted,false));
 end if;
 if p_op in ('create','claim','finish') and not coalesce(tagged,false) then
  raise exception 'tagged disposable account required' using errcode='PT403'; end if;
 return private.app_context_comparison(p_user,p_op,p_value);
end $$;
revoke all on function public.app_context_comparison(uuid,text,jsonb) from public,anon,authenticated;
grant execute on function public.app_context_comparison(uuid,text,jsonb) to service_role;

-- Serialize legacy selected-meal claims against comparison/sandbox admission.
-- The deployed single API worker additionally shares the existing process lock
-- with direct legacy forecasts. Multiple API workers are not an admitted topology.
alter function public.app_claim_forecast_group(uuid,uuid,uuid,uuid) set schema private;
create function public.app_claim_forecast_group(p_user uuid,p_request uuid,p_group uuid,p_attempt uuid) returns jsonb
language plpgsql security invoker set search_path='' as $$
declare shared private.sandbox_forecast_control;
begin
 select * into strict shared from private.sandbox_forecast_control where singleton for update;
 if shared.active_request is not null and shared.lease_until>now() then
  raise exception 'research computation busy' using errcode='PT429'; end if;
 return private.app_claim_forecast_group(p_user,p_request,p_group,p_attempt);
end $$;
revoke all on function public.app_claim_forecast_group(uuid,uuid,uuid,uuid) from public,anon,authenticated;
grant execute on function public.app_claim_forecast_group(uuid,uuid,uuid,uuid) to service_role;
commit;
