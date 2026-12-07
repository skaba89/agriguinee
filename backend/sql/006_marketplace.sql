BEGIN;
CREATE TABLE agri.market_listings (
 tenant_id uuid NOT NULL,id uuid NOT NULL,harvest_id uuid NOT NULL,
 title text NOT NULL CHECK(length(trim(title)) BETWEEN 1 AND 150),
 quantity_kg numeric(14,3) NOT NULL CHECK(quantity_kg>0 AND quantity_kg<'Infinity'::numeric),
 price_gnf_per_kg bigint NOT NULL CHECK(price_gnf_per_kg BETWEEN 1 AND 1000000000),
 status text NOT NULL DEFAULT 'draft' CHECK(status IN ('draft','published','closed')),
 PRIMARY KEY(tenant_id,id),FOREIGN KEY(tenant_id,harvest_id) REFERENCES agri.harvests(tenant_id,id)
);
CREATE TABLE agri.market_observations (
 tenant_id uuid NOT NULL REFERENCES agri.tenants(id),id uuid NOT NULL,
 country_code text NOT NULL CHECK(country_code ~ '^[A-Z]{2}$'),
 currency_code text NOT NULL CHECK(currency_code ~ '^[A-Z]{3}$'),
 market_name text NOT NULL CHECK(length(trim(market_name)) BETWEEN 1 AND 150),
 product text NOT NULL CHECK(length(trim(product)) BETWEEN 1 AND 100),
 observed_on date NOT NULL,
 price_per_kg numeric(18,4) NOT NULL CHECK(price_per_kg>0 AND price_per_kg<'Infinity'::numeric),
 source_reference text NOT NULL CHECK(length(trim(source_reference)) BETWEEN 1 AND 500),
 PRIMARY KEY(tenant_id,id)
);
DO $$ DECLARE t text; BEGIN
 FOREACH t IN ARRAY ARRAY['market_listings','market_observations'] LOOP
 EXECUTE format('ALTER TABLE agri.%I ENABLE ROW LEVEL SECURITY',t);
 EXECUTE format('ALTER TABLE agri.%I FORCE ROW LEVEL SECURITY',t);
 EXECUTE format('CREATE POLICY tenant_scope ON agri.%I USING (tenant_id=nullif(current_setting(''app.tenant_id'',true),'''')::uuid) WITH CHECK (tenant_id=nullif(current_setting(''app.tenant_id'',true),'''')::uuid)',t);
 EXECUTE format('GRANT SELECT, INSERT, UPDATE, DELETE ON agri.%I TO agri_runtime',t);
 END LOOP;
END $$;
COMMIT;
