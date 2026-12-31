
"""align event and booking models

Revision ID: b40dea88b648
Revises: 98afb8155e98
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "b40dea88b648"
down_revision: Union[str, Sequence[str], None] = "98afb8155e98"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # 1. Rename existing event columns.
    # PostgreSQL preserves the existing values.

    op.alter_column(
        "events",
        "location",
        new_column_name="venue",
        existing_type=sa.String(length=255),
        existing_nullable=False,
    )

    op.alter_column(
        "events",
        "starts_at",
        new_column_name="event_date",
        existing_type=sa.DateTime(),
        existing_nullable=False,
    )

    op.alter_column(
        "events",
        "capacity",
        new_column_name="total_capacity",
        existing_type=sa.Integer(),
        existing_nullable=False,
    )

    # 2. Rename existing booking columns.

    op.alter_column(
        "bookings",
        "user_id",
        new_column_name="customer_id",
        existing_type=sa.Integer(),
        existing_nullable=False,
    )

    op.alter_column(
        "bookings",
        "status",
        new_column_name="booking_status",
        existing_type=sa.String(length=30),
        existing_nullable=False,
    )

    # 3. Add new event columns as nullable initially.

    op.add_column(
        "events",
        sa.Column("ticket_price", sa.Numeric(10, 2), nullable=True),
    )

    op.add_column(
        "events",
        sa.Column("available_capacity", sa.Integer(), nullable=True),
    )

    op.add_column(
        "events",
        sa.Column("status", sa.String(length=30), nullable=True),
    )

    # 4. Backfill existing event records.
    # Preserve existing confirmed bookings when calculating availability.

    op.execute(
        """
        UPDATE events AS e
        SET
            ticket_price = 0.00,
            available_capacity = GREATEST(
                e.total_capacity - COALESCE(
                    (
                        SELECT SUM(b.quantity)
                        FROM bookings AS b
                        WHERE b.event_id = e.id
                          AND b.booking_status = 'confirmed'
                    ),
                    0
                ),
                0
            ),
            status = 'approved'
        """
    )

    # 5. Enforce NOT NULL after backfilling.

    op.alter_column(
        "events",
        "ticket_price",
        existing_type=sa.Numeric(10, 2),
        nullable=False,
    )

    op.alter_column(
        "events",
        "available_capacity",
        existing_type=sa.Integer(),
        nullable=False,
    )

    op.alter_column(
        "events",
        "status",
        existing_type=sa.String(length=30),
        nullable=False,
    )

    # 6. Add the new booking price column.

    op.add_column(
        "bookings",
        sa.Column("total_price", sa.Numeric(10, 2), nullable=True),
    )

    # Historical booking prices are unavailable in the old schema.
    op.execute(
        """
        UPDATE bookings
        SET total_price = 0.00
        """
    )

    op.alter_column(
        "bookings",
        "total_price",
        existing_type=sa.Numeric(10, 2),
        nullable=False,
    )

    # 7. Replace the old event capacity constraint.
    # The old constraint survived the column rename.

    op.drop_constraint(
        "check_event_capacity",
        "events",
        type_="check",
    )

    # 8. Add the new event constraints.

    op.create_check_constraint(
        "check_event_total_capacity",
        "events",
        "total_capacity > 0",
    )

    op.create_check_constraint(
        "check_event_available_capacity",
        "events",
        "available_capacity >= 0",
    )

    op.create_check_constraint(
        "check_event_capacity_limit",
        "events",
        "available_capacity <= total_capacity",
    )

    op.create_check_constraint(
        "check_event_ticket_price",
        "events",
        "ticket_price >= 0",
    )

    op.create_check_constraint(
        "check_event_status",
        "events",
        "status IN ('draft', 'pending_review', 'approved', 'rejected', 'cancelled')",
    )

    # 9. Add new booking constraints.
    # check_booking_quantity already exists in the database.
    # We deliberately keep it and do not recreate it.

    op.create_check_constraint(
        "check_booking_total_price",
        "bookings",
        "total_price >= 0",
    )

    op.create_check_constraint(
        "check_booking_status",
        "bookings",
        "booking_status IN ('confirmed', 'cancelled')",
    )


def downgrade() -> None:
    # 1. Remove constraints introduced by this migration.

    op.drop_constraint(
        "check_booking_status",
        "bookings",
        type_="check",
    )

    op.drop_constraint(
        "check_booking_total_price",
        "bookings",
        type_="check",
    )

    # check_booking_quantity was present before this migration.
    # Do not drop it.

    op.drop_constraint(
        "check_event_status",
        "events",
        type_="check",
    )

    op.drop_constraint(
        "check_event_ticket_price",
        "events",
        type_="check",
    )

    op.drop_constraint(
        "check_event_capacity_limit",
        "events",
        type_="check",
    )

    op.drop_constraint(
        "check_event_available_capacity",
        "events",
        type_="check",
    )

    op.drop_constraint(
        "check_event_total_capacity",
        "events",
        type_="check",
    )

    # 2. Remove columns introduced by this migration.

    op.drop_column("bookings", "total_price")

    op.drop_column("events", "status")
    op.drop_column("events", "available_capacity")
    op.drop_column("events", "ticket_price")

    # 3. Restore the original booking column names.

    op.alter_column(
        "bookings",
        "booking_status",
        new_column_name="status",
        existing_type=sa.String(length=30),
        existing_nullable=False,
    )

    op.alter_column(
        "bookings",
        "customer_id",
        new_column_name="user_id",
        existing_type=sa.Integer(),
        existing_nullable=False,
    )

    # 4. Restore the original event column names.

    op.alter_column(
        "events",
        "total_capacity",
        new_column_name="capacity",
        existing_type=sa.Integer(),
        existing_nullable=False,
    )

    op.alter_column(
        "events",
        "event_date",
        new_column_name="starts_at",
        existing_type=sa.DateTime(),
        existing_nullable=False,
    )

    op.alter_column(
        "events",
        "venue",
        new_column_name="location",
        existing_type=sa.String(length=255),
        existing_nullable=False,
    )

    # 5. Restore the original event capacity constraint.

    op.create_check_constraint(
        "check_event_capacity",
        "events",
        "capacity > 0",
    )
