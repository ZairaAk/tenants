from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field


class TenantBase(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    phone: str | None = Field(default=None, max_length=20)
    email: str | None = Field(default=None, max_length=100)
    id_proof: str | None = Field(default=None, max_length=100)
    notes: str | None = None


class TenantCreate(TenantBase):
    pass


class TenantUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=100)
    phone: str | None = Field(default=None, max_length=20)
    email: str | None = Field(default=None, max_length=100)
    id_proof: str | None = Field(default=None, max_length=100)
    notes: str | None = None
    is_active: bool | None = None


class TenantResponse(TenantBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    advance_balance: Decimal
    is_active: bool
    created_at: datetime
    updated_at: datetime
