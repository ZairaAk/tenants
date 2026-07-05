"""Seed fixed guest house rooms from PROJECT.md

Revision ID: 002_seed_rooms
Revises: 001_initial
Create Date: 2026-07-04

"""

from decimal import Decimal
from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "002_seed_rooms"
down_revision: Union[str, None] = "001_initial"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

rooms_table = sa.table(
    "rooms",
    sa.column("room_number", sa.String),
    sa.column("floor", sa.String),
    sa.column("room_type", sa.String),
    sa.column("monthly_rent", sa.Numeric),
    sa.column("is_active", sa.Boolean),
)


def upgrade() -> None:
    rows = [
        {
            "room_number": "0",
            "floor": "ground",
            "room_type": "2bhk",
            "monthly_rent": Decimal("16500.00"),
            "is_active": True,
        },
        {
            "room_number": "1",
            "floor": "first",
            "room_type": "single",
            "monthly_rent": Decimal("10000.00"),
            "is_active": True,
        },
        {
            "room_number": "2",
            "floor": "first",
            "room_type": "single",
            "monthly_rent": Decimal("8000.00"),
            "is_active": True,
        },
        {
            "room_number": "3",
            "floor": "first",
            "room_type": "single",
            "monthly_rent": Decimal("10000.00"),
            "is_active": True,
        },
        {
            "room_number": "4",
            "floor": "first",
            "room_type": "single",
            "monthly_rent": Decimal("9000.00"),
            "is_active": True,
        },
        {
            "room_number": "5",
            "floor": "first",
            "room_type": "single",
            "monthly_rent": Decimal("7500.00"),
            "is_active": True,
        },
        {
            "room_number": "6",
            "floor": "second",
            "room_type": "single",
            "monthly_rent": Decimal("7000.00"),
            "is_active": True,
        },
        {
            "room_number": "7",
            "floor": "second",
            "room_type": "single",
            "monthly_rent": Decimal("8000.00"),
            "is_active": True,
        },
        {
            "room_number": "8",
            "floor": "second",
            "room_type": "single",
            "monthly_rent": Decimal("8000.00"),
            "is_active": True,
        },
        {
            "room_number": "9",
            "floor": "second",
            "room_type": "single",
            "monthly_rent": Decimal("8000.00"),
            "is_active": True,
        },
        {
            "room_number": "10",
            "floor": "second",
            "room_type": "single",
            "monthly_rent": Decimal("7000.00"),
            "is_active": True,
        },
        {
            "room_number": "11",
            "floor": "second",
            "room_type": "single",
            "monthly_rent": Decimal("8000.00"),
            "is_active": True,
        },
        {
            "room_number": "12",
            "floor": "second",
            "room_type": "single",
            "monthly_rent": Decimal("8000.00"),
            "is_active": True,
        },
        {
            "room_number": "13",
            "floor": "second",
            "room_type": "single",
            "monthly_rent": Decimal("8000.00"),
            "is_active": True,
        },
    ]
    op.bulk_insert(rooms_table, rows)


def downgrade() -> None:
    op.execute(
        sa.text(
            "DELETE FROM rooms WHERE room_number IN "
            "('GF-2BHK','1','2','3','4','5','6','7','8','9','10','11','12','13')"
        )
    )
