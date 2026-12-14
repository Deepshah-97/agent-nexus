"""Bounded, owner-authorized text playground execution; no service-specific tools."""
from datetime import datetime, timedelta, timezone
from uuid import UUID
from typing import Annotated
from app.adapters import adapter
from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel, ConfigDict, StringConstraints
from sqlalchemy import select, func
from app.api import User, DB, agent_row, membership
from app.models import Workspace, ProviderConnection, Execution
from app.providers import unseal
from app.core.config import get_settings
from app.admin import current_policy, effective_model, service_id
from app.governance import lock_global, Limits
from app.models import SuspendedUser

router = APIRouter(prefix="/v1/workspaces/{workspace_id}")

class RunInput(BaseModel):
    model_config = ConfigDict(extra="forbid")
    message: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=8000)]

@router.post("/agents/{agent_id}/playground")
def execute(workspace_id: UUID, agent_id: UUID, data: RunInput, user: User, db: DB):
    if membership(db, workspace_id, user).role != "owner":
        raise HTTPException(403, "Owner access required")
    return run_text(workspace_id,agent_id,data,user,db)

def run_text(workspace_id,agent_id,data,user,db,developer=False):
    if db.get(SuspendedUser,user):
        raise HTTPException(403,"Account suspended")
    if not get_settings().execution_enabled:
        raise HTTPException(503, "Execution disabled")
    global_limits=Limits.model_validate(lock_global(db).settings)
    if not global_limits.execution_allowed or (developer and not global_limits.developer_api_allowed):
        raise HTTPException(503,"Execution disabled by administrator")
    # Serialize admission across platform and workspace.
    db.scalar(select(Workspace).where(Workspace.id == workspace_id).with_for_update())
    row = agent_row(db, workspace_id, agent_id)
    service = service_id(row.service)
    policy = current_policy(db, service)
    provider, model = effective_model(policy, row.configuration)
    connection = db.get(ProviderConnection, (workspace_id, provider))
    if connection is None:
        raise HTTPException(409, "Connect selected provider first")
    key = unseal(workspace_id, provider, connection.ciphertext)
    now = datetime.now(timezone.utc)
    all_runs=select(func.count()).select_from(Execution)
    workspace_runs=all_runs.where(Execution.workspace_id==workspace_id)
    for query,rpm,daily,concurrent in ((all_runs,global_limits.platform_rpm,global_limits.platform_daily,global_limits.platform_concurrent),(workspace_runs,global_limits.workspace_rpm,global_limits.workspace_daily,global_limits.workspace_concurrent)):
        if db.scalar(query.where(Execution.created_at>=now-timedelta(minutes=1)))>=rpm or db.scalar(query.where(Execution.created_at>=now-timedelta(days=1)))>=daily or db.scalar(query.where(Execution.status=="running",Execution.created_at>=now-timedelta(minutes=5)))>=concurrent:
            raise HTTPException(429,"Global or workspace execution limit reached")
    recent = select(func.count()).select_from(Execution).where(Execution.workspace_id == workspace_id, Execution.service == service)
    if db.scalar(recent.where(Execution.created_at >= now-timedelta(minutes=1))) >= policy.rpm:
        raise HTTPException(429, "Service minute limit reached")
    if db.scalar(recent.where(Execution.created_at >= now-timedelta(days=1))) >= policy.daily:
        raise HTTPException(429, "Service daily limit reached")
    if db.scalar(recent.where(Execution.status == "running", Execution.created_at >= now-timedelta(minutes=5))) >= policy.concurrent:
        raise HTTPException(429, "Service concurrency limit reached")
    record = Execution(workspace_id=workspace_id, agent_id=agent_id, agent_version=row.version,
                       model=model, provider=provider, service=service, status="running")
    instructions = policy.instructions + "\n\n" + row.configuration.get("instructions", "")
    db.add(record)
    db.flush()
    execution_id = record.id
    db.commit()
    try:
        content, tokens = adapter(provider).complete(key, model, instructions, data.message, policy.max_tokens, policy.temperature, policy.timeout)
    except HTTPException:
        saved = db.get(Execution, execution_id)
        if saved:
            saved.status = "failed"
            db.commit()
        raise
    saved = db.get(Execution, execution_id)
    if saved:
        saved.status = "succeeded"
        saved.total_tokens = tokens
        db.commit()
    return {"execution_id":execution_id, "output":content, "total_tokens":tokens,
            "mode":"developer_text" if developer else "text_playground", "provider":provider}

@router.get("/executions")
def history(workspace_id: UUID, user: User, db: DB, limit: int = Query(50, ge=1, le=100), offset: int = Query(0, ge=0)):
    membership(db, workspace_id, user)
    rows = db.scalars(select(Execution).where(Execution.workspace_id == workspace_id)
                      .order_by(Execution.created_at.desc(), Execution.id).limit(limit).offset(offset))
    return [{"id":r.id,"agent_id":r.agent_id,"agent_version":r.agent_version,"model":r.model,"provider":r.provider,
             "status":r.status,"total_tokens":r.total_tokens,"created_at":r.created_at} for r in rows]
