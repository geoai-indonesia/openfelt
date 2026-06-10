"""per-project logo on maps

Revision ID: 0003_map_logo
Revises: 0002_basemap_fields
Create Date: 2026-06-09
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "0003_map_logo"
down_revision: str | None = "0002_basemap_fields"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.add_column("maps", sa.Column("logo_url", sa.Text(), nullable=True))


def downgrade() -> None:
    op.drop_column("maps", "logo_url")
