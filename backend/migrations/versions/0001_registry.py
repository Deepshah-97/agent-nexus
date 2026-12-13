"""Initial workspace and agent registry."""
from alembic import op
import sqlalchemy as sa

revision = "0001_registry"
down_revision = None
branch_labels = None
depends_on = None

def upgrade():
    op.create_table("nexus_workspaces", sa.Column("id", sa.Uuid(), primary_key=True),
        sa.Column("name", sa.String(120), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False))
    op.create_table("nexus_memberships", sa.Column("workspace_id", sa.Uuid(), sa.ForeignKey("nexus_workspaces.id", ondelete="CASCADE"), primary_key=True),
        sa.Column("user_id", sa.Uuid(), primary_key=True), sa.Column("role", sa.String(16), nullable=False),
        sa.CheckConstraint("role in ('owner','editor','viewer')", name="membership_role"))
    op.create_index("ix_nexus_memberships_user_id", "nexus_memberships", ["user_id"])
    op.create_table("nexus_agents", sa.Column("id", sa.Uuid(), primary_key=True),
        sa.Column("workspace_id", sa.Uuid(), sa.ForeignKey("nexus_workspaces.id", ondelete="CASCADE"), nullable=False),
        sa.Column("name", sa.String(120), nullable=False), sa.Column("service", sa.String(80), nullable=False),
        sa.Column("version", sa.Integer(), nullable=False), sa.Column("configuration", sa.JSON(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.UniqueConstraint("workspace_id", "id", name="agent_workspace_id"))
    op.create_index("ix_nexus_agents_workspace_id", "nexus_agents", ["workspace_id"])
    op.create_table("nexus_agent_versions",
        sa.Column("workspace_id", sa.Uuid(), primary_key=True), sa.Column("agent_id", sa.Uuid(), primary_key=True),
        sa.Column("version", sa.Integer(), primary_key=True), sa.Column("snapshot", sa.JSON(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.ForeignKeyConstraint(["workspace_id", "agent_id"], ["nexus_agents.workspace_id", "nexus_agents.id"], ondelete="CASCADE"))
    # Deny browser/PostgREST access by default. Backend-only access via dedicated role.
    for table in ("nexus_workspaces", "nexus_memberships", "nexus_agents", "nexus_agent_versions"):
        op.execute(f"ALTER TABLE {table} ENABLE ROW LEVEL SECURITY")
        op.execute(f"REVOKE ALL ON TABLE {table} FROM PUBLIC")
        op.execute(f"""DO $$ BEGIN
          IF EXISTS (SELECT 1 FROM pg_roles WHERE rolname='anon') THEN REVOKE ALL ON TABLE {table} FROM anon; END IF;
          IF EXISTS (SELECT 1 FROM pg_roles WHERE rolname='authenticated') THEN REVOKE ALL ON TABLE {table} FROM authenticated; END IF;
        END $$""")

def downgrade():
    for table in ("nexus_agent_versions", "nexus_agents", "nexus_memberships", "nexus_workspaces"):
        op.drop_table(table)
