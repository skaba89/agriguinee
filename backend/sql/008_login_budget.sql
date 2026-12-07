BEGIN;
CREATE TABLE agri.login_budget (
 account_key text PRIMARY KEY CHECK(account_key ~ '^[0-9a-f]{64}$'),
 window_start timestamptz NOT NULL,
 attempts integer NOT NULL CHECK(attempts BETWEEN 1 AND 6)
);
GRANT SELECT, INSERT, UPDATE, DELETE ON agri.login_budget TO agri_auth;
REVOKE ALL ON agri.login_budget FROM PUBLIC;
COMMIT;
