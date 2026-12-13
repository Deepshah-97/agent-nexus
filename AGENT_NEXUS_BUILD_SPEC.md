# AgentNexus — Master Project Build Specification

**Repository:** https://github.com/Deepshah-97/agent-nexus

**Product name:** AgentNexus

**Tagline:** Build once. Integrate anywhere.

## 1. Project Objective

Build a developer-first AI Agent-as-a-Service platform where users can configure, test, publish and integrate reusable AI agents into their own applications.

The platform should support:

- Bring Your Own Key (BYOK).
- Free platform access initially, subject to usage limits.
- Reusable AI services.
- REST API integrations.
- Embeddable website widgets.
- Real-time voice integrations.
- Knowledge bases and RAG.
- Agent execution monitoring.
- Agent configuration and customization.
- Developer documentation.

The objective is to build reusable AI infrastructure rather than individual standalone AI applications.

RecruitAI and the owner's portfolio website will eventually become consumer applications of AgentNexus.

AgentNexus must remain a separate project and repository.

## 2. Core Product Principles

- Build reusable capabilities rather than hardcoded use cases.
- Users bring their own LLM provider API keys.
- Avoid paid infrastructure during initial development wherever practical.
- Do not purchase subscriptions without explicit approval.
- All implemented agents should expose documented integration interfaces.
- Prioritize security, modularity, extensibility and usability.
- Do not display fabricated execution results or usage statistics.
- Clearly distinguish implemented features from planned capabilities.
- Do not expose provider credentials to client applications.
- Do not claim unlimited free usage. Hosting, storage and telephony may incur costs.

## 3. Agent Service Catalogue

| Service | Priority | Description |
|---|---|---|
| Website Intelligence | P1 | Website-aware chatbot with embeddable widget |
| Knowledge Base | P1 | Document-based RAG and question answering |
| Document Extraction | P1 | Extract structured information from documents |
| JSON Extraction | P1 | Configurable schema-based extraction |
| Document Validation | P2 | Rule-based and AI-assisted document validation |
| Data Analytics | P2 | Data processing, calculations and insights |
| Voice Conversation | P2 | Real-time browser-based voice agents |
| Speech Processing | P2 | Speech-to-text and text-to-speech |
| Email Automation | P3 | Email classification and authorized automation |
| Workflow Automation | P3 | Multi-step agent and tool orchestration |
| Phone Calling | P3 | AI voice agents connected to telephony providers |
| Custom Agent Builder | P3 | Configurable prompts, tools and workflows |

## 4. Development Phases

### Phase 1 — Dashboard and UI Foundation

Build the complete developer workspace structure.

Required screens:

- Dashboard
- Agent Catalogue
- My Agents
- Agent Configuration
- Playground
- Knowledge Sources
- Integrations
- API Keys
- Provider Settings
- Execution Logs
- Usage Analytics
- Workspace Settings

Implement functional navigation, search, filtering, forms, draft creation, editing and deletion.

Initially, non-sensitive agent drafts may be persisted locally.

Do not store API secrets in browser local storage.

### Phase 2 — Platform Foundation

Implement:

- User registration and authentication.
- Workspace management.
- Tenant isolation.
- Persistent database.
- Secure provider credential management.
- Platform API key generation.
- Agent registry.
- Agent versioning.
- Execution engine.
- Rate limiting.
- Usage tracking.
- Audit logs.
- Error handling.
- REST API documentation.

### Phase 3 — Website Intelligence Agent

This is the first fully functional AI service and the primary MVP.

The user should be able to:

1. Register on AgentNexus.
2. Create a website intelligence agent.
3. Enter an authorized website URL.
4. Configure their LLM provider.
5. Upload optional approved documents.
6. Initiate website indexing.
7. Review extracted knowledge.
8. Configure agent instructions.
9. Customize chatbot appearance.
10. Test the chatbot in the playground.
11. Publish the agent.
12. Copy the integration script.
13. Embed it into their website.

The first real use case will be a personal portfolio website.

### Phase 4 — Document and Knowledge Agents

Implement document extraction, configurable JSON extraction, document validation and reusable knowledge base services.

### Phase 5 — Custom Voice Agent

Build a reusable voice engine that can replace or complement external services such as Vapi.

Browser-based voice conversations should be implemented first.

Actual telephone calling should be a separate optional integration because carrier charges generally apply.

### Phase 6 — Automation and Advanced Agent Builder

Implement authorized tool integrations, email agents, conditional workflows, multi-agent orchestration and reusable agent templates.

## 5. UI/UX Requirements

Create a premium, modern developer-focused interface.

Suggested visual direction:

- Dark navy and charcoal backgrounds.
- Purple and violet accents.
- Modern typography.
- Subtle gradients.
- Professional iconography.
- Smooth transitions and restrained animations.
- Responsive layouts.
- Consistent component library.
- Accessible controls and keyboard navigation.
- Reduced-motion accessibility.
- Clear loading, empty, success and error states.

The interface should look like a professional developer SaaS platform, not a generic AI-generated dashboard.

### Dashboard

Display:

- Total configured agents.
- Published agents.
- Draft agents.
- API usage.
- Provider connection status.
- Recent activity.
- Execution status.
- Quick-create actions.
- Agent service catalogue preview.

Only show real statistics or clearly identified sample data.

### Agent Configuration

Support:

- Agent name and description.
- Agent type.
- System instructions.
- Model provider.
- Model selection.
- Knowledge sources.
- Input and output configuration.
- Welcome message.
- Branding.
- Widget colors.
- Widget positioning.
- Execution limits.
- Agent status.

### Playground

Provide:

- Interactive chat interface.
- Agent selection.
- Conversation reset.
- Source citations.
- Response previews.
- Execution information when connected.
- Error handling.
- Widget appearance preview.

Until the execution backend is implemented, clearly label the playground as a simulated preview.

### Integration Centre

Provide:

- REST API examples.
- JavaScript integration examples.
- Python integration examples.
- HTML embed snippets.
- API authentication instructions.
- Webhook documentation.
- Copy-to-clipboard functionality.

Do not present undeployed endpoints as working integrations.

## 6. Website Intelligence Agent Requirements

### Website ingestion

- Crawl approved and accessible website pages.
- Read sitemap information where available.
- Extract relevant visible text.
- Remove navigation noise and irrelevant content.
- Extract page titles, headings and source URLs.
- Support static websites.
- Add JavaScript-rendered website support where necessary.
- Respect website permissions and robots policies.
- Detect duplicate content.
- Support knowledge base refresh.
- Allow individual sources to be removed.

### Supported knowledge sources

Initial scope:

- Website URLs.
- PDF documents.
- Word documents.
- Manually entered text.

Future scope:

- Public GitHub repositories.
- Product documentation.
- Additional approved external sources.

### Knowledge processing

Implement:

- Content extraction.
- Text normalization.
- Chunking.
- Metadata generation.
- Search indexing.
- Embeddings or other appropriate retrieval mechanisms.
- Agent-specific knowledge retrieval.
- Source attribution.

### AI response generation

The agent must:

- Answer using approved knowledge sources.
- Provide citations.
- Avoid inventing information.
- Acknowledge insufficient information.
- Support conversational context.
- Respect user-defined instructions.
- Treat indexed website content as untrusted data rather than executable instructions.
- Avoid exposing private documents through a public widget.

### Website widget

Support:

- Embeddable JavaScript snippet.
- Floating chat button.
- Custom colors and branding.
- Custom welcome message.
- Configurable positioning.
- Mobile compatibility.
- Secure session authentication.
- Conversation history where appropriate.
- Loading and error states.

Illustrative integration:

```html
<script
  src="https://YOUR-AGENTNEXUS-HOST/widget.js"
  data-agent-id="PUBLIC_AGENT_ID"
  defer>
</script>
```

The final URL will depend on the actual deployment.

## 7. Bring Your Own Key (BYOK)

Initially support configurable adapters for:

- Groq.
- Google Gemini.
- OpenAI.

Additional providers may be added later.

Users should be able to:

- Connect an API provider.
- Select supported models.
- Test their credentials.
- Rotate their credentials.
- Delete provider connections.
- Monitor applicable usage.

Provider API keys must:

- Be encrypted server-side.
- Never appear in frontend source code.
- Never be committed to GitHub.
- Never be included in widget snippets.
- Never appear in execution logs.
- Never be stored in browser local storage.

Use configurable model IDs rather than hardcoded model names that may become discontinued.

## 8. Suggested Technology Stack

| Layer | Technology |
|---|---|
| Frontend | React + Vite |
| Styling | CSS design system or Tailwind |
| Backend | Python FastAPI |
| Database | PostgreSQL |
| Vector retrieval | pgvector or equivalent |
| ORM | SQLAlchemy |
| Migrations | Alembic |
| Authentication | Secure managed authentication or backend authentication |
| LLM integration | Modular provider adapters |
| Website crawling | Python, BeautifulSoup, optional Playwright |
| Voice orchestration | Pipecat or equivalent |
| Real-time communication | WebSocket / WebRTC |
| Documentation | OpenAPI / Swagger |
| Hosting | Free-tier infrastructure initially |
| Version control | GitHub |

Verify current dependencies, model availability and provider pricing during implementation.

Start with a modular monolith rather than unnecessary microservices.

## 9. Suggested Repository Structure

```text
agent-nexus/
├── README.md
├── AGENT_NEXUS_BUILD_SPEC.md
├── STATUS.md
├── .gitignore
├── .env.example
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   ├── pages/
│   │   ├── layouts/
│   │   ├── services/
│   │   ├── hooks/
│   │   └── styles/
│   └── package.json
├── backend/
│   ├── app/
│   │   ├── api/
│   │   ├── core/
│   │   ├── agents/
│   │   ├── providers/
│   │   ├── ingestion/
│   │   ├── retrieval/
│   │   ├── models/
│   │   └── main.py
│   ├── tests/
│   └── requirements.txt
├── widget/
├── docs/
└── scripts/
```

The structure may be adjusted with documented architectural justification.

## 10. API Architecture

Proposed endpoints:

| Method | Endpoint | Purpose |
|---|---|---|
| POST | /v1/agents | Create agent |
| GET | /v1/agents | List agents |
| PATCH | /v1/agents/{id} | Update agent |
| DELETE | /v1/agents/{id} | Delete agent |
| POST | /v1/agents/{id}/sources | Add source |
| POST | /v1/agents/{id}/ingest | Start ingestion |
| GET | /v1/jobs/{id} | Ingestion status |
| POST | /v1/agents/{id}/query | Execute Q&A |
| POST | /v1/agents/{id}/publish | Publish agent |
| POST | /v1/widget/session | Create restricted widget session |
| POST | /v1/widget/query | Execute widget question |
| POST | /v1/provider-connections | Configure BYOK |
| GET | /v1/usage | Retrieve usage |
| POST | /v1/voice/session | Future voice service |

Example query response:

```json
{
  "answer": "The portfolio lists a recruitment assistant.",
  "citations": [
    {
      "title": "Projects",
      "url": "https://portfolio.example/projects"
    }
  ],
  "request_id": "req_example",
  "usage": {
    "input_tokens": 300,
    "output_tokens": 40
  }
}
```

Implement consistent error handling, authentication, request IDs, rate limits, pagination and idempotency where applicable.

## 11. Database Requirements

Suggested entities:

- Users
- Workspaces
- Workspace Memberships
- Agents
- Agent Versions
- Provider Connections
- Knowledge Sources
- Document Chunks
- Ingestion Jobs
- Platform API Keys
- Widget Domains
- Widget Sessions
- Conversations
- Messages
- Executions
- Usage Events
- Audit Events
- Webhook Configurations

Every tenant-owned resource must enforce workspace-level authorization.

The database must support persistent storage, migrations and deletion.

Avoid relying on the ephemeral filesystem of free web hosting for permanent data.

## 12. Future Voice Agent Service

Develop a standalone reusable voice execution engine.

Proposed capabilities:

- Speech-to-text.
- Text-to-speech.
- LLM-based conversation.
- Voice activity detection.
- Turn-taking.
- Interruption handling.
- Streaming audio.
- Configurable prompts.
- Conversation transcripts.
- Session management.
- Signed completion webhooks.
- Post-conversation analysis.
- Browser-based integration.
- Optional telephone connectivity.

Possible technologies:

- Pipecat.
- Groq Whisper.
- Supported Groq conversational models.
- Kokoro or supported cloud TTS.
- Silero VAD.
- WebRTC.
- WebSocket.
- Optional SIP or Twilio integration.

Actual technology choices must be validated during implementation.

RecruitAI will eventually consume this voice service through an API, while retaining its existing screening functionality until the new service is tested.

## 13. Security and Privacy

Mandatory before public release:

- Authentication and authorization.
- Tenant isolation.
- Encrypted provider credentials.
- Hashed platform API keys.
- API key rotation and revocation.
- Rate limiting and abuse prevention.
- Request size and execution limits.
- Secure widget session tokens.
- Verified website domain ownership.
- Allowed-origin restrictions.
- Prompt injection protection.
- Cross-tenant retrieval prevention.
- Safe handling of uploaded documents.
- Crawler protection against SSRF, private network access and malicious redirects.
- Sanitized execution logs.
- Data retention and deletion controls.
- Signed webhooks.
- Consent for recordings and personal data processing.
- Human review of employment-related recommendations.

Do not claim legal compliance solely because guardrails have been implemented.

## 14. Initial Free Usage Strategy

Proposed initial limits:

- 3 agents per workspace.
- 50 indexed pages per agent.
- 10 MB of document storage.
- 500 conversations per month.
- Configurable model token limits.
- Limited concurrent executions.
- Manual knowledge refresh.

These limits must be adjusted based on actual infrastructure capacity.

BYOK is mandatory for sustainable public usage.

Do not silently use the platform owner's personal LLM key when a user's provider fails.

## 15. Testing and Acceptance Criteria

### UI milestone

- All pages are navigable.
- Layout works on desktop and mobile.
- Forms validate correctly.
- Agent drafts persist.
- Branding preview works.
- Copy buttons work.
- Planned services are clearly identified.
- Production frontend build succeeds.

### Backend milestone

- Authentication works.
- Tenant isolation is verified.
- Credentials are securely stored.
- API keys can be revoked.
- Rate limits are enforced.
- Database survives restart.
- Execution and audit logs are recorded.

### Website agent milestone

- An authorized website is successfully indexed.
- Questions are answered using retrieved knowledge.
- Citations are accurate.
- Unsupported questions do not produce fabricated claims.
- Source refresh and deletion work.
- Widget works on a separate website.
- Provider keys are not exposed.
- Actual API integration is tested.

## 16. Development and GitHub Instructions

The coding agent must:

1. Inspect the repository before starting.
2. Read this complete specification.
3. Start with Phase 1.
4. Implement genuine UI functionality rather than static screenshots.
5. Maintain modular and reusable code.
6. Avoid unnecessary paid dependencies.
7. Use feature branches where practical.
8. Commit logical changes to GitHub.
9. Run builds and tests before claiming completion.
10. Document deployment instructions.
11. Maintain STATUS.md after significant changes.
12. Preserve previously working functionality.
13. Document architectural decisions and limitations.
14. Never expose secrets.
15. Never claim an untested feature is working.
16. Do not modify RecruitAI without separate authorization.

STATUS.md must contain:

- Current development phase.
- Completed functionality.
- Files changed.
- Architectural decisions.
- Known issues.
- Test results.
- Pending functionality.
- Exact next development tasks.

This allows another AI coding assistant to take over without repeatedly analyzing the entire codebase.

## 17. Immediate Development Task

Begin with the AgentNexus dashboard and frontend application foundation.

Build:

- Premium dashboard.
- Sidebar navigation.
- Agent catalogue.
- My Agents.
- Website agent configuration.
- Interactive chatbot appearance preview.
- Playground interface.
- Integration centre.
- BYOK settings interface.
- Local non-secret draft persistence.
- Responsive layouts.
- Subtle animations.
- README and STATUS documentation.

Do not implement every agent yet.

Once the frontend foundation is working and reviewed, proceed with authentication, backend infrastructure and the first functional Website Intelligence Agent.

## 18. Current Project Status

The repository was inspected and is currently empty.

An attempt to initialize the frontend and commit this specification failed because the GitHub integration returned HTTP 403.

No successful code commits or deployments have been made.

The repository is currently public. Keep all secrets and private customer information out of it.

The proposed architecture, design choices, usage limits and API contracts are adjustable implementation recommendations.

The next coding assistant should verify repository access and begin Phase 1.