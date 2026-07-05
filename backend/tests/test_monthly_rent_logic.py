from decimal import Decimal

from app.models import MonthlyRent, RentStatus
from app.crud.monthly_rent import allocate_advance_balance


def test_allocate_advance_balance_applies_to_future_monthly_rents():
    rents = [
        MonthlyRent(
            year=2026,
            month=7,
            amount_due=Decimal("1000"),
            amount_paid=Decimal("0"),
            status=RentStatus.PENDING,
        ),
        MonthlyRent(
            year=2026,
            month=8,
            amount_due=Decimal("1000"),
            amount_paid=Decimal("200"),
            status=RentStatus.PARTIAL,
        ),
        MonthlyRent(
            year=2026,
            month=9,
            amount_due=Decimal("1000"),
            amount_paid=Decimal("0"),
            status=RentStatus.PENDING,
        ),
    ]

    remaining = allocate_advance_balance(rents, Decimal("1500"))

    assert remaining == Decimal("0")
    assert rents[0].amount_paid == Decimal("1000")
    assert rents[0].status == RentStatus.PAID
    assert rents[1].amount_paid == Decimal("700")
    assert rents[1].status == RentStatus.PARTIAL
    assert rents[2].amount_paid == Decimal("0")
    assert rents[2].status == RentStatus.PENDING
