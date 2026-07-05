from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field, field_validator

from app.models import Floor, RoomType, normalize_floor, normalize_room_type


class RoomBase(BaseModel):
    room_number: str = Field(min_length=1, max_length=20)
    floor: Floor
    room_type: RoomType
    monthly_rent: Decimal = Field(gt=0, decimal_places=2)
    notes: str | None = None

    @field_validator("floor", mode="before")
    @classmethod
    def normalize_floor_value(cls, value: object) -> Floor:
        if value is None:
            return Floor.UNKNOWN
        return normalize_floor(value)

    @field_validator("room_type", mode="before")
    @classmethod
    def normalize_room_type_value(cls, value: object) -> RoomType:
        if value is None:
            return RoomType.UNKNOWN
        return normalize_room_type(value)


class RoomCreate(RoomBase):
    pass


class RoomUpdate(BaseModel):
    room_number: str | None = Field(default=None, min_length=1, max_length=20)
    floor: Floor | None = None
    room_type: RoomType | None = None
    monthly_rent: Decimal | None = Field(default=None, gt=0, decimal_places=2)
    is_active: bool | None = None
    notes: str | None = None

    @field_validator("floor", mode="before")
    @classmethod
    def normalize_floor_value(cls, value: object) -> Floor | None:
        if value is None:
            return None
        return normalize_floor(value)

    @field_validator("room_type", mode="before")
    @classmethod
    def normalize_room_type_value(cls, value: object) -> RoomType | None:
        if value is None:
            return None
        return normalize_room_type(value)


class RoomResponse(RoomBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    is_active: bool
    created_at: datetime
    updated_at: datetime
