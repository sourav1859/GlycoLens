begin;
-- service_role deliberately cannot SELECT Auth users. Expose only a boolean
-- through this fixed-search-path helper; do not broaden Auth table privileges.
create function private.comparison_test_owner(p_user uuid) returns boolean
language sql stable security definer set search_path='' as $$
 select coalesce(raw_app_meta_data->'synthetic'='true'::jsonb and
  (raw_app_meta_data->>'glycolens_disposable_test') ~ '^(dexcom-sandbox-|context-comparison-)',false)
 from auth.users where id=p_user;
$$;
revoke all on function private.comparison_test_owner(uuid) from public,anon,authenticated;
grant execute on function private.comparison_test_owner(uuid) to service_role;
create or replace function public.app_context_comparison(p_user uuid,p_op text,p_value jsonb default '{}') returns jsonb
language plpgsql security invoker set search_path='' as $$
declare permitted boolean; tagged boolean;
begin
 if not private.dexcom_session(p_user,(p_value->>'session_id')::uuid) then
  raise exception 'active session required' using errcode='PT401'; end if;
 tagged:=coalesce(private.comparison_test_owner(p_user),false);
 if p_op='capabilities' then
  select coalesce(enabled and p_user=any(allowed_users) and tagged,false) into permitted
   from private.context_comparison_control where singleton;
  return jsonb_build_object('enabled',coalesce(permitted,false));
 end if;
 if p_op in ('create','claim','finish') and not tagged then
  raise exception 'tagged disposable account required' using errcode='PT403'; end if;
 return private.app_context_comparison(p_user,p_op,p_value);
end $$;
commit;
