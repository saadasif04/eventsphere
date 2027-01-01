
from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field


class EventCreate(BaseModel):
    title: str = Field(min_length=3, max_length=150)
    description: str | None = None
    category: str = Field(min_length=2, max_length=100)
    venue: str = Field(min_length=2, max_length=255)
    event_date: datetime
    ticket_price: Decimal = Field(
        ge=0,
        max_digits=10,
        decimal_places=2,
    )
    total_capacity: int = Field(gt=0)


class EventUpdate(BaseModel):
    title: str | None = Field(
        default=None,
        min_length=3,
        max_length=150,
    )
    description: str | None = None
    category: str | None = Field(
        default=None,
        min_length=2,
        max_length=100,
    )
    venue: str | None = Field(
        default=None,
        min_length=2,
        max_length=255,
    )
    event_date: datetime | None = None
    ticket_price: Decimal | None = Field(
        default=None,
        ge=0,
        max_digits=10,
        decimal_places=2,
    )
    total_capacity: int | None = Field(
        default=None,
        gt=0,
    )


class EventResponse(BaseModel):
    id: int
    title: str
    description: str | None
    category: str
    venue: str
    event_date: datetime
    ticket_price: Decimal
    total_capacity: int
    available_capacity: int
    status: str
    organizer_id: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class EventListResponse(BaseModel):
    items: list[EventResponse]
    total: int
    page: int
    limit: int
    pages: int
