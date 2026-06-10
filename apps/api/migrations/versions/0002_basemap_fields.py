"""basemap label toggle + custom basemap on maps (OF-S2-2)

Revision ID: 0002_basemap_fields
Revises: 0001_initial
Create Date: 2026-06-08
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "0002_basemap_fields"
down_revision: str | None = "0001_initial"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.add_column(
        "maps",
        sa.Column("basemap_labels", sa.Boolean(), nullable=False, server_default=sa.true()),
    )
    op.add_column("maps", sa.Column("custom_basemap_json", sa.JSON(), nullable=True))


def downgrade() -> None:
    op.drop_column("maps", "custom_basemap_json")
    op.drop_column("maps", "basemap_labels")
