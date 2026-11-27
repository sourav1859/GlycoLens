-- Synthetic fixtures only; run in the disposable quality rehearsal transaction.
DO $$
DECLARE snap uuid:=gen_random_uuid(); rel uuid:=gen_random_uuid(); idx uuid:=gen_random_uuid(); bundle uuid:=gen_random_uuid();
 missing_id uuid:=gen_random_uuid(); conflict_id uuid:=gen_random_uuid(); valid_id uuid:=gen_random_uuid();
 owner_id uuid:=gen_random_uuid();def uuid; ordinal integer:=0; nutrient text; item jsonb; e jsonb; valid_e jsonb; prior jsonb; result jsonb; digest text;
BEGIN
 IF NOT catalog.serving_label_conflict('269g',283) OR catalog.serving_label_conflict('100 grams',100.5)
  OR catalog.serving_label_conflict('1 oz',28) OR catalog.serving_label_conflict(NULL,28)
  OR NOT catalog.serving_label_conflict('0.5 g',1) THEN RAISE EXCEPTION 'Explicit label comparison failed'; END IF;
 INSERT INTO catalog_source.snapshot(snapshot_id,package_fingerprint,manifest) VALUES(snap,repeat('f',64),'{}');
 INSERT INTO catalog_source.products(_ordinal,id,name,serving_size,serving_size_g,calories,total_carbs_g,protein_g,total_fat_g,dietary_fiber_g)
 VALUES(1,missing_id,'Synthetic missing fiber',NULL,28,90,1,6,7,0),
 (2,conflict_id,'Synthetic conflicting serving','269g',283,90,1,6,7,0),
 (3,valid_id,'Synthetic valid serving','28g',28,90,1,6,7,0);
 FOREACH nutrient IN ARRAY ARRAY['calories-energy','total-carbohydrates','protein','total-fat','dietary-fiber'] LOOP
  ordinal:=ordinal+1;def:=gen_random_uuid();
  INSERT INTO catalog_source.nutrition_definitions(_ordinal,id,nutrient_code) VALUES(ordinal,def,nutrient);
  INSERT INTO catalog_source.nutrition_facts(_ordinal,id,entity_type,entity_id,nutrient_id,amount,unit,per_amount)
  SELECT ordinal,gen_random_uuid(),'product',missing_id,def,CASE nutrient WHEN 'calories-energy' THEN 90 WHEN 'total-carbohydrates' THEN 1 WHEN 'protein' THEN 6 WHEN 'total-fat' THEN 7 END,
  CASE WHEN nutrient='calories-energy' THEN 'kcal' ELSE 'g' END,'serving' WHERE nutrient<>'dietary-fiber';
 END LOOP;
 IF catalog.product_nutrition_issues(missing_id)<>'[{"nutrient":"fiber_g","reason":"missing"}]'::jsonb THEN RAISE EXCEPTION 'Wrong missing nutrient evidence'; END IF;
 e:=jsonb_build_object('kind','product','source_id',conflict_id,'name','Synthetic conflicting serving','basis','per_100g','basis_grams','100',
 'yield_servings',NULL,'gtin','00000000000000','can_edit',false,'fingerprint',repeat('a',64),'source_fingerprint',repeat('b',64),'evidence','Synthetic quality acceptance only',
 'nutrients',jsonb_build_object('calories','100','carbs_g','1','protein_g','6','fat_g','7','fiber_g','0'));
 valid_e:=e||jsonb_build_object('source_id',valid_id,'name','Synthetic valid serving','fingerprint',repeat('c',64),'gtin',NULL);
 SELECT encode(sha256(convert_to(string_agg(value->>'fingerprint','' ORDER BY value->>'kind',(value->>'source_id')::uuid),'UTF8')),'hex') INTO digest
 FROM jsonb_array_elements(jsonb_build_array(e,valid_e));
 PERFORM public.catalog_begin_release(rel,repeat('d',64),digest,2,'{"product":2}');
 PERFORM public.catalog_import_batch(rel,jsonb_build_array(e,valid_e));PERFORM public.catalog_seal_release(rel);
 INSERT INTO catalog.active_release VALUES(true,rel);
 INSERT INTO catalog_discovery.indexes(id,snapshot_id,policy,digest,counts) VALUES(idx,snap,'full_catalog_v2',repeat('e',64),'{"product":3}');
 INSERT INTO catalog_discovery.entries(index_id,kind,source_id,name,keywords,category_ids,flags,gtin,fingerprint)
 VALUES(idx,'product',missing_id,'Synthetic missing fiber','',ARRAY[]::uuid[],32768,NULL,repeat('1',64)),
 (idx,'product',conflict_id,'Synthetic conflicting serving','',ARRAY[]::uuid[],0,NULL,repeat('2',64)),
 (idx,'product',valid_id,'Synthetic valid serving','',ARRAY[]::uuid[],0,NULL,repeat('3',64));
 UPDATE catalog_discovery.indexes SET status='sealed' WHERE id=idx;
 INSERT INTO catalog_discovery.releases(id,index_id,serving_id,status) VALUES(bundle,idx,rel,'sealed');
 INSERT INTO catalog_discovery.active_release VALUES(true,bundle);
 result:=public.catalog_discovery_detail(bundle,'product',missing_id);
 IF result->'nutrition_issues'<>'[{"nutrient":"fiber_g","reason":"missing"}]'::jsonb
  OR result->>'can_log'<>'false' OR result->>'serving_size_g'<>'28' OR result->'reported_nutrition'->>'fiber_g'<>'0' THEN RAISE EXCEPTION 'Missing-source display is incorrect'; END IF;
 result:=public.catalog_discovery_detail(bundle,'product',conflict_id);
 IF result->>'can_log'<>'false' OR result->'canonical'<>'null'::jsonb OR (result->>'flags')::integer<>33554432 THEN RAISE EXCEPTION 'Conflict detail allows logging'; END IF;
 IF public.catalog_get_entry(rel,'product',conflict_id) IS NOT NULL THEN RAISE EXCEPTION 'Legacy detail bypass'; END IF;
 IF public.catalog_barcode('00000000000000') IS NOT NULL THEN RAISE EXCEPTION 'Legacy barcode bypass'; END IF;
 IF public.catalog_get_entry(rel,'product',valid_id) IS NULL THEN RAISE EXCEPTION 'Valid product blocked'; END IF;
 result:=public.catalog_discovery_search('product','Synthetic');
 IF jsonb_array_length(result->'entries')<>3 OR (SELECT count(*) FROM jsonb_array_elements(result->'entries') r WHERE (r->>'can_log')::boolean)<>1 THEN RAISE EXCEPTION 'Search capability mismatch'; END IF;
 IF public.catalog_discovery_status()->'eligible_counts'->>'product'<>'1' THEN RAISE EXCEPTION 'Eligible count mismatch'; END IF;
 INSERT INTO auth.users(id) VALUES(owner_id);PERFORM public.app_initialize_user(owner_id);
 INSERT INTO public.catalog_favorites(user_id,kind,source_id,release_id,target)
 VALUES(owner_id,'product',conflict_id,rel,'canonical');
 IF public.catalog_favorites_v2(owner_id)->'favorites'->0->>'can_log'<>'false'
  OR public.catalog_list_favorites(owner_id)->0->>'available'<>'false' THEN RAISE EXCEPTION 'Favorite bypass'; END IF;
 item:=jsonb_build_object('kind','catalog','entity_type','product','source_id',conflict_id,'release_id',rel,'entry_fingerprint',repeat('a',64),'amount','100','unit','g');
 BEGIN PERFORM public.catalog_portion_facts(jsonb_build_array(item));RAISE EXCEPTION 'New meal bypass';EXCEPTION WHEN unique_violation THEN NULL;END;
 prior:=jsonb_build_array(jsonb_build_object('release_id',rel,'entity_type','product','source_id',conflict_id,'entry_fingerprint',repeat('a',64),'entry',e));
 result:=public.catalog_portion_facts(jsonb_build_array(item),prior);
 IF (result->'totals'->>'calories')::numeric<>100 OR (SELECT payload->>'fingerprint' FROM catalog.entries WHERE release_id=rel AND source_id=conflict_id)<>repeat('a',64) THEN RAISE EXCEPTION 'Historical snapshot rewritten'; END IF;
 IF has_function_privilege('anon','catalog.serving_label_conflict(text,numeric)','EXECUTE')
  OR has_function_privilege('authenticated','catalog.product_nutrition_issues(uuid)','EXECUTE')
  OR has_function_privilege('service_role','catalog.product_serving_conflict(uuid)','EXECUTE')
  OR has_function_privilege('authenticated','public.catalog_portion_facts(jsonb,jsonb)','EXECUTE') THEN RAISE EXCEPTION 'Private function exposed'; END IF;
END $$;
