from uuid import UUID
from fastapi import APIRouter, HTTPException, Response
from pydantic import BaseModel, ConfigDict, SecretStr, field_validator
from sqlalchemy.dialects.postgresql import insert
from app.api import User, DB, membership
from app.models import ProviderConnection,ProviderTest,Workspace
from app.governance import lock_global,Limits
from sqlalchemy import select,func
from datetime import datetime,timedelta,timezone
from app.providers import seal, unseal
from app.adapters import adapter
from typing import Literal
Provider = Literal['groq','gemini','openai']

router = APIRouter(prefix="/v1/workspaces/{workspace_id}/providers")

class CredentialInput(BaseModel):
    model_config = ConfigDict(extra="forbid")
    api_key: SecretStr

    @field_validator("api_key")
    @classmethod
    def validate_key(cls, value):
        key = value.get_secret_value()
        if not 10 <= len(key) <= 512 or not key.isascii() or any(c.isspace() or ord(c)<33 or ord(c)>126 for c in key):
            raise ValueError("Invalid credential format")
        return value

def owner(db, workspace_id, user):
    if membership(db, workspace_id, user).role != "owner":
        raise HTTPException(403, "Owner access required")

@router.get("/{provider}")
def status(workspace_id: UUID, provider: Provider, user: User, db: DB):
    owner(db, workspace_id, user)
    return {"provider":provider, "stored": db.get(ProviderConnection, (workspace_id, provider)) is not None}

@router.put("/{provider}")
def store(workspace_id: UUID, provider: Provider, data: CredentialInput, user: User, db: DB):
    owner(db, workspace_id, user)
    encrypted = seal(workspace_id, provider, data.api_key.get_secret_value())
    stmt = insert(ProviderConnection).values(workspace_id=workspace_id, provider=provider, ciphertext=encrypted)
    db.execute(stmt.on_conflict_do_update(index_elements=["workspace_id","provider"],
                                         set_={"ciphertext":encrypted}))
    db.commit()
    return {"provider":provider, "stored":True, "verified":False}

@router.post("/{provider}/test")
def test_connection(workspace_id: UUID, provider: Provider, user: User, db: DB):
    owner(db, workspace_id, user)
    row = db.get(ProviderConnection, (workspace_id, provider))
    if row is None:
        raise HTTPException(404, "Provider credential not stored")
    limits=Limits.model_validate(lock_global(db).settings)
    if not limits.provider_tests_allowed:
        raise HTTPException(503,"Provider tests disabled")
    db.scalar(select(Workspace).where(Workspace.id==workspace_id).with_for_update())
    if db.scalar(select(func.count()).select_from(ProviderTest).where(ProviderTest.workspace_id==workspace_id,ProviderTest.created_at>=datetime.now(timezone.utc)-timedelta(minutes=1)))>=5:
        raise HTTPException(429,"Provider test limit reached")
    secret=unseal(workspace_id,provider,row.ciphertext)
    db.add(ProviderTest(workspace_id=workspace_id))
    db.commit()
    models = adapter(provider).models(secret)
    return {"provider":provider, "verified":True, "models":models}

@router.delete("/{provider}", status_code=204)
def remove(workspace_id: UUID, provider: Provider, user: User, db: DB):
    owner(db, workspace_id, user)
    row = db.get(ProviderConnection, (workspace_id, provider))
    if row:
        db.delete(row)
        db.commit()
    return Response(status_code=204)
