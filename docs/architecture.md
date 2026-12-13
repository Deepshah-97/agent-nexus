# AgentNexus Architecture Notes

Source of truth: [AGENT_NEXUS_BUILD_SPEC.md](../AGENT_NEXUS_BUILD_SPEC.md).

## Phase 1: frontend-only

- **React + Vite** SPA under frontend/, using a dark design system in styles.css.
- components/: reusable primitives, navigation shell, agent editor, and chatbot preview.
- data/catalog.js: shared catalogue metadata, defaults, navigation and provider labels.
- lib/storage.js: constrained, locally persisted **non-secret** drafts and display preferences.
- App.jsx: phase-one page orchestration and functional local CRUD/navigation.
- Hash routes (#/dashboard, #/agents, etc.) support refresh on static hosting without server rewrite rules.

The application intentionally has **no functioning LLM calls, ingestion, user accounts, credential storage, API keys, publishing, usage billing or backend**. When backend functions are implied by the UI, controls are disabled, examples have placeholders, and simulated conversation output is explicitly identified as simulation.

No browser provider-key input exists. The local persistence layer uses an allowlist, intentionally excluding API secrets. Local data should still be treated as non-sensitive because it is not encrypted or remotely backed up.

## Future modular-monolith shape

backend/app/ will contain API, authentication/tenant middleware, data models, secure provider adapters, ingestion, retrieval, and execution services. The future widget will be built independently and only use short-lived restricted sessions. Keep the frontend UI separate from provider execution; do not add secret-bearing API client code into browser bundles.

## Design decisions

1. **Free-first**: no subscription, hosting, cloud, LLM or phone costs in Phase 1.
2. **Explicit simulated state**: empty metrics and execution screens are honest; no fabricated analytics.
3. **Editable drafts**: backend-ready configuration vocabulary, but only persisted locally.
4. **Composable UI**: shared elements and data-driven catalogue; split more components as features mature.
5. **Accessibility**: semantic controls, focus visibility, dialog roles, responsive layout and reduced-motion CSS.
6. **No RecruitAI changes**: this project has its own repository and does not touch RecruitAI.

## Security work needed before any public execution

Implement authentication/authorization, tenant isolation, encrypted secret storage, hashed platform keys, execution limits, rate limiting, verified domain origins, widget sessions, ingestion SSRF guardrails and abuse logging (per the master spec). API endpoints in Integrations are **illustrative**, not hosted.

## Handoff checklist

Read the spec and [STATUS.md](../STATUS.md). Run the frontend build/tests, review the open PR and CI output, and resolve any failures before Phase 2. Do not claim features active just because they appear in the UI.
