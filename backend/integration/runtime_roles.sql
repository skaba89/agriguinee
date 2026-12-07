BEGIN;
DO $$ BEGIN
 IF EXISTS (SELECT 1 FROM pg_roles WHERE rolname IN ('agri_auth','agri_runtime') AND (rolsuper OR rolbypassrls OR rolcanlogin)) THEN RAISE EXCEPTION 'Unsafe group role'; END IF;
 IF has_table_privilege('agri_runtime','agri.users','SELECT') THEN RAISE EXCEPTION 'Runtime can read identity'; END IF;
 IF has_table_privilege('agri_auth','agri.farms','SELECT') THEN RAISE EXCEPTION 'Auth can read farms'; END IF;
 IF NOT has_table_privilege('agri_runtime','agri.farms','INSERT') THEN RAISE EXCEPTION 'Runtime missing grant'; END IF;
 IF NOT has_column_privilege('agri_auth','agri.sessions','revoked_at','UPDATE') THEN RAISE EXCEPTION 'Auth missing revoke grant'; END IF;
 IF has_column_privilege('agri_auth','agri.sessions','expires_at','UPDATE') THEN RAISE EXCEPTION 'Auth can extend sessions'; END IF;
END $$;
ROLLBACK;
