
from datetime import datetime
from decimal import Decimal

from sqlalchemy import (
    Integer,
    DateTime,
    ForeignKey,
    String,
    CheckConstraint,
    Numeric,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.session import Base


class Booking(Base):
    __tablename__ = "bookings"

    __table_args__ = (
        CheckConstraint(
            "quantity > 0",
            name="check_booking_quantity",
        ),
        CheckConstraint(
            "total_price >= 0",
            name="check_booking_total_price",
        ),
        CheckConstraint(
            "booking_status IN ('confirmed', 'cancelled')",
            name="check_booking_status",
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True, index=True)

    customer_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    event_id: Mapped[int] = mapped_column(ForeignKey("events.id"))

    quantity: Mapped[int] = mapped_column(Integer)
    total_price: Mapped[Decimal] = mapped_column(Numeric(10, 2))

    booking_status: Mapped[str] = mapped_column(
        String(30),
        default="confirmed",
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime,
        default=datetime.utcnow,
    )

    customer: Mapped["User"] = relationship(
        back_populates="bookings"
    )

    event: Mapped["Event"] = relationship(
        back_populates="bookings"
    )
