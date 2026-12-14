from uuid import UUID
from typing import Annotated, Literal
from fastapi import APIRouter, Depends, HTTPException, Query, Response
from pydantic import BaseModel, ConfigDict, StringConstraints, Field
from sqlalchemy import select
from sqlalchemy.orm import Session
from app.core.auth import current_user
from app.core.db import session
from app.models import Workspace, Membership, Agent, AgentVersion

router = APIRouter(prefix="/v1")
User = Annotated[UUID, Depends(current_user)]
DB = Annotated[Session, Depends(session)]
Name = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=120)]

class WorkspaceInput(BaseModel):
    model_config = ConfigDict(extra="forbid")
    name: Name

class Configuration(BaseModel):
    model_config = ConfigDict(extra="forbid")
    instructions: str = Field(default="", max_length=12000)
    description: str = Field(default="", max_length=2000)
    model: str = Field(default="", max_length=100)
    provider: Literal["groq","gemini","openai"] | None = None

class AgentInput(BaseModel):
    model_config = ConfigDict(extra="forbid")
    name: Name
    service: Annotated[str, StringConstraints(min_length=1, max_length=80)]
    configuration: Configuration = Field(default_factory=Configuration)

class AgentUpdate(AgentInput):
    expected_version: int = Field(ge=1)

def membership(db, workspace_id, user, write=False):
    row = db.get(Membership, (workspace_id, user))
    if row is None:
        raise HTTPException(404, "Workspace not found")
    if write and row.role not in ("owner", "editor"):
        raise HTTPException(403, "Write access required")
    return row

def agent_row(db, workspace_id, agent_id, lock=False):
    statement = select(Agent).where(Agent.workspace_id == workspace_id, Agent.id == agent_id)
    row = db.scalar(statement.with_for_update() if lock else statement)
    if row is None:
        raise HTTPException(404, "Agent not found")
    return row

def serialize(row):
    return {"id": row.id, "workspace_id": row.workspace_id, "name": row.name,
            "service": row.service, "version": row.version, "configuration": row.configuration,
            "status": "draft"}

def snapshot(db, row):
    db.add(AgentVersion(workspace_id=row.workspace_id, agent_id=row.id, version=row.version,
                        snapshot={"name": row.name, "service": row.service, "configuration": row.configuration}))

@router.get("/me")
def me(user: User):
    return {"id": user}

@router.post("/workspaces", status_code=201)
def create_workspace(data: WorkspaceInput, user: User, db: DB):
    row = Workspace(name=data.name)
    db.add(row)
    db.flush()
    db.add(Membership(workspace_id=row.id, user_id=user, role="owner"))
    result = {"id": row.id, "name": row.name, "role": "owner"}
    db.commit()
    return result

@router.get("/workspaces")
def list_workspaces(user: User, db: DB, limit: int = Query(50, ge=1, le=100), offset: int = Query(0, ge=0)):
    rows = db.execute(select(Workspace, Membership.role).join(Membership)
        .where(Membership.user_id == user).order_by(Workspace.created_at, Workspace.id).limit(limit).offset(offset))
    return [{"id": w.id, "name": w.name, "role": role} for w, role in rows]

@router.post("/workspaces/{workspace_id}/agents", status_code=201)
def create_agent(workspace_id: UUID, data: AgentInput, user: User, db: DB):
    membership(db, workspace_id, user, True)
    row = Agent(workspace_id=workspace_id, name=data.name, service=data.service,
                configuration=data.configuration.model_dump())
    db.add(row)
    db.flush()
    snapshot(db, row)
    result = serialize(row)
    db.commit()
    return result

@router.get("/workspaces/{workspace_id}/agents")
def list_agents(workspace_id: UUID, user: User, db: DB, limit: int = Query(50, ge=1, le=100), offset: int = Query(0, ge=0)):
    membership(db, workspace_id, user)
    rows = db.scalars(select(Agent).where(Agent.workspace_id == workspace_id)
        .order_by(Agent.created_at, Agent.id).limit(limit).offset(offset))
    return [serialize(row) for row in rows]

@router.get("/workspaces/{workspace_id}/agents/{agent_id}")
def get_agent(workspace_id: UUID, agent_id: UUID, user: User, db: DB):
    membership(db, workspace_id, user)
    return serialize(agent_row(db, workspace_id, agent_id))

@router.patch("/workspaces/{workspace_id}/agents/{agent_id}")
def update_agent(workspace_id: UUID, agent_id: UUID, data: AgentUpdate, user: User, db: DB):
    membership(db, workspace_id, user, True)
    row = agent_row(db, workspace_id, agent_id, True)
    if row.version != data.expected_version:
        raise HTTPException(409, "Version conflict")
    row.name, row.service, row.configuration = data.name, data.service, data.configuration.model_dump()
    row.version += 1
    snapshot(db, row)
    result = serialize(row)
    db.commit()
    return result

@router.delete("/workspaces/{workspace_id}/agents/{agent_id}", status_code=204)
def delete_agent(workspace_id: UUID, agent_id: UUID, user: User, db: DB):
    membership(db, workspace_id, user, True)
    db.delete(agent_row(db, workspace_id, agent_id, True))
    db.commit()
    return Response(status_code=204)
