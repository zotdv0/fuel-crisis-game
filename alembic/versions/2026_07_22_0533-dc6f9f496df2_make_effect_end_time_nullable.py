"""Make effect.end_time nullable

Revision ID: dc6f9f496df2
Revises: 1228f561adc7
Create Date: 2026-07-22 05:33:26.591672

"""

from collections.abc import Sequence

from alembic import op

# revision identifiers, used by Alembic.
revision: str = "dc6f9f496df2"
down_revision: str | Sequence[str] | None = "1228f561adc7"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """Upgrade schema."""
    op.alter_column("effects", "end_time", nullable=True)

    op.drop_constraint("ck_effect_start_before_end", "effects", type_="check")
    op.create_check_constraint(
        "ck_effect_start_before_end",
        "effects",
        "end_time IS NULL OR start_time <= end_time",
    )


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_constraint("ck_effect_start_before_end", "effects", type_="check")
    op.create_check_constraint(
        "ck_effect_start_before_end",
        "effects",
        "start_time <= end_time",
    )

    op.alter_column("effects", "end_time", nullable=False)
