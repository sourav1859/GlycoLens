-- Additive catalog boundary. No source data, publication or existing app changes.
CREATE SCHEMA catalog;
REVOKE ALL ON SCHEMA catalog FROM PUBLIC, anon, authenticated, service_role;

CREATE TABLE catalog.releases (
  id uuid PRIMARY KEY,
  package_fingerprint text NOT NULL CHECK (package_fingerprint ~ '^[0-9a-f]{64}$'),
  entries_digest text NOT NULL CHECK (entries_digest ~ '^[0-9a-f]{64}$'),
  expected_entries integer NOT NULL CHECK (expected_entries BETWEEN 1 AND 100000),
  expected_counts jsonb NOT NULL CHECK (jsonb_typeof(expected_counts) = 'object'),
  status text NOT NULL DEFAULT 'draft' CHECK (status IN ('draft','sealed')),
  created_at timestamptz NOT NULL DEFAULT now(),
  sealed_at timestamptz
);
CREATE TABLE catalog.entries (
  release_id uuid NOT NULL REFERENCES catalog.releases(id),
  kind text NOT NULL CHECK (kind IN ('recipe','ingredient','product')),
  source_id uuid NOT NULL,
  fingerprint text NOT NULL CHECK (fingerprint ~ '^[0-9a-f]{64}$'),
  gtin text CHECK (gtin ~ '^[0-9]{14}$'),
  payload jsonb NOT NULL CHECK (jsonb_typeof(payload) = 'object'),
  PRIMARY KEY (release_id,kind,source_id),
  UNIQUE (release_id,gtin)
);
CREATE INDEX catalog_entries_name ON catalog.entries (release_id,lower((payload->>'name')) text_pattern_ops);
CREATE TABLE catalog.active_release (
  singleton boolean PRIMARY KEY DEFAULT true CHECK (singleton),
  release_id uuid NOT NULL REFERENCES catalog.releases(id)
);
ALTER TABLE catalog.releases ENABLE ROW LEVEL SECURITY;
ALTER TABLE catalog.entries ENABLE ROW LEVEL SECURITY;
ALTER TABLE catalog.active_release ENABLE ROW LEVEL SECURITY;
REVOKE ALL ON ALL TABLES IN SCHEMA catalog FROM PUBLIC, anon, authenticated, service_role;

CREATE FUNCTION catalog.valid_entry(e jsonb) RETURNS boolean
LANGUAGE plpgsql IMMUTABLE SET search_path = pg_catalog AS $$
DECLARE k text; v text; i integer; total integer := 0;
BEGIN
  IF e IS NULL OR jsonb_typeof(e)<>'object'
     OR (e->>'kind') IS NULL OR e->>'kind' NOT IN ('recipe','ingredient','product')
     OR (e->>'basis') IS NULL OR e->>'basis' NOT IN ('per_100g','per_recipe','per_serving')
     OR coalesce(length(btrim(e->>'name')),0) NOT BETWEEN 1 AND 500
     OR (e->>'fingerprint') IS NULL OR e->>'fingerprint' !~ '^[0-9a-f]{64}$'
     OR (e->>'source_fingerprint') IS NULL OR e->>'source_fingerprint' !~ '^[0-9a-f]{64}$'
     OR coalesce(length(btrim(e->>'evidence')),0) NOT BETWEEN 1 AND 10000
     OR e->'can_edit' IS DISTINCT FROM 'false'::jsonb
     OR jsonb_typeof(e->'nutrients') IS DISTINCT FROM 'object' THEN RETURN false; END IF;
  PERFORM (e->>'source_id')::uuid;
  IF e->>'source_id' IS NULL THEN RETURN false; END IF;
  FOREACH k IN ARRAY ARRAY['calories','carbs_g','protein_g','fat_g','fiber_g'] LOOP
    v := e->'nutrients'->>k;
    IF v IS NULL OR v !~ '^[0-9]+(\.[0-9]+)?([eE][+-]?[0-9]+)?$'
       OR v::numeric NOT BETWEEN 0 AND 1000000000 THEN RETURN false; END IF;
  END LOOP;
  IF e->>'kind'<>'recipe' AND e->>'basis'<>'per_100g' THEN RETURN false; END IF;
  IF e->>'basis'='per_100g' AND (e->>'basis_grams') IS DISTINCT FROM '100' THEN RETURN false; END IF;
  IF e->>'basis'='per_recipe' THEN
    v := e->>'yield_servings';
    IF v IS NULL OR v !~ '^[0-9]+(\.[0-9]+)?([eE][+-]?[0-9]+)?$'
       OR v::numeric<=0 OR v::numeric>10000 THEN RETURN false; END IF;
  END IF;
  IF e->>'kind'='product' THEN
    v := e->>'gtin';
    IF v IS NULL OR v !~ '^[0-9]{14}$' THEN RETURN false; END IF;
    FOR i IN 1..13 LOOP total := total + substring(v,i,1)::integer * CASE WHEN i%2=1 THEN 3 ELSE 1 END; END LOOP;
    IF (10-total%10)%10<>substring(v,14,1)::integer THEN RETURN false; END IF;
  ELSIF e->>'gtin' IS NOT NULL THEN RETURN false;
  END IF;
  RETURN true;
EXCEPTION WHEN invalid_text_representation OR numeric_value_out_of_range THEN RETURN false;
END $$;

CREATE FUNCTION public.catalog_begin_release(p_release uuid,p_package text,p_digest text,p_count integer,p_counts jsonb)
RETURNS jsonb LANGUAGE plpgsql SECURITY DEFINER SET search_path = pg_catalog AS $$
DECLARE r catalog.releases;
BEGIN
  IF pg_database_size(current_database())+100000000>400000000 THEN RAISE EXCEPTION 'Catalog capacity gate failed' USING ERRCODE='23514'; END IF;
  INSERT INTO catalog.releases(id,package_fingerprint,entries_digest,expected_entries,expected_counts)
    VALUES(p_release,p_package,p_digest,p_count,p_counts) ON CONFLICT DO NOTHING;
  SELECT * INTO STRICT r FROM catalog.releases WHERE id=p_release FOR UPDATE;
  IF r.package_fingerprint<>p_package OR r.entries_digest<>p_digest OR r.expected_entries<>p_count OR r.expected_counts<>p_counts THEN
    RAISE EXCEPTION 'Release identity conflict' USING ERRCODE='23514'; END IF;
  RETURN jsonb_build_object('release_id',r.id,'status',r.status);
END $$;

CREATE FUNCTION public.catalog_import_batch(p_release uuid,p_entries jsonb)
RETURNS integer LANGUAGE plpgsql SECURITY DEFINER SET search_path = pg_catalog AS $$
DECLARE r catalog.releases; e jsonb; existing jsonb; n integer;
BEGIN
  SELECT * INTO STRICT r FROM catalog.releases WHERE id=p_release FOR UPDATE;
  IF r.status<>'draft' THEN RAISE EXCEPTION 'Release is immutable' USING ERRCODE='23514'; END IF;
  IF jsonb_typeof(p_entries) IS DISTINCT FROM 'array' OR jsonb_array_length(p_entries) NOT BETWEEN 1 AND 250 THEN
    RAISE EXCEPTION 'Invalid bounded batch' USING ERRCODE='23514'; END IF;
  FOR e IN SELECT value FROM jsonb_array_elements(p_entries) LOOP
    IF NOT catalog.valid_entry(e) THEN RAISE EXCEPTION 'Invalid canonical entry' USING ERRCODE='23514'; END IF;
    SELECT payload INTO existing FROM catalog.entries WHERE release_id=p_release AND kind=e->>'kind' AND source_id=(e->>'source_id')::uuid;
    IF FOUND AND existing IS DISTINCT FROM e THEN RAISE EXCEPTION 'Entry identity conflict' USING ERRCODE='23514'; END IF;
    INSERT INTO catalog.entries(release_id,kind,source_id,fingerprint,gtin,payload)
      VALUES(p_release,e->>'kind',(e->>'source_id')::uuid,e->>'fingerprint',e->>'gtin',e) ON CONFLICT DO NOTHING;
    -- A GTIN conflict must not silently drop another entity.
    IF NOT EXISTS(SELECT 1 FROM catalog.entries WHERE release_id=p_release AND kind=e->>'kind' AND source_id=(e->>'source_id')::uuid AND payload=e) THEN
      RAISE EXCEPTION 'Canonical GTIN collision' USING ERRCODE='23514'; END IF;
  END LOOP;
  SELECT count(*) INTO n FROM catalog.entries WHERE release_id=p_release;
  IF n>r.expected_entries OR pg_database_size(current_database())+100000000>400000000 THEN
    RAISE EXCEPTION 'Release count or capacity gate failed' USING ERRCODE='23514'; END IF;
  RETURN n;
END $$;

CREATE FUNCTION public.catalog_seal_release(p_release uuid) RETURNS jsonb
LANGUAGE plpgsql SECURITY DEFINER SET search_path = pg_catalog AS $$
DECLARE r catalog.releases; n integer; d text; counts jsonb;
BEGIN
  SELECT * INTO STRICT r FROM catalog.releases WHERE id=p_release FOR UPDATE;
  SELECT count(*),encode(sha256(convert_to(coalesce(string_agg(fingerprint,'' ORDER BY kind COLLATE "C",source_id),''),'UTF8')),'hex')
    INTO n,d FROM catalog.entries WHERE release_id=p_release;
  SELECT coalesce(jsonb_object_agg(kind,total),'{}'::jsonb) INTO counts
    FROM (SELECT kind,count(*) total FROM catalog.entries WHERE release_id=p_release GROUP BY kind) c;
  IF n<>r.expected_entries OR d<>r.entries_digest OR counts<>r.expected_counts THEN
    RAISE EXCEPTION 'Release reconciliation failed' USING ERRCODE='23514'; END IF;
  IF pg_database_size(current_database())+100000000>400000000 THEN RAISE EXCEPTION 'Catalog capacity gate failed' USING ERRCODE='23514'; END IF;
  UPDATE catalog.releases SET status='sealed',sealed_at=coalesce(sealed_at,now()) WHERE id=p_release;
  RETURN jsonb_build_object('release_id',p_release,'status','sealed','entries',n,'entries_digest',d);
END $$;

CREATE FUNCTION public.catalog_activate_release(p_release uuid) RETURNS uuid
LANGUAGE plpgsql SECURITY DEFINER SET search_path = pg_catalog AS $$
BEGIN
  PERFORM 1 FROM catalog.releases WHERE id=p_release AND status='sealed' FOR UPDATE;
  IF NOT FOUND THEN RAISE EXCEPTION 'Only sealed releases can be activated' USING ERRCODE='23514'; END IF;
  INSERT INTO catalog.active_release(singleton,release_id) VALUES(true,p_release)
    ON CONFLICT(singleton) DO UPDATE SET release_id=excluded.release_id;
  RETURN p_release;
END $$;

CREATE FUNCTION public.catalog_search(p_query text,p_kind text,p_after uuid DEFAULT NULL)
RETURNS jsonb LANGUAGE sql STABLE SECURITY DEFINER SET search_path = pg_catalog AS $$
  SELECT coalesce(jsonb_agg(row),'[]'::jsonb) FROM (
    SELECT e.release_id,e.kind,e.source_id,e.payload - 'evidence' - 'source_fingerprint' AS entry
    FROM catalog.entries e JOIN catalog.active_release a ON a.release_id=e.release_id
    WHERE length(p_query) BETWEEN 2 AND 100 AND e.kind=p_kind
      AND (p_after IS NULL OR e.source_id>p_after)
      AND starts_with(lower(e.payload->>'name'),lower(p_query))
    ORDER BY e.source_id,e.kind LIMIT 25
  ) row
$$;
CREATE FUNCTION public.catalog_get_entry(p_release uuid,p_kind text,p_source uuid)
RETURNS jsonb LANGUAGE sql STABLE SECURITY DEFINER SET search_path = pg_catalog AS $$
  SELECT e.payload - 'evidence' - 'source_fingerprint' FROM catalog.entries e
  JOIN catalog.active_release a ON a.release_id=e.release_id
  WHERE e.release_id=p_release AND e.kind=p_kind AND e.source_id=p_source
$$;

REVOKE ALL ON FUNCTION catalog.valid_entry(jsonb) FROM PUBLIC,anon,authenticated,service_role;
REVOKE ALL ON FUNCTION public.catalog_begin_release(uuid,text,text,integer,jsonb),
  public.catalog_import_batch(uuid,jsonb),public.catalog_seal_release(uuid),public.catalog_activate_release(uuid),
  public.catalog_search(text,text,uuid),public.catalog_get_entry(uuid,text,uuid) FROM PUBLIC,anon,authenticated;
GRANT EXECUTE ON FUNCTION public.catalog_begin_release(uuid,text,text,integer,jsonb),
  public.catalog_import_batch(uuid,jsonb),public.catalog_seal_release(uuid),public.catalog_activate_release(uuid),
  public.catalog_search(text,text,uuid),public.catalog_get_entry(uuid,text,uuid) TO service_role;
