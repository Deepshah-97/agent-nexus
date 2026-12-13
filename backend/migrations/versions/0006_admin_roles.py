"""Optional delegated administrator roles."""
from alembic import op
import sqlalchemy as sa
revision="0006_admin_roles"
down_revision="0005_provider_execution"
branch_labels=None
depends_on=None
def upgrade():
    op.create_table("nexus_admin_grants",sa.Column("user_id",sa.Uuid(),primary_key=True),
        sa.Column("role",sa.String(16),nullable=False),
        sa.CheckConstraint("role in ('admin','support','analyst')",name="admin_grant_role"))
    op.create_table("nexus_admin_grant_audit",sa.Column("id",sa.Uuid(),primary_key=True),
        sa.Column("actor",sa.Uuid(),nullable=False),sa.Column("target",sa.Uuid(),nullable=False),
        sa.Column("action",sa.String(16),nullable=False),sa.Column("role",sa.String(16),nullable=False),
        sa.Column("created_at",sa.DateTime(timezone=True),server_default=sa.func.now(),nullable=False))
    for table in ("nexus_admin_grants","nexus_admin_grant_audit"):
        op.execute(f"ALTER TABLE {table} ENABLE ROW LEVEL SECURITY")
        op.execute(f"REVOKE ALL ON TABLE {table} FROM PUBLIC")
        op.execute(f"""DO $$ BEGIN
        IF EXISTS (SELECT 1 FROM pg_roles WHERE rolname='anon') THEN REVOKE ALL ON TABLE {table} FROM anon; END IF;
        IF EXISTS (SELECT 1 FROM pg_roles WHERE rolname='authenticated') THEN REVOKE ALL ON TABLE {table} FROM authenticated; END IF;
        END $$""")
def downgrade():
    op.drop_table("nexus_admin_grant_audit")
    op.drop_table("nexus_admin_grants")
