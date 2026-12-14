"""Agent-scoped, expiring developer credentials. Raw keys returned once."""
from datetime import datetime,timedelta,timezone
from uuid import UUID
from hashlib import sha256
from secrets import token_urlsafe
from fastapi import APIRouter, HTTPException, Depends, Response
from fastapi.security import HTTPBearer,HTTPAuthorizationCredentials
from pydantic import BaseModel,ConfigDict,Field
from sqlalchemy import select,func
from app.api import User,DB,membership,agent_row
from app.models import PlatformKey,Workspace,Membership,SuspendedUser
from app.execution import RunInput,run_text

router=APIRouter(prefix="/v1")
bearer=HTTPBearer(auto_error=False)

class KeyInput(BaseModel):
    model_config=ConfigDict(extra="forbid")
    name:str=Field(min_length=1,max_length=120)
    agent_id:UUID
    expires_days:int=Field(default=30,ge=1,le=90)

def owner(db,w,user):
    if membership(db,w,user).role!="owner":
        raise HTTPException(403,"Owner access required")

def metadata(row):
    return {"id":row.id,"name":row.name,"agent_id":row.agent_id,"scope":"agent:execute","revoked":row.revoked,"created_at":row.created_at,"expires_at":row.expires_at}

def issue(db,w,user,data):
    raw="anx_"+token_urlsafe(32)
    row=PlatformKey(workspace_id=w,agent_id=data.agent_id,owner_id=user,name=data.name,digest=sha256(raw.encode()).hexdigest(),expires_at=datetime.now(timezone.utc)+timedelta(days=data.expires_days))
    db.add(row)
    db.flush()
    return {**metadata(row),"key":raw}

@router.post("/workspaces/{workspace_id}/keys",status_code=201)
def create_key(workspace_id:UUID,data:KeyInput,user:User,db:DB,response:Response):
    owner(db,workspace_id,user)
    db.scalar(select(Workspace).where(Workspace.id==workspace_id).with_for_update())
    agent_row(db,workspace_id,data.agent_id)
    if db.scalar(select(func.count()).select_from(PlatformKey).where(PlatformKey.workspace_id==workspace_id,PlatformKey.revoked==False,PlatformKey.expires_at>datetime.now(timezone.utc)))>=20:
        raise HTTPException(429,"Active key limit reached")
    result=issue(db,workspace_id,user,data)
    db.commit()
    response.headers["Cache-Control"]="no-store"
    return result

@router.get("/workspaces/{workspace_id}/keys")
def list_keys(workspace_id:UUID,user:User,db:DB):
    owner(db,workspace_id,user)
    return [metadata(r) for r in db.scalars(select(PlatformKey).where(PlatformKey.workspace_id==workspace_id).order_by(PlatformKey.created_at.desc()).limit(100))]

def scoped_key(db,w,k):
    row=db.scalar(select(PlatformKey).where(PlatformKey.workspace_id==w,PlatformKey.id==k).with_for_update())
    if not row: raise HTTPException(404,"Key not found")
    return row

@router.delete("/workspaces/{workspace_id}/keys/{key_id}",status_code=204)
def revoke_key(workspace_id:UUID,key_id:UUID,user:User,db:DB):
    owner(db,workspace_id,user)
    scoped_key(db,workspace_id,key_id).revoked=True
    db.commit()
    return Response(status_code=204)

@router.post("/workspaces/{workspace_id}/keys/{key_id}/rotate")
def rotate_key(workspace_id:UUID,key_id:UUID,user:User,db:DB,response:Response):
    owner(db,workspace_id,user)
    db.scalar(select(Workspace).where(Workspace.id==workspace_id).with_for_update())
    row=scoped_key(db,workspace_id,key_id)
    if row.revoked or row.expires_at<=datetime.now(timezone.utc):
        raise HTTPException(409,"Key inactive")
    row.revoked=True
    result=issue(db,workspace_id,user,KeyInput(name=row.name,agent_id=row.agent_id))
    db.commit()
    response.headers["Cache-Control"]="no-store"
    return result

@router.post("/agents/{agent_id}/query")
def query(agent_id:UUID,data:RunInput,db:DB,credentials:HTTPAuthorizationCredentials|None=Depends(bearer)):
    raw=credentials.credentials if credentials else ""
    if not raw.startswith("anx_") or len(raw)!=47:
        raise HTTPException(401,"Invalid platform key")
    row=db.scalar(select(PlatformKey).where(PlatformKey.digest==sha256(raw.encode()).hexdigest()))
    if not row or row.revoked or row.expires_at<=datetime.now(timezone.utc) or row.agent_id!=agent_id:
        raise HTTPException(401,"Invalid platform key")
    member=db.get(Membership,(row.workspace_id,row.owner_id))
    if not member or member.role!="owner" or db.get(SuspendedUser,row.owner_id):
        raise HTTPException(403,"Key owner access unavailable")
    return run_text(row.workspace_id,agent_id,data,row.owner_id,db,developer=True)
