-- Complete approved gold export; no application catalog activation.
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

CREATE TABLE catalog_source.cuisines(_ordinal integer PRIMARY KEY CHECK(_ordinal>0),
"id" uuid NOT NULL,
"code" text,
"name" text,
"region" text,
"country" text,
"parent_cuisine_id" uuid,
"description" text,
UNIQUE(id),
FOREIGN KEY(parent_cuisine_id) REFERENCES catalog_source.cuisines(id) DEFERRABLE INITIALLY DEFERRED);
CREATE TRIGGER mutable_archive BEFORE INSERT OR UPDATE OR DELETE ON catalog_source.cuisines FOR EACH ROW EXECUTE FUNCTION catalog_source.mutable_only();
INSERT INTO catalog_source.datasets(name,columns) VALUES('cuisines','["id","code","name","region","country","parent_cuisine_id","description"]'::jsonb);
CREATE TABLE catalog_source.nutrition_definitions(_ordinal integer PRIMARY KEY CHECK(_ordinal>0),
"id" uuid NOT NULL,
"nutrient_name" text,
"nutrient_code" text,
"usda_nutrient_id" bigint,
"unit_name" text,
UNIQUE(id));
CREATE TRIGGER mutable_archive BEFORE INSERT OR UPDATE OR DELETE ON catalog_source.nutrition_definitions FOR EACH ROW EXECUTE FUNCTION catalog_source.mutable_only();
INSERT INTO catalog_source.datasets(name,columns) VALUES('nutrition_definitions','["id","nutrient_name","nutrient_code","usda_nutrient_id","unit_name"]'::jsonb);
CREATE TABLE catalog_source.product_categories(_ordinal integer PRIMARY KEY CHECK(_ordinal>0),
"id" uuid NOT NULL,
"slug" text,
"name" text,
"description" text,
"sort_order" bigint,
"is_active" boolean,
UNIQUE(id));
CREATE TRIGGER mutable_archive BEFORE INSERT OR UPDATE OR DELETE ON catalog_source.product_categories FOR EACH ROW EXECUTE FUNCTION catalog_source.mutable_only();
INSERT INTO catalog_source.datasets(name,columns) VALUES('product_categories','["id","slug","name","description","sort_order","is_active"]'::jsonb);
CREATE TABLE catalog_source.ingredients(_ordinal integer PRIMARY KEY CHECK(_ordinal>0),
"id" uuid NOT NULL,
"name" text,
"common_names" jsonb,
"category" text,
"ingredient_type" text,
"usda_fdc_id" text,
"calories" numeric,
"total_carbs_g" numeric,
"protein_g" numeric,
"total_fat_g" numeric,
"dietary_fiber_g" numeric,
"display_status" text,
"updated_at" text,
UNIQUE(id));
CREATE TRIGGER mutable_archive BEFORE INSERT OR UPDATE OR DELETE ON catalog_source.ingredients FOR EACH ROW EXECUTE FUNCTION catalog_source.mutable_only();
INSERT INTO catalog_source.datasets(name,columns) VALUES('ingredients','["id","name","common_names","category","ingredient_type","usda_fdc_id","calories","total_carbs_g","protein_g","total_fat_g","dietary_fiber_g","display_status","updated_at"]'::jsonb);
CREATE TABLE catalog_source.products(_ordinal integer PRIMARY KEY CHECK(_ordinal>0),
"id" uuid NOT NULL,
"name" text,
"brand" text,
"description" text,
"gtin" text,
"normalized_gtin" text,
"serving_size" text,
"serving_size_g" numeric,
"package_weight_g" numeric,
"servings_per_container" numeric,
"calories" numeric,
"total_carbs_g" numeric,
"protein_g" numeric,
"total_fat_g" numeric,
"dietary_fiber_g" numeric,
"image_url" text,
"product_url" text,
"source_system" text,
"display_status" text,
"status" text,
"updated_at" text,
UNIQUE(id));
CREATE TRIGGER mutable_archive BEFORE INSERT OR UPDATE OR DELETE ON catalog_source.products FOR EACH ROW EXECUTE FUNCTION catalog_source.mutable_only();
INSERT INTO catalog_source.datasets(name,columns) VALUES('products','["id","name","brand","description","gtin","normalized_gtin","serving_size","serving_size_g","package_weight_g","servings_per_container","calories","total_carbs_g","protein_g","total_fat_g","dietary_fiber_g","image_url","product_url","source_system","display_status","status","updated_at"]'::jsonb);
CREATE TABLE catalog_source.recipes(_ordinal integer PRIMARY KEY CHECK(_ordinal>0),
"id" uuid NOT NULL,
"title" text,
"description" text,
"cuisine_id" uuid,
"meal_type" text,
"difficulty" text,
"prep_time_minutes" bigint,
"cook_time_minutes" bigint,
"total_time_minutes" bigint,
"servings" bigint,
"instructions" jsonb,
"image_url" text,
"source_url" text,
"source_type" text,
"display_status" text,
"updated_at" text,
UNIQUE(id),
FOREIGN KEY(cuisine_id) REFERENCES catalog_source.cuisines(id) DEFERRABLE INITIALLY DEFERRED);
CREATE TRIGGER mutable_archive BEFORE INSERT OR UPDATE OR DELETE ON catalog_source.recipes FOR EACH ROW EXECUTE FUNCTION catalog_source.mutable_only();
INSERT INTO catalog_source.datasets(name,columns) VALUES('recipes','["id","title","description","cuisine_id","meal_type","difficulty","prep_time_minutes","cook_time_minutes","total_time_minutes","servings","instructions","image_url","source_url","source_type","display_status","updated_at"]'::jsonb);
CREATE TABLE catalog_source.recipe_nutrition_profiles(_ordinal integer PRIMARY KEY CHECK(_ordinal>0),
"id" uuid NOT NULL,
"recipe_id" uuid,
"per_basis" text,
"serving_size_g" numeric,
"servings" numeric,
"calories" numeric,
"total_carbs_g" numeric,
"protein_g" numeric,
"total_fat_g" numeric,
"dietary_fiber_g" numeric,
"data_source" text,
"updated_at" text,
UNIQUE(id),
FOREIGN KEY(recipe_id) REFERENCES catalog_source.recipes(id) DEFERRABLE INITIALLY DEFERRED);
CREATE TRIGGER mutable_archive BEFORE INSERT OR UPDATE OR DELETE ON catalog_source.recipe_nutrition_profiles FOR EACH ROW EXECUTE FUNCTION catalog_source.mutable_only();
INSERT INTO catalog_source.datasets(name,columns) VALUES('recipe_nutrition_profiles','["id","recipe_id","per_basis","serving_size_g","servings","calories","total_carbs_g","protein_g","total_fat_g","dietary_fiber_g","data_source","updated_at"]'::jsonb);
CREATE TABLE catalog_source.recipe_ingredients(_ordinal integer PRIMARY KEY CHECK(_ordinal>0),
"id" uuid NOT NULL,
"recipe_id" uuid,
"ingredient_id" uuid,
"product_id" uuid,
"quantity" numeric,
"unit" text,
"quantity_normalized_g" numeric,
"ingredient_order" bigint,
"preparation_note" text,
"is_optional" boolean,
"preferred_type_of_ingredient" text,
"updated_at" text,
UNIQUE(id),
FOREIGN KEY(recipe_id) REFERENCES catalog_source.recipes(id) DEFERRABLE INITIALLY DEFERRED,
FOREIGN KEY(ingredient_id) REFERENCES catalog_source.ingredients(id) DEFERRABLE INITIALLY DEFERRED,
FOREIGN KEY(product_id) REFERENCES catalog_source.products(id) DEFERRABLE INITIALLY DEFERRED);
CREATE TRIGGER mutable_archive BEFORE INSERT OR UPDATE OR DELETE ON catalog_source.recipe_ingredients FOR EACH ROW EXECUTE FUNCTION catalog_source.mutable_only();
INSERT INTO catalog_source.datasets(name,columns) VALUES('recipe_ingredients','["id","recipe_id","ingredient_id","product_id","quantity","unit","quantity_normalized_g","ingredient_order","preparation_note","is_optional","preferred_type_of_ingredient","updated_at"]'::jsonb);
CREATE TABLE catalog_source.product_ingredients(_ordinal integer PRIMARY KEY CHECK(_ordinal>0),
"id" uuid NOT NULL,
"product_id" uuid,
"ingredient_id" uuid,
"ingredient_order" bigint,
"quantity" text,
"unit" text,
"quantity_normalized_g" text,
"preparation_note" text,
"preferred_type_of_ingredient" text,
"updated_at" text,
UNIQUE(id),
FOREIGN KEY(product_id) REFERENCES catalog_source.products(id) DEFERRABLE INITIALLY DEFERRED,
FOREIGN KEY(ingredient_id) REFERENCES catalog_source.ingredients(id) DEFERRABLE INITIALLY DEFERRED);
CREATE TRIGGER mutable_archive BEFORE INSERT OR UPDATE OR DELETE ON catalog_source.product_ingredients FOR EACH ROW EXECUTE FUNCTION catalog_source.mutable_only();
INSERT INTO catalog_source.datasets(name,columns) VALUES('product_ingredients','["id","product_id","ingredient_id","ingredient_order","quantity","unit","quantity_normalized_g","preparation_note","preferred_type_of_ingredient","updated_at"]'::jsonb);
CREATE TABLE catalog_source.nutrition_facts(_ordinal integer PRIMARY KEY CHECK(_ordinal>0),
"id" uuid NOT NULL,
"entity_type" text,
"entity_id" uuid,
"nutrient_id" uuid,
"amount" numeric,
"unit" text,
"per_amount" text,
"per_amount_grams" numeric,
"data_source" text,
"confidence_score" numeric,
"measurement_date" text,
"updated_at" text,
UNIQUE(id),
FOREIGN KEY(nutrient_id) REFERENCES catalog_source.nutrition_definitions(id) DEFERRABLE INITIALLY DEFERRED);
CREATE TRIGGER mutable_archive BEFORE INSERT OR UPDATE OR DELETE ON catalog_source.nutrition_facts FOR EACH ROW EXECUTE FUNCTION catalog_source.mutable_only();
INSERT INTO catalog_source.datasets(name,columns) VALUES('nutrition_facts','["id","entity_type","entity_id","nutrient_id","amount","unit","per_amount","per_amount_grams","data_source","confidence_score","measurement_date","updated_at"]'::jsonb);
CREATE TABLE catalog_source.data_lineage(_ordinal integer PRIMARY KEY CHECK(_ordinal>0),
"id" uuid NOT NULL,
"entity_type" text,
"entity_id" uuid,
"source_system" text,
"ingested_at" text,
"processed_at" text,
UNIQUE(id));
CREATE TRIGGER mutable_archive BEFORE INSERT OR UPDATE OR DELETE ON catalog_source.data_lineage FOR EACH ROW EXECUTE FUNCTION catalog_source.mutable_only();
INSERT INTO catalog_source.datasets(name,columns) VALUES('data_lineage','["id","entity_type","entity_id","source_system","ingested_at","processed_at"]'::jsonb);
CREATE TABLE catalog_source.product_category_mapping(_ordinal integer PRIMARY KEY CHECK(_ordinal>0),
"product_id" uuid NOT NULL,
"category_id" uuid NOT NULL,
"method" text,
"confidence" numeric,
"updated_at" text,
UNIQUE(product_id,category_id),
FOREIGN KEY(product_id) REFERENCES catalog_source.products(id) DEFERRABLE INITIALLY DEFERRED,
FOREIGN KEY(category_id) REFERENCES catalog_source.product_categories(id) DEFERRABLE INITIALLY DEFERRED);
CREATE TRIGGER mutable_archive BEFORE INSERT OR UPDATE OR DELETE ON catalog_source.product_category_mapping FOR EACH ROW EXECUTE FUNCTION catalog_source.mutable_only();
INSERT INTO catalog_source.datasets(name,columns) VALUES('product_category_mapping','["product_id","category_id","method","confidence","updated_at"]'::jsonb);
CREATE TABLE catalog_source.unit_conversions(_ordinal integer PRIMARY KEY CHECK(_ordinal>0),
"id" uuid NOT NULL,
"from_unit" text,
"to_unit" text,
"factor" numeric,
"ingredient_id" uuid,
"unit_category" text,
"aliases" jsonb,
"system" text,
"is_approximate" boolean,
"source" text,
UNIQUE(id),
FOREIGN KEY(ingredient_id) REFERENCES catalog_source.ingredients(id) DEFERRABLE INITIALLY DEFERRED);
CREATE TRIGGER mutable_archive BEFORE INSERT OR UPDATE OR DELETE ON catalog_source.unit_conversions FOR EACH ROW EXECUTE FUNCTION catalog_source.mutable_only();
INSERT INTO catalog_source.datasets(name,columns) VALUES('unit_conversions','["id","from_unit","to_unit","factor","ingredient_id","unit_category","aliases","system","is_approximate","source"]'::jsonb);
CREATE TABLE catalog_source.ingredient_measures(_ordinal integer PRIMARY KEY CHECK(_ordinal>0),
"id" uuid NOT NULL,
"ingredient_id" uuid,
"name_pattern" text,
"food_form" text,
"density_g_per_ml" numeric,
"piece_grams" numeric,
"piece_label" text,
"piece_size" text,
"piece_sane_max" numeric,
"priority" bigint,
"source" text,
"is_approximate" boolean,
"is_active" boolean,
UNIQUE(id),
FOREIGN KEY(ingredient_id) REFERENCES catalog_source.ingredients(id) DEFERRABLE INITIALLY DEFERRED);
CREATE TRIGGER mutable_archive BEFORE INSERT OR UPDATE OR DELETE ON catalog_source.ingredient_measures FOR EACH ROW EXECUTE FUNCTION catalog_source.mutable_only();
INSERT INTO catalog_source.datasets(name,columns) VALUES('ingredient_measures','["id","ingredient_id","name_pattern","food_form","density_g_per_ml","piece_grams","piece_label","piece_size","piece_sane_max","priority","source","is_approximate","is_active"]'::jsonb);
CREATE INDEX ON catalog_source.recipe_ingredients(recipe_id);
CREATE INDEX ON catalog_source.recipe_ingredients(ingredient_id);
CREATE INDEX ON catalog_source.recipe_ingredients(product_id);
CREATE INDEX ON catalog_source.recipe_nutrition_profiles(recipe_id);
CREATE INDEX ON catalog_source.product_ingredients(product_id);
CREATE INDEX ON catalog_source.product_ingredients(ingredient_id);
CREATE INDEX ON catalog_source.recipes(cuisine_id);
CREATE INDEX ON catalog_source.nutrition_facts(nutrient_id);
CREATE INDEX ON catalog_source.cuisines(parent_cuisine_id);
CREATE INDEX ON catalog_source.product_category_mapping(category_id);
CREATE INDEX ON catalog_source.unit_conversions(ingredient_id);
CREATE INDEX ON catalog_source.ingredient_measures(ingredient_id);
CREATE INDEX ON catalog_source.nutrition_facts(entity_type,entity_id);
CREATE INDEX ON catalog_source.data_lineage(entity_type,entity_id);
CREATE FUNCTION catalog_source.projection(p_dataset text) RETURNS text
LANGUAGE plpgsql IMMUTABLE SET search_path=pg_catalog AS $$ BEGIN CASE p_dataset
WHEN 'recipes' THEN RETURN 'jsonb_build_object(''id'',t."id",''title'',t."title",''description'',t."description",''cuisine_id'',t."cuisine_id",''meal_type'',t."meal_type",''difficulty'',t."difficulty",''prep_time_minutes'',t."prep_time_minutes",''cook_time_minutes'',t."cook_time_minutes",''total_time_minutes'',t."total_time_minutes",''servings'',t."servings",''instructions'',t."instructions",''image_url'',t."image_url",''source_url'',t."source_url",''source_type'',t."source_type",''display_status'',t."display_status",''updated_at'',t."updated_at")';
WHEN 'recipe_ingredients' THEN RETURN 'jsonb_build_object(''id'',t."id",''recipe_id'',t."recipe_id",''ingredient_id'',t."ingredient_id",''product_id'',t."product_id",''quantity'',t."quantity"::text,''unit'',t."unit",''quantity_normalized_g'',t."quantity_normalized_g"::text,''ingredient_order'',t."ingredient_order",''preparation_note'',t."preparation_note",''is_optional'',t."is_optional",''preferred_type_of_ingredient'',t."preferred_type_of_ingredient",''updated_at'',t."updated_at")';
WHEN 'recipe_nutrition_profiles' THEN RETURN 'jsonb_build_object(''id'',t."id",''recipe_id'',t."recipe_id",''per_basis'',t."per_basis",''serving_size_g'',t."serving_size_g"::text,''servings'',t."servings"::text,''calories'',t."calories"::text,''total_carbs_g'',t."total_carbs_g"::text,''protein_g'',t."protein_g"::text,''total_fat_g'',t."total_fat_g"::text,''dietary_fiber_g'',t."dietary_fiber_g"::text,''data_source'',t."data_source",''updated_at'',t."updated_at")';
WHEN 'ingredients' THEN RETURN 'jsonb_build_object(''id'',t."id",''name'',t."name",''common_names'',t."common_names",''category'',t."category",''ingredient_type'',t."ingredient_type",''usda_fdc_id'',t."usda_fdc_id",''calories'',t."calories"::text,''total_carbs_g'',t."total_carbs_g"::text,''protein_g'',t."protein_g"::text,''total_fat_g'',t."total_fat_g"::text,''dietary_fiber_g'',t."dietary_fiber_g"::text,''display_status'',t."display_status",''updated_at'',t."updated_at")';
WHEN 'products' THEN RETURN 'jsonb_build_object(''id'',t."id",''name'',t."name",''brand'',t."brand",''description'',t."description",''gtin'',t."gtin",''normalized_gtin'',t."normalized_gtin",''serving_size'',t."serving_size",''serving_size_g'',t."serving_size_g"::text,''package_weight_g'',t."package_weight_g"::text,''servings_per_container'',t."servings_per_container"::text,''calories'',t."calories"::text,''total_carbs_g'',t."total_carbs_g"::text,''protein_g'',t."protein_g"::text,''total_fat_g'',t."total_fat_g"::text,''dietary_fiber_g'',t."dietary_fiber_g"::text,''image_url'',t."image_url",''product_url'',t."product_url",''source_system'',t."source_system",''display_status'',t."display_status",''status'',t."status",''updated_at'',t."updated_at")';
WHEN 'product_ingredients' THEN RETURN 'jsonb_build_object(''id'',t."id",''product_id'',t."product_id",''ingredient_id'',t."ingredient_id",''ingredient_order'',t."ingredient_order",''quantity'',t."quantity",''unit'',t."unit",''quantity_normalized_g'',t."quantity_normalized_g",''preparation_note'',t."preparation_note",''preferred_type_of_ingredient'',t."preferred_type_of_ingredient",''updated_at'',t."updated_at")';
WHEN 'nutrition_facts' THEN RETURN 'jsonb_build_object(''id'',t."id",''entity_type'',t."entity_type",''entity_id'',t."entity_id",''nutrient_id'',t."nutrient_id",''amount'',t."amount"::text,''unit'',t."unit",''per_amount'',t."per_amount",''per_amount_grams'',t."per_amount_grams"::text,''data_source'',t."data_source",''confidence_score'',t."confidence_score"::text,''measurement_date'',t."measurement_date",''updated_at'',t."updated_at")';
WHEN 'data_lineage' THEN RETURN 'jsonb_build_object(''id'',t."id",''entity_type'',t."entity_type",''entity_id'',t."entity_id",''source_system'',t."source_system",''ingested_at'',t."ingested_at",''processed_at'',t."processed_at")';
WHEN 'cuisines' THEN RETURN 'jsonb_build_object(''id'',t."id",''code'',t."code",''name'',t."name",''region'',t."region",''country'',t."country",''parent_cuisine_id'',t."parent_cuisine_id",''description'',t."description")';
WHEN 'nutrition_definitions' THEN RETURN 'jsonb_build_object(''id'',t."id",''nutrient_name'',t."nutrient_name",''nutrient_code'',t."nutrient_code",''usda_nutrient_id'',t."usda_nutrient_id",''unit_name'',t."unit_name")';
WHEN 'product_categories' THEN RETURN 'jsonb_build_object(''id'',t."id",''slug'',t."slug",''name'',t."name",''description'',t."description",''sort_order'',t."sort_order",''is_active'',t."is_active")';
WHEN 'product_category_mapping' THEN RETURN 'jsonb_build_object(''product_id'',t."product_id",''category_id'',t."category_id",''method'',t."method",''confidence'',t."confidence"::text,''updated_at'',t."updated_at")';
WHEN 'unit_conversions' THEN RETURN 'jsonb_build_object(''id'',t."id",''from_unit'',t."from_unit",''to_unit'',t."to_unit",''factor'',t."factor"::text,''ingredient_id'',t."ingredient_id",''unit_category'',t."unit_category",''aliases'',t."aliases",''system'',t."system",''is_approximate'',t."is_approximate",''source'',t."source")';
WHEN 'ingredient_measures' THEN RETURN 'jsonb_build_object(''id'',t."id",''ingredient_id'',t."ingredient_id",''name_pattern'',t."name_pattern",''food_form'',t."food_form",''density_g_per_ml'',t."density_g_per_ml"::text,''piece_grams'',t."piece_grams"::text,''piece_label'',t."piece_label",''piece_size'',t."piece_size",''piece_sane_max'',t."piece_sane_max"::text,''priority'',t."priority",''source'',t."source",''is_approximate'',t."is_approximate",''is_active'',t."is_active")';
ELSE RAISE EXCEPTION 'Unknown archive dataset'; END CASE; END $$;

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

ALTER TABLE catalog_source.snapshot ENABLE ROW LEVEL SECURITY;
ALTER TABLE catalog_source.datasets ENABLE ROW LEVEL SECURITY;
ALTER TABLE catalog_source.recipes ENABLE ROW LEVEL SECURITY;
ALTER TABLE catalog_source.recipe_ingredients ENABLE ROW LEVEL SECURITY;
ALTER TABLE catalog_source.recipe_nutrition_profiles ENABLE ROW LEVEL SECURITY;
ALTER TABLE catalog_source.ingredients ENABLE ROW LEVEL SECURITY;
ALTER TABLE catalog_source.products ENABLE ROW LEVEL SECURITY;
ALTER TABLE catalog_source.product_ingredients ENABLE ROW LEVEL SECURITY;
ALTER TABLE catalog_source.nutrition_facts ENABLE ROW LEVEL SECURITY;
ALTER TABLE catalog_source.data_lineage ENABLE ROW LEVEL SECURITY;
ALTER TABLE catalog_source.cuisines ENABLE ROW LEVEL SECURITY;
ALTER TABLE catalog_source.nutrition_definitions ENABLE ROW LEVEL SECURITY;
ALTER TABLE catalog_source.product_categories ENABLE ROW LEVEL SECURITY;
ALTER TABLE catalog_source.product_category_mapping ENABLE ROW LEVEL SECURITY;
ALTER TABLE catalog_source.unit_conversions ENABLE ROW LEVEL SECURITY;
ALTER TABLE catalog_source.ingredient_measures ENABLE ROW LEVEL SECURITY;
REVOKE ALL ON ALL TABLES IN SCHEMA catalog_source FROM PUBLIC,anon,authenticated,service_role;
REVOKE ALL ON ALL FUNCTIONS IN SCHEMA catalog_source FROM PUBLIC,anon,authenticated,service_role;

REVOKE ALL ON FUNCTION public.catalog_archive_begin(jsonb,text) FROM PUBLIC,anon,authenticated; GRANT EXECUTE ON FUNCTION public.catalog_archive_begin(jsonb,text) TO service_role;
REVOKE ALL ON FUNCTION public.catalog_archive_batch(uuid,text,jsonb) FROM PUBLIC,anon,authenticated; GRANT EXECUTE ON FUNCTION public.catalog_archive_batch(uuid,text,jsonb) TO service_role;
REVOKE ALL ON FUNCTION public.catalog_archive_read(uuid,text,integer,integer) FROM PUBLIC,anon,authenticated; GRANT EXECUTE ON FUNCTION public.catalog_archive_read(uuid,text,integer,integer) TO service_role;
REVOKE ALL ON FUNCTION public.catalog_archive_seal(uuid,jsonb) FROM PUBLIC,anon,authenticated; GRANT EXECUTE ON FUNCTION public.catalog_archive_seal(uuid,jsonb) TO service_role;
