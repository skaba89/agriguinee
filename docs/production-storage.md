# Production data
003_production.sql requires 001_schema.sql. Apply to a disposable database first. Plot and harvest records use composite tenant keys and forced RLS. Geometry is optional and must be validated for geographic extent and area by the application before accepting real data. No CRUD endpoints or grants yet.
