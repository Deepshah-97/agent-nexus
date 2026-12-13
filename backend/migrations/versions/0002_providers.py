"""Encrypted provider connections."""
from alembic import op
import sqlalchemy as sa

revision = "0002_providers"
down_revision = "0001_registry"
branch_labels = None
depends_on = None

def upgrade():
    op.create_table("nexus_provider_connections",
        sa.Column("workspace_id", sa.Uuid(), sa.ForeignKey("nexus_workspaces.id", ondelete="CASCADE"), primary_key=True),
        sa.Column("provider", sa.String(32), primary_key=True),
        sa.Column("ciphertext", sa.Text(), nullable=False))
    op.execute("ALTER TABLE nexus_provider_connections ENABLE ROW LEVEL SECURITY")
    op.execute("REVOKE ALL ON TABLE nexus_provider_connections FROM PUBLIC")
    op.execute("""DO $$ BEGIN
      IF EXISTS (SELECT 1 FROM pg_roles WHERE rolname='anon') THEN REVOKE ALL ON TABLE nexus_provider_connections FROM anon; END IF;
      IF EXISTS (SELECT 1 FROM pg_roles WHERE rolname='authenticated') THEN REVOKE ALL ON TABLE nexus_provider_connections FROM authenticated; END IF;
    END $$""")

def downgrade():
    op.drop_table("nexus_provider_connections")
