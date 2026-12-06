# Security design (not implemented)

Tenant membership is resolved server-side. PostgreSQL RLS must deny access by default; application roles must not bypass RLS. Set tenant context transaction-locally and test pooled connections. Require MFA for privileged accounts. Use secure HttpOnly cookies or short-lived access credentials with protected refresh flows. Rate-limit authentication; store hashed recovery codes; never log tokens. Test cross-tenant read/write, forged identifiers, expired sessions and privilege escalation on real PostgreSQL. No production authorization before evidence.
