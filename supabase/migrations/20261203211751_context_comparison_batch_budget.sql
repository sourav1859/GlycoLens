begin;
-- Bound the decomposed stored JSON plus worst-case future responses, not only
-- the incoming review. A rejection rolls back the entire RPC statement.
create or replace function public.app_context_comparison(p_user uuid,p_op text,p_value jsonb default '{}') returns jsonb
language plpgsql security invoker set search_path='' as $$
declare permitted boolean; tagged boolean; result jsonb; rid uuid; retained bigint; pending bigint;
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
 result:=private.app_context_comparison(p_user,p_op,p_value);
 if p_op in ('create','finish') then
  rid:=case when p_op='create' then (result->>'request_id')::uuid else (p_value->>'request_id')::uuid end;
  select coalesce(sum(bytes),0) into retained from (
   select octet_length(review::text)::bigint as bytes from public.context_comparison_requests where user_id=p_user and id=rid
   union all select octet_length(input::text)::bigint from public.context_comparison_groups where user_id=p_user and request_id=rid
   union all select octet_length(payload::text)::bigint from public.context_comparison_inputs where user_id=p_user and request_id=rid
   union all select octet_length(definition::text)::bigint+coalesce(octet_length(response::text),0) from public.context_comparison_variants where user_id=p_user and request_id=rid
  ) stored;
  select count(*)*65536 into pending from public.context_comparison_variants
   where user_id=p_user and request_id=rid and input_id is not null and response is null;
  if retained+pending>4194304 then
   raise exception 'comparison batch storage budget exceeded' using errcode='PT429'; end if;
 end if;
 return result;
end $$;
revoke all on function public.app_context_comparison(uuid,text,jsonb) from public,anon,authenticated;
grant execute on function public.app_context_comparison(uuid,text,jsonb) to service_role;
commit;
