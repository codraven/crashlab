"""Create the project table. Existing deployments can adopt an identical table."""

import sqlalchemy as sa
from alembic import op

revision = "0001_projects"
down_revision = None


def upgrade() -> None:
    op.create_table(
        "projects",
        sa.Column("id", sa.Uuid(), primary_key=True),
        sa.Column("name", sa.String(100), nullable=False),
    )


def downgrade() -> None:
    op.drop_table("projects")
