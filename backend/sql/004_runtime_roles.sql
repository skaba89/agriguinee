BEGIN;
CREATE ROLE agri_auth NOLOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE NOBYPASSRLS;
CREATE ROLE agri_runtime NOLOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE NOBYPASSRLS;
GRANT USAGE ON SCHEMA agri TO agri_auth, agri_runtime;
GRANT SELECT ON agri.users, agri.memberships TO agri_auth;
GRANT SELECT, INSERT ON agri.sessions TO agri_auth;
GRANT UPDATE (revoked_at) ON agri.sessions TO agri_auth;
GRANT SELECT, INSERT, UPDATE, DELETE ON agri.producers, agri.farms, agri.plots, agri.harvests TO agri_runtime;
COMMIT;
