BEGIN;
CREATE TABLE agri.users (
 id uuid PRIMARY KEY,
 email text NOT NULL UNIQUE CHECK (email = lower(trim(email)) AND length(email) BETWEEN 3 AND 254),
 password_hash text NOT NULL,
 active boolean NOT NULL DEFAULT true
);
CREATE TABLE agri.memberships (
 user_id uuid NOT NULL REFERENCES agri.users(id),
 tenant_id uuid NOT NULL REFERENCES agri.tenants(id),
 role text NOT NULL CHECK (role IN ('owner','manager','viewer')),
 active boolean NOT NULL DEFAULT true,
 PRIMARY KEY (user_id,tenant_id)
);
CREATE TABLE agri.sessions (
 token_digest text PRIMARY KEY CHECK (token_digest ~ '^[0-9a-f]{64}$'),
 user_id uuid NOT NULL,
 tenant_id uuid NOT NULL,
 issued_at timestamptz NOT NULL,
 expires_at timestamptz NOT NULL CHECK (expires_at > issued_at AND expires_at <= issued_at + interval '1 hour'),
 revoked_at timestamptz,
 FOREIGN KEY(user_id,tenant_id) REFERENCES agri.memberships(user_id,tenant_id)
);
CREATE INDEX sessions_expiry ON agri.sessions(expires_at);
REVOKE ALL ON agri.users,agri.memberships,agri.sessions FROM PUBLIC;
COMMIT;
