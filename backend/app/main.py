from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.core.config import get_settings
from app.api import router
from app.admin import router as admin_router
from app.governance import router as governance_router
from app.developer import router as developer_router
from app.admin_roles import router as admin_roles_router
from app.execution import router as execution_router
from app.provider_api import router as provider_router
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

settings = get_settings()
app = FastAPI(title="AgentNexus API", version="0.1.0",
              description="Phase 2 foundation. No live agent execution is enabled.")
app.add_middleware(CORSMiddleware,
    allow_origins=[settings.frontend_origin, settings.local_frontend_origin],
    allow_credentials=False, allow_methods=["GET", "POST", "PATCH", "PUT", "DELETE"],
    allow_headers=["Authorization", "Content-Type"])

@app.get("/health")
def health():
    return {"status": "ok", "service": "agent-nexus", "phase": "2.8"}

@app.get("/v1/capabilities")
def capabilities():
    return {"authentication": "configuration_required", "agent_registry": "configuration_required",
            "provider_connections": "configuration_required", "execution": "configuration_required" if settings.execution_enabled else "disabled"}

app.include_router(router)
app.include_router(admin_router)
app.include_router(governance_router)
app.include_router(developer_router)
app.include_router(admin_roles_router)

app.include_router(provider_router)
app.include_router(execution_router)

@app.exception_handler(RequestValidationError)
async def validation_error(request, exc):
    # Never echo submitted input, including malformed credential fields.
    return JSONResponse(status_code=422, content={"detail":"Invalid request"})
