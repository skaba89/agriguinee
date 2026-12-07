DO $$
DECLARE table_name text;
BEGIN
 FOREACH table_name IN ARRAY ARRAY['tenants','users','memberships','sessions','producers','farms','plots','harvests'] LOOP
  IF to_regclass('agri.' || table_name) IS NULL THEN RAISE EXCEPTION 'Missing table %',table_name; END IF;
 END LOOP;
 IF (SELECT count(*) FROM pg_class c JOIN pg_namespace n ON n.oid=c.relnamespace WHERE n.nspname='agri' AND c.relname IN ('producers','farms','plots','harvests') AND c.relrowsecurity AND c.relforcerowsecurity) <> 4 THEN RAISE EXCEPTION 'Missing forced RLS'; END IF;
END $$;
