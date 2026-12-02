-- Exact companion cleanup for an explicitly approved committed claim test.
-- Disable/rotate before deleting; never reset the project or delete other owners.
begin;
select public.app_set_sandbox_forecast_control(false);
commit;
-- Persist disabled control even if an owner-tag check subsequently fails.
begin;
do $$ begin
 assert not exists(select 1 from auth.users where id='00000000-0000-4000-8000-000000002591'
  and raw_app_meta_data->>'glycolens_disposable_test' is distinct from 'dexcom-sandbox-df25-contention');
end $$;
delete from auth.sessions where user_id='00000000-0000-4000-8000-000000002591'
 and exists(select 1 from auth.users where id='00000000-0000-4000-8000-000000002591'
 and raw_app_meta_data->>'glycolens_disposable_test'='dexcom-sandbox-df25-contention');
delete from auth.users where id='00000000-0000-4000-8000-000000002591'
 and raw_app_meta_data->>'glycolens_disposable_test'='dexcom-sandbox-df25-contention';
commit;
