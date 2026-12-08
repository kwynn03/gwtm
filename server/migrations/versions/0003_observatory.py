"""Add the observatory table and instrument.observatory_id.

An observatory is a ground-based site (name, latitude, longitude, elevation).
observatory_id is nullable: space instruments and networks spread over several
sites have none. Adding a nullable column is safe while the previous release is
still serving.

Generated with autogenerate, then trimmed: it also proposed altering five enum
columns (instrument_type, pointing status/band/depth_unit, gw_candidate
magnitude_unit, gw_galaxy_score score_type) only because those enum types live
in the postgis schema. Those are not real changes and are left out.

Revision ID: 0003_observatory
Revises: 0002_pointing_status_index
Create Date: 2026-12-08
"""

from alembic import op
import sqlalchemy as sa

revision = "0003_observatory"
down_revision = "0002_pointing_status_index"
branch_labels = None
depends_on = None

FK_NAME = "instrument_observatory_id_fkey"


def upgrade():
    op.create_table(
        "observatory",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("name", sa.String(length=128), nullable=False),
        sa.Column("latitude", sa.Float(), nullable=False),
        sa.Column("longitude", sa.Float(), nullable=False),
        sa.Column("elevation", sa.Float(), nullable=True),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("name"),
        schema="public",
    )
    op.add_column(
        "instrument",
        sa.Column("observatory_id", sa.Integer(), nullable=True),
        schema="public",
    )
    op.create_foreign_key(
        FK_NAME,
        "instrument",
        "observatory",
        ["observatory_id"],
        ["id"],
        source_schema="public",
        referent_schema="public",
        ondelete="SET NULL",
    )


def downgrade():
    op.drop_constraint(FK_NAME, "instrument", schema="public", type_="foreignkey")
    op.drop_column("instrument", "observatory_id", schema="public")
    op.drop_table("observatory", schema="public")
