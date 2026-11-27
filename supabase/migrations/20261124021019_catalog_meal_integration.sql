-- Reviewed catalog application integration. Preserves all previous meal snapshots.
create or replace function public.app_commit_meal(p_user uuid,p_meal uuid,p_revision integer,p_key uuid,p_values jsonb)
returns jsonb language plpgsql security invoker set search_path='' as $$
declare old public.meals; current_source uuid; fact jsonb; totals jsonb; saved public.meals; receipt private.meal_requests;
  request jsonb := jsonb_build_object('meal',p_meal,'revision',p_revision,'values',p_values); result jsonb;
  new_state text := p_values->>'state'; at_time timestamptz := (p_values->>'recorded_at')::timestamptz;
begin
  if p_user is null or p_key is null or new_state not in ('planned','logged','cancelled')
      or at_time is null or p_values->>'confirmed' is distinct from 'true' then
    raise exception 'review required' using errcode='22023';
  end if;
  if p_values->>'workspace' is null or p_values->>'workspace' not in ('personal','simulation') then
    raise exception 'explicit workspace required; reload the application' using errcode='22023';
  end if;
  current_source := (p_values->>'source_session_id')::uuid;
  if ((p_values->>'workspace'='simulation') <> (current_source is not null)) then
    raise exception 'workspace/source mismatch' using errcode='22023';
  end if;
  if current_source is not null and not exists(select 1 from public.source_sessions where id=current_source and user_id=p_user) then
    raise exception 'owned source required' using errcode='22023';
  end if;
  perform pg_advisory_xact_lock(hashtextextended(p_user::text||p_key::text,0));
  select * into receipt from private.meal_requests where user_id=p_user and key=p_key;
  if found then
    if receipt.request is distinct from request then raise exception 'request key reused' using errcode='23505'; end if;
    return receipt.result;
  end if;
  if p_meal is not null then
    select * into strict old from public.meals where id=p_meal and user_id=p_user for update;
    if old.revision is distinct from p_revision then raise exception 'stale revision' using errcode='23505'; end if;
    if old.state='cancelled' then raise exception 'cancelled meal is immutable; copy it' using errcode='22023'; end if;
    if old.workspace is distinct from p_values->>'workspace' or old.source_session_id is distinct from current_source then
      raise exception 'meal workspace is immutable' using errcode='22023';
    end if;
  elsif p_revision<>0 or new_state='cancelled' then raise exception 'invalid initial state' using errcode='22023';
  end if;
  fact := private.meal_facts(p_values->'items',old.nutrition_provenance); totals := fact->'totals';
  if p_values ? 'expected_totals' and p_values->'expected_totals' is distinct from totals then
    raise exception 'displayed facts changed; review again' using errcode='23505';
  end if;
  if p_meal is null then
    insert into public.meals(user_id,recorded_at,name,idempotency_key,source_session_id,workspace)
      values(p_user,at_time,p_values->>'name',p_key,current_source,p_values->>'workspace') returning * into saved;
  else saved:=old;
  end if;
  update public.meals set recorded_at=at_time,name=p_values->>'name',state=new_state,
    consumed_at=case when new_state='logged' then (p_values->>'consumed_at')::timestamptz else null end,
    meal_type=p_values->>'meal_type',revision=case when p_meal is null then 1 else old.revision+1 end,updated_at=now(),
    calories=(totals->>'calories')::numeric,carbs_g=(totals->>'carbs_g')::numeric,protein_g=(totals->>'protein_g')::numeric,
    fat_g=(totals->>'fat_g')::numeric,fiber_g=(totals->>'fiber_g')::numeric,nutrition_provenance=fact,
    input_snapshot=coalesce(p_values->'input_snapshot','{}')
    where id=saved.id returning * into saved;
  delete from public.meal_items where meal_id=saved.id;
  insert into public.meal_items(meal_id,food_id,quantity,unit,grams)
    select saved.id,(value->>'food_id')::uuid,(value->>'grams')::numeric,'g',(value->>'grams')::numeric
      from jsonb_array_elements(fact->'food_snapshots');
  insert into public.meal_revisions(meal_id,revision,user_id,snapshot) values(saved.id,saved.revision,p_user,to_jsonb(saved)-'embedding');
  result:=jsonb_build_object('meal_id',saved.id,'revision',saved.revision);
  insert into private.meal_requests values(p_user,p_key,request,result);
  return result;
end $$;
ALTER FUNCTION private.meal_facts(jsonb,jsonb) RENAME TO provider_meal_facts;

CREATE FUNCTION public.catalog_portion_facts(p_items jsonb,p_prior jsonb DEFAULT '[]') RETURNS jsonb
LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog AS $$
DECLARE item jsonb; e jsonb; prior jsonb; amount numeric; scale numeric; nutrient_name text;
  nutrients jsonb; snapshots jsonb:='[]'; totals jsonb;
BEGIN
  IF jsonb_typeof(p_items) IS DISTINCT FROM 'array' OR jsonb_array_length(p_items) NOT BETWEEN 1 AND 100 THEN
    RAISE EXCEPTION 'Invalid bounded catalog items' USING ERRCODE='22023'; END IF;
  -- Share the pointer lock with cutover: one statement cannot mix active releases.
  PERFORM 1 FROM catalog.active_release FOR SHARE;
  FOR item IN SELECT value FROM jsonb_array_elements(p_items) LOOP
    IF item->>'kind' IS DISTINCT FROM 'catalog' OR item->>'entity_type' IS NULL
       OR item->>'entity_type' NOT IN ('recipe','ingredient','product') THEN
      RAISE EXCEPTION 'Invalid catalog item' USING ERRCODE='22023'; END IF;
    amount:=(item->>'amount')::numeric;
    IF amount IS NULL OR amount::text IN ('NaN','Infinity','-Infinity') OR amount<=0 OR amount>10000 THEN
      RAISE EXCEPTION 'Invalid portion amount' USING ERRCODE='22023'; END IF;
    SELECT value INTO prior FROM jsonb_array_elements(coalesce(p_prior,'[]'))
      WHERE value->>'release_id'=item->>'release_id' AND value->>'entity_type'=item->>'entity_type'
        AND value->>'source_id'=item->>'source_id' AND value->>'entry_fingerprint'=item->>'entry_fingerprint' LIMIT 1;
    IF prior IS NOT NULL THEN e:=prior->'entry';
    ELSE
      SELECT t.payload-'evidence'-'source_fingerprint' INTO e FROM catalog.entries t
        JOIN catalog.active_release a ON a.release_id=t.release_id
        WHERE t.release_id=(item->>'release_id')::uuid AND t.kind=item->>'entity_type' AND t.source_id=(item->>'source_id')::uuid;
    END IF;
    IF e IS NULL OR e->>'fingerprint' IS DISTINCT FROM item->>'entry_fingerprint' THEN
      RAISE EXCEPTION 'Catalog facts unavailable or changed; review again' USING ERRCODE='23505'; END IF;
    IF e->>'basis'='per_100g' AND item->>'unit'='g' THEN scale:=amount/(e->>'basis_grams')::numeric;
    ELSIF e->>'basis'='per_recipe' AND item->>'unit'='servings' THEN scale:=amount/(e->>'yield_servings')::numeric;
    ELSIF e->>'basis'='per_serving' AND item->>'unit'='servings' THEN scale:=amount;
    ELSE RAISE EXCEPTION 'Incompatible portion unit' USING ERRCODE='22023'; END IF;
    nutrients:='{}';
    FOREACH nutrient_name IN ARRAY ARRAY['calories','carbs_g','protein_g','fat_g','fiber_g'] LOOP
      nutrients:=nutrients||jsonb_build_object(nutrient_name,(e->'nutrients'->>nutrient_name)::numeric*scale);
    END LOOP;
    snapshots:=snapshots||jsonb_build_array(jsonb_build_object('release_id',item->>'release_id',
      'entity_type',item->>'entity_type','source_id',item->>'source_id','entry_fingerprint',e->>'fingerprint',
      'amount',amount,'unit',item->>'unit','entry',e,'nutrients',nutrients));
  END LOOP;
  SELECT jsonb_object_agg(n,total) INTO totals FROM (
    SELECT n,CASE WHEN bool_and(value->'nutrients'->>n IS NOT NULL) THEN sum((value->'nutrients'->>n)::numeric) END total
    FROM jsonb_array_elements(snapshots) CROSS JOIN unnest(ARRAY['calories','carbs_g','protein_g','fat_g','fiber_g']) n GROUP BY n) x;
  RETURN jsonb_build_object('totals',totals,'catalog_snapshots',snapshots);
END $$;
REVOKE ALL ON FUNCTION public.catalog_portion_facts(jsonb,jsonb) FROM PUBLIC,anon,authenticated;
GRANT EXECUTE ON FUNCTION public.catalog_portion_facts(jsonb,jsonb) TO service_role;

CREATE FUNCTION private.meal_facts(p_items jsonb,p_prior jsonb) RETURNS jsonb
LANGUAGE plpgsql SECURITY INVOKER SET search_path='' AS $$
DECLARE provider_items jsonb; catalog_items jsonb; provider jsonb; imported jsonb; totals jsonb; parts jsonb:='[]';
BEGIN
  IF jsonb_typeof(p_items) IS DISTINCT FROM 'array' OR jsonb_array_length(p_items) NOT BETWEEN 1 AND 100 THEN
    RAISE EXCEPTION 'Invalid bounded meal items' USING ERRCODE='22023'; END IF;
  SELECT coalesce(jsonb_agg(value) FILTER(WHERE value->>'kind'='catalog'),'[]'),
    coalesce(jsonb_agg(value) FILTER(WHERE value->>'kind' IS NULL),'[]') INTO catalog_items,provider_items FROM jsonb_array_elements(p_items);
  IF jsonb_array_length(catalog_items)+jsonb_array_length(provider_items)<>jsonb_array_length(p_items) THEN
    RAISE EXCEPTION 'Unknown meal item type' USING ERRCODE='22023'; END IF;
  IF jsonb_array_length(provider_items)>0 THEN
    provider:=private.provider_meal_facts(provider_items,CASE WHEN jsonb_typeof(p_prior)='array' THEN p_prior ELSE p_prior->'food_snapshots' END);
    parts:=parts||jsonb_build_array(provider->'totals');
  END IF;
  IF jsonb_array_length(catalog_items)>0 THEN
    imported:=public.catalog_portion_facts(catalog_items,p_prior->'catalog_snapshots');
    parts:=parts||jsonb_build_array(imported->'totals');
  END IF;
  SELECT jsonb_object_agg(n,total) INTO totals FROM (
    SELECT n,CASE WHEN bool_and(value->>n IS NOT NULL) THEN round(sum((value->>n)::numeric),3) END total
    FROM jsonb_array_elements(parts) CROSS JOIN unnest(ARRAY['calories','carbs_g','protein_g','fat_g','fiber_g']) n GROUP BY n) x;
  RETURN jsonb_build_object('totals',totals,'food_snapshots',coalesce(provider->'food_snapshots','[]'),
    'catalog_snapshots',coalesce(imported->'catalog_snapshots','[]'),'confirmed',true,'calculation','mixed_catalog_facts_v3');
END $$;
REVOKE ALL ON FUNCTION private.meal_facts(jsonb,jsonb) FROM PUBLIC,anon,authenticated;
GRANT EXECUTE ON FUNCTION private.meal_facts(jsonb,jsonb),private.provider_meal_facts(jsonb,jsonb) TO service_role;

CREATE FUNCTION public.app_preview_meal(p_user uuid,p_items jsonb,p_meal uuid DEFAULT NULL,p_revision integer DEFAULT 0)
RETURNS jsonb LANGUAGE plpgsql SECURITY INVOKER SET search_path='' AS $$
DECLARE old public.meals;
BEGIN
  IF p_user IS NULL THEN RAISE EXCEPTION 'Verified owner required' USING ERRCODE='22023'; END IF;
  IF p_meal IS NOT NULL THEN
    SELECT * INTO STRICT old FROM public.meals WHERE id=p_meal AND user_id=p_user;
    IF old.revision<>p_revision THEN RAISE EXCEPTION 'Stale revision' USING ERRCODE='23505'; END IF;
  END IF;
  RETURN private.meal_facts(p_items,old.nutrition_provenance);
END $$;
REVOKE ALL ON FUNCTION public.app_preview_meal(uuid,jsonb,uuid,integer) FROM PUBLIC,anon,authenticated;
GRANT EXECUTE ON FUNCTION public.app_preview_meal(uuid,jsonb,uuid,integer) TO service_role;

CREATE TABLE public.catalog_favorites (
 user_id uuid NOT NULL REFERENCES public.users(id) ON DELETE CASCADE,
 kind text NOT NULL CHECK(kind IN ('recipe','ingredient','product')),
 source_id uuid NOT NULL, release_id uuid NOT NULL, created_at timestamptz NOT NULL DEFAULT now(),
 PRIMARY KEY(user_id,kind,source_id)
);
CREATE INDEX catalog_favorites_page ON public.catalog_favorites(user_id,source_id,kind);
ALTER TABLE public.catalog_favorites ENABLE ROW LEVEL SECURITY;
REVOKE ALL ON public.catalog_favorites FROM PUBLIC,anon,authenticated;
GRANT SELECT ON public.catalog_favorites TO authenticated;
CREATE POLICY owner_read ON public.catalog_favorites FOR SELECT TO authenticated USING((SELECT auth.uid())=user_id);
CREATE POLICY active_session_gate ON public.catalog_favorites AS RESTRICTIVE FOR ALL TO authenticated USING((SELECT private.session_is_active()));

CREATE FUNCTION public.catalog_set_favorite(p_user uuid,p_release uuid,p_kind text,p_source uuid,p_enabled boolean)
RETURNS boolean LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog AS $$
BEGIN
 IF p_user IS NULL OR p_enabled IS NULL THEN RAISE EXCEPTION 'Verified owner required' USING ERRCODE='22023'; END IF;
 IF NOT p_enabled THEN DELETE FROM public.catalog_favorites WHERE user_id=p_user AND kind=p_kind AND source_id=p_source; RETURN false; END IF;
 PERFORM pg_advisory_xact_lock(hashtextextended('catalog_favorites:'||p_user::text,0));
 IF NOT EXISTS(SELECT 1 FROM catalog.entries e JOIN catalog.active_release a ON a.release_id=e.release_id
   WHERE e.release_id=p_release AND e.kind=p_kind AND e.source_id=p_source) THEN
   RAISE EXCEPTION 'Active catalog entry required' USING ERRCODE='23505'; END IF;
 IF (SELECT count(*) FROM public.catalog_favorites WHERE user_id=p_user)>=1000 AND NOT EXISTS(
   SELECT 1 FROM public.catalog_favorites WHERE user_id=p_user AND kind=p_kind AND source_id=p_source) THEN
   RAISE EXCEPTION 'Favorite limit reached' USING ERRCODE='22023'; END IF;
 INSERT INTO public.catalog_favorites(user_id,kind,source_id,release_id) VALUES(p_user,p_kind,p_source,p_release)
   ON CONFLICT(user_id,kind,source_id) DO UPDATE SET release_id=excluded.release_id;
 RETURN true;
END $$;
CREATE FUNCTION public.catalog_list_favorites(p_user uuid,p_after uuid DEFAULT NULL) RETURNS jsonb
LANGUAGE sql STABLE SECURITY DEFINER SET search_path=pg_catalog AS $$
 SELECT coalesce(jsonb_agg(row),'[]') FROM (
   SELECT f.kind,f.source_id,f.release_id,e.payload->>'name' AS name,a.release_id IS NOT NULL AS available
   FROM public.catalog_favorites f LEFT JOIN catalog.entries e ON e.release_id=f.release_id AND e.kind=f.kind AND e.source_id=f.source_id
   LEFT JOIN catalog.active_release a ON a.release_id=e.release_id
   WHERE f.user_id=p_user AND (p_after IS NULL OR f.source_id>p_after) ORDER BY f.source_id,f.kind LIMIT 25) row
$$;
REVOKE ALL ON FUNCTION public.catalog_set_favorite(uuid,uuid,text,uuid,boolean),public.catalog_list_favorites(uuid,uuid) FROM PUBLIC,anon,authenticated;
GRANT EXECUTE ON FUNCTION public.catalog_set_favorite(uuid,uuid,text,uuid,boolean),public.catalog_list_favorites(uuid,uuid) TO service_role;

CREATE FUNCTION public.catalog_barcode(p_gtin text) RETURNS jsonb
LANGUAGE sql STABLE SECURITY DEFINER SET search_path=pg_catalog AS $$
 SELECT jsonb_build_object('release_id',e.release_id,'kind',e.kind,'source_id',e.source_id,'entry',e.payload-'evidence'-'source_fingerprint')
 FROM catalog.entries e JOIN catalog.active_release a ON a.release_id=e.release_id
 WHERE e.gtin=p_gtin AND e.kind='product'
$$;
CREATE FUNCTION public.catalog_deactivate_release(p_expected uuid) RETURNS boolean
LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog AS $$
BEGIN
 DELETE FROM catalog.active_release WHERE release_id=p_expected;
 RETURN FOUND;
END $$;
REVOKE ALL ON FUNCTION public.catalog_barcode(text),public.catalog_deactivate_release(uuid) FROM PUBLIC,anon,authenticated;
GRANT EXECUTE ON FUNCTION public.catalog_barcode(text),public.catalog_deactivate_release(uuid) TO service_role;
