-- Versioned admission guard; never rewrite the sealed archive, entries or old meals.
-- Only explicit whole gram labels are compared, with 1% / 0.01 g rounding tolerance.
CREATE FUNCTION catalog.serving_label_conflict(p_label text,p_grams numeric) RETURNS boolean
LANGUAGE plpgsql IMMUTABLE SECURITY INVOKER SET search_path=pg_catalog AS $$
DECLARE m text[];
BEGIN
 IF p_label IS NULL OR length(p_label)>100 OR p_grams IS NULL OR p_grams<=0
  OR p_grams::text IN('NaN','Infinity','-Infinity') THEN RETURN false; END IF;
 m:=regexp_match(lower(btrim(p_label)),'^([0-9]+(?:[.][0-9]+)?)[[:space:]]*(?:g|gram|grams)$');
 IF m IS NULL THEN RETURN false; END IF;
 RETURN abs(m[1]::numeric-p_grams)>greatest(0.01,p_grams*0.01);
END $$;

CREATE FUNCTION catalog.product_serving_conflict(p_source uuid) RETURNS boolean
LANGUAGE sql STABLE SECURITY INVOKER SET search_path=pg_catalog AS $$
 SELECT coalesce((SELECT catalog.serving_label_conflict(serving_size,serving_size_g)
 FROM catalog_source.products WHERE id=p_source),false)
$$;

CREATE FUNCTION catalog.product_nutrition_issues(p_source uuid) RETURNS jsonb
LANGUAGE sql STABLE SECURITY INVOKER SET search_path=pg_catalog AS $$
 WITH core(nutrient,code,field,unit,ordering) AS(VALUES
 ('calories','calories-energy','calories','kcal',1),
 ('carbs_g','total-carbohydrates','total_carbs_g','g',2),
 ('protein_g','protein','protein_g','g',3),('fat_g','total-fat','total_fat_g','g',4),
 ('fiber_g','dietary-fiber','dietary_fiber_g','g',5)), checked AS(
 SELECT core.nutrient,core.ordering,CASE WHEN f.n=0 THEN 'missing' WHEN f.n<>1 THEN 'ambiguous'
  WHEN f.valid_basis IS NOT TRUE THEN 'basis' WHEN f.valid_unit IS NOT TRUE THEN 'unit'
  WHEN f.amount IS NULL OR (to_jsonb(p)->>core.field) IS NULL
   OR abs(f.amount-(to_jsonb(p)->>core.field)::numeric)>0.01 THEN 'value' END AS reason
 FROM catalog_source.products p CROSS JOIN core CROSS JOIN LATERAL(
 SELECT count(*) n,min(n.amount) amount,
  bool_and(n.per_amount IN('serving','per_serving')) valid_basis,bool_and(n.unit=core.unit) valid_unit
 FROM catalog_source.nutrition_facts n JOIN catalog_source.nutrition_definitions d ON d.id=n.nutrient_id
 WHERE n.entity_type='product' AND n.entity_id=p.id AND d.nutrient_code=core.code) f
 WHERE p.id=p_source)
 SELECT coalesce(jsonb_agg(jsonb_build_object('nutrient',nutrient,'reason',reason) ORDER BY ordering)
 FILTER(WHERE reason IS NOT NULL),'[]'::jsonb) FROM checked
$$;

REVOKE ALL ON FUNCTION catalog.serving_label_conflict(text,numeric),
 catalog.product_serving_conflict(uuid),catalog.product_nutrition_issues(uuid)
 FROM PUBLIC,anon,authenticated,service_role;

-- Future v2 compilation can carry the appended reason bit. Existing sealed rows stay intact.
ALTER TABLE catalog_discovery.indexes DROP CONSTRAINT indexes_policy_check;
ALTER TABLE catalog_discovery.indexes ADD CONSTRAINT indexes_policy_check CHECK(policy IN('full_catalog_v1','full_catalog_v2'));
ALTER TABLE catalog_discovery.entries DROP CONSTRAINT entries_flags_check;
ALTER TABLE catalog_discovery.entries ADD CONSTRAINT entries_flags_check CHECK(flags BETWEEN 0 AND 67108863);


CREATE OR REPLACE FUNCTION public.catalog_get_entry(p_release uuid,p_kind text,p_source uuid)
RETURNS jsonb LANGUAGE sql STABLE SECURITY DEFINER SET search_path = pg_catalog AS $$
  SELECT e.payload - 'evidence' - 'source_fingerprint' FROM catalog.entries e
  JOIN catalog.active_release a ON a.release_id=e.release_id
  WHERE e.release_id=p_release AND e.kind=p_kind AND e.source_id=p_source AND (e.kind<>'product' OR NOT catalog.product_serving_conflict(e.source_id))
$$;

CREATE OR REPLACE FUNCTION public.catalog_search(p_query text,p_kind text,p_after uuid DEFAULT NULL)
RETURNS jsonb LANGUAGE sql STABLE SECURITY DEFINER SET search_path = pg_catalog AS $$
  SELECT coalesce(jsonb_agg(row),'[]'::jsonb) FROM (
    SELECT e.release_id,e.kind,e.source_id,e.payload - 'evidence' - 'source_fingerprint' AS entry
    FROM catalog.entries e JOIN catalog.active_release a ON a.release_id=e.release_id
    WHERE (e.kind<>'product' OR NOT catalog.product_serving_conflict(e.source_id)) AND length(p_query) BETWEEN 2 AND 100 AND e.kind=p_kind
      AND (p_after IS NULL OR e.source_id>p_after)
      AND starts_with(lower(e.payload->>'name'),lower(p_query))
    ORDER BY e.source_id,e.kind LIMIT 25
  ) row
$$;

CREATE OR REPLACE FUNCTION public.catalog_barcode(p_gtin text) RETURNS jsonb
LANGUAGE sql STABLE SECURITY DEFINER SET search_path=pg_catalog AS $$
 SELECT jsonb_build_object('release_id',e.release_id,'kind',e.kind,'source_id',e.source_id,'entry',e.payload-'evidence'-'source_fingerprint')
 FROM catalog.entries e JOIN catalog.active_release a ON a.release_id=e.release_id
 WHERE e.gtin=p_gtin AND e.kind='product' AND NOT catalog.product_serving_conflict(e.source_id)
$$;

CREATE OR REPLACE FUNCTION public.catalog_discovery_status() RETURNS jsonb LANGUAGE sql STABLE SECURITY DEFINER SET search_path=pg_catalog AS $$
 SELECT jsonb_build_object('release_id',b.id,'snapshot_id',i.snapshot_id,'counts',i.counts,'serving_release',b.serving_id,
  'quality_policy','serving-label-grams-v1','eligible_counts',(SELECT jsonb_object_agg(kind,n) FROM(SELECT kind,count(*) n FROM catalog.entries WHERE release_id=b.serving_id AND (kind<>'product' OR NOT catalog.product_serving_conflict(source_id)) GROUP BY kind) c),
  'cuisines',(SELECT jsonb_agg(jsonb_build_object('id',id,'name',name) ORDER BY name) FROM catalog_source.cuisines),
  'categories',(SELECT jsonb_agg(jsonb_build_object('id',id,'name',name) ORDER BY sort_order,name) FROM catalog_source.product_categories WHERE is_active))
 FROM catalog_discovery.active_release a JOIN catalog_discovery.releases b ON b.id=a.release_id JOIN catalog_discovery.indexes i ON i.id=b.index_id
 JOIN catalog.active_release ca ON ca.release_id=b.serving_id
$$;

CREATE OR REPLACE FUNCTION public.catalog_discovery_search(p_kind text,p_query text,p_cuisine uuid DEFAULT NULL,p_category uuid DEFAULT NULL,p_release uuid DEFAULT NULL,p_after jsonb DEFAULT NULL)
RETURNS jsonb LANGUAGE plpgsql STABLE SECURITY DEFINER SET search_path=pg_catalog AS $$
DECLARE b catalog_discovery.releases; rows jsonb; after_value jsonb; q tsquery;
BEGIN
 IF p_kind IS NULL OR p_kind NOT IN('recipe','product','ingredient') OR p_query IS NULL OR length(p_query)>100 OR length(p_query)=1 THEN RAISE EXCEPTION 'Invalid search' USING ERRCODE='22023'; END IF;
 SELECT d.* INTO STRICT b FROM catalog_discovery.active_release a JOIN catalog_discovery.releases d ON d.id=a.release_id JOIN catalog.active_release c ON c.release_id=d.serving_id;
 IF p_release IS NOT NULL AND p_release<>b.id THEN RAISE EXCEPTION 'Catalog changed; restart search' USING ERRCODE='23505'; END IF;
 q:=websearch_to_tsquery('simple'::regconfig,p_query);
 WITH hits AS(
 SELECT e.kind,e.source_id,e.name,(e.flags | CASE WHEN e.kind='product' AND catalog.product_serving_conflict(e.source_id) THEN 33554432 ELSE 0 END) AS flags,e.gtin IS NOT NULL AS can_lookup_barcode,
  c.source_id IS NOT NULL AS can_log,coalesce(jsonb_array_length(c.payload->'components')>0,false) AS can_customize_draft,
  CASE WHEN lower(e.name)=lower(p_query) THEN 0 WHEN starts_with(lower(e.name),lower(p_query)) THEN 1 ELSE 2 END AS bucket,
  lower(e.name) COLLATE "C" AS sort_name
 FROM catalog_discovery.entries e LEFT JOIN catalog.entries c ON c.release_id=b.serving_id AND c.kind=e.kind AND c.source_id=e.source_id AND (e.kind<>'product' OR NOT catalog.product_serving_conflict(e.source_id))
 WHERE e.index_id=b.index_id AND e.kind=p_kind AND (p_query='' OR e.fts@@q OR starts_with(lower(e.name),lower(p_query)))
 AND (p_cuisine IS NULL OR e.cuisine_id=p_cuisine) AND (p_category IS NULL OR p_category=ANY(e.category_ids))
 ), page AS(SELECT * FROM hits WHERE p_after IS NULL OR (bucket,sort_name,source_id)>((p_after->>'bucket')::integer,(p_after->>'name') COLLATE "C",(p_after->>'id')::uuid) ORDER BY bucket,sort_name,source_id LIMIT 26)
 SELECT coalesce(jsonb_agg(to_jsonb(page) ORDER BY bucket,sort_name,source_id),'[]') INTO rows FROM page;
 IF jsonb_array_length(rows)>25 THEN
  after_value:=jsonb_build_object('bucket',rows->24->'bucket','name',rows->24->'sort_name','id',rows->24->'source_id');
  rows:=rows-25;
 END IF;
 SELECT coalesce(jsonb_agg(value-'bucket'-'sort_name'),'[]') INTO rows FROM jsonb_array_elements(rows);
 RETURN jsonb_build_object('release_id',b.id,'entries',rows,'next_after',after_value);
END $$;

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
  'brand',s->>'brand','description',s->>'description','instructions',s->'instructions','source_url',coalesce(s->>'source_url',s->>'product_url'),
  'source_label',coalesce(s->>'source_type',s->>'source_system','Source catalog'),'reported_nutrition',facts,'reported_basis',basis,
  'servings',s->>'servings','serving_size_g',p->>'serving_size_g',
  'details',jsonb_strip_nulls(jsonb_build_object('serving_grams',p->>'serving_size_g','prep_minutes',s->>'prep_time_minutes','cook_minutes',s->>'cook_time_minutes','total_minutes',s->>'total_time_minutes','difficulty',s->>'difficulty','meal_type',s->>'meal_type','serving_label',s->>'serving_size','package_grams',s->>'package_weight_g','servings_per_package',s->>'servings_per_container','ingredient_category',s->>'category','ingredient_type',s->>'ingredient_type','common_names',s->'common_names')),
  'can_log',c IS NOT NULL,'can_customize_draft',coalesce(jsonb_array_length(c->'components')>0,false),'can_lookup_barcode',e.gtin IS NOT NULL,
  'canonical',CASE WHEN c IS NULL THEN NULL ELSE jsonb_build_object('release_id',b.serving_id,'kind',e.kind,'source_id',e.source_id,'entry',c) END);
END $$;

CREATE OR REPLACE FUNCTION public.catalog_list_favorites(p_user uuid,p_after uuid DEFAULT NULL) RETURNS jsonb
LANGUAGE sql STABLE SECURITY DEFINER SET search_path=pg_catalog AS $$
 SELECT coalesce(jsonb_agg(row),'[]') FROM(
 SELECT f.kind,f.source_id,f.release_id,e.payload->>'name' AS name,(a.release_id IS NOT NULL AND (f.kind<>'product' OR NOT catalog.product_serving_conflict(f.source_id))) AS available
 FROM public.catalog_favorites f LEFT JOIN catalog.entries e ON e.release_id=f.release_id AND e.kind=f.kind AND e.source_id=f.source_id
 LEFT JOIN catalog.active_release a ON a.release_id=e.release_id
 WHERE f.user_id=p_user AND f.target='canonical' AND(p_after IS NULL OR f.source_id>p_after) ORDER BY f.source_id,f.kind LIMIT 25) row
$$;

CREATE OR REPLACE FUNCTION public.catalog_favorites_v2(p_user uuid,p_after jsonb DEFAULT NULL) RETURNS jsonb
LANGUAGE plpgsql STABLE SECURITY DEFINER SET search_path=pg_catalog AS $$
DECLARE rows jsonb; nxt jsonb;
BEGIN
 IF p_user IS NULL THEN RAISE EXCEPTION 'Owner required' USING ERRCODE='22023'; END IF;
 SELECT coalesce(jsonb_agg(row ORDER BY source_id,kind),'[]') INTO rows FROM(
 SELECT f.kind,f.source_id,f.target,coalesce(f.release_id,f.discovery_release_id) AS release_id,
  coalesce(e.name,c.payload->>'name','Catalog item') AS name,
  CASE WHEN f.target='canonical' THEN ca.release_id IS NOT NULL ELSE da.release_id IS NOT NULL END AS available,
  CASE WHEN f.target='canonical' THEN ca.release_id IS NOT NULL ELSE da.release_id IS NOT NULL AND current_entry.source_id IS NOT NULL END AND (f.kind<>'product' OR NOT catalog.product_serving_conflict(f.source_id)) AS can_log
 FROM public.catalog_favorites f
 LEFT JOIN catalog.entries c ON c.release_id=f.release_id AND c.kind=f.kind AND c.source_id=f.source_id
 LEFT JOIN catalog.active_release ca ON ca.release_id=f.release_id
 LEFT JOIN catalog_discovery.releases b ON b.id=f.discovery_release_id
 LEFT JOIN catalog_discovery.entries e ON e.index_id=b.index_id AND e.kind=f.kind AND e.source_id=f.source_id
 LEFT JOIN catalog_discovery.active_release da ON da.release_id=f.discovery_release_id
 LEFT JOIN catalog.entries current_entry ON current_entry.release_id=b.serving_id AND current_entry.kind=f.kind AND current_entry.source_id=f.source_id
 WHERE f.user_id=p_user AND(p_after IS NULL OR(f.source_id,f.kind COLLATE "C")>((p_after->>'id')::uuid,(p_after->>'kind') COLLATE "C"))
 ORDER BY f.source_id,f.kind COLLATE "C" LIMIT 26) row;
 IF jsonb_array_length(rows)>25 THEN nxt:=jsonb_build_object('id',rows->24->'source_id','kind',rows->24->'kind'); rows:=rows-25; END IF;
 RETURN jsonb_build_object('favorites',rows,'next_after',nxt);
END $$;

CREATE OR REPLACE FUNCTION public.catalog_portion_facts(p_items jsonb,p_prior jsonb DEFAULT '[]') RETURNS jsonb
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
      IF item->>'entity_type'='product' AND catalog.product_serving_conflict((item->>'source_id')::uuid) THEN
        RAISE EXCEPTION 'Product serving weights conflict; review the source label' USING ERRCODE='23505';
      END IF;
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

NOTIFY pgrst, 'reload schema';
