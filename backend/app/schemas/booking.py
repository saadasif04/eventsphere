
from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field


class BookingCreate(BaseModel):
    event_id: int = Field(gt=0)
    quantity: int = Field(gt=0)


class BookingResponse(BaseModel):
    id: int
    customer_id: int
    event_id: int
    quantity: int
    total_price: Decimal
    booking_status: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class BookingListResponse(BaseModel):
    items: list[BookingResponse]
    total: int
    page: int
    limit: int
    pages: int
