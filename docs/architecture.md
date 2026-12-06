# Agri360 Africa — G0

Pilot target: 22 December 2026. Target maturity 80/100; industrial target 99/100. No score without evidence.

## Proposed architecture
Next.js TypeScript PWA; FastAPI modular monolith; PostgreSQL/PostGIS with tenant RLS; Redis for jobs; Docker Compose; Caddy; encrypted backups. Tenant context derived from authenticated membership, never trusted from client input. Secrets outside Git.

## Delivery sequence
V01 Docker and API foundation; V02 CI and security checks; V03 identity, MFA, RBAC, RLS; V04 responsive design system. V05–V18 agricultural modules and qualification.

## Acceptance gates
Unit, integration and browser tests; real PostgreSQL isolation tests; migration checks; backup restoration; load tests; no production activation without explicit approval. AI recommendations require human validation. Demo data labeled. Offline sync needs conflict handling and tenant separation.

## Baseline
README present. Implementation and test status unverified. Production NO-GO.
