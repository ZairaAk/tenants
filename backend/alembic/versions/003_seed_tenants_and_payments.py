"""Seed tenant, occupancy, monthly rent, and payment data from guest house records

Revision ID: 003_seed_tenants_and_payments
Revises: 002_seed_rooms
Create Date: 2026-07-04

"""

from datetime import date
from decimal import Decimal
from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "003_seed_tenants_and_payments"
down_revision: Union[str, None] = "002_seed_rooms"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

rooms_table = sa.table(
    "rooms",
    sa.column("id", sa.Integer),
    sa.column("room_number", sa.String),
)

tenants_table = sa.table(
    "tenants",
    sa.column("id", sa.Integer),
    sa.column("name", sa.String),
    sa.column("phone", sa.String),
    sa.column("notes", sa.Text),
    sa.column("advance_balance", sa.Numeric),
)

occupancies_table = sa.table(
    "occupancies",
    sa.column("id", sa.Integer),
    sa.column("tenant_id", sa.Integer),
    sa.column("room_id", sa.Integer),
    sa.column("move_in_date", sa.Date),
    sa.column("move_out_date", sa.Date),
    sa.column("notes", sa.Text),
)

monthly_rents_table = sa.table(
    "monthly_rents",
    sa.column("id", sa.Integer),
    sa.column("tenant_id", sa.Integer),
    sa.column("room_id", sa.Integer),
    sa.column("year", sa.Integer),
    sa.column("month", sa.Integer),
    sa.column("amount_due", sa.Numeric),
    sa.column("amount_paid", sa.Numeric),
    sa.column("status", sa.String),
    sa.column("due_date", sa.Date),
    sa.column("notes", sa.Text),
)

payments_table = sa.table(
    "payments",
    sa.column("id", sa.Integer),
    sa.column("tenant_id", sa.Integer),
    sa.column("monthly_rent_id", sa.Integer),
    sa.column("payment_type", sa.String),
    sa.column("amount", sa.Numeric),
    sa.column("payment_date", sa.Date),
    sa.column("notes", sa.Text),
)


def upgrade() -> None:
    connection = op.get_bind()

    tenant_rows = [
        {"name": "Nowsheen", "phone": "+91 7889644269", "notes": None, "advance_balance": Decimal("0.00")},
        {"name": "Dr Akhtar Hussain", "phone": "9906137501", "notes": None, "advance_balance": Decimal("0.00")},
        {"name": "Bushra Fayaz", "phone": "6006735060", "notes": None, "advance_balance": Decimal("0.00")},
        {"name": "Dr Deepmala", "phone": "6005237142", "notes": None, "advance_balance": Decimal("0.00")},
        {"name": "Dr Anchal Dogra", "phone": "7889483920", "notes": None, "advance_balance": Decimal("0.00")},
        {"name": "Dr Shradul", "phone": "8949249891", "notes": None, "advance_balance": Decimal("0.00")},
        {"name": "Dr Karan", "phone": "8264667692", "notes": "Electricity pending and May/June rent pending.", "advance_balance": Decimal("0.00")},
        {"name": "Rajeev Kumar", "phone": "9951899511", "notes": "Paid 20k on 6 March as advance.", "advance_balance": Decimal("20000.00")},
        {"name": "Pawan Kumar", "phone": "8899990545", "notes": None, "advance_balance": Decimal("0.00")},
        {"name": "Dr Akanksha", "phone": "8968524124", "notes": "Pending May/June rent.", "advance_balance": Decimal("0.00")},
        {"name": "Mehak", "phone": "7006402414", "notes": None, "advance_balance": Decimal("0.00")},
    ]

    op.bulk_insert(tenants_table, tenant_rows)

    tenant_map = {
        row[1]: row[0]
        for row in connection.execute(sa.text("SELECT id, name FROM tenants")).fetchall()
    }

    room_map = {
        row[1]: row[0]
        for row in connection.execute(sa.text("SELECT id, room_number FROM rooms")).fetchall()
    }

    occupancy_rows = [
        {
            "tenant_id": tenant_map["Nowsheen"],
            "room_id": room_map["0"],
            "move_in_date": date(2026, 9, 1),
            "move_out_date": None,
            "notes": None,
        },
        {
            "tenant_id": tenant_map["Dr Akhtar Hussain"],
            "room_id": room_map["1"],
            "move_in_date": date(2026, 6, 18),
            "move_out_date": None,
            "notes": None,
        },
        {
            "tenant_id": tenant_map["Bushra Fayaz"],
            "room_id": room_map["2"],
            "move_in_date": date(2026, 2, 6),
            "move_out_date": None,
            "notes": "Paid for July.",
        },
        {
            "tenant_id": tenant_map["Dr Deepmala"],
            "room_id": room_map["3"],
            "move_in_date": date(2026, 2, 8),
            "move_out_date": None,
            "notes": "Paid for July.",
        },
        {
            "tenant_id": tenant_map["Dr Anchal Dogra"],
            "room_id": room_map["4"],
            "move_in_date": date(2026, 2, 26),
            "move_out_date": None,
            "notes": "Due this month.",
        },
        {
            "tenant_id": tenant_map["Dr Shradul"],
            "room_id": room_map["5"],
            "move_in_date": date(2026, 2, 19),
            "move_out_date": None,
            "notes": None,
        },
        {
            "tenant_id": tenant_map["Dr Akhtar Hussain"],
            "room_id": room_map["6"],
            "move_in_date": date(2026, 6, 18),
            "move_out_date": None,
            "notes": None,
        },
        {
            "tenant_id": tenant_map["Dr Karan"],
            "room_id": room_map["7"],
            "move_in_date": date(2026, 3, 4),
            "move_out_date": None,
            "notes": "Last payment 23 April; electricity due 1020 and May/June rent pending.",
        },
        {
            "tenant_id": tenant_map["Rajeev Kumar"],
            "room_id": room_map["8"],
            "move_in_date": date(2026, 3, 1),
            "move_out_date": None,
            "notes": "Advance payment received.",
        },
        {
            "tenant_id": tenant_map["Pawan Kumar"],
            "room_id": room_map["9"],
            "move_in_date": date(2026, 3, 5),
            "move_out_date": None,
            "notes": None,
        },
        {
            "tenant_id": tenant_map["Dr Akanksha"],
            "room_id": room_map["10"],
            "move_in_date": date(2026, 4, 7),
            "move_out_date": None,
            "notes": "Pending May/June rent.",
        },
        {
            "tenant_id": tenant_map["Dr Akanksha"],
            "room_id": room_map["11"],
            "move_in_date": date(2026, 2, 7),
            "move_out_date": None,
            "notes": "Paid May; last payment 28 May.",
        },
        {
            "tenant_id": tenant_map["Mehak"],
            "room_id": room_map["13"],
            "move_in_date": date(2026, 4, 25),
            "move_out_date": None,
            "notes": None,
        },
    ]

    op.bulk_insert(occupancies_table, occupancy_rows)

    monthly_rent_rows = [
        {
            "tenant_id": tenant_map["Nowsheen"],
            "room_id": room_map["0"],
            "year": 2026,
            "month": 9,
            "amount_due": Decimal("16500.00"),
            "amount_paid": Decimal("16500.00"),
            "status": "paid",
            "due_date": date(2026, 9, 1),
            "notes": None,
        },
        {
            "tenant_id": tenant_map["Dr Akhtar Hussain"],
            "room_id": room_map["1"],
            "year": 2026,
            "month": 6,
            "amount_due": Decimal("10000.00"),
            "amount_paid": Decimal("10000.00"),
            "status": "paid",
            "due_date": date(2026, 6, 18),
            "notes": None,
        },
        {
            "tenant_id": tenant_map["Dr Akhtar Hussain"],
            "room_id": room_map["6"],
            "year": 2026,
            "month": 6,
            "amount_due": Decimal("7000.00"),
            "amount_paid": Decimal("7000.00"),
            "status": "paid",
            "due_date": date(2026, 6, 18),
            "notes": None,
        },
        {
            "tenant_id": tenant_map["Bushra Fayaz"],
            "room_id": room_map["2"],
            "year": 2026,
            "month": 7,
            "amount_due": Decimal("8000.00"),
            "amount_paid": Decimal("8000.00"),
            "status": "paid",
            "due_date": date(2026, 7, 6),
            "notes": "Paid for July.",
        },
        {
            "tenant_id": tenant_map["Dr Deepmala"],
            "room_id": room_map["3"],
            "year": 2026,
            "month": 7,
            "amount_due": Decimal("10000.00"),
            "amount_paid": Decimal("10000.00"),
            "status": "paid",
            "due_date": date(2026, 7, 8),
            "notes": "Paid for July.",
        },
        {
            "tenant_id": tenant_map["Dr Anchal Dogra"],
            "room_id": room_map["4"],
            "year": 2026,
            "month": 7,
            "amount_due": Decimal("9000.00"),
            "amount_paid": Decimal("0.00"),
            "status": "pending",
            "due_date": date(2026, 7, 26),
            "notes": "Due this month.",
        },
        {
            "tenant_id": tenant_map["Dr Shradul"],
            "room_id": room_map["5"],
            "year": 2026,
            "month": 7,
            "amount_due": Decimal("7500.00"),
            "amount_paid": Decimal("7500.00"),
            "status": "paid",
            "due_date": date(2026, 7, 19),
            "notes": None,
        },
        {
            "tenant_id": tenant_map["Dr Karan"],
            "room_id": room_map["7"],
            "year": 2026,
            "month": 7,
            "amount_due": Decimal("8000.00"),
            "amount_paid": Decimal("0.00"),
            "status": "pending",
            "due_date": date(2026, 7, 4),
            "notes": "Electricity due 1020 and May/June rent pending; last payment 23 April.",
        },
        {
            "tenant_id": tenant_map["Rajeev Kumar"],
            "room_id": room_map["8"],
            "year": 2026,
            "month": 7,
            "amount_due": Decimal("8000.00"),
            "amount_paid": Decimal("0.00"),
            "status": "pending",
            "due_date": date(2026, 7, 1),
            "notes": "Advance available 20k.",
        },
        {
            "tenant_id": tenant_map["Pawan Kumar"],
            "room_id": room_map["9"],
            "year": 2026,
            "month": 7,
            "amount_due": Decimal("8000.00"),
            "amount_paid": Decimal("8000.00"),
            "status": "paid",
            "due_date": date(2026, 7, 5),
            "notes": None,
        },
        {
            "tenant_id": tenant_map["Dr Akanksha"],
            "room_id": room_map["10"],
            "year": 2026,
            "month": 7,
            "amount_due": Decimal("7000.00"),
            "amount_paid": Decimal("0.00"),
            "status": "pending",
            "due_date": date(2026, 7, 7),
            "notes": "Pending May/June rent.",
        },
        {
            "tenant_id": tenant_map["Dr Akanksha"],
            "room_id": room_map["11"],
            "year": 2026,
            "month": 7,
            "amount_due": Decimal("8000.00"),
            "amount_paid": Decimal("8000.00"),
            "status": "paid",
            "due_date": date(2026, 7, 7),
            "notes": "Last payment 28 May.",
        },
        {
            "tenant_id": tenant_map["Mehak"],
            "room_id": room_map["13"],
            "year": 2026,
            "month": 7,
            "amount_due": Decimal("8000.00"),
            "amount_paid": Decimal("8000.00"),
            "status": "paid",
            "due_date": date(2026, 7, 25),
            "notes": None,
        },
    ]

    op.bulk_insert(monthly_rents_table, monthly_rent_rows)

    rent_rows = connection.execute(sa.text("SELECT id, tenant_id, room_id, year, month FROM monthly_rents")).fetchall()
    rent_map = {
        (row[1], row[2], row[3], row[4]): row[0] for row in rent_rows
    }

    payment_rows = [
        {
            "tenant_id": tenant_map["Nowsheen"],
            "monthly_rent_id": rent_map[(tenant_map["Nowsheen"], room_map["0"], 2026, 9)],
            "payment_type": "rent",
            "amount": Decimal("16500.00"),
            "payment_date": date(2026, 9, 1),
            "notes": "Paid in full.",
        },
        {
            "tenant_id": tenant_map["Dr Akhtar Hussain"],
            "monthly_rent_id": rent_map[(tenant_map["Dr Akhtar Hussain"], room_map["1"], 2026, 6)],
            "payment_type": "rent",
            "amount": Decimal("10000.00"),
            "payment_date": date(2026, 6, 18),
            "notes": "Paid in full.",
        },
        {
            "tenant_id": tenant_map["Dr Akhtar Hussain"],
            "monthly_rent_id": rent_map[(tenant_map["Dr Akhtar Hussain"], room_map["6"], 2026, 6)],
            "payment_type": "rent",
            "amount": Decimal("7000.00"),
            "payment_date": date(2026, 6, 18),
            "notes": "Paid in full.",
        },
        {
            "tenant_id": tenant_map["Bushra Fayaz"],
            "monthly_rent_id": rent_map[(tenant_map["Bushra Fayaz"], room_map["2"], 2026, 7)],
            "payment_type": "rent",
            "amount": Decimal("8000.00"),
            "payment_date": date(2026, 7, 6),
            "notes": "Paid for July.",
        },
        {
            "tenant_id": tenant_map["Dr Deepmala"],
            "monthly_rent_id": rent_map[(tenant_map["Dr Deepmala"], room_map["3"], 2026, 7)],
            "payment_type": "rent",
            "amount": Decimal("10000.00"),
            "payment_date": date(2026, 7, 8),
            "notes": "Paid for July.",
        },
        {
            "tenant_id": tenant_map["Dr Shradul"],
            "monthly_rent_id": rent_map[(tenant_map["Dr Shradul"], room_map["5"], 2026, 7)],
            "payment_type": "rent",
            "amount": Decimal("7500.00"),
            "payment_date": date(2026, 7, 19),
            "notes": "Paid in full.",
        },
        {
            "tenant_id": tenant_map["Rajeev Kumar"],
            "monthly_rent_id": None,
            "payment_type": "advance",
            "amount": Decimal("20000.00"),
            "payment_date": date(2026, 3, 6),
            "notes": "Advance payment for July.",
        },
        {
            "tenant_id": tenant_map["Pawan Kumar"],
            "monthly_rent_id": rent_map[(tenant_map["Pawan Kumar"], room_map["9"], 2026, 7)],
            "payment_type": "rent",
            "amount": Decimal("8000.00"),
            "payment_date": date(2026, 7, 5),
            "notes": "Paid in full.",
        },
        {
            "tenant_id": tenant_map["Dr Akanksha"],
            "monthly_rent_id": rent_map[(tenant_map["Dr Akanksha"], room_map["11"], 2026, 7)],
            "payment_type": "rent",
            "amount": Decimal("8000.00"),
            "payment_date": date(2026, 5, 28),
            "notes": "Paid in full.",
        },
        {
            "tenant_id": tenant_map["Mehak"],
            "monthly_rent_id": rent_map[(tenant_map["Mehak"], room_map["13"], 2026, 7)],
            "payment_type": "rent",
            "amount": Decimal("8000.00"),
            "payment_date": date(2026, 7, 25),
            "notes": "Paid in full.",
        },
    ]

    op.bulk_insert(payments_table, payment_rows)


def downgrade() -> None:
    op.execute("DELETE FROM payments")
    op.execute("DELETE FROM monthly_rents")
    op.execute("DELETE FROM occupancies")
    op.execute("DELETE FROM tenants")
