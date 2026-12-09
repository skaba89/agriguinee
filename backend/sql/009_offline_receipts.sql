BEGIN;
CREATE TABLE agri.offline_receipts (
 tenant_id uuid NOT NULL REFERENCES agri.tenants(id),
 user_id uuid NOT NULL,
 operation_id uuid NOT NULL,
 request_hash text NOT NULL CHECK(request_hash ~ '^[0-9a-f]{64}$'),
 producer_id uuid NOT NULL,
 PRIMARY KEY(tenant_id,user_id,operation_id),
 FOREIGN KEY(tenant_id,producer_id) REFERENCES agri.producers(tenant_id,id) DEFERRABLE INITIALLY DEFERRED
);
ALTER TABLE agri.offline_receipts ENABLE ROW LEVEL SECURITY;
ALTER TABLE agri.offline_receipts FORCE ROW LEVEL SECURITY;
CREATE POLICY tenant_scope ON agri.offline_receipts USING (tenant_id=nullif(current_setting('app.tenant_id',true),'')::uuid) WITH CHECK (tenant_id=nullif(current_setting('app.tenant_id',true),'')::uuid);
GRANT SELECT,INSERT ON agri.offline_receipts TO agri_runtime;
COMMIT;
