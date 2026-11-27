-- Tagged synthetic transaction. ALL fixtures, active-pointer changes and account rows roll back.
DO $$
DECLARE owner_id uuid:=gen_random_uuid(); other_id uuid:=gen_random_uuid(); sid uuid:=gen_random_uuid();
 r uuid:=gen_random_uuid(); recipe_id uuid:=gen_random_uuid(); ingredient_id uuid:=gen_random_uuid(); food_id uuid:=gen_random_uuid();
 e jsonb; ing jsonb; digest text; item jsonb; items jsonb; facts jsonb; values_to_save jsonb; saved jsonb; meal_id uuid;
 k uuid:=gen_random_uuid(); previous jsonb; prior_active uuid;
BEGIN
 BEGIN
  INSERT INTO auth.users(id) VALUES(owner_id),(other_id);
  INSERT INTO auth.sessions(id,user_id) VALUES(sid,owner_id);
  PERFORM public.app_initialize_user(owner_id); PERFORM public.app_initialize_user(other_id);
  e:=jsonb_build_object('kind','recipe','source_id',recipe_id,'name','Synthetic typed recipe',
    'basis','per_recipe','yield_servings','4','basis_grams',NULL,'gtin',NULL,'can_edit',false,
    'fingerprint',repeat('a',64),'source_fingerprint',repeat('b',64),'evidence','Synthetic SQL acceptance only',
    'nutrients',jsonb_build_object('calories','800','carbs_g','100','protein_g','40','fat_g','20','fiber_g','10'));
  ing:=e||jsonb_build_object('kind','ingredient','source_id',ingredient_id,'name','Synthetic ingredient',
    'basis','per_100g','basis_grams','100','yield_servings',NULL,'fingerprint',repeat('c',64));
  digest:=encode(sha256(convert_to(repeat('c',64)||repeat('a',64),'UTF8')),'hex');
  PERFORM public.catalog_begin_release(r,repeat('d',64),digest,2,'{"recipe":1,"ingredient":1}');
  PERFORM public.catalog_import_batch(r,jsonb_build_array(e,ing));
  PERFORM public.catalog_seal_release(r); PERFORM public.catalog_activate_release(r);
  item:=jsonb_build_object('kind','catalog','release_id',r,'entity_type','recipe','source_id',recipe_id,
    'entry_fingerprint',repeat('a',64),'amount','1.5','unit','servings');
  facts:=public.app_preview_meal(owner_id,jsonb_build_array(item),NULL,0);
  IF (facts->'totals'->>'calories')::numeric<>300 THEN RAISE EXCEPTION 'Double scaled recipe'; END IF;
  IF (facts->'catalog_snapshots'->0->>'unit')<>'servings' OR facts->'catalog_snapshots'->0 ? 'grams' THEN RAISE EXCEPTION 'Invented grams'; END IF;
  BEGIN PERFORM public.catalog_portion_facts(jsonb_build_array(item||'{"unit":"g"}')); RAISE EXCEPTION 'Accepted recipe grams'; EXCEPTION WHEN invalid_parameter_value THEN NULL; END;
  BEGIN PERFORM public.catalog_portion_facts(jsonb_build_array(item||jsonb_build_object('entry_fingerprint',repeat('e',64)))); RAISE EXCEPTION 'Accepted stale facts'; EXCEPTION WHEN unique_violation THEN NULL; END;
  INSERT INTO public.foods(id,name,source,source_food_id,calories,carbs_g,protein_g,fat_g,fiber_g)
    VALUES(food_id,'Synthetic legacy food','synthetic',food_id::text,100,20,6,3,NULL);
  items:=jsonb_build_array(item,jsonb_build_object('food_id',food_id,'grams',50));
  facts:=public.app_preview_meal(owner_id,items,NULL,0);
  IF (facts->'totals'->>'calories')::numeric<>350 OR facts->'totals'->>'fiber_g' IS NOT NULL THEN RAISE EXCEPTION 'Mixed/unknown totals wrong'; END IF;
  values_to_save:=jsonb_build_object('workspace','personal','source_session_id',NULL,'name','Synthetic mixed catalog meal',
    'recorded_at','2026-11-23T12:00:00Z','confirmed',true,'state','logged','consumed_at','2026-11-23T12:00:00Z',
    'items',items,'expected_totals',facts->'totals');
  saved:=public.app_commit_meal(owner_id,NULL,0,k,values_to_save); meal_id:=(saved->>'meal_id')::uuid;
  IF public.app_commit_meal(owner_id,NULL,0,k,values_to_save) IS DISTINCT FROM saved THEN RAISE EXCEPTION 'Retry not idempotent'; END IF;
  IF (SELECT calories FROM public.meals WHERE id=meal_id)<>350 OR (SELECT count(*) FROM public.meal_items mi WHERE mi.meal_id=(saved->>'meal_id')::uuid)<>1 THEN RAISE EXCEPTION 'Saved totals/provider rows wrong'; END IF;
  BEGIN PERFORM public.app_commit_meal(owner_id,NULL,0,gen_random_uuid(),values_to_save||'{"expected_totals":{}}'); RAISE EXCEPTION 'Accepted wrong displayed totals'; EXCEPTION WHEN unique_violation THEN NULL; END;
  BEGIN PERFORM public.app_preview_meal(other_id,items,meal_id,1); RAISE EXCEPTION 'Cross-owner meal read'; EXCEPTION WHEN no_data_found THEN NULL; END;
  BEGIN PERFORM public.app_commit_meal(owner_id,meal_id,99,gen_random_uuid(),values_to_save); RAISE EXCEPTION 'Accepted stale revision'; EXCEPTION WHEN unique_violation THEN NULL; END;
  PERFORM public.catalog_set_favorite(owner_id,r,'recipe',recipe_id,true);
  PERFORM public.catalog_set_favorite(owner_id,r,'recipe',recipe_id,true);
  IF jsonb_array_length(public.catalog_list_favorites(owner_id))<>1 OR public.catalog_list_favorites(other_id)<>'[]'::jsonb THEN RAISE EXCEPTION 'Favorite ownership/retry failure'; END IF;
  PERFORM set_config('request.jwt.claims',jsonb_build_object('sub',owner_id,'session_id',sid)::text,true);
  SET LOCAL ROLE authenticated;
  IF (SELECT count(*) FROM public.catalog_favorites)<>1 THEN RAISE EXCEPTION 'Owner RLS failure'; END IF;
  RESET ROLE;
  PERFORM set_config('request.jwt.claims',jsonb_build_object('sub',other_id,'session_id',sid)::text,true);
  SET LOCAL ROLE authenticated;
  IF (SELECT count(*) FROM public.catalog_favorites)<>0 THEN RAISE EXCEPTION 'Cross-owner RLS failure'; END IF;
  RESET ROLE;
  previous:=(SELECT nutrition_provenance FROM public.meals WHERE id=meal_id);
  IF NOT public.catalog_deactivate_release(r) THEN RAISE EXCEPTION 'First-release disable failure'; END IF;
  IF public.catalog_search('Synthetic','recipe',NULL)<>'[]'::jsonb THEN RAISE EXCEPTION 'Disabled catalog remained visible'; END IF;
  facts:=public.app_preview_meal(owner_id,items,meal_id,1);
  IF facts->'totals' IS DISTINCT FROM previous->'totals' THEN RAISE EXCEPTION 'Frozen historical facts changed'; END IF;
  BEGIN PERFORM public.app_preview_meal(owner_id,jsonb_build_array(item),NULL,0); RAISE EXCEPTION 'New meal used inactive release'; EXCEPTION WHEN unique_violation THEN NULL; END;
  IF public.catalog_list_favorites(owner_id)->0->>'available'<>'false' THEN RAISE EXCEPTION 'Stale favorite not marked'; END IF;
  values_to_save:=values_to_save||'{"state":"cancelled","consumed_at":null}';
  PERFORM public.app_commit_meal(owner_id,meal_id,1,gen_random_uuid(),values_to_save);
  IF (SELECT state FROM public.meals WHERE id=meal_id)<>'cancelled' THEN RAISE EXCEPTION 'Catalog cancellation failed'; END IF;
  PERFORM public.catalog_activate_release(r);
  IF public.catalog_get_entry(r,'recipe',recipe_id) IS NULL THEN RAISE EXCEPTION 'Rollback failed'; END IF;
  DELETE FROM auth.users WHERE id=owner_id;
  IF EXISTS(SELECT 1 FROM public.catalog_favorites WHERE user_id=owner_id) OR EXISTS(SELECT 1 FROM public.meals WHERE user_id=owner_id) THEN RAISE EXCEPTION 'Account cascade failure'; END IF;
  RAISE EXCEPTION USING ERRCODE='ZX002',MESSAGE='Rollback synthetic acceptance';
 EXCEPTION WHEN SQLSTATE 'ZX002' THEN NULL;
 END;
 IF EXISTS(SELECT 1 FROM public.users WHERE id IN(owner_id,other_id)) THEN RAISE EXCEPTION 'Synthetic cleanup failed'; END IF;
END $$;
SELECT 'PASS' AS catalog_typed_meals_favorites_rls_freeze_disable_rollback;
