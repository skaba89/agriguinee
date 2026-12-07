BEGIN;
CREATE TABLE agri.trace_batches (
 tenant_id uuid NOT NULL,id uuid NOT NULL,harvest_id uuid NOT NULL,
 public_code uuid NOT NULL UNIQUE,
 PRIMARY KEY(tenant_id,id),FOREIGN KEY(tenant_id,harvest_id) REFERENCES agri.harvests(tenant_id,id)
);
CREATE TABLE agri.trace_events (
 tenant_id uuid NOT NULL,id uuid NOT NULL,batch_id uuid NOT NULL,
 event text NOT NULL CHECK(event IN ('harvested','stored','dispatched','received')),
 occurred_at timestamptz NOT NULL,
 location text NOT NULL CHECK(length(trim(location)) BETWEEN 1 AND 150),
 PRIMARY KEY(tenant_id,id),FOREIGN KEY(tenant_id,batch_id) REFERENCES agri.trace_batches(tenant_id,id)
);
ALTER TABLE agri.trace_batches ENABLE ROW LEVEL SECURITY;
ALTER TABLE agri.trace_batches FORCE ROW LEVEL SECURITY;
ALTER TABLE agri.trace_events ENABLE ROW LEVEL SECURITY;
ALTER TABLE agri.trace_events FORCE ROW LEVEL SECURITY;
CREATE POLICY tenant_scope ON agri.trace_batches USING (tenant_id=nullif(current_setting('app.tenant_id',true),'')::uuid) WITH CHECK (tenant_id=nullif(current_setting('app.tenant_id',true),'')::uuid);
CREATE POLICY tenant_scope ON agri.trace_events USING (tenant_id=nullif(current_setting('app.tenant_id',true),'')::uuid) WITH CHECK (tenant_id=nullif(current_setting('app.tenant_id',true),'')::uuid);
GRANT SELECT,INSERT ON agri.trace_batches,agri.trace_events TO agri_runtime;
COMMIT;
