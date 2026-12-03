begin;
-- Preserve the exact reviewed virtual source identity through claim and finish.
-- Additive guard only: no rows, admission controls or saved results are rewritten.
create or replace function private.comparison_source_current(p_review jsonb,p_user uuid) returns boolean
language plpgsql security invoker set search_path='' as $$
declare g jsonb; meal jsonb; s public.source_sessions; m public.meals;
begin
 select * into s from public.source_sessions where id=(p_review->'source'->>'id')::uuid and user_id=p_user;
 if not found or s.mode not in ('simulation','replay')
  or s.mode is distinct from p_review->'source'->>'mode'
  or s.metadata is distinct from p_review->'source'->'metadata'
  or s.clock_at is distinct from (p_review->'source'->>'clock_at')::timestamptz then return false; end if;
 for g in select value from jsonb_array_elements(p_review->'groups') loop
  for meal in select value from jsonb_array_elements(g->'meals') loop
   select * into m from public.meals where id=(meal->>'id')::uuid and user_id=p_user;
   if not found or m.state='cancelled' or m.revision is distinct from (meal->>'revision')::integer
    or m.workspace is distinct from meal->>'workspace' then return false; end if;
  end loop;
 end loop;
 return true;
end $$;
revoke all on function private.comparison_source_current(jsonb,uuid) from public,anon,authenticated;
grant execute on function private.comparison_source_current(jsonb,uuid) to service_role;
commit;
