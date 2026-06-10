"""ingest: datasets, layers, features (OF-S3)

Dialect-aware: on PostgreSQL the features table uses a real PostGIS geometry
column with GIST/GIN indexes; on sqlite (the no-Docker dev/test fallback) it
degrades to text/JSON so `alembic upgrade head` still runs.

Revision ID: 0004_ingest
Revises: 0003_map_logo
Create Date: 2026-06-09
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op
from geoalchemy2 import Geometry
from sqlalchemy.dialects import postgresql

revision: str = "0004_ingest"
down_revision: str | None = "0003_map_logo"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    bind = op.get_bind()
    is_pg = bind.dialect.name == "postgresql"

    op.create_table(
        "datasets",
        sa.Column("id", sa.Uuid(), primary_key=True),
        sa.Column(
            "org_id",
            sa.Uuid(),
            sa.ForeignKey("organizations.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("name", sa.String(300), nullable=False),
        sa.Column("source_type", sa.String(20), nullable=False),
        sa.Column("original_format", sa.String(50), nullable=True),
        sa.Column("original_crs", sa.String(50), nullable=True),
        sa.Column("storage_uri", sa.String(1000), nullable=True),
        sa.Column("feature_count", sa.Integer(), nullable=True),
        sa.Column("geometry_type", sa.String(30), nullable=True),
        sa.Column("bbox", sa.JSON(), nullable=True),
        sa.Column("status", sa.String(20), nullable=False),
        sa.Column("error_message", sa.Text(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_datasets_org_id", "datasets", ["org_id"])

    op.create_table(
        "layers",
        sa.Column("id", sa.Uuid(), primary_key=True),
        sa.Column(
            "map_id", sa.Uuid(), sa.ForeignKey("maps.id", ondelete="CASCADE"), nullable=False
        ),
        sa.Column(
            "dataset_id",
            sa.Uuid(),
            sa.ForeignKey("datasets.id", ondelete="CASCADE"),
            nullable=True,
        ),
        sa.Column("name", sa.String(300), nullable=False),
        sa.Column("geometry_type", sa.String(30), nullable=True),
        sa.Column("style_json", sa.JSON(), nullable=False),
        sa.Column("filter_json", sa.JSON(), nullable=True),
        sa.Column("opacity", sa.Float(), nullable=False),
        sa.Column("min_zoom", sa.Integer(), nullable=True),
        sa.Column("max_zoom", sa.Integer(), nullable=True),
        sa.Column("z_index", sa.Integer(), nullable=False),
        sa.Column("visible", sa.Boolean(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_layers_map_id", "layers", ["map_id"])

    if is_pg:
        geometry_col = sa.Column(
            "geometry",
            Geometry(geometry_type="GEOMETRY", srid=4326, spatial_index=False),
            nullable=False,
        )
    else:
        geometry_col = sa.Column("geometry", sa.Text(), nullable=False)
    properties_col = (
        sa.Column("properties", postgresql.JSONB(), nullable=False)
        if is_pg
        else sa.Column("properties", sa.JSON(), nullable=False)
    )
    op.create_table(
        "features",
        sa.Column("id", sa.Uuid(), primary_key=True),
        sa.Column(
            "dataset_id",
            sa.Uuid(),
            sa.ForeignKey("datasets.id", ondelete="CASCADE"),
            nullable=False,
        ),
        geometry_col,
        properties_col,
    )
    op.create_index("ix_features_dataset_id", "features", ["dataset_id"])
    if is_pg:
        op.create_index(
            "idx_features_geometry", "features", ["geometry"], postgresql_using="gist"
        )
        op.create_index(
            "idx_features_properties", "features", ["properties"], postgresql_using="gin"
        )


def downgrade() -> None:
    op.drop_table("features")
    op.drop_index("ix_layers_map_id", table_name="layers")
    op.drop_table("layers")
    op.drop_index("ix_datasets_org_id", table_name="datasets")
    op.drop_table("datasets")
