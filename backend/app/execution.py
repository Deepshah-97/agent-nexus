"""Bounded, owner-authorized text playground execution; no service-specific tools."""
from datetime import datetime, timedelta, timezone
from uuid import UUID
from typing import Annotated
import httpx
from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel, ConfigDict, StringConstraints
from sqlalchemy import select, func
from app.api import User, DB, agent_row, membership
from app.models import Workspace, ProviderConnection, Execution
from app.providers import unseal
from app.core.config import get_settings
from app.admin import current_policy, effective_model, service_id

router = APIRouter(prefix="/v1/workspaces/{workspace_id}")

class RunInput(BaseModel):
    model_config = ConfigDict(extra="forbid")
    message: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=8000)]

def groq_complete(key, model, instructions, message, max_tokens, temperature, timeout):
    try:
        with httpx.Client(timeout=httpx.Timeout(timeout, connect=5), follow_redirects=False, trust_env=False) as client:
            r = client.post("https://api.groq.com/openai/v1/chat/completions",
                headers={"Authorization": "Bearer " + key},
                json={"model":model, "messages":[{"role":"system","content":instructions},
                    {"role":"user","content":message}], "max_completion_tokens":max_tokens,
                    "temperature":temperature, "stream":False})
        if r.status_code == 429:
            raise HTTPException(429, "Provider rate limit reached")
        r.raise_for_status()
        body = r.json()
        content = body["choices"][0]["message"]["content"]
        if not isinstance(content, str):
            raise ValueError()
        usage = body.get("usage") or {}
        tokens = usage.get("total_tokens")
        return content, tokens if type(tokens) is int and tokens >= 0 else None
    except (httpx.HTTPError, ValueError, KeyError, IndexError, TypeError):
        raise HTTPException(502, "Provider request failed") from None

@router.post("/agents/{agent_id}/playground")
def execute(workspace_id: UUID, agent_id: UUID, data: RunInput, user: User, db: DB):
    if membership(db, workspace_id, user).role != "owner":
        raise HTTPException(403, "Owner access required")
    if not get_settings().execution_enabled:
        raise HTTPException(503, "Execution disabled")
    # Serialize admission per workspace across backend processes.
    db.scalar(select(Workspace).where(Workspace.id == workspace_id).with_for_update())
    row = agent_row(db, workspace_id, agent_id)
    service = service_id(row.service)
    policy = current_policy(db, service)
    provider, model = effective_model(policy, row.configuration)
    connection = db.get(ProviderConnection, (workspace_id, "groq"))
    if connection is None:
        raise HTTPException(409, "Connect Groq first")
    key = unseal(workspace_id, "groq", connection.ciphertext)
    now = datetime.now(timezone.utc)
    recent = select(func.count()).select_from(Execution).where(Execution.workspace_id == workspace_id, Execution.service == service)
    if db.scalar(recent.where(Execution.created_at >= now-timedelta(minutes=1))) >= policy.rpm:
        raise HTTPException(429, "Service minute limit reached")
    if db.scalar(recent.where(Execution.created_at >= now-timedelta(days=1))) >= policy.daily:
        raise HTTPException(429, "Service daily limit reached")
    if db.scalar(recent.where(Execution.status == "running", Execution.created_at >= now-timedelta(minutes=5))) >= policy.concurrent:
        raise HTTPException(429, "Service concurrency limit reached")
    record = Execution(workspace_id=workspace_id, agent_id=agent_id, agent_version=row.version,
                       model=model, service=service, status="running")
    instructions = policy.instructions + "\n\n" + row.configuration.get("instructions", "")
    db.add(record)
    db.flush()
    execution_id = record.id
    db.commit()
    try:
        content, tokens = groq_complete(key, model, instructions, data.message, policy.max_tokens, policy.temperature, policy.timeout)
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
            "mode":"text_playground", "provider":"groq"}

@router.get("/executions")
def history(workspace_id: UUID, user: User, db: DB, limit: int = Query(50, ge=1, le=100), offset: int = Query(0, ge=0)):
    membership(db, workspace_id, user)
    rows = db.scalars(select(Execution).where(Execution.workspace_id == workspace_id)
                      .order_by(Execution.created_at.desc(), Execution.id).limit(limit).offset(offset))
    return [{"id":r.id,"agent_id":r.agent_id,"agent_version":r.agent_version,"model":r.model,
             "status":r.status,"total_tokens":r.total_tokens,"created_at":r.created_at} for r in rows]
