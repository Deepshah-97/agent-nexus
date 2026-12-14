from uuid import uuid4, UUID
from sqlalchemy import String, ForeignKey, ForeignKeyConstraint, UniqueConstraint, CheckConstraint, DateTime, func, JSON, Text, Index
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column
from sqlalchemy.types import Uuid

class Base(DeclarativeBase):
    pass

class Workspace(Base):
    __tablename__ = "nexus_workspaces"
    id: Mapped[UUID] = mapped_column(Uuid, primary_key=True, default=uuid4)
    name: Mapped[str] = mapped_column(String(120))
    created_at = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)

class Membership(Base):
    __tablename__ = "nexus_memberships"
    workspace_id: Mapped[UUID] = mapped_column(ForeignKey("nexus_workspaces.id", ondelete="CASCADE"), primary_key=True)
    user_id: Mapped[UUID] = mapped_column(Uuid, primary_key=True, index=True)
    role: Mapped[str] = mapped_column(String(16))
    __table_args__ = (CheckConstraint("role in ('owner','editor','viewer')", name="membership_role"),)

class Agent(Base):
    __tablename__ = "nexus_agents"
    id: Mapped[UUID] = mapped_column(Uuid, primary_key=True, default=uuid4)
    workspace_id: Mapped[UUID] = mapped_column(ForeignKey("nexus_workspaces.id", ondelete="CASCADE"), index=True)
    name: Mapped[str] = mapped_column(String(120))
    service: Mapped[str] = mapped_column(String(80))
    version: Mapped[int] = mapped_column(default=1)
    configuration: Mapped[dict] = mapped_column(JSON, default=dict)
    created_at = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    __table_args__ = (UniqueConstraint("workspace_id", "id", name="agent_workspace_id"),)

class AgentVersion(Base):
    __tablename__ = "nexus_agent_versions"
    workspace_id: Mapped[UUID] = mapped_column(Uuid, primary_key=True)
    agent_id: Mapped[UUID] = mapped_column(Uuid, primary_key=True)
    version: Mapped[int] = mapped_column(primary_key=True)
    snapshot: Mapped[dict] = mapped_column(JSON)
    created_at = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    __table_args__ = (ForeignKeyConstraint(["workspace_id", "agent_id"], ["nexus_agents.workspace_id", "nexus_agents.id"], ondelete="CASCADE"),)

class ProviderConnection(Base):
    __tablename__ = "nexus_provider_connections"
    workspace_id: Mapped[UUID] = mapped_column(ForeignKey("nexus_workspaces.id", ondelete="CASCADE"), primary_key=True)
    provider: Mapped[str] = mapped_column(String(32), primary_key=True)
    ciphertext: Mapped[str] = mapped_column(Text)

class Execution(Base):
    __tablename__ = "nexus_executions"
    id: Mapped[UUID] = mapped_column(Uuid, primary_key=True, default=uuid4)
    workspace_id: Mapped[UUID] = mapped_column(ForeignKey("nexus_workspaces.id", ondelete="CASCADE"))
    agent_id: Mapped[UUID] = mapped_column(Uuid)
    agent_version: Mapped[int]
    provider: Mapped[str] = mapped_column(String(32))
    service: Mapped[str] = mapped_column(String(80))
    model: Mapped[str] = mapped_column(String(100))
    status: Mapped[str] = mapped_column(String(16))
    total_tokens: Mapped[int | None]
    created_at = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    __table_args__ = (Index("ix_nexus_executions_workspace_created", "workspace_id", "created_at"),)

class ServicePolicy(Base):
    __tablename__="nexus_service_policies"
    service: Mapped[str]=mapped_column(String(80),primary_key=True)
    version: Mapped[int]
    settings: Mapped[dict]=mapped_column(JSON)

class PolicyAudit(Base):
    __tablename__="nexus_policy_audit"
    id: Mapped[UUID]=mapped_column(Uuid,primary_key=True,default=uuid4)
    service: Mapped[str]=mapped_column(String(80))
    actor: Mapped[UUID]=mapped_column(Uuid)
    version: Mapped[int]
    before: Mapped[dict]=mapped_column(JSON)
    after: Mapped[dict]=mapped_column(JSON)
    created_at=mapped_column(DateTime(timezone=True),server_default=func.now(),nullable=False)

class AdminGrant(Base):
    __tablename__="nexus_admin_grants"
    user_id: Mapped[UUID]=mapped_column(Uuid,primary_key=True)
    role: Mapped[str]=mapped_column(String(16))
    __table_args__=(CheckConstraint("role in ('admin','support','analyst')",name="admin_grant_role"),)

class AdminGrantAudit(Base):
    __tablename__="nexus_admin_grant_audit"
    id: Mapped[UUID]=mapped_column(Uuid,primary_key=True,default=uuid4)
    actor: Mapped[UUID]=mapped_column(Uuid)
    target: Mapped[UUID]=mapped_column(Uuid)
    action: Mapped[str]=mapped_column(String(16))
    role: Mapped[str]=mapped_column(String(16))
    created_at=mapped_column(DateTime(timezone=True),server_default=func.now(),nullable=False)

class GlobalPolicy(Base):
    __tablename__="nexus_global_policy"
    id: Mapped[int]=mapped_column(primary_key=True)
    version: Mapped[int]
    settings: Mapped[dict]=mapped_column(JSON)

class SuspendedUser(Base):
    __tablename__="nexus_suspended_users"
    user_id: Mapped[UUID]=mapped_column(Uuid,primary_key=True)

class GovernanceAudit(Base):
    __tablename__="nexus_governance_audit"
    id: Mapped[UUID]=mapped_column(Uuid,primary_key=True,default=uuid4)
    actor: Mapped[UUID]=mapped_column(Uuid)
    action: Mapped[str]=mapped_column(String(32))
    target: Mapped[str]=mapped_column(String(100))
    before: Mapped[dict]=mapped_column(JSON)
    after: Mapped[dict]=mapped_column(JSON)
    created_at=mapped_column(DateTime(timezone=True),server_default=func.now(),nullable=False)

class PlatformKey(Base):
    __tablename__="nexus_platform_keys"
    id: Mapped[UUID]=mapped_column(Uuid,primary_key=True,default=uuid4)
    workspace_id: Mapped[UUID]=mapped_column(ForeignKey("nexus_workspaces.id",ondelete="CASCADE"),index=True)
    agent_id: Mapped[UUID]=mapped_column(Uuid)
    owner_id: Mapped[UUID]=mapped_column(Uuid)
    name: Mapped[str]=mapped_column(String(120))
    digest: Mapped[str]=mapped_column(String(64),unique=True)
    revoked: Mapped[bool]=mapped_column(default=False)
    created_at=mapped_column(DateTime(timezone=True),server_default=func.now(),nullable=False)
    expires_at=mapped_column(DateTime(timezone=True),nullable=False)
    __table_args__=(ForeignKeyConstraint(["workspace_id","agent_id"],["nexus_agents.workspace_id","nexus_agents.id"],ondelete="CASCADE"),)

class ProviderTest(Base):
    __tablename__="nexus_provider_tests"
    id: Mapped[UUID]=mapped_column(Uuid,primary_key=True,default=uuid4)
    workspace_id: Mapped[UUID]=mapped_column(ForeignKey("nexus_workspaces.id",ondelete="CASCADE"),index=True)
    created_at=mapped_column(DateTime(timezone=True),server_default=func.now(),nullable=False)
