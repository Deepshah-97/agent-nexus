# AgentNexus

**Build once. Integrate anywhere.**

AgentNexus is a developer-first platform for building reusable Agent-as-a-Service capabilities. The [master build specification](./AGENT_NEXUS_BUILD_SPEC.md) is the product and implementation source of truth.

## Current state — Phase 1 frontend foundation

This repository contains a responsive React + Vite **local developer workspace**. It is **not a live AI execution platform** yet.

**Implemented in the Phase 1 frontend**
- Premium dark workspace with animated hero, responsive sidebar, and functional page navigation.
- Searchable, filterable 12-service Agent Catalogue.
- Create, edit and delete agent configuration drafts; non-sensitive local persistence.
- Multi-tab agent editor: core details, instructions, provider/model metadata, appearance, interface constraints.
- Interactive welcome message, accent, placement and chatbot appearance preview.
- Playground conversation **simulation**, including selection and reset (no real AI replies).
- Planned integration snippets for cURL, JavaScript, Python and HTML, with copy controls.
- BYOK provider status cards, API keys, knowledge sources, execution logs, analytics and settings surfaces.
- Explicit empty/planned states instead of fabricated platform activity.

**NOT implemented (planned)**
- Authentication, workspaces/tenants, backend database or API.
- Secure provider key connections, active integrations, live agent execution.
- Crawling, indexing, RAG, document upload, citations or published widgets.
- Real execution logs, usage analytics, voice processing, email automation.

### Run locally

Node.js 20.19+ or 22+ recommended.

~~~bash
cd frontend
npm install
npm run dev
~~~

Then open the local address shown by Vite (typically http://localhost:5173).

~~~bash
npm test
npm run build
npm run preview
~~~

The project does not require a .env file in Phase 1. **Never put API keys in frontend variables or commit them.** The interface stores only a limited allowlist of non-secret draft properties and a workspace display name in localStorage. Drafts are not synced across devices.

### GitHub Pages preview

The public Phase 1 frontend is configured to deploy from main using GitHub Actions. Expected URL: https://deepshah-97.github.io/agent-nexus/ (available only after successful deployment). Enable Pages under repository Settings → Pages → Build and deployment → Source → GitHub Actions if automatic enablement fails. The deployment workflow runs tests and builds the static frontend before publishing. No backend or API credentials are deployed.

### Repository map

- frontend/src/App.jsx — pages and local workspace orchestration.
- frontend/src/components/ — shared components, responsive shell, editor, widget preview.
- frontend/src/data/catalog.js — catalogue and navigation metadata.
- frontend/src/lib/storage.js — local non-secret draft storage.
- frontend/src/styles.css — responsive design system, animation, reduced-motion handling.
- docs/architecture.md — decisions and future boundaries.
- STATUS.md — exact implementation, testing and takeover state.
- .github/workflows/frontend-ci.yml — install/test/build verification.

### Project rules

- Follow AGENT_NEXUS_BUILD_SPEC.md; Phase 1 stays UI-only.
- No paid services or paid API/provider usage without explicit approval.
- Do not treat mock messages, static documentation or visual previews as real integrations.
- Provider credentials must never appear in browser localStorage, GitHub or public widget snippets.
- Keep AgentNexus separate from **RecruitAI**. Do not modify RecruitAI without separate authorization.

For implementation history and next tasks, read [STATUS.md](./STATUS.md) before making changes.

## Phase 2 backend (development branch)

Run locally with Python 3.12: cd backend, create a virtual environment, install requirements.txt, then run uvicorn app.main:app --reload. Swagger is at http://localhost:8000/docs. Run python -m pytest -q from backend/. No Supabase or Groq credentials are needed for this skeleton. See docs/platform-foundation.md for the security plan.

### Phase 2.2 registry

Backend development branch includes workspace creation/listing and versioned draft CRUD scoped to verified user membership. JWT verification supports ES256/RS256 Supabase signing keys only; legacy HS256 is deliberately rejected. Configure DATABASE_URL and SUPABASE_URL privately. Run alembic upgrade head only against a reviewed target database; never run downgrade on live data. CI uses disposable PostgreSQL. Migration enables RLS with no public policies; owner-role CI is not evidence of production RLS enforcement. Production runtime role and grants/policies must be provisioned before deployment. No live execution, credentials, or frontend auth yet.

### Phase 2.3 provider vault

Owner-only Groq credential storage, replacement, deletion and explicit model-list connectivity test. Generate CREDENTIAL_ENCRYPTION_KEY privately with python -c 'from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())' and set it in backend hosting secrets. Keep a secure backup; loss prevents decryption. Never commit it. Credentials are encrypted with workspace/provider binding. No chat completion or real provider calls in CI. Do not enable public traffic until runtime DB privileges, abuse limits, TLS, and live integration tests are complete.

### Phase 2.4 text playground

Authenticated workspace owners can call POST /v1/workspaces/{workspace_id}/agents/{agent_id}/playground with a message. Uses stored Groq credential and explicit draft model; no crawling/RAG/tools. Disabled by default (EXECUTION_ENABLED=false). Limits: 5 admitted calls/minute, 50/rolling day, one recent running call per workspace, 8000 input characters and 512 completion tokens. History stores metadata only; provider-reported tokens may be null. Stale running rows need reconciliation; no automatic retry. Mocked CI only. Do not expose publicly until broader abuse safeguards and least-privilege database role are verified.

### Phase 2.5 admin policies

Set SUPER_ADMIN_USER_ID to the owner's verified Supabase user UUID in backend secrets. Unset means no admin. The Admin Control Center route is locked until VITE_API_URL and a verified administrator session are configured. Service policies default disabled and are stored in PostgreSQL with revision checks and audit history. Admin sets default provider/model and approved alternatives; users supply their own credentials; no fallback. Groq is the only implemented adapter; Gemini/OpenAI settings can be prepared but execution fails closed until adapters exist. Per-workspace per-service minute/day/concurrency limits and token/temperature/timeout settings are enforced at execution admission. Full frontend auth and model picker remain pending. No real credentials or deployment changes.

### Phase 2.6 multi-provider adapters

Groq, Gemini (OpenAI-compatible endpoint), OpenAI text adapters and provider-specific encrypted credentials. Each request uses exactly one approved provider/model and never falls back. Blank agent model inherits service default pair; explicit override must be approved. Model listings do not guarantee capability compatibility. Unsupported parameters/models fail with sanitized errors; no live API calls in tests. Reference: https://ai.google.dev/gemini-api/docs/openai, https://console.groq.com/docs/openai, https://platform.openai.com/docs/api-reference/chat/create.

### Phase 2.7 delegated admin roles (initial slice)

ADMIN_DELEGATION_ENABLED=false by default. The configured SUPER_ADMIN_USER_ID remains the only active administrator. When explicitly enabled server-side, only the super admin can grant/revoke admin (policy write), support or analyst (policy/audit read) roles by verified user UUID. Role changes are audited. Delegated users cannot grant roles, change the bootstrap super admin, or access workspace provider credentials. Role management UI added; authentication remains pending. Global policies, user suspension, feature flags, fallback/credential modes and full rollback are not implemented.

### Phase 2.7–2.8 governance and developer API

Platform-wide emergency stop, feature flags for developer execution and provider tests, global/workspace quotas, suspension and service-policy rollback APIs. Developer keys are agent-scoped, expire after 1–90 days, hashed at rest, shown once, revocable and rotatable. POST /v1/agents/{agent_id}/query uses the key owner's workspace BYOK credentials and the same execution limits as playground. Developer execution is off by default. No public widget keys. The backend remains undeployed; runtime DB privileges and live checks are mandatory before enabling public traffic.

### Phase 2.9 connected dashboard (initial integration)

Set public VITE_API_URL, VITE_SUPABASE_URL and VITE_SUPABASE_PUBLISHABLE_KEY as local frontend environment variables or GitHub Actions repository variables. Never use a service-role key. Without all three values the original offline preview remains active. Connected mode includes email/password auth, in-memory sessions, workspace selection, server agent CRUD, approved model selection, BYOK management, developer key lifecycle, text playground, execution history and existing admin service/role controls. No local drafts are uploaded automatically. Global governance UI, rollback UI, password recovery, full branding parity and live deployment verification remain pending. Session is intentionally not persisted across reloads. Supabase email confirmation redirects must be configured for the Pages URL.

### Phase 2.10 deployment preparation

See [deployment runbook](docs/deployment.md). Added Dockerfile, runtime-role provisioning SQL, database readiness endpoint, bounded request buffering, global governance and rollback UI, password recovery flow. Actual migration, runtime role provisioning and hosting require owner-side setup. Execution stays disabled by default. No production deployment performed.
