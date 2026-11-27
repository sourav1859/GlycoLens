-- Full catalog discovery. Raw source and existing meals remain immutable.
CREATE SCHEMA catalog_discovery;
REVOKE ALL ON SCHEMA catalog_discovery FROM PUBLIC,anon,authenticated,service_role;
-- Compress medium-size canonical JSON tuples before the default 2-KB threshold.
-- Existing payloads and fingerprints are not rewritten.
ALTER TABLE catalog.entries SET (toast_tuple_target=1024);

CREATE TABLE catalog_discovery.indexes(
 id uuid PRIMARY KEY, snapshot_id uuid NOT NULL REFERENCES catalog_source.snapshot(snapshot_id),
 policy text NOT NULL CHECK(policy='full_catalog_v1'), digest text NOT NULL CHECK(digest~'^[0-9a-f]{64}$'),
 counts jsonb NOT NULL, status text NOT NULL DEFAULT 'draft' CHECK(status IN('draft','sealed')),
 UNIQUE(snapshot_id,policy,digest)
);
CREATE TABLE catalog_discovery.releases(
 id uuid PRIMARY KEY, index_id uuid NOT NULL REFERENCES catalog_discovery.indexes(id),
 serving_id uuid NOT NULL REFERENCES catalog.releases(id),
 status text NOT NULL DEFAULT 'draft' CHECK(status IN('draft','sealed')),
 created_at timestamptz NOT NULL DEFAULT now()
);
CREATE TABLE catalog_discovery.entries(
 index_id uuid NOT NULL REFERENCES catalog_discovery.indexes(id),
 kind text NOT NULL CHECK(kind IN('recipe','product','ingredient')),
 source_id uuid NOT NULL, name text NOT NULL CHECK(length(btrim(name)) BETWEEN 1 AND 500),
 keywords text NOT NULL CHECK(length(keywords)<=8000), cuisine_id uuid, category_ids uuid[] NOT NULL,
 flags integer NOT NULL CHECK(flags BETWEEN 0 AND 33554431),
 gtin text CHECK(gtin~'^[0-9]{14}$'), fingerprint text NOT NULL CHECK(fingerprint~'^[0-9a-f]{64}$'),
 fts tsvector GENERATED ALWAYS AS(setweight(to_tsvector('simple'::regconfig,name),'A')||setweight(to_tsvector('simple'::regconfig,keywords),'B')) STORED,
 PRIMARY KEY(index_id,kind,source_id), UNIQUE(index_id,gtin)
);
CREATE INDEX discovery_text ON catalog_discovery.entries USING gin(fts);
CREATE INDEX discovery_names ON catalog_discovery.entries(index_id,kind,(lower(name) COLLATE "C"),source_id);
CREATE TABLE catalog_discovery.active_release(singleton boolean PRIMARY KEY DEFAULT true CHECK(singleton),release_id uuid NOT NULL REFERENCES catalog_discovery.releases(id));
ALTER TABLE catalog_discovery.indexes ENABLE ROW LEVEL SECURITY;
ALTER TABLE catalog_discovery.releases ENABLE ROW LEVEL SECURITY;
ALTER TABLE catalog_discovery.entries ENABLE ROW LEVEL SECURITY;
ALTER TABLE catalog_discovery.active_release ENABLE ROW LEVEL SECURITY;
REVOKE ALL ON ALL TABLES IN SCHEMA catalog_discovery FROM PUBLIC,anon,authenticated,service_role;

CREATE FUNCTION catalog_discovery.mutable_index() RETURNS trigger LANGUAGE plpgsql SET search_path=pg_catalog AS $$
BEGIN
 IF NOT EXISTS(SELECT 1 FROM catalog_discovery.indexes WHERE id=coalesce(NEW.index_id,OLD.index_id) AND status='draft') THEN
  RAISE EXCEPTION 'Sealed discovery index is immutable' USING ERRCODE='23514';
 END IF;
 RETURN coalesce(NEW,OLD);
END $$;
CREATE TRIGGER immutable_discovery BEFORE INSERT OR UPDATE OR DELETE ON catalog_discovery.entries FOR EACH ROW EXECUTE FUNCTION catalog_discovery.mutable_index();

CREATE FUNCTION public.catalog_discovery_begin(p_release uuid,p_index uuid,p_snapshot uuid,p_serving uuid,p_policy text,p_digest text,p_counts jsonb,p_package text)
RETURNS jsonb LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog AS $$
DECLARE x catalog_discovery.indexes; b catalog_discovery.releases; actual jsonb;
BEGIN
 IF pg_database_size(current_database())+100000000>400000000 THEN RAISE EXCEPTION 'Capacity guard' USING ERRCODE='23514'; END IF;
 IF NOT EXISTS(SELECT 1 FROM catalog_source.snapshot WHERE snapshot_id=p_snapshot AND status='complete' AND package_fingerprint=p_package)
  OR NOT EXISTS(SELECT 1 FROM catalog.releases WHERE id=p_serving AND status='sealed') THEN RAISE EXCEPTION 'Verified source and sealed serving release required' USING ERRCODE='23514'; END IF;
 SELECT jsonb_build_object('recipe',(SELECT count(*) FROM catalog_source.recipes),'product',(SELECT count(*) FROM catalog_source.products),'ingredient',(SELECT count(*) FROM catalog_source.ingredients)) INTO actual;
 IF p_counts IS DISTINCT FROM actual THEN RAISE EXCEPTION 'Discovery source counts disagree' USING ERRCODE='23514'; END IF;
 PERFORM pg_advisory_xact_lock(hashtextextended('discovery-import',0));
 INSERT INTO catalog_discovery.indexes(id,snapshot_id,policy,digest,counts) VALUES(p_index,p_snapshot,p_policy,p_digest,p_counts) ON CONFLICT(id) DO NOTHING;
 SELECT * INTO STRICT x FROM catalog_discovery.indexes WHERE id=p_index;
 IF (x.snapshot_id,x.policy,x.digest,x.counts) IS DISTINCT FROM (p_snapshot,p_policy,p_digest,p_counts) THEN RAISE EXCEPTION 'Changed index retry' USING ERRCODE='23505'; END IF;
 INSERT INTO catalog_discovery.releases(id,index_id,serving_id) VALUES(p_release,p_index,p_serving) ON CONFLICT(id) DO NOTHING;
 SELECT * INTO STRICT b FROM catalog_discovery.releases WHERE id=p_release;
 IF (b.index_id,b.serving_id) IS DISTINCT FROM (p_index,p_serving) THEN RAISE EXCEPTION 'Changed bundle retry' USING ERRCODE='23505'; END IF;
 RETURN jsonb_build_object('status',b.status,'index_status',x.status,'loaded',(SELECT count(*) FROM catalog_discovery.entries WHERE index_id=p_index));
END $$;

CREATE FUNCTION public.catalog_discovery_batch(p_index uuid,p_rows jsonb) RETURNS integer
LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog AS $$
DECLARE n integer; s text; r jsonb;
BEGIN
 IF jsonb_typeof(p_rows) IS DISTINCT FROM 'array' OR jsonb_array_length(p_rows) NOT BETWEEN 1 AND 500 OR octet_length(p_rows::text)>1500000 THEN RAISE EXCEPTION 'Invalid bounded discovery batch' USING ERRCODE='22023'; END IF;
 IF pg_database_size(current_database())+100000000>400000000 THEN RAISE EXCEPTION 'Capacity guard' USING ERRCODE='23514'; END IF;
 SELECT status INTO STRICT s FROM catalog_discovery.indexes WHERE id=p_index FOR UPDATE;
 FOR r IN SELECT value FROM jsonb_array_elements(p_rows) LOOP
  IF (SELECT array_agg(key ORDER BY key) FROM jsonb_object_keys(r) key) IS DISTINCT FROM ARRAY['category_ids','cuisine_id','fingerprint','flags','gtin','keywords','kind','name','source_id']::text[] THEN RAISE EXCEPTION 'Discovery columns disagree' USING ERRCODE='22023'; END IF;
 END LOOP;
 IF s='draft' THEN
  INSERT INTO catalog_discovery.entries(index_id,kind,source_id,name,keywords,cuisine_id,category_ids,flags,gtin,fingerprint)
  SELECT p_index,kind,source_id,name,keywords,cuisine_id,category_ids,flags,gtin,fingerprint FROM jsonb_to_recordset(p_rows)
   AS r(kind text,source_id uuid,name text,keywords text,cuisine_id uuid,category_ids uuid[],flags integer,gtin text,fingerprint text)
  ON CONFLICT(index_id,kind,source_id) DO NOTHING;
 END IF;
 IF EXISTS(SELECT 1 FROM jsonb_array_elements(p_rows) incoming(value) LEFT JOIN catalog_discovery.entries e ON e.index_id=p_index AND e.kind=incoming.value->>'kind' AND e.source_id=(incoming.value->>'source_id')::uuid
  WHERE e.source_id IS NULL OR (to_jsonb(e)-'index_id'-'fts') IS DISTINCT FROM incoming.value) THEN RAISE EXCEPTION 'Conflicting discovery retry' USING ERRCODE='23505'; END IF;
 SELECT count(*) INTO n FROM catalog_discovery.entries WHERE index_id=p_index;
 RETURN n;
END $$;

CREATE FUNCTION public.catalog_discovery_seal(p_release uuid) RETURNS jsonb
LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog AS $$
DECLARE b catalog_discovery.releases; x catalog_discovery.indexes; counts jsonb; digest text;
BEGIN
 SELECT * INTO STRICT b FROM catalog_discovery.releases WHERE id=p_release FOR UPDATE;
 SELECT * INTO STRICT x FROM catalog_discovery.indexes WHERE id=b.index_id FOR UPDATE;
 SELECT jsonb_object_agg(kind,n) INTO counts FROM(SELECT kind,count(*) n FROM catalog_discovery.entries WHERE index_id=x.id GROUP BY kind) s;
 SELECT encode(sha256(convert_to(coalesce(string_agg(fingerprint,'' ORDER BY kind COLLATE "C",source_id),''),'UTF8')),'hex') INTO digest FROM catalog_discovery.entries WHERE index_id=x.id;
 IF counts IS DISTINCT FROM x.counts OR digest<>x.digest THEN RAISE EXCEPTION 'Discovery count/digest mismatch' USING ERRCODE='23514'; END IF;
 IF EXISTS(
  (SELECT 'recipe',id FROM catalog_source.recipes UNION ALL SELECT 'product',id FROM catalog_source.products UNION ALL SELECT 'ingredient',id FROM catalog_source.ingredients)
  EXCEPT SELECT kind,source_id FROM catalog_discovery.entries WHERE index_id=x.id
 ) OR EXISTS(
  SELECT kind,source_id FROM catalog_discovery.entries WHERE index_id=x.id
  EXCEPT (SELECT 'recipe',id FROM catalog_source.recipes UNION ALL SELECT 'product',id FROM catalog_source.products UNION ALL SELECT 'ingredient',id FROM catalog_source.ingredients)
 ) THEN RAISE EXCEPTION 'Discovery identity coverage mismatch' USING ERRCODE='23514'; END IF;
 IF EXISTS(SELECT 1 FROM catalog.entries c WHERE c.release_id=b.serving_id AND NOT EXISTS(SELECT 1 FROM catalog_discovery.entries e WHERE e.index_id=x.id AND e.kind=c.kind AND e.source_id=c.source_id)) THEN RAISE EXCEPTION 'Canonical entity outside source index' USING ERRCODE='23514'; END IF;
 UPDATE catalog_discovery.indexes SET status='sealed' WHERE id=x.id AND status='draft';
 UPDATE catalog_discovery.releases SET status='sealed' WHERE id=p_release;
 RETURN jsonb_build_object('release_id',p_release,'index_id',x.id,'counts',counts,'digest',digest);
END $$;

CREATE FUNCTION public.catalog_activate_bundle(p_release uuid) RETURNS uuid
LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog AS $$
DECLARE b catalog_discovery.releases;
BEGIN
 PERFORM pg_advisory_xact_lock(hashtextextended('catalog-bundle',0));
 -- All readers/activation take the serving pointer before the discovery pointer.
 PERFORM 1 FROM catalog.active_release FOR UPDATE;
 PERFORM 1 FROM catalog_discovery.active_release FOR UPDATE;
 SELECT * INTO STRICT b FROM catalog_discovery.releases WHERE id=p_release AND status='sealed';
 IF NOT EXISTS(SELECT 1 FROM catalog.releases WHERE id=b.serving_id AND status='sealed') THEN RAISE EXCEPTION 'Sealed pair required' USING ERRCODE='23514'; END IF;
 INSERT INTO catalog.active_release(singleton,release_id) VALUES(true,b.serving_id) ON CONFLICT(singleton) DO UPDATE SET release_id=excluded.release_id;
 INSERT INTO catalog_discovery.active_release(singleton,release_id) VALUES(true,b.id) ON CONFLICT(singleton) DO UPDATE SET release_id=excluded.release_id;
 RETURN b.id;
END $$;
CREATE OR REPLACE FUNCTION public.catalog_activate_release(p_release uuid) RETURNS uuid
LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog AS $$
BEGIN
 PERFORM pg_advisory_xact_lock(hashtextextended('catalog-bundle',0));
 PERFORM 1 FROM catalog.active_release FOR UPDATE;
 IF EXISTS(SELECT 1 FROM catalog_discovery.active_release a JOIN catalog_discovery.releases b ON b.id=a.release_id WHERE b.serving_id<>p_release) THEN RAISE EXCEPTION 'Use atomic bundle activation' USING ERRCODE='23505'; END IF;
 IF NOT EXISTS(SELECT 1 FROM catalog.releases WHERE id=p_release AND status='sealed') THEN RAISE EXCEPTION 'Sealed release required' USING ERRCODE='23514'; END IF;
 INSERT INTO catalog.active_release(singleton,release_id) VALUES(true,p_release) ON CONFLICT(singleton) DO UPDATE SET release_id=excluded.release_id;
 RETURN p_release;
END $$;
CREATE OR REPLACE FUNCTION public.catalog_deactivate_release(p_expected uuid) RETURNS boolean
LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog AS $$
BEGIN
 PERFORM pg_advisory_xact_lock(hashtextextended('catalog-bundle',0));
 PERFORM 1 FROM catalog.active_release FOR UPDATE;
 IF EXISTS(SELECT 1 FROM catalog_discovery.active_release) THEN RAISE EXCEPTION 'Restore prior bundle instead' USING ERRCODE='23505'; END IF;
 DELETE FROM catalog.active_release WHERE release_id=p_expected;
 RETURN FOUND;
END $$;

CREATE FUNCTION public.catalog_discovery_status() RETURNS jsonb LANGUAGE sql STABLE SECURITY DEFINER SET search_path=pg_catalog AS $$
 SELECT jsonb_build_object('release_id',b.id,'snapshot_id',i.snapshot_id,'counts',i.counts,'serving_release',b.serving_id,
  'eligible_counts',(SELECT jsonb_object_agg(kind,n) FROM(SELECT kind,count(*) n FROM catalog.entries WHERE release_id=b.serving_id GROUP BY kind) c),
  'cuisines',(SELECT jsonb_agg(jsonb_build_object('id',id,'name',name) ORDER BY name) FROM catalog_source.cuisines),
  'categories',(SELECT jsonb_agg(jsonb_build_object('id',id,'name',name) ORDER BY sort_order,name) FROM catalog_source.product_categories WHERE is_active))
 FROM catalog_discovery.active_release a JOIN catalog_discovery.releases b ON b.id=a.release_id JOIN catalog_discovery.indexes i ON i.id=b.index_id
 JOIN catalog.active_release ca ON ca.release_id=b.serving_id
$$;

CREATE FUNCTION public.catalog_discovery_search(p_kind text,p_query text,p_cuisine uuid DEFAULT NULL,p_category uuid DEFAULT NULL,p_release uuid DEFAULT NULL,p_after jsonb DEFAULT NULL)
RETURNS jsonb LANGUAGE plpgsql STABLE SECURITY DEFINER SET search_path=pg_catalog AS $$
DECLARE b catalog_discovery.releases; rows jsonb; after_value jsonb; q tsquery;
BEGIN
 IF p_kind IS NULL OR p_kind NOT IN('recipe','product','ingredient') OR p_query IS NULL OR length(p_query)>100 OR length(p_query)=1 THEN RAISE EXCEPTION 'Invalid search' USING ERRCODE='22023'; END IF;
 SELECT d.* INTO STRICT b FROM catalog_discovery.active_release a JOIN catalog_discovery.releases d ON d.id=a.release_id JOIN catalog.active_release c ON c.release_id=d.serving_id;
 IF p_release IS NOT NULL AND p_release<>b.id THEN RAISE EXCEPTION 'Catalog changed; restart search' USING ERRCODE='23505'; END IF;
 q:=websearch_to_tsquery('simple'::regconfig,p_query);
 WITH hits AS(
 SELECT e.kind,e.source_id,e.name,e.flags,e.gtin IS NOT NULL AS can_lookup_barcode,
  c.source_id IS NOT NULL AS can_log,coalesce(jsonb_array_length(c.payload->'components')>0,false) AS can_customize_draft,
  CASE WHEN lower(e.name)=lower(p_query) THEN 0 WHEN starts_with(lower(e.name),lower(p_query)) THEN 1 ELSE 2 END AS bucket,
  lower(e.name) COLLATE "C" AS sort_name
 FROM catalog_discovery.entries e LEFT JOIN catalog.entries c ON c.release_id=b.serving_id AND c.kind=e.kind AND c.source_id=e.source_id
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

CREATE FUNCTION public.catalog_discovery_detail(p_release uuid,p_kind text,p_source uuid) RETURNS jsonb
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
  SELECT CASE WHEN count(*)>0 AND bool_and(per_amount IN('serving','per_serving')) THEN 'per_serving' END INTO basis FROM catalog_source.nutrition_facts WHERE entity_type='product' AND entity_id=p_source;
 ELSE
  SELECT to_jsonb(r) INTO s FROM catalog_source.ingredients r WHERE id=p_source; p:=s;
  SELECT CASE WHEN count(*)>0 AND bool_and(per_amount='per_100g') THEN 'per_100g' END INTO basis FROM catalog_source.nutrition_facts WHERE entity_type='ingredient' AND entity_id=p_source;
 END IF;
 facts:=jsonb_build_object('calories',p->>'calories','carbs_g',p->>'total_carbs_g','protein_g',p->>'protein_g','fat_g',p->>'total_fat_g','fiber_g',p->>'dietary_fiber_g');
 RETURN jsonb_build_object('discovery_release_id',b.id,'snapshot_id',(SELECT snapshot_id FROM catalog_discovery.indexes WHERE id=b.index_id),'kind',e.kind,'source_id',e.source_id,'name',e.name,'flags',e.flags,
  'brand',s->>'brand','description',s->>'description','instructions',s->'instructions','source_url',coalesce(s->>'source_url',s->>'product_url'),
  'source_label',coalesce(s->>'source_type',s->>'source_system','Source catalog'),'reported_nutrition',facts,'reported_basis',basis,
  'servings',s->>'servings','serving_size_g',p->>'serving_size_g',
  'details',jsonb_strip_nulls(jsonb_build_object('prep_minutes',s->>'prep_time_minutes','cook_minutes',s->>'cook_time_minutes','total_minutes',s->>'total_time_minutes','difficulty',s->>'difficulty','meal_type',s->>'meal_type','serving_label',s->>'serving_size','package_grams',s->>'package_weight_g','servings_per_package',s->>'servings_per_container','ingredient_category',s->>'category','ingredient_type',s->>'ingredient_type','common_names',s->'common_names')),
  'can_log',c IS NOT NULL,'can_customize_draft',coalesce(jsonb_array_length(c->'components')>0,false),'can_lookup_barcode',e.gtin IS NOT NULL,
  'canonical',CASE WHEN c IS NULL THEN NULL ELSE jsonb_build_object('release_id',b.serving_id,'kind',e.kind,'source_id',e.source_id,'entry',c) END);
END $$;

CREATE FUNCTION public.catalog_discovery_components(p_release uuid,p_kind text,p_source uuid,p_offset integer DEFAULT 0) RETURNS jsonb
LANGUAGE plpgsql STABLE SECURITY DEFINER SET search_path=pg_catalog AS $$
DECLARE rows jsonb; n integer;
BEGIN
 IF p_kind IS NULL OR p_kind NOT IN('recipe','product') OR p_offset IS NULL OR p_offset NOT BETWEEN 0 AND 100000 THEN RAISE EXCEPTION 'Invalid component page' USING ERRCODE='22023'; END IF;
 IF NOT EXISTS(SELECT 1 FROM catalog_discovery.active_release a JOIN catalog_discovery.releases b ON b.id=a.release_id JOIN catalog.active_release ca ON ca.release_id=b.serving_id WHERE b.id=p_release) THEN RAISE EXCEPTION 'Catalog changed' USING ERRCODE='23505'; END IF;
 WITH lines AS(
 SELECT r.id,r.ingredient_id,r.product_id,r.ingredient_order,r.quantity::text AS quantity,r.unit,r.quantity_normalized_g::text AS grams,r.is_optional,r.preparation_note
 FROM catalog_source.recipe_ingredients r WHERE p_kind='recipe' AND r.recipe_id=p_source
 UNION ALL
 SELECT r.id,r.ingredient_id,NULL::uuid,r.ingredient_order,r.quantity,r.unit,r.quantity_normalized_g,false,r.preparation_note
 FROM catalog_source.product_ingredients r WHERE p_kind='product' AND r.product_id=p_source
 ), page AS(SELECT l.*,coalesce(i.name,p.name,'Source component') AS name FROM lines l LEFT JOIN catalog_source.ingredients i ON i.id=l.ingredient_id LEFT JOIN catalog_source.products p ON p.id=l.product_id ORDER BY ingredient_order NULLS LAST,l.id OFFSET p_offset LIMIT 26)
 SELECT coalesce(jsonb_agg(to_jsonb(page) ORDER BY ingredient_order NULLS LAST,id),'[]') INTO rows FROM page;
 n:=jsonb_array_length(rows);
 RETURN jsonb_build_object('entries',CASE WHEN n>25 THEN rows-25 ELSE rows END,'next_offset',CASE WHEN n>25 THEN p_offset+25 ELSE NULL END);
END $$;

CREATE FUNCTION public.catalog_discovery_lookup(p_gtin text) RETURNS jsonb
LANGUAGE plpgsql STABLE SECURITY DEFINER SET search_path=pg_catalog AS $$
DECLARE rid uuid; sid uuid;
BEGIN
 IF p_gtin IS NULL OR p_gtin!~'^[0-9]{14}$' THEN RAISE EXCEPTION 'Invalid barcode' USING ERRCODE='22023'; END IF;
 SELECT b.id,e.source_id INTO rid,sid FROM catalog_discovery.active_release a JOIN catalog_discovery.releases b ON b.id=a.release_id JOIN catalog.active_release ca ON ca.release_id=b.serving_id JOIN catalog_discovery.entries e ON e.index_id=b.index_id AND e.kind='product' AND e.gtin=p_gtin;
 IF rid IS NULL THEN RETURN NULL; END IF;
 RETURN public.catalog_discovery_detail(rid,'product',sid);
END $$;


-- Null GTIN is explicit name-only admission; non-null GTINs remain checksum validated.
CREATE OR REPLACE FUNCTION catalog.valid_entry(e jsonb) RETURNS boolean
LANGUAGE plpgsql IMMUTABLE SET search_path=pg_catalog AS $$
DECLARE k text; v text; i integer; total integer:=0;
BEGIN
 IF e IS NULL OR jsonb_typeof(e)<>'object' OR e->>'kind' IS NULL OR e->>'kind' NOT IN('recipe','ingredient','product')
  OR e->>'basis' IS NULL OR e->>'basis' NOT IN('per_100g','per_recipe','per_serving')
  OR coalesce(length(btrim(e->>'name')),0) NOT BETWEEN 1 AND 500
  OR coalesce(e->>'fingerprint','')!~'^[0-9a-f]{64}$' OR coalesce(e->>'source_fingerprint','')!~'^[0-9a-f]{64}$'
  OR coalesce(length(btrim(e->>'evidence')),0) NOT BETWEEN 1 AND 10000
  OR e->'can_edit' IS DISTINCT FROM 'false'::jsonb OR jsonb_typeof(e->'nutrients') IS DISTINCT FROM 'object' THEN RETURN false; END IF;
 IF e->>'source_id' IS NULL THEN RETURN false; END IF;
 PERFORM (e->>'source_id')::uuid;
 FOREACH k IN ARRAY ARRAY['calories','carbs_g','protein_g','fat_g','fiber_g'] LOOP
  v:=e->'nutrients'->>k;
  IF v IS NULL OR v!~'^[0-9]+(\.[0-9]+)?([eE][+-]?[0-9]+)?$' OR v::numeric NOT BETWEEN 0 AND 1000000000 THEN RETURN false; END IF;
 END LOOP;
 IF e->>'kind'<>'recipe' AND e->>'basis'<>'per_100g' THEN RETURN false; END IF;
 IF e->>'basis'='per_100g' AND e->>'basis_grams' IS DISTINCT FROM '100' THEN RETURN false; END IF;
 IF e->>'basis'='per_recipe' THEN
  v:=e->>'yield_servings';
  IF v IS NULL OR v!~'^[0-9]+(\.[0-9]+)?$' OR v::numeric<=0 OR v::numeric>10000 THEN RETURN false; END IF;
 END IF;
 v:=e->>'gtin';
 IF e->>'kind'='product' AND v IS NOT NULL THEN
  IF v!~'^[0-9]{14}$' THEN RETURN false; END IF;
  FOR i IN 1..13 LOOP total:=total+substring(v,i,1)::integer*CASE WHEN i%2=1 THEN 3 ELSE 1 END; END LOOP;
  IF (10-total%10)%10<>substring(v,14,1)::integer THEN RETURN false; END IF;
 ELSIF e->>'kind'<>'product' AND v IS NOT NULL THEN RETURN false;
 END IF;
 RETURN true;
EXCEPTION WHEN invalid_text_representation OR numeric_value_out_of_range THEN RETURN false;
END $$;

ALTER TABLE public.catalog_favorites ALTER COLUMN release_id DROP NOT NULL;
ALTER TABLE public.catalog_favorites ADD COLUMN target text NOT NULL DEFAULT 'canonical' CHECK(target IN('canonical','discovery'));
ALTER TABLE public.catalog_favorites ADD COLUMN discovery_release_id uuid REFERENCES catalog_discovery.releases(id);
ALTER TABLE public.catalog_favorites ADD CONSTRAINT favorite_target_shape CHECK(
 (target='canonical' AND release_id IS NOT NULL AND discovery_release_id IS NULL) OR
 (target='discovery' AND release_id IS NULL AND discovery_release_id IS NOT NULL));

CREATE FUNCTION public.catalog_favorite_v2(p_user uuid,p_release uuid,p_kind text,p_source uuid,p_enabled boolean,p_target text DEFAULT 'discovery')
RETURNS boolean LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog AS $$
BEGIN
 IF p_user IS NULL OR p_enabled IS NULL OR p_kind IS NULL OR p_kind NOT IN('recipe','ingredient','product') OR p_target IS NULL OR p_target NOT IN('canonical','discovery') THEN RAISE EXCEPTION 'Valid owner and favorite required' USING ERRCODE='22023'; END IF;
 IF NOT p_enabled THEN DELETE FROM public.catalog_favorites WHERE user_id=p_user AND kind=p_kind AND source_id=p_source; RETURN false; END IF;
 PERFORM pg_advisory_xact_lock(hashtextextended('catalog_favorites:'||p_user::text,0));
 IF p_target='canonical' THEN
  IF NOT EXISTS(SELECT 1 FROM catalog.entries e JOIN catalog.active_release a ON a.release_id=e.release_id WHERE e.release_id=p_release AND e.kind=p_kind AND e.source_id=p_source) THEN RAISE EXCEPTION 'Active canonical reference required' USING ERRCODE='23505'; END IF;
 ELSE
  IF NOT EXISTS(SELECT 1 FROM catalog_discovery.active_release a JOIN catalog_discovery.releases b ON b.id=a.release_id JOIN catalog_discovery.entries e ON e.index_id=b.index_id WHERE b.id=p_release AND e.kind=p_kind AND e.source_id=p_source) THEN RAISE EXCEPTION 'Active discovery reference required' USING ERRCODE='23505'; END IF;
 END IF;
 IF (SELECT count(*) FROM public.catalog_favorites WHERE user_id=p_user)>=1000 AND NOT EXISTS(SELECT 1 FROM public.catalog_favorites WHERE user_id=p_user AND kind=p_kind AND source_id=p_source) THEN RAISE EXCEPTION 'Favorite limit reached' USING ERRCODE='22023'; END IF;
 INSERT INTO public.catalog_favorites(user_id,kind,source_id,target,release_id,discovery_release_id) VALUES(p_user,p_kind,p_source,p_target,CASE WHEN p_target='canonical' THEN p_release END,CASE WHEN p_target='discovery' THEN p_release END)
 ON CONFLICT(user_id,kind,source_id) DO UPDATE SET target=excluded.target,release_id=excluded.release_id,discovery_release_id=excluded.discovery_release_id;
 RETURN true;
END $$;
CREATE OR REPLACE FUNCTION public.catalog_set_favorite(p_user uuid,p_release uuid,p_kind text,p_source uuid,p_enabled boolean)
RETURNS boolean LANGUAGE sql SECURITY DEFINER SET search_path=pg_catalog AS $$
 SELECT public.catalog_favorite_v2(p_user,p_release,p_kind,p_source,p_enabled,'canonical')
$$;
CREATE OR REPLACE FUNCTION public.catalog_list_favorites(p_user uuid,p_after uuid DEFAULT NULL) RETURNS jsonb
LANGUAGE sql STABLE SECURITY DEFINER SET search_path=pg_catalog AS $$
 SELECT coalesce(jsonb_agg(row),'[]') FROM(
 SELECT f.kind,f.source_id,f.release_id,e.payload->>'name' AS name,a.release_id IS NOT NULL AS available
 FROM public.catalog_favorites f LEFT JOIN catalog.entries e ON e.release_id=f.release_id AND e.kind=f.kind AND e.source_id=f.source_id
 LEFT JOIN catalog.active_release a ON a.release_id=e.release_id
 WHERE f.user_id=p_user AND f.target='canonical' AND(p_after IS NULL OR f.source_id>p_after) ORDER BY f.source_id,f.kind LIMIT 25) row
$$;
CREATE FUNCTION public.catalog_favorites_v2(p_user uuid,p_after jsonb DEFAULT NULL) RETURNS jsonb
LANGUAGE plpgsql STABLE SECURITY DEFINER SET search_path=pg_catalog AS $$
DECLARE rows jsonb; nxt jsonb;
BEGIN
 IF p_user IS NULL THEN RAISE EXCEPTION 'Owner required' USING ERRCODE='22023'; END IF;
 SELECT coalesce(jsonb_agg(row ORDER BY source_id,kind),'[]') INTO rows FROM(
 SELECT f.kind,f.source_id,f.target,coalesce(f.release_id,f.discovery_release_id) AS release_id,
  coalesce(e.name,c.payload->>'name','Catalog item') AS name,
  CASE WHEN f.target='canonical' THEN ca.release_id IS NOT NULL ELSE da.release_id IS NOT NULL END AS available,
  CASE WHEN f.target='canonical' THEN ca.release_id IS NOT NULL ELSE da.release_id IS NOT NULL AND current_entry.source_id IS NOT NULL END AS can_log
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

-- Expand explicit customized batches before the existing authoritative mixed-meal calculator.
ALTER FUNCTION private.meal_facts(jsonb,jsonb) RENAME TO catalog_base_meal_facts;
CREATE FUNCTION private.meal_facts(p_items jsonb,p_prior jsonb) RETURNS jsonb
LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog AS $$
DECLARE item jsonb; parent jsonb; old jsonb; line jsonb; expanded jsonb:='[]'; groups jsonb:='[]';
 customs jsonb:='[]'; component jsonb; original jsonb; amount numeric; batch_yield numeric; consumed numeric;
 n integer; idx integer; custom_idx integer:=0; facts jsonb; snapshots jsonb; snap jsonb; checked jsonb;
BEGIN
 IF jsonb_typeof(p_items) IS DISTINCT FROM 'array' OR jsonb_array_length(p_items) NOT BETWEEN 1 AND 100 THEN RAISE EXCEPTION 'Invalid meal items' USING ERRCODE='22023'; END IF;
 PERFORM 1 FROM catalog.active_release FOR SHARE;
 FOR item IN SELECT value FROM jsonb_array_elements(p_items) LOOP
  IF item->>'kind' IS DISTINCT FROM 'customized_recipe' THEN
   expanded:=expanded||jsonb_build_array(item);
   IF item->>'kind'='catalog' THEN groups:=groups||'[null]'::jsonb; END IF;
   CONTINUE;
  END IF;
  parent:=NULL;
  SELECT value INTO old FROM jsonb_array_elements(coalesce(p_prior->'customization_snapshots','[]'))
   WHERE value->>'release_id'=item->>'release_id' AND value->>'source_id'=item->>'source_id' AND value->>'entry_fingerprint'=item->>'entry_fingerprint' LIMIT 1;
  IF old IS NOT NULL THEN parent:=old->'parent_entry'; ELSE
   SELECT c.payload-'evidence'-'source_fingerprint' INTO parent FROM catalog.entries c JOIN catalog.active_release a ON a.release_id=c.release_id
    WHERE c.release_id=(item->>'release_id')::uuid AND c.kind='recipe' AND c.source_id=(item->>'source_id')::uuid;
  END IF;
  IF parent IS NULL OR parent->>'fingerprint' IS DISTINCT FROM item->>'entry_fingerprint'
    OR coalesce(jsonb_array_length(parent->'components'),0) NOT BETWEEN 1 AND 100 THEN RAISE EXCEPTION 'Recipe cannot be customized; review current facts' USING ERRCODE='23505'; END IF;
  batch_yield:=(item->>'batch_yield')::numeric; consumed:=(item->>'consumed_servings')::numeric;
  IF batch_yield IS NULL OR consumed IS NULL OR batch_yield::text IN('NaN','Infinity','-Infinity') OR consumed::text IN('NaN','Infinity','-Infinity') OR batch_yield<=0 OR batch_yield>10000 OR consumed<=0 OR consumed>10000 THEN RAISE EXCEPTION 'Invalid customized yield/portion' USING ERRCODE='22023'; END IF;
  n:=jsonb_array_length(parent->'components');
  IF jsonb_typeof(item->'components') IS DISTINCT FROM 'array' OR jsonb_array_length(item->'components')<>n THEN RAISE EXCEPTION 'Explicit component decisions required' USING ERRCODE='22023'; END IF;
  checked:='[]';
  FOR idx IN 0..n-1 LOOP
   component:=item->'components'->idx; original:=parent->'components'->idx;
   IF(component->>'line')::integer IS DISTINCT FROM idx OR component->>'source_id' IS DISTINCT FROM original->>'source_id' OR jsonb_typeof(component->'included') IS DISTINCT FROM 'boolean' THEN RAISE EXCEPTION 'Recipe component identity changed' USING ERRCODE='22023'; END IF;
   amount:=(component->>'grams')::numeric;
   IF amount IS NULL OR amount::text IN('NaN','Infinity','-Infinity') OR amount<=0 OR amount>10000 THEN RAISE EXCEPTION 'Invalid component grams' USING ERRCODE='22023'; END IF;
   SELECT c.payload-'evidence'-'source_fingerprint' INTO line FROM catalog.entries c WHERE c.release_id=(item->>'release_id')::uuid AND c.kind='ingredient' AND c.source_id=(component->>'source_id')::uuid;
   IF line IS NULL THEN RAISE EXCEPTION 'Ingredient facts unavailable' USING ERRCODE='23505'; END IF;
   checked:=checked||jsonb_build_array(jsonb_build_object('line',idx,'source_id',component->>'source_id','name',line->>'name','grams',amount,'included',component->'included'));
   IF(component->>'included')::boolean THEN
    expanded:=expanded||jsonb_build_array(jsonb_build_object('kind','catalog','entity_type','ingredient','release_id',item->>'release_id','source_id',component->>'source_id','entry_fingerprint',line->>'fingerprint','amount',amount*consumed/batch_yield,'unit','g'));
    groups:=groups||jsonb_build_array(custom_idx);
   END IF;
  END LOOP;
  IF NOT EXISTS(SELECT 1 FROM jsonb_array_elements(checked) c WHERE(c->>'included')::boolean) THEN RAISE EXCEPTION 'Include at least one ingredient' USING ERRCODE='22023'; END IF;
  customs:=customs||jsonb_build_array(jsonb_build_object('kind','customized_recipe','release_id',item->>'release_id','source_id',item->>'source_id','entry_fingerprint',item->>'entry_fingerprint','batch_yield',batch_yield,'consumed_servings',consumed,'components',checked,'parent_entry',parent));
  custom_idx:=custom_idx+1;
 END LOOP;
 IF jsonb_array_length(expanded)>100 THEN RAISE EXCEPTION 'Expanded meal exceeds 100 items' USING ERRCODE='22023'; END IF;
 facts:=private.catalog_base_meal_facts(expanded,p_prior);
 snapshots:='[]'; idx:=0;
 FOR snap IN SELECT value FROM jsonb_array_elements(coalesce(facts->'catalog_snapshots','[]')) LOOP
  IF groups->idx IS DISTINCT FROM 'null'::jsonb THEN snap:=snap||jsonb_build_object('customization_group',groups->idx); END IF;
  snapshots:=snapshots||jsonb_build_array(snap); idx:=idx+1;
 END LOOP;
 RETURN facts||jsonb_build_object('catalog_snapshots',snapshots,'customization_snapshots',customs,'calculation','mixed_catalog_facts_v4');
END $$;
REVOKE ALL ON FUNCTION private.meal_facts(jsonb,jsonb),private.catalog_base_meal_facts(jsonb,jsonb) FROM PUBLIC,anon,authenticated;
GRANT EXECUTE ON FUNCTION private.meal_facts(jsonb,jsonb),private.catalog_base_meal_facts(jsonb,jsonb) TO service_role;

-- Deliberately grant only named RPC entrypoints; browser roles cannot dispatch them.
DO $$
DECLARE f record;
BEGIN
 FOR f IN SELECT p.oid::regprocedure AS signature FROM pg_proc p JOIN pg_namespace n ON n.oid=p.pronamespace
 WHERE n.nspname='public' AND(p.proname LIKE 'catalog_discovery_%' OR p.proname IN('catalog_activate_bundle','catalog_favorite_v2','catalog_favorites_v2')) LOOP
  EXECUTE format('REVOKE ALL ON FUNCTION %s FROM PUBLIC,anon,authenticated',f.signature);
  EXECUTE format('GRANT EXECUTE ON FUNCTION %s TO service_role',f.signature);
 END LOOP;
END $$;
REVOKE ALL ON ALL FUNCTIONS IN SCHEMA catalog_discovery FROM PUBLIC,anon,authenticated,service_role;
