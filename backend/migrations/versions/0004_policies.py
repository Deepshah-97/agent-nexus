"""Platform service policies and audit history."""
from alembic import op
import sqlalchemy as sa
revision="0004_policies"
down_revision="0003_executions"
branch_labels=None
depends_on=None

def upgrade():
    op.create_table("nexus_service_policies",sa.Column("service",sa.String(80),primary_key=True),
        sa.Column("version",sa.Integer(),nullable=False),sa.Column("settings",sa.JSON(),nullable=False))
    op.create_table("nexus_policy_audit",sa.Column("id",sa.Uuid(),primary_key=True),
        sa.Column("service",sa.String(80),nullable=False),sa.Column("actor",sa.Uuid(),nullable=False),
        sa.Column("version",sa.Integer(),nullable=False),sa.Column("before",sa.JSON(),nullable=False),
        sa.Column("after",sa.JSON(),nullable=False),
        sa.Column("created_at",sa.DateTime(timezone=True),server_default=sa.func.now(),nullable=False))
    op.add_column("nexus_executions",sa.Column("service",sa.String(80),nullable=False,server_default="legacy"))
    for table in ("nexus_service_policies","nexus_policy_audit"):
        op.execute(f"ALTER TABLE {table} ENABLE ROW LEVEL SECURITY")
        op.execute(f"REVOKE ALL ON TABLE {table} FROM PUBLIC")
        op.execute(f"""DO $$ BEGIN
        IF EXISTS (SELECT 1 FROM pg_roles WHERE rolname='anon') THEN REVOKE ALL ON TABLE {table} FROM anon; END IF;
        IF EXISTS (SELECT 1 FROM pg_roles WHERE rolname='authenticated') THEN REVOKE ALL ON TABLE {table} FROM authenticated; END IF;
        END $$""")

def downgrade():
    op.drop_column("nexus_executions","service")
    op.drop_table("nexus_policy_audit")
    op.drop_table("nexus_service_policies")
