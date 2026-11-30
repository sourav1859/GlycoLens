-- Additive UI reads; sealed catalog data and admission policy are unchanged.
BEGIN;
CREATE FUNCTION public.catalog_discovery_search_v2(
 p_kind text,p_query text,p_cuisine uuid DEFAULT NULL,p_category uuid DEFAULT NULL,
 p_release uuid DEFAULT NULL,p_after jsonb DEFAULT NULL,p_filters jsonb DEFAULT '{}'::jsonb,
 p_sort text DEFAULT 'relevance') RETURNS jsonb
LANGUAGE plpgsql STABLE SECURITY DEFINER SET search_path=pg_catalog AS $$
DECLARE b catalog_discovery.releases; rows jsonb; nxt jsonb; matches bigint; q tsquery;
BEGIN
 IF p_kind NOT IN('recipe','product','ingredient') OR p_kind IS NULL OR p_query IS NULL
 OR length(p_query)>100 OR length(p_query)=1 OR p_sort NOT IN('relevance','name_asc','name_desc','time_asc')
 OR (p_kind<>'recipe' AND (p_sort='time_asc' OR p_filters ?| array['meal_types','difficulties','max_minutes','nutrition']))
 OR jsonb_typeof(p_filters)<>'object' THEN RAISE EXCEPTION 'Invalid query' USING ERRCODE='22023'; END IF;
 SELECT d.* INTO STRICT b FROM catalog_discovery.active_release a JOIN catalog_discovery.releases d ON d.id=a.release_id
 JOIN catalog.active_release c ON c.release_id=d.serving_id;
 IF p_release IS NOT NULL AND p_release<>b.id THEN RAISE EXCEPTION 'Restart search' USING ERRCODE='23505'; END IF;
 q:=websearch_to_tsquery('simple'::regconfig,p_query);
 WITH hits AS MATERIALIZED (
 SELECT e.kind,e.source_id,e.name,e.flags | CASE WHEN e.kind='product' AND catalog.product_serving_conflict(e.source_id) THEN 33554432 ELSE 0 END flags,
 e.gtin IS NOT NULL can_lookup_barcode,c.source_id IS NOT NULL can_log,
 coalesce(jsonb_array_length(c.payload->'components')>0,false) can_customize_draft,
 CASE WHEN p_sort='relevance' THEN CASE WHEN lower(e.name)=lower(p_query) THEN 0 WHEN starts_with(lower(e.name),lower(p_query)) THEN 1 ELSE 2 END ELSE 0 END bucket,
 CASE WHEN p_sort='time_asc' THEN coalesce(r.total_time_minutes,9223372036854775807) ELSE 0 END sort_time,
 lower(e.name) COLLATE "C" sort_name,r.total_time_minutes total_minutes,r.difficulty,r.meal_type,
 c.payload->'nutrients' nutrients,c.payload->>'basis' basis,c.payload->>'yield_servings' yield_servings,
 CASE WHEN c.payload->>'basis'='per_recipe' THEN nullif((c.payload->>'yield_servings')::numeric,0) ELSE 1 END divisor
 FROM catalog_discovery.entries e
 LEFT JOIN catalog.entries c ON c.release_id=b.serving_id AND c.kind=e.kind AND c.source_id=e.source_id
 AND (e.kind<>'product' OR NOT catalog.product_serving_conflict(e.source_id))
 LEFT JOIN catalog_source.recipes r ON e.kind='recipe' AND r.id=e.source_id
 WHERE e.index_id=b.index_id AND e.kind=p_kind AND (p_query='' OR e.fts@@q OR starts_with(lower(e.name),lower(p_query)))
 AND (p_cuisine IS NULL OR e.cuisine_id=p_cuisine) AND (p_category IS NULL OR p_category=ANY(e.category_ids))
 AND (NOT coalesce((p_filters->>'can_log')::boolean,false) OR c.source_id IS NOT NULL)
 AND (NOT p_filters ? 'meal_types' OR r.meal_type IN(SELECT jsonb_array_elements_text(p_filters->'meal_types')))
 AND (NOT p_filters ? 'difficulties' OR r.difficulty IN(SELECT jsonb_array_elements_text(p_filters->'difficulties')))
 AND (NOT p_filters ? 'max_minutes' OR r.total_time_minutes <= (p_filters->>'max_minutes')::integer)
 ), filtered AS MATERIALIZED (
 SELECT * FROM hits WHERE NOT EXISTS (
 SELECT 1 FROM jsonb_array_elements_text(coalesce(p_filters->'nutrition','[]')) n
 WHERE NOT coalesce(CASE n
 WHEN 'high_protein' THEN (nutrients->>'protein_g')::numeric/divisor>=25
 WHEN 'low_carb' THEN (nutrients->>'carbs_g')::numeric/divisor<30
 WHEN 'low_calorie' THEN (nutrients->>'calories')::numeric/divisor<400
 WHEN 'low_fat' THEN (nutrients->>'fat_g')::numeric/divisor<15
 WHEN 'high_fiber' THEN (nutrients->>'fiber_g')::numeric/divisor>=8 ELSE false END,false))
 ), page AS (
 SELECT * FROM filtered WHERE p_after IS NULL OR
 CASE WHEN p_sort='name_desc' THEN (bucket,sort_time,sort_name,source_id)<((p_after->>'bucket')::integer,(p_after->>'time')::bigint,(p_after->>'name') COLLATE "C",(p_after->>'id')::uuid)
 ELSE (bucket,sort_time,sort_name,source_id)>((p_after->>'bucket')::integer,(p_after->>'time')::bigint,(p_after->>'name') COLLATE "C",(p_after->>'id')::uuid) END
 ORDER BY bucket,sort_time,CASE WHEN p_sort<>'name_desc' THEN sort_name END COLLATE "C",CASE WHEN p_sort='name_desc' THEN sort_name END COLLATE "C" DESC,
 CASE WHEN p_sort<>'name_desc' THEN source_id END,CASE WHEN p_sort='name_desc' THEN source_id END DESC LIMIT 26
 ) SELECT (SELECT count(*) FROM filtered),coalesce(jsonb_agg(to_jsonb(page) ORDER BY bucket,sort_time,
 CASE WHEN p_sort<>'name_desc' THEN sort_name END COLLATE "C",CASE WHEN p_sort='name_desc' THEN sort_name END COLLATE "C" DESC,
 CASE WHEN p_sort<>'name_desc' THEN source_id END,CASE WHEN p_sort='name_desc' THEN source_id END DESC),'[]') INTO matches,rows FROM page;
 IF jsonb_array_length(rows)>25 THEN
 nxt:=jsonb_build_object('bucket',rows->24->'bucket','time',rows->24->'sort_time','name',rows->24->'sort_name','id',rows->24->'source_id'); rows:=rows-25; END IF;
 -- Enrich only the bounded page, never call detail per card.
 SELECT coalesce(jsonb_agg((v-'bucket'-'sort_time'-'sort_name'-'nutrients'-'divisor'-'basis'-'yield_servings') ||
 jsonb_build_object('image_url',CASE p_kind WHEN 'recipe' THEN (SELECT image_url FROM catalog_source.recipes WHERE id=(v->>'source_id')::uuid)
 WHEN 'product' THEN (SELECT image_url FROM catalog_source.products WHERE id=(v->>'source_id')::uuid) END,
 'brand',CASE WHEN p_kind='product' THEN (SELECT brand FROM catalog_source.products WHERE id=(v->>'source_id')::uuid) END,
 'display_basis',CASE WHEN p_kind='recipe' THEN 'per_serving' ELSE v->>'basis' END,
 'display_nutrition',CASE WHEN v->'nutrients' IS NULL OR v->'nutrients'='null'::jsonb THEN NULL ELSE
 (SELECT jsonb_object_agg(key,(value#>>'{}')::numeric/nullif((v->>'divisor')::numeric,0)) FROM jsonb_each(v->'nutrients')) END) ORDER BY ord),'[]') INTO rows
 FROM jsonb_array_elements(rows) WITH ORDINALITY x(v,ord);
 RETURN jsonb_build_object('release_id',b.id,'entries',rows,'match_count',matches,'next_after',nxt);
END $$;
REVOKE ALL ON FUNCTION public.catalog_discovery_search_v2(text,text,uuid,uuid,uuid,jsonb,jsonb,text) FROM PUBLIC,anon,authenticated;
GRANT EXECUTE ON FUNCTION public.catalog_discovery_search_v2(text,text,uuid,uuid,uuid,jsonb,jsonb,text) TO service_role;

CREATE OR REPLACE FUNCTION public.catalog_discovery_detail(p_release uuid,p_kind text,p_source uuid) RETURNS jsonb
LANGUAGE plpgsql STABLE SECURITY DEFINER SET search_path=pg_catalog AS $$
DECLARE b catalog_discovery.releases; e catalog_discovery.entries; c jsonb; s jsonb; p jsonb; basis text; facts jsonb;
BEGIN
 SELECT d.* INTO b FROM catalog_discovery.active_release a JOIN catalog_discovery.releases d ON d.id=a.release_id JOIN catalog.active_release ca ON ca.release_id=d.serving_id WHERE d.id=p_release;
 IF NOT FOUND THEN RAISE EXCEPTION 'Catalog changed; search again' USING ERRCODE='23505'; END IF;
 SELECT * INTO e FROM catalog_discovery.entries WHERE index_id=b.index_id AND kind=p_kind AND source_id=p_source;
 IF NOT FOUND THEN RETURN NULL; END IF;
 SELECT payload-'evidence'-'source_fingerprint' INTO c FROM catalog.entries WHERE release_id=b.serving_id AND kind=p_kind AND source_id=p_source;
 IF p_kind='recipe' THEN
  SELECT to_jsonb(r) INTO s FROM catalog_source.recipes r WHERE id=p_source;
  SELECT to_jsonb(r) INTO p FROM catalog_source.recipe_nutrition_profiles r WHERE recipe_id=p_source;
  basis:=p->>'per_basis';
 ELSIF p_kind='product' THEN
  SELECT to_jsonb(r) INTO s FROM catalog_source.products r WHERE id=p_source; p:=s;
  IF catalog.product_serving_conflict(p_source) THEN e.flags:=e.flags | 33554432; c:=NULL; END IF;
  SELECT CASE WHEN count(*)>0 AND bool_and(per_amount IN('serving','per_serving')) THEN 'per_serving' END INTO basis FROM catalog_source.nutrition_facts WHERE entity_type='product' AND entity_id=p_source;
 ELSE
  SELECT to_jsonb(r) INTO s FROM catalog_source.ingredients r WHERE id=p_source; p:=s;
  SELECT CASE WHEN count(*)>0 AND bool_and(per_amount='per_100g') THEN 'per_100g' END INTO basis FROM catalog_source.nutrition_facts WHERE entity_type='ingredient' AND entity_id=p_source;
 END IF;
 facts:=jsonb_build_object('calories',p->>'calories','carbs_g',p->>'total_carbs_g','protein_g',p->>'protein_g','fat_g',p->>'total_fat_g','fiber_g',p->>'dietary_fiber_g');
 RETURN jsonb_build_object('discovery_release_id',b.id,'snapshot_id',(SELECT snapshot_id FROM catalog_discovery.indexes WHERE id=b.index_id),'kind',e.kind,'source_id',e.source_id,'name',e.name,'flags',e.flags,
  'nutrition_issues',CASE WHEN p_kind='product' THEN catalog.product_nutrition_issues(p_source) ELSE '[]'::jsonb END,
  'image_url',s->>'image_url','brand',s->>'brand','description',s->>'description','instructions',s->'instructions','source_url',coalesce(s->>'source_url',s->>'product_url'),
  'source_label',coalesce(s->>'source_type',s->>'source_system','Source catalog'),'reported_nutrition',facts,'reported_basis',basis,
  'servings',s->>'servings','serving_size_g',p->>'serving_size_g',
  'details',jsonb_strip_nulls(jsonb_build_object('serving_grams',p->>'serving_size_g','prep_minutes',s->>'prep_time_minutes','cook_minutes',s->>'cook_time_minutes','total_minutes',s->>'total_time_minutes','difficulty',s->>'difficulty','meal_type',s->>'meal_type','serving_label',s->>'serving_size','package_grams',s->>'package_weight_g','servings_per_package',s->>'servings_per_container','ingredient_category',s->>'category','ingredient_type',s->>'ingredient_type','common_names',s->'common_names')),
  'can_log',c IS NOT NULL,'can_customize_draft',coalesce(jsonb_array_length(c->'components')>0,false),'can_lookup_barcode',e.gtin IS NOT NULL,
  'canonical',CASE WHEN c IS NULL THEN NULL ELSE jsonb_build_object('release_id',b.serving_id,'kind',e.kind,'source_id',e.source_id,'entry',c) END);
END $$;


-- Authenticated, RLS-protected complete period summaries, independent of event pagination.
CREATE FUNCTION public.meal_calendar(p_start date,p_end date,p_timezone text) RETURNS jsonb
LANGUAGE plpgsql STABLE SECURITY INVOKER SET search_path=pg_catalog AS $$
DECLARE result jsonb;
BEGIN
 IF auth.uid() IS NULL OR p_end<=p_start OR p_end-p_start>42 OR p_start<'1970-01-01' OR p_end>'2101-01-01'
 OR NOT EXISTS(SELECT 1 FROM public.user_preferences WHERE user_id=auth.uid() AND timezone=p_timezone)
 THEN RAISE EXCEPTION 'Invalid calendar' USING ERRCODE='22023'; END IF;
 WITH days AS(SELECT d::date AS day FROM generate_series(p_start::timestamp,(p_end-1)::timestamp,interval '1 day') d),
 events AS(SELECT *,((CASE WHEN state='logged' THEN consumed_at ELSE recorded_at END) AT TIME ZONE p_timezone)::date AS day
 FROM public.meals WHERE user_id=auth.uid() AND workspace='personal' AND source_session_id IS NULL
 AND (CASE WHEN state='logged' THEN consumed_at ELSE recorded_at END)>=p_start::timestamp AT TIME ZONE p_timezone
 AND (CASE WHEN state='logged' THEN consumed_at ELSE recorded_at END)<p_end::timestamp AT TIME ZONE p_timezone),
 counts AS(SELECT day,count(*) FILTER(WHERE state='logged') eaten,count(*) FILTER(WHERE state='planned') planned,count(*) FILTER(WHERE state='cancelled') cancelled FROM events GROUP BY day),
 facts AS(SELECT days.day,nutrient,count(e.id) meal_count,count(e.id) FILTER(WHERE to_jsonb(e)->>nutrient IS NOT NULL) known_meals,
 coalesce(sum((to_jsonb(e)->>nutrient)::numeric),0) known_total FROM days
 CROSS JOIN unnest(array['calories','carbs_g','protein_g','fat_g','fiber_g']) nutrient
 LEFT JOIN events e ON e.day=days.day AND e.state='logged' GROUP BY days.day,nutrient),
 nutrition AS(SELECT day,max(meal_count) meal_count,jsonb_object_agg(nutrient,jsonb_build_object('total',CASE WHEN known_meals=meal_count THEN known_total END,
 'known_total',known_total,'known_meals',known_meals,'missing_meals',meal_count-known_meals)) nutrients FROM facts GROUP BY day)
 SELECT jsonb_build_object('days',coalesce(jsonb_agg(jsonb_build_object('day',days.day,'eaten',coalesce(eaten,0),'planned',coalesce(planned,0),'cancelled',coalesce(cancelled,0)) ORDER BY days.day),'[]'),
 'nutrition',(SELECT jsonb_agg(to_jsonb(nutrition) ORDER BY day) FROM nutrition)) INTO result
 FROM days LEFT JOIN counts USING(day);
 RETURN result;
END $$;
REVOKE ALL ON FUNCTION public.meal_calendar(date,date,text) FROM PUBLIC,anon;
GRANT EXECUTE ON FUNCTION public.meal_calendar(date,date,text) TO authenticated;

-- Small private receipts; expire only through a separately reviewed maintenance policy.
CREATE TABLE public.nutrition_goal_requests(
 user_id uuid NOT NULL REFERENCES auth.users(id) ON DELETE CASCADE,
 request_id uuid NOT NULL,request jsonb NOT NULL,response jsonb NOT NULL,
 created_at timestamptz NOT NULL DEFAULT now(),PRIMARY KEY(user_id,request_id));
ALTER TABLE public.nutrition_goal_requests ENABLE ROW LEVEL SECURITY;
REVOKE ALL ON public.nutrition_goal_requests FROM PUBLIC,anon,authenticated;
CREATE FUNCTION public.app_set_nutrition_goals(p_user uuid,p_key uuid,p_day date,p_values jsonb,p_expected jsonb) RETURNS jsonb
LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog AS $$
DECLARE request jsonb; prior public.nutrition_goal_requests; current_values jsonb; item jsonb; response jsonb; zone text;
BEGIN
 SELECT timezone INTO STRICT zone FROM public.user_preferences WHERE user_id=p_user;
 IF p_day<(now() AT TIME ZONE zone)::date OR p_day>'2100-12-31' OR p_key IS NULL OR jsonb_typeof(p_values)<>'array'
 OR jsonb_array_length(p_values) NOT BETWEEN 1 AND 5 OR jsonb_typeof(p_expected)<>'array'
 THEN RAISE EXCEPTION 'Invalid goals' USING ERRCODE='22023'; END IF;
 PERFORM pg_advisory_xact_lock(hashtextextended('goals:'||p_user::text,0));
 request:=jsonb_build_object('day',p_day,'values',p_values,'expected',p_expected);
 SELECT * INTO prior FROM public.nutrition_goal_requests WHERE user_id=p_user AND request_id=p_key;
 IF FOUND THEN
 IF prior.request<>request THEN RAISE EXCEPTION 'Request key reused' USING ERRCODE='23505'; END IF;
 RETURN prior.response; END IF;
 SELECT coalesce(jsonb_agg(jsonb_build_object('nutrient',nutrient,'target',target,'unit',unit) ORDER BY nutrient),'[]') INTO current_values
 FROM public.nutrition_goals WHERE user_id=p_user AND effective_date=p_day;
 IF current_values<>p_expected THEN RAISE EXCEPTION 'Targets changed; reload' USING ERRCODE='23505'; END IF;
 IF (SELECT count(DISTINCT value->>'nutrient') FROM jsonb_array_elements(p_values))<>jsonb_array_length(p_values)
 THEN RAISE EXCEPTION 'Duplicate nutrient' USING ERRCODE='22023'; END IF;
 FOR item IN SELECT value FROM jsonb_array_elements(p_values) LOOP
 IF item->>'nutrient' NOT IN('calories','carbs_g','protein_g','fat_g','fiber_g') OR item->>'nutrient' IS NULL
 OR item->>'unit' IS DISTINCT FROM (CASE WHEN item->>'nutrient'='calories' THEN 'kcal' ELSE 'g' END)
 OR (item->>'target')::numeric IS NULL OR (item->>'target')::numeric<=0 OR (item->>'target')::numeric>10000
 OR (item->>'target')::numeric::text IN('NaN','Infinity','-Infinity')
 THEN RAISE EXCEPTION 'Invalid target' USING ERRCODE='22023'; END IF;
 INSERT INTO public.nutrition_goals(user_id,nutrient,target,unit,effective_date)
 VALUES(p_user,item->>'nutrient',(item->>'target')::numeric,item->>'unit',p_day)
 ON CONFLICT(user_id,nutrient,effective_date) DO UPDATE SET target=excluded.target,unit=excluded.unit;
 END LOOP;
 SELECT coalesce(jsonb_agg(jsonb_build_object('nutrient',nutrient,'target',target,'unit',unit) ORDER BY nutrient),'[]') INTO response FROM public.nutrition_goals WHERE user_id=p_user AND effective_date=p_day;
 INSERT INTO public.nutrition_goal_requests(user_id,request_id,request,response) VALUES(p_user,p_key,request,response);
 RETURN response;
END $$;
REVOKE ALL ON FUNCTION public.app_set_nutrition_goals(uuid,uuid,date,jsonb,jsonb) FROM PUBLIC,anon,authenticated;
GRANT EXECUTE ON FUNCTION public.app_set_nutrition_goals(uuid,uuid,date,jsonb,jsonb) TO service_role;
COMMIT;
