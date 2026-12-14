# Deployment runbook

Use a dedicated Supabase project and a free Render Python or Docker web service. Do not enable paid resources. Free hosting is suitable for initial tests, not guaranteed uptime.

## Stage A — Supabase
1. Confirm email/password auth and asymmetric JWT signing (ES256 or RS256). Set site URL and allowed redirect URL to https://deepshah-97.github.io/agent-nexus/.
2. Create the owner account and record its verified user UUID from Authentication > Users.
3. In Connect, copy session pooler URI (port 5432). Convert postgresql:// to postgresql+psycopg://, substitute the URL-encoded database password, add sslmode=require. Prefer certificate-verified TLS for production. Never share this URI or password.
4. Run migrations locally from backend with the migration-owner DATABASE_URL: python -m alembic upgrade head. Use a dedicated database only. Do not run downgrade on real data.
5. Create a separate login nexus_runtime with a strong password, no elevated role memberships, no superuser/createdb/createrole/bypassrls. Run backend/scripts/provision_runtime.sql as migration owner. Use custom-role session pooler username nexus_runtime.PROJECT_REF. Verify login and browser denial; runtime policy permits backend access, not database-enforced per-tenant RLS.

## Stage B — Render
Create free web service from this repository, branch containing reviewed code (prefer main after PR merge), root directory backend, Python runtime, build command pip install -r requirements.txt, start command uvicorn app.main:app --host 0.0.0.0 --port $PORT --workers 1 --no-access-log. Health check /ready. Alternatively use Dockerfile in backend. Do not run migrations from the web process.
Set ENVIRONMENT=production, DATABASE_URL=restricted runtime URI, SUPABASE_URL=project HTTPS URL, SUPER_ADMIN_USER_ID=owner UUID, CREDENTIAL_ENCRYPTION_KEY=private Fernet key, FRONTEND_ORIGIN=https://deepshah-97.github.io, EXECUTION_ENABLED=false, ADMIN_DELEGATION_ENABLED=false. Generate encryption key locally: python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())". Secure backup required.
Verify /health and /ready. No provider keys in host env; users connect their own via dashboard.

## Stage C — Frontend
GitHub Settings > Secrets and variables > Actions > Variables: VITE_API_URL (Render HTTPS URL), VITE_SUPABASE_URL, VITE_SUPABASE_PUBLISHABLE_KEY (public publishable key only). Run Pages workflow on main. Do not use service-role or secret keys.
Verify login, owner role, workspace CRUD, admin and credential lifecycle. Keep developer API disabled. Enable execution only after security review and explicit authorization for test usage. Configure one text service and an approved available model; no crawling or public widget yet.

## Remaining production gates
Live tenant isolation and runtime-role verification, provider smoke tests, auth recovery tests, request rate controls for unauthenticated traffic, deployment and dependency audit, backup/recovery, full editor parity and browser QA. Free service may sleep, and provider requests may incur costs under user accounts. No automatic fallback.
