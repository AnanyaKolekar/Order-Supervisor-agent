"""Persist workflow wake state for the run detail view."""

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "002"
down_revision: Union[str, None] = "001"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column("workflow_runs", sa.Column("agent_state", sa.String(32), nullable=False, server_default="sleeping"))
    op.add_column("workflow_runs", sa.Column("last_wake_reason", sa.String(64), nullable=True))
    op.add_column("workflow_runs", sa.Column("next_wake_at", sa.DateTime(timezone=True), nullable=True))


def downgrade() -> None:
    op.drop_column("workflow_runs", "next_wake_at")
    op.drop_column("workflow_runs", "last_wake_reason")
    op.drop_column("workflow_runs", "agent_state")
