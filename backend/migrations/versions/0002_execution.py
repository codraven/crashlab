"""Store project definitions and durable execution records."""

import sqlalchemy as sa
from alembic import op

revision = "0002_execution"
down_revision = "0001_projects"


def upgrade() -> None:
    op.create_table(
        "definitions",
        sa.Column("id", sa.Uuid(), primary_key=True),
        sa.Column(
            "project_id", sa.Uuid(), sa.ForeignKey("projects.id"), nullable=False
        ),
        sa.Column("kind", sa.String(16), nullable=False),
        sa.Column("document", sa.JSON(), nullable=False),
        sa.CheckConstraint(
            "kind in ('experiment', 'contract')", name="definition_kind"
        ),
    )
    op.create_index("ix_definitions_project_id", "definitions", ["project_id"])
    op.create_table(
        "runs",
        sa.Column("id", sa.Uuid(), primary_key=True),
        sa.Column(
            "project_id", sa.Uuid(), sa.ForeignKey("projects.id"), nullable=False
        ),
        sa.Column(
            "experiment_id", sa.Uuid(), sa.ForeignKey("definitions.id"), nullable=False
        ),
        sa.Column("snapshot", sa.JSON(), nullable=False),
        sa.Column("status", sa.String(16), nullable=False),
        sa.Column("verdict", sa.String(16)),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("lease_until", sa.DateTime(timezone=True)),
        sa.Column("lease_token", sa.Uuid()),
        sa.Column("cancel_requested", sa.Boolean(), nullable=False),
        sa.CheckConstraint(
            "status in ('queued', 'running', 'completed', 'cancelled', 'error')",
            name="run_status",
        ),
        sa.CheckConstraint(
            "verdict in ('passed', 'failed', 'inconclusive')", name="run_verdict"
        ),
    )
    op.create_index("ix_runs_project_id", "runs", ["project_id"])
    op.create_index("ix_runs_queue", "runs", ["status", "created_at", "id"])


def downgrade() -> None:
    op.drop_table("runs")
    op.drop_table("definitions")
