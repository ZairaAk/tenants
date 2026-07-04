from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class AdminBase(BaseModel):
    username: str = Field(min_length=3, max_length=50)


class AdminCreate(AdminBase):
    password: str = Field(min_length=6, max_length=100)


class AdminUpdate(BaseModel):
    username: str | None = Field(default=None, min_length=3, max_length=50)
    password: str | None = Field(default=None, min_length=6, max_length=100)
    is_active: bool | None = None


class AdminResponse(AdminBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    is_active: bool
    created_at: datetime
    updated_at: datetime
