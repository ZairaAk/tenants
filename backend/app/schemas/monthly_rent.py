from datetime import date, datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field

from app.models import RentStatus


class MonthlyRentBase(BaseModel):
    tenant_id: int
    room_id: int
    year: int = Field(ge=2000, le=2100)
    month: int = Field(ge=1, le=12)
    amount_due: Decimal = Field(gt=0, decimal_places=2)
    due_date: date | None = None
    notes: str | None = None


class MonthlyRentCreate(MonthlyRentBase):
    pass


class MonthlyRentUpdate(BaseModel):
    amount_due: Decimal | None = Field(default=None, gt=0, decimal_places=2)
    amount_paid: Decimal | None = Field(default=None, ge=0, decimal_places=2)
    status: RentStatus | None = None
    due_date: date | None = None
    notes: str | None = None


class MonthlyRentResponse(MonthlyRentBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    amount_paid: Decimal
    status: RentStatus
    created_at: datetime
    updated_at: datetime


def compute_rent_status(amount_due: Decimal, amount_paid: Decimal) -> RentStatus:
    if amount_paid <= 0:
        return RentStatus.PENDING
    if amount_paid >= amount_due:
        return RentStatus.PAID
    return RentStatus.PARTIAL
