from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field

from app.models import Floor, RoomType


class RoomBase(BaseModel):
    room_number: str = Field(min_length=1, max_length=20)
    floor: Floor
    room_type: RoomType
    monthly_rent: Decimal = Field(gt=0, decimal_places=2)
    notes: str | None = None


class RoomCreate(RoomBase):
    pass


class RoomUpdate(BaseModel):
    room_number: str | None = Field(default=None, min_length=1, max_length=20)
    floor: Floor | None = None
    room_type: RoomType | None = None
    monthly_rent: Decimal | None = Field(default=None, gt=0, decimal_places=2)
    is_active: bool | None = None
    notes: str | None = None


class RoomResponse(RoomBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    is_active: bool
    created_at: datetime
    updated_at: datetime
