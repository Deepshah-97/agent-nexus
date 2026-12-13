# Phase 2 platform foundation

Decision: dedicated Supabase PostgreSQL and Supabase Auth; Groq is the first BYOK adapter. No paid service is authorized. Phase 2.1 is a standalone FastAPI skeleton with health and capability discovery, not a connected platform.

## Security design (to implement and verify)
- Validate Supabase access tokens server-side against the project issuer, audience, expiry and signature; support the project's actual signing-key configuration.
- Derive user identity from the verified subject, never request fields.
- Enforce workspace membership on every resource operation. Database RLS is defense in depth; server roles that bypass RLS must independently authorize every query.
- Store encrypted provider keys using a server-only encryption key; never place Groq keys, database passwords, service-role keys or encryption keys in Vite configuration.
- Use hashed, scoped, revocable platform API keys; avoid raw request bodies and secrets in logs.
- Use explicit migrations and a separate application database role with least privilege. Do not run SQL against the user's project before review.
- Do not use the owner's Groq credential as a fallback for other users.

## Next milestone
1. Add reviewed SQLAlchemy models and Alembic migrations for workspaces, memberships, agents and versions.
2. Add Supabase JWT verification with negative tests and tenant-isolation integration tests against PostgreSQL.
3. Add authenticated draft CRUD and wire frontend only after verification.
4. Select backend hosting and configure server-side environment variables via its secret settings.
5. Add encrypted BYOK vault and Groq adapter; test using an authorized key and explicit model ID.

No database migration, provider call or hosting deployment has been performed.
