BEGIN;
CREATE TABLE agri.plots (
 tenant_id uuid NOT NULL,
 id uuid NOT NULL,
 farm_id uuid NOT NULL,
 name text NOT NULL CHECK(length(trim(name)) BETWEEN 1 AND 150),
 boundary geometry(MultiPolygon,4326),
 PRIMARY KEY(tenant_id,id),
 FOREIGN KEY(tenant_id,farm_id) REFERENCES agri.farms(tenant_id,id),
 CHECK(boundary IS NULL OR (ST_IsValid(boundary) AND NOT ST_IsEmpty(boundary)))
);
CREATE INDEX plots_boundary_gix ON agri.plots USING gist(boundary);
CREATE TABLE agri.harvests (
 tenant_id uuid NOT NULL,
 id uuid NOT NULL,
 plot_id uuid NOT NULL,
 crop text NOT NULL CHECK(length(trim(crop)) BETWEEN 1 AND 100),
 harvested_on date NOT NULL,
 quantity_kg numeric(14,3) NOT NULL CHECK(quantity_kg>0 AND quantity_kg<'Infinity'::numeric),
 PRIMARY KEY(tenant_id,id),
 FOREIGN KEY(tenant_id,plot_id) REFERENCES agri.plots(tenant_id,id)
);
ALTER TABLE agri.plots ENABLE ROW LEVEL SECURITY;
ALTER TABLE agri.plots FORCE ROW LEVEL SECURITY;
ALTER TABLE agri.harvests ENABLE ROW LEVEL SECURITY;
ALTER TABLE agri.harvests FORCE ROW LEVEL SECURITY;
CREATE POLICY plot_tenant ON agri.plots USING (tenant_id=nullif(current_setting('app.tenant_id',true),'')::uuid) WITH CHECK (tenant_id=nullif(current_setting('app.tenant_id',true),'')::uuid);
CREATE POLICY harvest_tenant ON agri.harvests USING (tenant_id=nullif(current_setting('app.tenant_id',true),'')::uuid) WITH CHECK (tenant_id=nullif(current_setting('app.tenant_id',true),'')::uuid);
COMMIT;
