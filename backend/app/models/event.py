
from datetime import datetime
from decimal import Decimal

from sqlalchemy import (
    String,
    Text,
    Integer,
    DateTime,
    ForeignKey,
    CheckConstraint,
    Numeric,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.session import Base


class Event(Base):
    __tablename__ = "events"

    __table_args__ = (
        CheckConstraint(
            "total_capacity > 0",
            name="check_event_total_capacity",
        ),
        CheckConstraint(
            "available_capacity >= 0",
            name="check_event_available_capacity",
        ),
        CheckConstraint(
            "available_capacity <= total_capacity",
            name="check_event_capacity_limit",
        ),
        CheckConstraint(
            "ticket_price >= 0",
            name="check_event_ticket_price",
        ),
        CheckConstraint(
            "status IN ('draft', 'pending_review', 'approved', 'rejected', 'cancelled')",
            name="check_event_status",
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True, index=True)

    title: Mapped[str] = mapped_column(String(150))
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    category: Mapped[str] = mapped_column(String(100))
    venue: Mapped[str] = mapped_column(String(255))
    event_date: Mapped[datetime] = mapped_column(DateTime)

    ticket_price: Mapped[Decimal] = mapped_column(Numeric(10, 2))
    total_capacity: Mapped[int] = mapped_column(Integer)
    available_capacity: Mapped[int] = mapped_column(Integer)

    status: Mapped[str] = mapped_column(
        String(30),
        default="pending_review",
    )

    organizer_id: Mapped[int] = mapped_column(ForeignKey("users.id"))

    created_at: Mapped[datetime] = mapped_column(
        DateTime,
        default=datetime.utcnow,
    )

    organizer: Mapped["User"] = relationship(
        back_populates="organized_events"
    )

    bookings: Mapped[list["Booking"]] = relationship(
        back_populates="event"
    )
