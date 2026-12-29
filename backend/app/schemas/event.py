from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class EventCreate(BaseModel):
    title: str = Field(min_length=3, max_length=150)
    description: str | None = None
    category: str = Field(min_length=2, max_length=100)
    location: str = Field(min_length=2, max_length=255)
    starts_at: datetime
    capacity: int = Field(gt=0)


class EventUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=3, max_length=150)
    description: str | None = None
    category: str | None = Field(default=None, min_length=2, max_length=100)
    location: str | None = Field(default=None, min_length=2, max_length=255)
    starts_at: datetime | None = None
    capacity: int | None = Field(default=None, gt=0)


class EventResponse(BaseModel):
    id: int
    title: str
    description: str | None
    category: str
    location: str
    starts_at: datetime
    capacity: int
    organizer_id: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
    
class EventListResponse(BaseModel):
    items: list[EventResponse]
    total: int
    page: int
    limit: int
    pages: int