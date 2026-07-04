from datetime import date, datetime

from pydantic import BaseModel, ConfigDict, model_validator


class OccupancyBase(BaseModel):
    tenant_id: int
    room_id: int
    move_in_date: date
    move_out_date: date | None = None
    notes: str | None = None

    @model_validator(mode="after")
    def validate_dates(self) -> "OccupancyBase":
        if self.move_out_date and self.move_out_date < self.move_in_date:
            raise ValueError("move_out_date must be on or after move_in_date")
        return self


class OccupancyCreate(OccupancyBase):
    pass


class OccupancyUpdate(BaseModel):
    tenant_id: int | None = None
    room_id: int | None = None
    move_in_date: date | None = None
    move_out_date: date | None = None
    notes: str | None = None

    @model_validator(mode="after")
    def validate_dates(self) -> "OccupancyUpdate":
        if (
            self.move_in_date
            and self.move_out_date
            and self.move_out_date < self.move_in_date
        ):
            raise ValueError("move_out_date must be on or after move_in_date")
        return self


class OccupancyResponse(OccupancyBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    created_at: datetime
    updated_at: datetime
