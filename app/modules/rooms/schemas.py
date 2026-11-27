from datetime import datetime
from pydantic import BaseModel, Field


class RoomCreate(BaseModel):
    name: str = Field(min_length=1, max_length=255)
    capacity: int = Field(ge=1)
    description: str | None = None


class RoomOut(BaseModel):
    id: int
    name: str
    capacity: int
    description: str | None
    created_at: datetime

    model_config = {"from_attributes": True}