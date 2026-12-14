"""Global policy, user suspension, scoped developer keys and provider throttles."""
from alembic import op
import sqlalchemy as sa
revision="0007_governance_keys"
down_revision="0006_admin_roles"
branch_labels=None
depends_on=None
def upgrade():
    op.create_table("nexus_global_policy",sa.Column("id",sa.Integer(),primary_key=True),sa.Column("version",sa.Integer(),nullable=False),sa.Column("settings",sa.JSON(),nullable=False))
    op.create_table("nexus_suspended_users",sa.Column("user_id",sa.Uuid(),primary_key=True))
    op.create_table("nexus_governance_audit",sa.Column("id",sa.Uuid(),primary_key=True),sa.Column("actor",sa.Uuid(),nullable=False),sa.Column("action",sa.String(32),nullable=False),sa.Column("target",sa.String(100),nullable=False),sa.Column("before",sa.JSON(),nullable=False),sa.Column("after",sa.JSON(),nullable=False),sa.Column("created_at",sa.DateTime(timezone=True),server_default=sa.func.now(),nullable=False))
    op.create_table("nexus_platform_keys",sa.Column("id",sa.Uuid(),primary_key=True),sa.Column("workspace_id",sa.Uuid(),sa.ForeignKey("nexus_workspaces.id",ondelete="CASCADE"),nullable=False),sa.Column("agent_id",sa.Uuid(),nullable=False),sa.Column("owner_id",sa.Uuid(),nullable=False),sa.Column("name",sa.String(120),nullable=False),sa.Column("digest",sa.String(64),nullable=False,unique=True),sa.Column("revoked",sa.Boolean(),nullable=False),sa.Column("created_at",sa.DateTime(timezone=True),server_default=sa.func.now(),nullable=False),sa.Column("expires_at",sa.DateTime(timezone=True),nullable=False),sa.ForeignKeyConstraint(["workspace_id","agent_id"],["nexus_agents.workspace_id","nexus_agents.id"],ondelete="CASCADE"))
    op.create_index("ix_nexus_platform_keys_workspace_id","nexus_platform_keys",["workspace_id"])
    op.create_table("nexus_provider_tests",sa.Column("id",sa.Uuid(),primary_key=True),sa.Column("workspace_id",sa.Uuid(),sa.ForeignKey("nexus_workspaces.id",ondelete="CASCADE"),nullable=False),sa.Column("created_at",sa.DateTime(timezone=True),server_default=sa.func.now(),nullable=False))
    op.create_index("ix_nexus_provider_tests_workspace_id","nexus_provider_tests",["workspace_id"])
    for table in ("nexus_global_policy","nexus_suspended_users","nexus_governance_audit","nexus_platform_keys","nexus_provider_tests"):
        op.execute(f"ALTER TABLE {table} ENABLE ROW LEVEL SECURITY")
        op.execute(f"REVOKE ALL ON TABLE {table} FROM PUBLIC")
        op.execute(f"""DO $$ BEGIN
        IF EXISTS (SELECT 1 FROM pg_roles WHERE rolname='anon') THEN REVOKE ALL ON TABLE {table} FROM anon; END IF;
        IF EXISTS (SELECT 1 FROM pg_roles WHERE rolname='authenticated') THEN REVOKE ALL ON TABLE {table} FROM authenticated; END IF;
        END $$""")
def downgrade():
    for table in ("nexus_provider_tests","nexus_platform_keys","nexus_governance_audit","nexus_suspended_users","nexus_global_policy"):
        op.drop_table(table)
