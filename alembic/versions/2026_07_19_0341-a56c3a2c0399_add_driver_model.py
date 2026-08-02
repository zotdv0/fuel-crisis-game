"""Add driver model

Revision ID: a56c3a2c0399
Revises: cc13821bbedb
Create Date: 2026-07-19 03:41:59.979618

"""

from collections.abc import Sequence

import sqlalchemy as sa
import sqlmodel

from alembic import op

# revision identifiers, used by Alembic.
revision: str = "a56c3a2c0399"
down_revision: str | Sequence[str] | None = "cc13821bbedb"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """Upgrade schema."""
    op.create_table(
        "drivers",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column(
            "name",
            sqlmodel.sql.sqltypes.AutoString(length=256),
            server_default=sa.text("''"),
            nullable=False,
        ),
        sa.Column("city_id", sa.Integer(), nullable=True),
        sa.Column("fuel", sa.Integer(), server_default=sa.text("0"), nullable=False),
        sa.Column(
            "capacity", sa.Integer(), server_default=sa.text("0"), nullable=False
        ),
        sa.Column("luck", sa.Float(), server_default=sa.text("0"), nullable=False),
        sa.CheckConstraint("fuel <= capacity", name="ck_fuel_le_capacity"),
        sa.ForeignKeyConstraint(["city_id"], ["cities.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_table("drivers")
