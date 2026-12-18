"""Optional supplier contact of a material: name, phone, address and a link to the supplier's offer.

Revision ID: 0002
Revises: 0001
Create Date: 2026-12-17
"""

from collections.abc import Sequence

from alembic import op

revision: str = "0002"
down_revision: str | None = "0001"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

COLUMNS = ("supplier_name", "supplier_phone", "supplier_address", "supplier_url")


def upgrade() -> None:
    for column in COLUMNS:
        op.execute(f"ALTER TABLE materials ADD COLUMN {column} TEXT")


def downgrade() -> None:
    for column in reversed(COLUMNS):
        op.execute(f"ALTER TABLE materials DROP COLUMN {column}")
