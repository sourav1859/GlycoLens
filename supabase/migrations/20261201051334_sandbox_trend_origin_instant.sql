-- Compare timestamp instants across JSON serializers; never rewrite snapshots.
begin;
do $$
declare definition text; old_expression text := 'payload->>''origin'' is distinct from ctx.payload->>''origin''';
begin
 definition:=pg_get_functiondef('public.app_sandbox_forecast(uuid,text,jsonb)'::regprocedure);
 if position(old_expression in definition)=0 then
  raise exception 'Expected source-time comparison was not found';
 end if;
 definition:=replace(definition,old_expression,
  '(payload->>''origin'')::timestamptz is distinct from (ctx.payload->>''origin'')::timestamptz');
 execute definition;
end $$;
commit;
