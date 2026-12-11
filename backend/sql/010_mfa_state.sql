BEGIN;
CREATE TABLE agri.mfa_totp_state (
 user_id uuid PRIMARY KEY REFERENCES agri.users(id),
 encrypted_secret bytea NOT NULL CHECK(octet_length(encrypted_secret)>=28),
 key_version integer NOT NULL CHECK(key_version>0),
 last_counter bigint NOT NULL DEFAULT -1 CHECK(last_counter>=-1),
 enrolled_at timestamptz NOT NULL DEFAULT now()
);
REVOKE ALL ON agri.mfa_totp_state FROM PUBLIC;
GRANT SELECT,INSERT,DELETE ON agri.mfa_totp_state TO agri_auth;
GRANT UPDATE(last_counter) ON agri.mfa_totp_state TO agri_auth;
COMMIT;
