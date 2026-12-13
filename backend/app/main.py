from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.core.config import get_settings

settings = get_settings()
app = FastAPI(title="AgentNexus API", version="0.1.0",
              description="Phase 2 foundation. No live agent execution is enabled.")
app.add_middleware(CORSMiddleware,
    allow_origins=[settings.frontend_origin, settings.local_frontend_origin],
    allow_credentials=False, allow_methods=["GET", "POST", "PATCH", "DELETE"],
    allow_headers=["Authorization", "Content-Type"])

@app.get("/health")
def health():
    return {"status": "ok", "service": "agent-nexus", "phase": "2.1"}

@app.get("/v1/capabilities")
def capabilities():
    return {"authentication": "planned", "agent_registry": "planned",
            "provider_connections": "planned", "execution": "disabled"}
