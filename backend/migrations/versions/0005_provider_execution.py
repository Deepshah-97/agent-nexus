"""Record actual execution provider."""
from alembic import op
import sqlalchemy as sa
revision="0005_provider_execution"
down_revision="0004_policies"
branch_labels=None
depends_on=None
def upgrade():
    op.add_column("nexus_executions",sa.Column("provider",sa.String(32),nullable=False,server_default="groq"))
def downgrade():
    op.drop_column("nexus_executions","provider")
