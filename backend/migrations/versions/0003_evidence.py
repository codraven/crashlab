"""Persist structured execution evidence separately from user definitions."""

import sqlalchemy as sa
from alembic import op

revision = "0003_evidence"
down_revision = "0002_execution"


def upgrade() -> None:
    op.add_column("runs", sa.Column("evidence", sa.JSON(), nullable=True))
    op.add_column(
        "runs", sa.Column("started_at", sa.DateTime(timezone=True), nullable=True)
    )
    op.add_column(
        "runs", sa.Column("finished_at", sa.DateTime(timezone=True), nullable=True)
    )


def downgrade() -> None:
    op.drop_column("runs", "finished_at")
    op.drop_column("runs", "started_at")
    op.drop_column("runs", "evidence")
