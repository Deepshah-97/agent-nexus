from uuid import UUID
from fastapi import APIRouter, HTTPException, Response
from pydantic import BaseModel, ConfigDict, SecretStr, field_validator
from sqlalchemy.dialects.postgresql import insert
from app.api import User, DB, membership
from app.models import ProviderConnection
from app.providers import seal, unseal, groq_models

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

@router.get("/groq")
def status(workspace_id: UUID, user: User, db: DB):
    owner(db, workspace_id, user)
    return {"provider":"groq", "stored": db.get(ProviderConnection, (workspace_id, "groq")) is not None}

@router.put("/groq")
def store(workspace_id: UUID, data: CredentialInput, user: User, db: DB):
    owner(db, workspace_id, user)
    encrypted = seal(workspace_id, "groq", data.api_key.get_secret_value())
    stmt = insert(ProviderConnection).values(workspace_id=workspace_id, provider="groq", ciphertext=encrypted)
    db.execute(stmt.on_conflict_do_update(index_elements=["workspace_id","provider"],
                                         set_={"ciphertext":encrypted}))
    db.commit()
    return {"provider":"groq", "stored":True, "verified":False}

@router.post("/groq/test")
def test_connection(workspace_id: UUID, user: User, db: DB):
    owner(db, workspace_id, user)
    row = db.get(ProviderConnection, (workspace_id, "groq"))
    if row is None:
        raise HTTPException(404, "Provider credential not stored")
    models = groq_models(unseal(workspace_id, "groq", row.ciphertext))
    return {"provider":"groq", "verified":True, "models":models}

@router.delete("/groq", status_code=204)
def remove(workspace_id: UUID, user: User, db: DB):
    owner(db, workspace_id, user)
    row = db.get(ProviderConnection, (workspace_id, "groq"))
    if row:
        db.delete(row)
        db.commit()
    return Response(status_code=204)
