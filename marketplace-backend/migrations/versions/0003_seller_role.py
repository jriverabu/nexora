"""SELLER role and product ownership.

Revision ID: 0003
Revises: 0002
Create Date: 2026-12-17
"""

from collections.abc import Sequence

from alembic import op

revision: str = "0003"
down_revision: str | None = "0002"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.execute("ALTER TABLE users DROP CONSTRAINT users_role_check")
    op.execute(
        "ALTER TABLE users ADD CONSTRAINT users_role_check CHECK (role IN ('CUSTOMER', 'SELLER', 'ADMIN'))"
    )
    op.execute("ALTER TABLE products ADD COLUMN owner_id UUID REFERENCES users (id) ON DELETE SET NULL")


def downgrade() -> None:
    op.execute("ALTER TABLE products DROP COLUMN owner_id")
    op.execute("UPDATE users SET role = 'CUSTOMER' WHERE role = 'SELLER'")
    op.execute("ALTER TABLE users DROP CONSTRAINT users_role_check")
    op.execute("ALTER TABLE users ADD CONSTRAINT users_role_check CHECK (role IN ('CUSTOMER', 'ADMIN'))")
