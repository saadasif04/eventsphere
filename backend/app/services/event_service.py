
from math import ceil

from sqlalchemy.orm import Session

from app.models import Event
from app.schemas.event import EventCreate, EventUpdate


def create_event(
    db: Session,
    event_data: EventCreate,
    organizer_id: int,
) -> Event:
    event = Event(
        **event_data.model_dump(),
        organizer_id=organizer_id,
        available_capacity=event_data.total_capacity,
        status="draft",
    )

    db.add(event)
    db.commit()
    db.refresh(event)

    return event


def _paginate(query, page: int, limit: int) -> dict:
    total = query.count()

    events = (
        query
        .order_by(Event.event_date.asc())
        .offset((page - 1) * limit)
        .limit(limit)
        .all()
    )

    return {
        "items": events,
        "total": total,
        "page": page,
        "limit": limit,
        "pages": ceil(total / limit) if total else 0,
    }


def get_events(
    db: Session,
    page: int = 1,
    limit: int = 10,
    search: str | None = None,
    category: str | None = None,
    venue: str | None = None,
) -> dict:
    query = db.query(Event).filter(Event.status == "approved")

    if search:
        query = query.filter(Event.title.ilike(f"%{search}%"))

    if category:
        query = query.filter(Event.category.ilike(f"%{category}%"))

    if venue:
        query = query.filter(Event.venue.ilike(f"%{venue}%"))

    return _paginate(query, page, limit)


def get_organizer_events(
    db: Session,
    organizer_id: int,
    page: int = 1,
    limit: int = 10,
) -> dict:
    query = db.query(Event).filter(
        Event.organizer_id == organizer_id
    )

    return _paginate(query, page, limit)


def get_pending_events(
    db: Session,
    page: int = 1,
    limit: int = 10,
) -> dict:
    query = db.query(Event).filter(
        Event.status == "pending_review"
    )

    return _paginate(query, page, limit)


def get_event(db: Session, event_id: int) -> Event | None:
    return db.query(Event).filter(Event.id == event_id).first()


def get_public_event(db: Session, event_id: int) -> Event | None:
    return (
        db.query(Event)
        .filter(
            Event.id == event_id,
            Event.status == "approved",
        )
        .first()
    )


def update_event(
    db: Session,
    event_id: int,
    event_data: EventUpdate,
) -> Event:
    # Lock the row while changing event details and capacity.
    event = (
        db.query(Event)
        .filter(Event.id == event_id)
        .with_for_update()
        .first()
    )

    if event is None:
        raise ValueError("Event not found")

    if event.status == "cancelled":
        raise ValueError("Cancelled events cannot be edited")

    updates = event_data.model_dump(exclude_unset=True)

    # These fields must never be explicitly set to None.
    required_fields = {
        "title",
        "category",
        "venue",
        "event_date",
        "ticket_price",
        "total_capacity",
    }

    for field, value in updates.items():
        if field in required_fields and value is None:
            raise ValueError(f"{field} cannot be null")

    # Calculate how many tickets have already been sold.
    tickets_sold = event.total_capacity - event.available_capacity

    new_capacity = updates.get(
        "total_capacity",
        event.total_capacity,
    )

    if new_capacity < tickets_sold:
        raise ValueError(
            f"Capacity cannot be less than tickets already sold ({tickets_sold})"
        )

    # Preserve the number of tickets already sold.
    event.available_capacity = new_capacity - tickets_sold

    for field, value in updates.items():
        if field != "total_capacity":
            setattr(event, field, value)

    event.total_capacity = new_capacity

    # Any edits to a non-draft event require administrator review again.
    if event.status != "draft":
        event.status = "pending_review"

    db.commit()
    db.refresh(event)

    return event


def submit_event(
    db: Session,
    event: Event,
) -> Event:
    if event.status not in ("draft", "rejected"):
        raise ValueError(
            "Only draft or rejected events can be submitted for review"
        )

    event.status = "pending_review"

    db.commit()
    db.refresh(event)

    return event


def approve_event(
    db: Session,
    event: Event,
) -> Event:
    if event.status != "pending_review":
        raise ValueError("Only pending events can be approved")

    event.status = "approved"

    db.commit()
    db.refresh(event)

    return event


def reject_event(
    db: Session,
    event: Event,
) -> Event:
    if event.status != "pending_review":
        raise ValueError("Only pending events can be rejected")

    event.status = "rejected"

    db.commit()
    db.refresh(event)

    return event


def cancel_event(
    db: Session,
    event: Event,
) -> Event:
    if event.status == "cancelled":
        raise ValueError("Event is already cancelled")

    event.status = "cancelled"

    db.commit()
    db.refresh(event)

    return event
