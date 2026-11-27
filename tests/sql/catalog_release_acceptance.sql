-- Run only against the guarded development target after the foundation migration.
-- A PL/pgSQL subtransaction rolls back ALL synthetic writes even on success.
DO $$
DECLARE r uuid := gen_random_uuid(); s uuid := gen_random_uuid(); e jsonb; d text; result jsonb;
BEGIN
  BEGIN
    e := jsonb_build_object('kind','recipe','source_id',s,'name','Synthetic cloud catalog acceptance',
      'basis','per_recipe','basis_grams',NULL,'yield_servings','4',
      'nutrients',jsonb_build_object('calories','800','carbs_g','100','protein_g','30','fat_g','30','fiber_g','10'),
      'gtin',NULL,'source_fingerprint',repeat('b',64),'evidence','Synthetic acceptance fixture only',
      'instructions',jsonb_build_array('Synthetic fixture'),'can_edit',false,'fingerprint',repeat('a',64));
    d := encode(sha256(convert_to(repeat('a',64),'UTF8')),'hex');
    PERFORM public.catalog_begin_release(r,repeat('c',64),d,1,'{"recipe":1}');
    PERFORM public.catalog_begin_release(r,repeat('c',64),d,1,'{"recipe":1}');
    IF public.catalog_search('Synthetic cloud catalog','recipe',NULL)<>'[]'::jsonb THEN RAISE EXCEPTION 'Draft exposed'; END IF;
    BEGIN
      PERFORM public.catalog_seal_release(r);
      RAISE EXCEPTION 'Incomplete release sealed';
    EXCEPTION WHEN check_violation THEN NULL;
    END;
    PERFORM public.catalog_import_batch(r,jsonb_build_array(e));
    PERFORM public.catalog_import_batch(r,jsonb_build_array(e));
    IF (SELECT count(*) FROM catalog.entries WHERE release_id=r)<>1 THEN RAISE EXCEPTION 'Retry duplicated'; END IF;
    result := public.catalog_seal_release(r);
    IF result->>'entries_digest'<>d OR result->>'status'<>'sealed' THEN RAISE EXCEPTION 'Digest mismatch'; END IF;
    PERFORM public.catalog_activate_release(r);
    result := public.catalog_get_entry(r,'recipe',s);
    IF result->'nutrients'->>'calories'<>'800' OR result ? 'evidence' THEN RAISE EXCEPTION 'Read mismatch'; END IF;
    BEGIN
      PERFORM public.catalog_import_batch(r,jsonb_build_array(e));
      RAISE EXCEPTION 'Sealed release mutable';
    EXCEPTION WHEN check_violation THEN NULL;
    END;
    RAISE EXCEPTION USING ERRCODE='ZX001',MESSAGE='Synthetic test rollback';
  EXCEPTION WHEN SQLSTATE 'ZX001' THEN NULL;
  END;
  IF EXISTS(SELECT 1 FROM catalog.releases WHERE id=r) THEN RAISE EXCEPTION 'Synthetic cleanup failed'; END IF;
END $$;
SELECT 'PASS' AS cloud_synthetic_release_acceptance,
  (SELECT count(*) FROM catalog.releases) AS remaining_releases,
  (SELECT count(*) FROM catalog.entries) AS remaining_entries,
  (SELECT count(*) FROM catalog.active_release) AS remaining_active_releases;
