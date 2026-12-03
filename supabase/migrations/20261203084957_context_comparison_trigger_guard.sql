begin;
create or replace function private.context_comparison_immutable() returns trigger
language plpgsql security invoker set search_path='' as $$
begin
 if tg_table_name in ('context_comparison_groups','context_comparison_inputs','context_comparison_group_variants')
 or (tg_table_name='context_comparison_requests' and (to_jsonb(new)-'state') is distinct from (to_jsonb(old)-'state'))
 or (tg_table_name='context_comparison_variants' and (
  (to_jsonb(new)-array['state','attempt','attempt_count','lease_until','error_code','response']) is distinct from
  (to_jsonb(old)-array['state','attempt','attempt_count','lease_until','error_code','response']) or to_jsonb(old)->>'response' is not null))
 then raise exception 'immutable comparison' using errcode='22023'; end if;
 return new;
end $$;
commit;
