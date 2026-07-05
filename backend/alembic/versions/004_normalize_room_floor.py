"""Normalize room floor values to a simple string column

Revision ID: 004_normalize_room_floor
Revises: 003_seed_tenants_and_payments
Create Date: 2026-07-05

"""

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "004_normalize_room_floor"
down_revision: Union[str, None] = "003_seed_tenants_and_payments"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.alter_column(
        "rooms",
        "floor",
        existing_type=sa.Enum("ground", "first", "second", name="floor_enum"),
        type_=sa.String(length=20),
        existing_nullable=False,
        postgresql_using="floor::text",
    )


def downgrade() -> None:
    op.alter_column(
        "rooms",
        "floor",
        existing_type=sa.String(length=20),
        type_=sa.Enum("ground", "first", "second", name="floor_enum"),
        existing_nullable=False,
        postgresql_using="floor::floor_enum",
    )
