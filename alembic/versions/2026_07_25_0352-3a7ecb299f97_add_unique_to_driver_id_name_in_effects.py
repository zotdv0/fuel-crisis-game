"""Add unique to driver_id+name in effects

Revision ID: 3a7ecb299f97
Revises: dc6f9f496df2
Create Date: 2026-07-25 03:52:01.647144

"""

from collections.abc import Sequence

from alembic import op

# revision identifiers, used by Alembic.
revision: str = "3a7ecb299f97"
down_revision: str | Sequence[str] | None = "dc6f9f496df2"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """Upgrade schema."""
    op.create_unique_constraint(
        "uq_effect_user_id_name", "effects", ["driver_id", "name"]
    )


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_constraint("uq_effect_user_id_name", "effects", type_="unique")
