DO $$ BEGIN
 IF (SELECT count(*) FROM pg_class c JOIN pg_namespace n ON n.oid=c.relnamespace WHERE n.nspname='agri' AND c.relname IN ('cooperatives','cooperative_members','herds') AND c.relrowsecurity AND c.relforcerowsecurity) <> 3 THEN RAISE EXCEPTION 'Missing cooperative RLS'; END IF;
 IF has_table_privilege('agri_auth','agri.cooperatives','SELECT') THEN RAISE EXCEPTION 'Unexpected identity access'; END IF;
END $$;
