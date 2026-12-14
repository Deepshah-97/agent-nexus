"""Delegation is opt-in. Only the configured super admin can grant or revoke."""
from uuid import UUID
from typing import Literal
from fastapi import APIRouter, HTTPException, Response
from pydantic import BaseModel, ConfigDict
from sqlalchemy import select
from sqlalchemy.dialects.postgresql import insert
from app.api import User, DB
from app.core.config import get_settings
from app.models import AdminGrant, AdminGrantAudit

router=APIRouter(prefix="/v1/admin")
Role=Literal["admin","support","analyst"]

def super_admin(user):
    try:
        return user==UUID(get_settings().super_admin_user_id)
    except (ValueError,TypeError):
        return False

def admin_role(db,user):
    if super_admin(user):
        return "super_admin"
    # No delegation unless owner explicitly enables it server-side.
    if not get_settings().admin_delegation_enabled:
        return None
    row=db.get(AdminGrant,user)
    return row.role if row else None

def require_role(db,user,roles):
    role=admin_role(db,user)
    if role not in roles:
        raise HTTPException(403,"Admin access required")
    return role

class GrantInput(BaseModel):
    model_config=ConfigDict(extra="forbid")
    role: Role

@router.get("/roles")
def list_roles(user:User,db:DB):
    require_role(db,user,{"super_admin"})
    return {"delegation_enabled":get_settings().admin_delegation_enabled,
            "grants":[{"user_id":r.user_id,"role":r.role} for r in db.scalars(select(AdminGrant).order_by(AdminGrant.user_id).limit(100))]}

@router.put("/roles/{target}")
def grant(target:UUID,data:GrantInput,user:User,db:DB):
    require_role(db,user,{"super_admin"})
    if target==user:
        raise HTTPException(422,"Cannot modify super admin")
    if not get_settings().admin_delegation_enabled:
        raise HTTPException(409,"Delegation disabled")
    stmt=insert(AdminGrant).values(user_id=target,role=data.role)
    db.execute(stmt.on_conflict_do_update(index_elements=["user_id"],set_={"role":data.role}))
    db.add(AdminGrantAudit(actor=user,target=target,action="grant",role=data.role))
    db.commit()
    return {"user_id":target,"role":data.role}

@router.delete("/roles/{target}",status_code=204)
def revoke(target:UUID,user:User,db:DB):
    require_role(db,user,{"super_admin"})
    if target==user:
        raise HTTPException(422,"Cannot modify super admin")
    row=db.get(AdminGrant,target)
    if row:
        db.add(AdminGrantAudit(actor=user,target=target,action="revoke",role=row.role))
        db.delete(row)
        db.commit()
    return Response(status_code=204)

@router.get("/role-audit")
def role_audit(user:User,db:DB):
    require_role(db,user,{"super_admin"})
    return [{"actor":r.actor,"target":r.target,"action":r.action,"role":r.role,"created_at":r.created_at}
        for r in db.scalars(select(AdminGrantAudit).order_by(AdminGrantAudit.created_at.desc()).limit(100))]
