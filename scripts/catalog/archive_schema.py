"""Reviewed compact, lossless schema for the complete exported catalog snapshot.

Numeric source strings are exact NUMERIC columns; archive reads stringify them
again (including scale). Source timestamps remain text to preserve naive/offset
lexemes without assigning an invented timezone. JSON arrays remain JSONB.
"""

from scripts.catalog.specs import BY_NAME

DECIMALS = set(
    "quantity quantity_normalized_g serving_size_g package_weight_g servings_per_container calories total_carbs_g protein_g total_fat_g dietary_fiber_g amount per_amount_grams confidence_score confidence factor density_g_per_ml piece_grams piece_sane_max".split()
)
INTEGERS = set(
    "prep_time_minutes cook_time_minutes total_time_minutes servings ingredient_order usda_nutrient_id sort_order priority".split()
)
BOOLEANS = set("is_optional is_active is_approximate".split())
JSON_FIELDS = {"instructions", "aliases", "common_names"}
ORDER = (
    "cuisines",
    "nutrition_definitions",
    "product_categories",
    "ingredients",
    "products",
    "recipes",
    "recipe_nutrition_profiles",
    "recipe_ingredients",
    "product_ingredients",
    "nutrition_facts",
    "data_lineage",
    "product_category_mapping",
    "unit_conversions",
    "ingredient_measures",
)
REFERENCES = {
    "recipes": [("cuisine_id", "cuisines")],
    "recipe_ingredients": [
        ("recipe_id", "recipes"),
        ("ingredient_id", "ingredients"),
        ("product_id", "products"),
    ],
    "recipe_nutrition_profiles": [("recipe_id", "recipes")],
    "product_ingredients": [("product_id", "products"), ("ingredient_id", "ingredients")],
    "nutrition_facts": [("nutrient_id", "nutrition_definitions")],
    "cuisines": [("parent_cuisine_id", "cuisines")],
    "product_category_mapping": [("product_id", "products"), ("category_id", "product_categories")],
    "unit_conversions": [("ingredient_id", "ingredients")],
    "ingredient_measures": [("ingredient_id", "ingredients")],
}


def column_type(dataset, column):
    # 437 source values per field use exponent notation. Keep their original
    # strings rather than changing bytes on NUMERIC's display conversion.
    if dataset == "product_ingredients" and column in {"quantity", "quantity_normalized_g"}:
        return "text"
    if (
        column == "id"
        or column.endswith("_id")
        and column not in {"usda_fdc_id", "usda_nutrient_id"}
    ):
        return "uuid"
    if column in DECIMALS or dataset == "recipe_nutrition_profiles" and column == "servings":
        return "numeric"
    if column in INTEGERS:
        return "bigint"
    if column in BOOLEANS:
        return "boolean"
    if column in JSON_FIELDS:
        return "jsonb"
    return "text"


def projection(dataset, alias="t"):
    fields = []
    for field in BY_NAME[dataset].columns.split(","):
        expr = f'{alias}."{field}"'
        if column_type(dataset, field) == "numeric":
            expr += "::text"
        fields.extend(["'" + field + "'", expr])
    return "jsonb_build_object(" + ",".join(fields) + ")"


def render_schema():
    import json

    statements = [
        """-- Complete approved gold export; no application catalog activation.
CREATE SCHEMA catalog_source;
REVOKE ALL ON SCHEMA catalog_source FROM PUBLIC,anon,authenticated,service_role;
CREATE TABLE catalog_source.snapshot (
 singleton boolean PRIMARY KEY DEFAULT true CHECK(singleton),
 snapshot_id uuid NOT NULL UNIQUE, package_fingerprint text NOT NULL CHECK(package_fingerprint ~ '^[a-f0-9]{64}$'),
 manifest jsonb NOT NULL, status text NOT NULL DEFAULT 'loading' CHECK(status IN ('loading','complete')),
 created_at timestamptz NOT NULL DEFAULT now(), completed_at timestamptz, verification jsonb
);
CREATE TABLE catalog_source.datasets (
 name text PRIMARY KEY, columns jsonb NOT NULL, expected_rows integer,
 raw_sha256 text, raw_bytes bigint, loaded_rows integer NOT NULL DEFAULT 0
);
CREATE FUNCTION catalog_source.mutable_only() RETURNS trigger
LANGUAGE plpgsql SET search_path=pg_catalog AS $$
BEGIN
 IF NOT EXISTS(SELECT 1 FROM catalog_source.snapshot WHERE singleton AND status='loading') THEN
  RAISE EXCEPTION 'Archive is immutable or has not begun';
 END IF;
 RETURN CASE WHEN TG_OP='DELETE' THEN OLD ELSE NEW END;
END $$;
"""
    ]
    for name in ORDER:
        spec = BY_NAME[name]
        columns = spec.columns.split(",")
        defs = ["_ordinal integer PRIMARY KEY CHECK(_ordinal>0)"]
        defs += [
            f'"{c}" {column_type(name, c)}' + (" NOT NULL" if c in spec.key else "")
            for c in columns
        ]
        defs += ["UNIQUE(" + ",".join(spec.key) + ")"]
        defs += [
            f"FOREIGN KEY({c}) REFERENCES catalog_source.{p}(id) DEFERRABLE INITIALLY DEFERRED"
            for c, p in REFERENCES.get(name, [])
        ]
        statements.append(f"CREATE TABLE catalog_source.{name}(" + ",\n".join(defs) + ");")
        statements.append(
            f"CREATE TRIGGER mutable_archive BEFORE INSERT OR UPDATE OR DELETE ON catalog_source.{name} FOR EACH ROW EXECUTE FUNCTION catalog_source.mutable_only();"
        )
        value = json.dumps(columns, separators=(",", ":"))
        statements.append(
            f"INSERT INTO catalog_source.datasets(name,columns) VALUES('{name}','{value}'::jsonb);"
        )
    # FK access paths; small lookup references need no extra duplicate index.
    for table, fields in {
        "recipe_ingredients": "recipe_id ingredient_id product_id",
        "recipe_nutrition_profiles": "recipe_id",
        "product_ingredients": "product_id ingredient_id",
        "recipes": "cuisine_id",
        "nutrition_facts": "nutrient_id",
        "cuisines": "parent_cuisine_id",
        "product_category_mapping": "category_id",
        "unit_conversions": "ingredient_id",
        "ingredient_measures": "ingredient_id",
    }.items():
        for field in fields.split():
            statements.append(f"CREATE INDEX ON catalog_source.{table}({field});")
    for table in ["nutrition_facts", "data_lineage"]:
        statements.append(f"CREATE INDEX ON catalog_source.{table}(entity_type,entity_id);")
    # Reconstruct exact source JSON types, not PostgreSQL's numeric JSON values.
    cases = "\n".join(
        f"WHEN '{n}' THEN RETURN '{projection(n).replace(chr(39), chr(39) * 2)}';" for n in BY_NAME
    )
    statements.append(
        """CREATE FUNCTION catalog_source.projection(p_dataset text) RETURNS text
LANGUAGE plpgsql IMMUTABLE SET search_path=pg_catalog AS $$ BEGIN CASE p_dataset
"""
        + cases
        + "\nELSE RAISE EXCEPTION 'Unknown archive dataset'; END CASE; END $$;"
    )
    statements.append(SERVER_SQL)
    for name in ["snapshot", "datasets", *BY_NAME]:
        statements.append(f"ALTER TABLE catalog_source.{name} ENABLE ROW LEVEL SECURITY;")
    statements.append("""REVOKE ALL ON ALL TABLES IN SCHEMA catalog_source FROM PUBLIC,anon,authenticated,service_role;
REVOKE ALL ON ALL FUNCTIONS IN SCHEMA catalog_source FROM PUBLIC,anon,authenticated,service_role;
""")
    for name, signature in {
        "catalog_archive_begin": "jsonb,text",
        "catalog_archive_batch": "uuid,text,jsonb",
        "catalog_archive_read": "uuid,text,integer,integer",
        "catalog_archive_seal": "uuid,jsonb",
    }.items():
        statements.append(
            f"REVOKE ALL ON FUNCTION public.{name}({signature}) FROM PUBLIC,anon,authenticated; GRANT EXECUTE ON FUNCTION public.{name}({signature}) TO service_role;"
        )
    return "\n".join(statements) + "\n"


SERVER_SQL = """
CREATE FUNCTION public.catalog_archive_begin(p_manifest jsonb,p_fingerprint text) RETURNS jsonb
LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog AS $$
DECLARE s catalog_source.snapshot; d record; supplied jsonb;
BEGIN
 IF p_manifest->>'format' IS DISTINCT FROM 'glycolens-catalog-jsonl-v1'
 OR p_manifest->'source'->>'database' IS DISTINCT FROM 'nutripartner'
 OR p_manifest->'source'->>'read_only' IS DISTINCT FROM 'on'
 OR p_manifest->'source'->>'tls' IS DISTINCT FROM 'true'
 OR jsonb_typeof(p_manifest->'datasets') IS DISTINCT FROM 'object'
 OR (SELECT count(*) FROM jsonb_object_keys(p_manifest->'datasets'))<>14
 OR p_fingerprint !~ '^[a-f0-9]{64}$' THEN RAISE EXCEPTION 'Invalid archive manifest'; END IF;
 INSERT INTO catalog_source.snapshot(snapshot_id,package_fingerprint,manifest)
 VALUES((p_manifest->>'release_id')::uuid,p_fingerprint,p_manifest) ON CONFLICT(singleton) DO NOTHING;
 SELECT * INTO STRICT s FROM catalog_source.snapshot WHERE singleton FOR UPDATE;
 IF s.manifest IS DISTINCT FROM p_manifest OR s.package_fingerprint<>p_fingerprint THEN
  RAISE EXCEPTION 'Another snapshot or manifest already exists'; END IF;
 FOR d IN SELECT * FROM catalog_source.datasets LOOP
  supplied:=p_manifest->'datasets'->d.name;
  IF supplied IS NULL OR supplied->'columns' IS DISTINCT FROM d.columns
   OR supplied->>'file' IS DISTINCT FROM d.name||'.jsonl.gz'
   OR jsonb_typeof(supplied->'rows') IS DISTINCT FROM 'number'
   OR jsonb_typeof(supplied->'raw_bytes') IS DISTINCT FROM 'number'
   OR supplied->>'raw_sha256' IS NULL
   OR (supplied->>'rows')::integer<0 OR (supplied->>'raw_bytes')::bigint<0
   OR supplied->>'raw_sha256' !~ '^[a-f0-9]{64}$' THEN RAISE EXCEPTION 'Archive projection differs'; END IF;
  UPDATE catalog_source.datasets SET expected_rows=(supplied->>'rows')::integer,
   raw_sha256=supplied->>'raw_sha256',raw_bytes=(supplied->>'raw_bytes')::bigint WHERE name=d.name;
 END LOOP;
 RETURN jsonb_build_object('snapshot_id',s.snapshot_id,'status',s.status,'datasets',
  (SELECT jsonb_object_agg(name,jsonb_build_object('loaded_rows',loaded_rows,'expected_rows',expected_rows)) FROM catalog_source.datasets));
END $$;

CREATE FUNCTION public.catalog_archive_batch(p_snapshot uuid,p_dataset text,p_rows jsonb) RETURNS jsonb
LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog AS $$
DECLARE d catalog_source.datasets; state text; n integer; first_row integer; last_row integer; bad boolean;
BEGIN
 SELECT status INTO STRICT state FROM catalog_source.snapshot WHERE snapshot_id=p_snapshot FOR SHARE;
 IF state<>'loading' THEN RAISE EXCEPTION 'Archive is immutable'; END IF;
 SELECT * INTO STRICT d FROM catalog_source.datasets WHERE name=p_dataset FOR UPDATE;
 IF jsonb_typeof(p_rows) IS DISTINCT FROM 'array' OR jsonb_array_length(p_rows) NOT BETWEEN 1 AND 1000
  OR pg_column_size(p_rows)>1500000 THEN RAISE EXCEPTION 'Invalid archive batch size'; END IF;
 IF EXISTS(SELECT 1 FROM jsonb_array_elements(p_rows) r WHERE jsonb_typeof(r)<>'object'
  OR (SELECT jsonb_agg(k ORDER BY k) FROM jsonb_object_keys(r) k) IS DISTINCT FROM
   (SELECT jsonb_agg(v ORDER BY v) FROM jsonb_array_elements_text(d.columns||'"_ordinal"'::jsonb) v)) THEN
  RAISE EXCEPTION 'Invalid archive row columns'; END IF;
 SELECT count(*),min((r->>'_ordinal')::integer),max((r->>'_ordinal')::integer)
 INTO n,first_row,last_row FROM jsonb_array_elements(p_rows) r;
 IF first_row<1 OR last_row>d.expected_rows OR last_row-first_row+1<>n
  OR (SELECT count(DISTINCT r->>'_ordinal') FROM jsonb_array_elements(p_rows) r)<>n
  OR first_row>d.loaded_rows+1 THEN RAISE EXCEPTION 'Archive batch has a gap or invalid ordinal'; END IF;
 IF pg_database_size(current_database())+100000000>400000000 THEN RAISE EXCEPTION 'Archive capacity gate exceeded'; END IF;
 EXECUTE format('INSERT INTO catalog_source.%I SELECT * FROM jsonb_populate_recordset(NULL::catalog_source.%I,$1) ON CONFLICT(_ordinal) DO NOTHING',p_dataset,p_dataset) USING p_rows;
 EXECUTE format('SELECT EXISTS(SELECT 1 FROM jsonb_populate_recordset(NULL::catalog_source.%I,$1) incoming JOIN catalog_source.%I existing USING(_ordinal) WHERE to_jsonb(incoming) IS DISTINCT FROM to_jsonb(existing))',p_dataset,p_dataset)
 INTO bad USING p_rows;
 IF bad THEN RAISE EXCEPTION 'Archive retry content differs'; END IF;
 UPDATE catalog_source.datasets SET loaded_rows=greatest(loaded_rows,last_row) WHERE name=p_dataset RETURNING * INTO d;
 RETURN jsonb_build_object('loaded_rows',d.loaded_rows,'expected_rows',d.expected_rows);
END $$;

CREATE FUNCTION public.catalog_archive_read(p_snapshot uuid,p_dataset text,p_after integer DEFAULT 0,p_limit integer DEFAULT 1000) RETURNS jsonb
LANGUAGE plpgsql STABLE SECURITY DEFINER SET search_path=pg_catalog AS $$
DECLARE result jsonb; expr text;
BEGIN
 IF NOT EXISTS(SELECT 1 FROM catalog_source.snapshot WHERE snapshot_id=p_snapshot)
 OR p_after IS NULL OR p_limit IS NULL OR p_after<0 OR p_limit NOT BETWEEN 1 AND 1000 THEN RAISE EXCEPTION 'Invalid archive read'; END IF;
 expr:=catalog_source.projection(p_dataset);
 EXECUTE format('SELECT coalesce(jsonb_agg(v ORDER BY pos),''[]''::jsonb) FROM (SELECT %s v,t._ordinal pos FROM catalog_source.%I t WHERE t._ordinal>$1 ORDER BY t._ordinal LIMIT $2) q',expr,p_dataset)
 INTO result USING p_after,p_limit;
 RETURN result;
END $$;

CREATE FUNCTION public.catalog_archive_seal(p_snapshot uuid,p_verification jsonb) RETURNS jsonb
LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog AS $$
DECLARE s catalog_source.snapshot; d record; actual bigint; high integer; low integer; checks jsonb;
BEGIN
 SELECT * INTO STRICT s FROM catalog_source.snapshot WHERE snapshot_id=p_snapshot FOR UPDATE;
 IF s.status='complete' THEN
  IF s.verification IS DISTINCT FROM p_verification THEN RAISE EXCEPTION 'Verification receipt differs'; END IF;
  RETURN jsonb_build_object('status','complete','snapshot_id',s.snapshot_id);
 END IF;
 IF jsonb_typeof(p_verification) IS DISTINCT FROM 'object'
  OR (SELECT count(*) FROM jsonb_object_keys(p_verification))<>14 THEN RAISE EXCEPTION 'Incomplete verification'; END IF;
 FOR d IN SELECT * FROM catalog_source.datasets LOOP
  EXECUTE format('SELECT count(*),coalesce(min(_ordinal),0),coalesce(max(_ordinal),0) FROM catalog_source.%I',d.name) INTO actual,low,high;
  checks:=p_verification->d.name;
  IF actual<>d.expected_rows OR high<>d.expected_rows OR (actual>0 AND low<>1)
   OR d.loaded_rows<>d.expected_rows OR checks IS NULL
   OR checks->>'raw_sha256' IS DISTINCT FROM d.raw_sha256
   OR (checks->>'rows')::bigint IS DISTINCT FROM actual
   OR (checks->>'raw_bytes')::bigint IS DISTINCT FROM d.raw_bytes THEN RAISE EXCEPTION 'Archive count or checksum verification incomplete'; END IF;
 END LOOP;
 IF EXISTS(SELECT 1 FROM catalog_source.recipe_ingredients WHERE ingredient_id IS NULL AND product_id IS NULL)
 OR EXISTS(SELECT 1 FROM catalog_source.nutrition_facts f WHERE NOT (
  f.entity_type='recipe' AND EXISTS(SELECT 1 FROM catalog_source.recipes e WHERE e.id=f.entity_id) OR
  f.entity_type='product' AND EXISTS(SELECT 1 FROM catalog_source.products e WHERE e.id=f.entity_id) OR
  f.entity_type='ingredient' AND EXISTS(SELECT 1 FROM catalog_source.ingredients e WHERE e.id=f.entity_id)))
 OR EXISTS(SELECT 1 FROM catalog_source.data_lineage f WHERE NOT (
  f.entity_type='recipes' AND EXISTS(SELECT 1 FROM catalog_source.recipes e WHERE e.id=f.entity_id) OR
  f.entity_type='products' AND EXISTS(SELECT 1 FROM catalog_source.products e WHERE e.id=f.entity_id) OR
  f.entity_type='ingredients' AND EXISTS(SELECT 1 FROM catalog_source.ingredients e WHERE e.id=f.entity_id)))
 THEN RAISE EXCEPTION 'Archive dependency check failed'; END IF;
 UPDATE catalog_source.snapshot SET status='complete',completed_at=now(),verification=p_verification WHERE singleton;
 RETURN jsonb_build_object('status','complete','snapshot_id',s.snapshot_id,'rows',(SELECT sum(expected_rows) FROM catalog_source.datasets),'database_bytes',pg_database_size(current_database()));
END $$;
"""
