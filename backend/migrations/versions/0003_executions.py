"""Execution metadata and quota accounting."""
from alembic import op
import sqlalchemy as sa
revision = "0003_executions"
down_revision = "0002_providers"
branch_labels = None
depends_on = None

def upgrade():
    op.create_table("nexus_executions",
        sa.Column("id", sa.Uuid(), primary_key=True),
        sa.Column("workspace_id", sa.Uuid(), sa.ForeignKey("nexus_workspaces.id", ondelete="CASCADE"), nullable=False),
        sa.Column("agent_id", sa.Uuid(), nullable=False),
        sa.Column("agent_version", sa.Integer(), nullable=False),
        sa.Column("model", sa.String(100), nullable=False),
        sa.Column("status", sa.String(16), nullable=False),
        sa.Column("total_tokens", sa.Integer(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False))
    op.create_index("ix_nexus_executions_workspace_created", "nexus_executions", ["workspace_id","created_at"])
    op.execute("ALTER TABLE nexus_executions ENABLE ROW LEVEL SECURITY")
    op.execute("REVOKE ALL ON TABLE nexus_executions FROM PUBLIC")
    op.execute("""DO $$ BEGIN
      IF EXISTS (SELECT 1 FROM pg_roles WHERE rolname='anon') THEN REVOKE ALL ON TABLE nexus_executions FROM anon; END IF;
      IF EXISTS (SELECT 1 FROM pg_roles WHERE rolname='authenticated') THEN REVOKE ALL ON TABLE nexus_executions FROM authenticated; END IF;
    END $$""")
def downgrade():
    op.drop_table("nexus_executions")
