from datetime import date, datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field, model_validator

from app.models import PaymentType


class PaymentBase(BaseModel):
    tenant_id: int
    payment_type: PaymentType
    amount: Decimal = Field(gt=0, decimal_places=2)
    payment_date: date
    monthly_rent_id: int | None = None
    notes: str | None = None

    @model_validator(mode="after")
    def validate_payment_type(self) -> "PaymentBase":
        if self.payment_type == PaymentType.RENT and self.monthly_rent_id is None:
            raise ValueError("monthly_rent_id is required for rent payments")
        if self.payment_type == PaymentType.ADVANCE and self.monthly_rent_id is not None:
            raise ValueError("monthly_rent_id must be null for advance payments")
        return self


class PaymentCreate(PaymentBase):
    pass


class PaymentUpdate(BaseModel):
    payment_type: PaymentType | None = None
    amount: Decimal | None = Field(default=None, gt=0, decimal_places=2)
    payment_date: date | None = None
    monthly_rent_id: int | None = None
    notes: str | None = None


class PaymentResponse(PaymentBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    created_at: datetime
    updated_at: datetime
