"""Platform policy: only the configured, verified Supabase subject may write."""
from uuid import UUID
from typing import Literal
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, ConfigDict, Field, model_validator
from sqlalchemy import select, func
from sqlalchemy.dialects.postgresql import insert
from app.api import User, DB
from app.core.config import get_settings
from app.models import ServicePolicy, PolicyAudit
from app.admin_roles import require_role

SERVICES = ("website","knowledge","document","json","validation","analytics",
            "voice","speech","email","workflow","phone","custom")
ALIASES = {"website-intelligence":"website"}
router = APIRouter(prefix="/v1")

class ModelChoice(BaseModel):
    model_config = ConfigDict(extra="forbid")
    provider: Literal["groq","gemini","openai"]
    model: str = Field(min_length=1,max_length=100,pattern=r"^[A-Za-z0-9._:/-]+$")

class Policy(BaseModel):
    model_config = ConfigDict(extra="forbid")
    enabled: bool = False
    provider: Literal["groq","gemini","openai"] = "groq"
    model: str = Field(default="",max_length=100,pattern=r"^[A-Za-z0-9._:/-]*$")
    alternatives: list[ModelChoice] = Field(default_factory=list,max_length=20)
    rpm: int = Field(default=5,ge=1,le=60)
    daily: int = Field(default=50,ge=1,le=1000)
    max_tokens: int = Field(default=512,ge=1,le=4096)
    temperature: float = Field(default=0.2,ge=0,le=1)
    timeout: int = Field(default=20,ge=5,le=60)
    concurrent: int = Field(default=1,ge=1,le=3)
    instructions: str = Field(default="",max_length=8000)

    @model_validator(mode="after")
    def enabled_model(self):
        if self.enabled and not self.model:
            raise ValueError("Enabled service requires a model")
        return self

class Update(BaseModel):
    model_config = ConfigDict(extra="forbid")
    expected_version: int = Field(ge=0)
    policy: Policy

def service_id(value):
    value = ALIASES.get(value,value)
    if value not in SERVICES:
        raise HTTPException(404,"Unknown service")
    return value

def current_policy(db, service):
    row = db.get(ServicePolicy, service_id(service))
    return Policy.model_validate(row.settings) if row else Policy()

def effective_model(policy, config):
    if not policy.enabled:
        raise HTTPException(503,"Service disabled by administrator")
    # Blank model means inherit the complete current default pair.
    model = config.get("model") or policy.model
    provider = (config.get("provider") or policy.provider) if config.get("model") else policy.provider
    allowed = {(policy.provider,policy.model)} | {(x.provider,x.model) for x in policy.alternatives}
    if (provider,model) not in allowed:
        raise HTTPException(422,"Selected model is not approved for this service")
    return provider,model

@router.get("/admin/session")
def admin_session(user: User, db: DB):
    role=require_role(db,user,{"super_admin","admin","support","analyst"})
    return {"authorized":True,"role":role}

@router.get("/service-policies")
def policies(user: User, db: DB):
    return [{"service":s, **current_policy(db,s).model_dump(exclude={"instructions"})} for s in SERVICES]

@router.get("/admin/services")
def admin_services(user: User, db: DB):
    require_role(db,user,{"super_admin","admin","support","analyst"})
    return [{"service":s,"version":row.version if (row:=db.get(ServicePolicy,s)) else 0,
             "policy":Policy.model_validate(row.settings).model_dump() if row else Policy().model_dump()} for s in SERVICES]

@router.put("/admin/services/{service}")
def update_service(service: str, data: Update, user: User, db: DB):
    require_role(db,user,{"super_admin","admin"})
    service = service_id(service)
    db.execute(insert(ServicePolicy).values(service=service,version=0,settings=Policy().model_dump())
               .on_conflict_do_nothing(index_elements=["service"]))
    row = db.scalar(select(ServicePolicy).where(ServicePolicy.service==service).with_for_update())
    if row.version != data.expected_version:
        raise HTTPException(409,"Policy changed; reload before saving")
    before = row.settings
    row.settings = data.policy.model_dump()
    row.version += 1
    db.add(PolicyAudit(service=service,actor=user,version=row.version,before=before,after=row.settings))
    result={"service":service,"version":row.version,"policy":row.settings}
    db.commit()
    return result

@router.get("/admin/audit")
def audit(user: User, db: DB):
    require_role(db,user,{"super_admin","admin","support","analyst"})
    rows=db.scalars(select(PolicyAudit).order_by(PolicyAudit.created_at.desc(),PolicyAudit.id).limit(100))
    return [{"service":r.service,"actor":r.actor,"version":r.version,"before":r.before,"after":r.after,"created_at":r.created_at} for r in rows]

class Rollback(BaseModel):
    model_config=ConfigDict(extra="forbid")
    expected_version:int=Field(ge=1)
    revision:int=Field(ge=1)

@router.post("/admin/services/{service}/rollback")
def rollback(service:str,data:Rollback,user:User,db:DB):
    require_role(db,user,{"super_admin","admin"})
    service=service_id(service)
    previous=db.scalar(select(PolicyAudit).where(PolicyAudit.service==service,PolicyAudit.version==data.revision))
    if not previous:
        raise HTTPException(404,"Revision not found")
    return update_service(service,Update(expected_version=data.expected_version,policy=Policy.model_validate(previous.after)),user,db)
