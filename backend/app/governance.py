"""Platform-wide execution safeguards and administrative controls."""
from uuid import UUID
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy import select
from sqlalchemy.dialects.postgresql import insert
from app.api import User, DB
from app.admin_roles import require_role, super_admin
from app.models import GlobalPolicy, GovernanceAudit, SuspendedUser

router=APIRouter(prefix="/v1/admin")

class Limits(BaseModel):
    model_config=ConfigDict(extra="forbid")
    execution_allowed: bool=True
    developer_api_allowed: bool=False
    provider_tests_allowed: bool=True
    workspace_rpm: int=Field(default=15,ge=1,le=120)
    workspace_daily: int=Field(default=100,ge=1,le=2000)
    workspace_concurrent: int=Field(default=2,ge=1,le=5)
    platform_rpm: int=Field(default=60,ge=1,le=600)
    platform_daily: int=Field(default=500,ge=1,le=10000)
    platform_concurrent: int=Field(default=5,ge=1,le=30)

class GlobalUpdate(BaseModel):
    model_config=ConfigDict(extra="forbid")
    expected_version:int=Field(ge=0)
    policy:Limits

class Suspension(BaseModel):
    model_config=ConfigDict(extra="forbid")
    suspended:bool

def lock_global(db):
    db.execute(insert(GlobalPolicy).values(id=1,version=0,settings=Limits().model_dump()).on_conflict_do_nothing(index_elements=["id"]))
    return db.scalar(select(GlobalPolicy).where(GlobalPolicy.id==1).with_for_update())

def audit_event(db,user,action,target,before,after):
    db.add(GovernanceAudit(actor=user,action=action,target=str(target),before=before,after=after))

@router.get("/global-policy")
def read_global(user:User,db:DB):
    require_role(db,user,{"super_admin","admin","support","analyst"})
    row=db.get(GlobalPolicy,1)
    return {"version":row.version if row else 0,"policy":row.settings if row else Limits().model_dump()}

@router.put("/global-policy")
def write_global(data:GlobalUpdate,user:User,db:DB):
    require_role(db,user,{"super_admin"})
    row=lock_global(db)
    if row.version!=data.expected_version:
        raise HTTPException(409,"Global policy changed; reload")
    before=row.settings
    row.settings=data.policy.model_dump()
    row.version+=1
    audit_event(db,user,"global_policy","platform",before,row.settings)
    result={"version":row.version,"policy":row.settings}
    db.commit()
    return result

@router.get("/suspensions")
def suspensions(user:User,db:DB):
    require_role(db,user,{"super_admin"})
    return [{"user_id":r.user_id} for r in db.scalars(select(SuspendedUser).order_by(SuspendedUser.user_id).limit(100))]

@router.put("/suspensions/{target}")
def suspension(target:UUID,data:Suspension,user:User,db:DB):
    require_role(db,user,{"super_admin"})
    if super_admin(target):
        raise HTTPException(422,"Cannot suspend super administrator")
    row=db.get(SuspendedUser,target)
    before=row is not None
    if data.suspended and not row:
        db.execute(insert(SuspendedUser).values(user_id=target).on_conflict_do_nothing())
    elif not data.suspended and row:
        db.delete(row)
    audit_event(db,user,"suspension",target,{"suspended":before},{"suspended":data.suspended})
    db.commit()
    return {"user_id":target,"suspended":data.suspended}

@router.get("/governance-audit")
def governance_audit(user:User,db:DB):
    require_role(db,user,{"super_admin"})
    return [{"actor":r.actor,"action":r.action,"target":r.target,"before":r.before,"after":r.after,"created_at":r.created_at}
            for r in db.scalars(select(GovernanceAudit).order_by(GovernanceAudit.created_at.desc()).limit(100))]
