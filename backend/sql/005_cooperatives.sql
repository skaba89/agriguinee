BEGIN;
CREATE TABLE agri.cooperatives (
 tenant_id uuid NOT NULL REFERENCES agri.tenants(id), id uuid NOT NULL,
 name text NOT NULL CHECK(length(trim(name)) BETWEEN 1 AND 150),
 locality text NOT NULL CHECK(length(trim(locality)) BETWEEN 1 AND 150),
 PRIMARY KEY(tenant_id,id)
);
CREATE TABLE agri.cooperative_members (
 tenant_id uuid NOT NULL, cooperative_id uuid NOT NULL, producer_id uuid NOT NULL,
 PRIMARY KEY(tenant_id,cooperative_id,producer_id),
 FOREIGN KEY(tenant_id,cooperative_id) REFERENCES agri.cooperatives(tenant_id,id),
 FOREIGN KEY(tenant_id,producer_id) REFERENCES agri.producers(tenant_id,id)
);
CREATE TABLE agri.herds (
 tenant_id uuid NOT NULL,id uuid NOT NULL,farm_id uuid NOT NULL,
 species text NOT NULL CHECK(length(trim(species)) BETWEEN 1 AND 80),
 animal_count integer NOT NULL CHECK(animal_count BETWEEN 1 AND 1000000),
 PRIMARY KEY(tenant_id,id),FOREIGN KEY(tenant_id,farm_id) REFERENCES agri.farms(tenant_id,id)
);
DO $$ DECLARE t text; BEGIN
 FOREACH t IN ARRAY ARRAY['cooperatives','cooperative_members','herds'] LOOP
 EXECUTE format('ALTER TABLE agri.%I ENABLE ROW LEVEL SECURITY',t);
 EXECUTE format('ALTER TABLE agri.%I FORCE ROW LEVEL SECURITY',t);
 EXECUTE format('CREATE POLICY tenant_scope ON agri.%I USING (tenant_id=nullif(current_setting(''app.tenant_id'',true),'''')::uuid) WITH CHECK (tenant_id=nullif(current_setting(''app.tenant_id'',true),'''')::uuid)',t);
 EXECUTE format('GRANT SELECT, INSERT, UPDATE, DELETE ON agri.%I TO agri_runtime',t);
 END LOOP;
END $$;
COMMIT;
