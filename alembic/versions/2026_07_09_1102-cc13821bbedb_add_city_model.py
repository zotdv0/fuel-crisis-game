"""Add city model

Revision ID: cc13821bbedb
Revises:
Create Date: 2026-07-09 11:02:29.562816

"""

from collections.abc import Sequence

import sqlalchemy as sa
import sqlmodel
from sqlalchemy.dialects import postgresql

from alembic import op

# revision identifiers, used by Alembic.
revision: str = "cc13821bbedb"
down_revision: str | Sequence[str] | None = None
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """Upgrade schema."""
    op.create_table(
        "cities",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column(
            "name",
            sqlmodel.sql.sqltypes.AutoString(length=256),
            server_default=sa.text("''"),
            nullable=False,
        ),
        sa.Column(
            "win_price", sa.Integer(), server_default=sa.text("0"), nullable=False
        ),
        sa.Column(
            "init_fuel", sa.Integer(), server_default=sa.text("0"), nullable=False
        ),
        sa.Column(
            "init_capacity", sa.Integer(), server_default=sa.text("0"), nullable=False
        ),
        sa.Column(
            "station_capacity",
            sa.Integer(),
            server_default=sa.text("0"),
            nullable=False,
        ),
        sa.Column(
            "canister_capacity",
            sa.Integer(),
            server_default=sa.text("0"),
            nullable=False,
        ),
        sa.Column(
            "canister_price", sa.Integer(), server_default=sa.text("0"), nullable=False
        ),
        sa.Column(
            "steal_capacity", sa.Integer(), server_default=sa.text("0"), nullable=False
        ),
        sa.Column(
            "protection_force", sa.Float(), server_default=sa.text("0"), nullable=False
        ),
        sa.Column(
            "init_cooldown_durations",
            sa.JSON().with_variant(
                postgresql.JSONB(astext_type=sa.Text()), "postgresql"
            ),
            server_default=sa.text("'{}'"),
            nullable=False,
        ),
        sa.PrimaryKeyConstraint("id"),
    )


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_table("cities")
